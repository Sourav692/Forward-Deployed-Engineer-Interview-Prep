# Travel Agent Worked Example — Technical Deep Dives (Interview Format)

> **The goal:** defend the corrected design under follow-ups: what each component now owns, what the cache may reuse, how agents reach retrieval and tools, and when another agent is worth its cost.

## 30-Second Cheat Sheet

- **Same components, new scope:** the gateway holds rate limiting, the cache is checked first, agents own their RAG and tools, and the **synthesiser is the one addition**.
- **Semantic cache:** matches by **embedding similarity**, so a hit skips the **whole fan-out**. Require the **answer-changing parameters** (route, date, cabin, company) to match **exactly**.
- **Never cache actions:** a booking or payment is **an action, not an answer**.
- **Retrieval:** **shared** (residency and guardrails in one place) or **per-agent** (framework default, risks duplicate embedding stacks). The real mistake is **drawing RAG as a peer of the agents**.
- **Regional or global stores:** regional eases **residency and latency**; global is **simpler and consistent**. **Regional stores aren't what compliance means.**
- **Another agent earns its cost** only when its **tools, guardrails or scaling needs differ** from every existing agent's.
- **MCP:** `tools/list` and `list_changed` refresh a **connected** server's tools. **Discovery isn't authorisation.**
- **Identity:** send the **access token** to APIs, **not the ID token**.

---

## 1. Components and What Changed from the Draft

- **The component list matches the first draft.**
- The gateway, the cache and the agent-owned services have **a new scope**, and **the synthesiser is new**.
- The table merges both source component tables.

| Component | Purpose | Change |
|---|---|---|
| **Client** | Web and mobile app where users search, book and manage trips | Unchanged |
| **Authentication** | **Runs first**, before any other step. Confirms identity through **SSO with OpenID Connect** (an identity layer built on OAuth 2.0), issuing **JWTs** as tokens | Unchanged |
| **Load balancer** | Shares traffic across API instances to keep the service available | Unchanged |
| **API gateway** | **The one way in.** Routing, request validation and throttling form a **single policy layer** rather than an extra hop | **Now holds rate limiting** |
| **Supervisor agent** | Reads the query and **checks the cache**. Only on a miss does it choose which specialised agents to spawn | **Refocused** |
| **Semantic cache** | Consulted **as soon as the supervisor has the query**. On a hit, the answer goes back with **no agent spawned** | **Now checked first** |
| **Search, Booking, Pricing, Recommendation and Policy agents** | Each fetches its own domain context and calls its own tools. **Booking talks to the payment gateway itself**; nothing passes through a single shared LLM step | **Own their RAG and tools** |
| **Regional vector DBs (AMER, EMEA, APJ)** | Still the shared retrieval layer, but now **something agents call into when they choose**, not a stage every request passes in turn | **Called, not passed through** |
| **MCP tool registry** | **Finds tools at run time.** Any agent can reach it on its own, whenever it needs to | **Reached by each agent** |
| **External APIs** | Flight, hotel, map and payment providers, **called through MCP servers** | **Reached by each agent** |
| **Synthesiser agent** | Combines the output of every agent that ran, **settles conflicts** (for example, Policy overriding a Booking choice) and returns **one coherent reply** | **Added** |
| **Monitoring and logging** | Records latency, token usage, failures and **per-agent traces** for the whole request | Unchanged |

### Four identity terms, kept apart

| Term | What it does |
|---|---|
| **OAuth 2.0** | Lets an app act with a user's permission. **On its own, doesn't say who the user is** |
| **OpenID Connect (OIDC)** | **Adds that identity** as a signed **ID token** |
| **SSO** (single sign-on) | The one company login that uses it |
| **JWT** (JSON Web Token) | A signed token **format** |

- **ID token:** tells the **client** who signed in. It's a JWT.
- **Access token:** tells an **API** what a request may do. A separate token, often also a JWT.
- **Send the access token to APIs, not the ID token.**

### What the table doesn't contain

- No separate **rate limiter**.
- No shared **retrieval stage**.
- No shared **LLM step**.
- No shared **tool stage**.
- Each became **a behaviour of another component** or **a backend service agents call**.

> **Soundbite:** "Same boxes as the draft; the rate limiter, retrieval stage, LLM step and tool stage became behaviours or backend services."

---

## 2. The Semantic Cache: Placement, Matching and What May Be Reused

### Two kinds of cache

| Cache | Hits on | Example |
|---|---|---|
| **Traditional** | Only an **exact repeat** of a request | Misses "Flights from FRA to SIN on Tuesday" after "Fly Frankfurt to Singapore next Tuesday" |
| **Semantic** | **Near-duplicates**: turns the question into an **embedding** and returns a stored answer when an earlier question's embedding is **similar enough** | Can share one answer for both, once both dates resolve to **the same calendar day** |

> **Embedding** = a list of numbers that represents a text's meaning.

- **Redis LangCache**, which the source cites, works this way: it matches similar questions **by embedding similarity rather than exact text**.

### Why placement makes it worth more here

- **Placed before the supervisor**, a hit **skips the entire fan-out of agents**.
- Further down, it would save only **a single model call**.

### The same similarity is the risk

- "FRA to SIN on **Tuesday**" and "FRA to SIN on **Wednesday**" embed **almost identically**, yet need **different answers**.
- **The fix:**
  1. **Extract the parameters that change the answer:** route, date, cabin, the traveller's company.
  2. **Require them to match exactly.**
  3. Use **embedding similarity only for the wording around them**.
- **The cost:** the system must decide whether a similar earlier answer **really applies** to the new request.

### What may be reused (the casebook's reasoning, not the source's)

> **Caveat:** the source doesn't say which queries may be served from the cache, and its level calibration marks that as **what a senior answer is missing**. The points below are the casebook's reasoning.

| Limit | Why |
|---|---|
| **Fares and seat availability change** | A cached price may be **stale** by the time a second user asks |
| **No cross-user personal or policy details** | A cached reply must not carry **one user's personal or policy-specific details** to another user |
| **Never replay a booking or payment** | It's **an action, not an answer** |

- **In the interview:** name these limits and **ask the customer for freshness and personalisation rules** before you set a hit-rate target.

> **Soundbite:** "Match the answer-changing parameters exactly, use similarity only for the wording, and never replay an action from the cache."

<!-- DIAGRAM:deep-dives START -->
```mermaid
sequenceDiagram
  participant U as Traveller
  participant C as Semantic cache
  participant S as Supervisor
  participant B as Booking
  participant P as Policy
  participant Y as Synthesiser
  participant M as Flight / Payment MCP
  U->>C: FRA to SIN on Wednesday
  C-->>S: similar to Tuesday entry, but date differs: miss
  S->>B: start (after Search and Pricing fare)
  S->>P: start rules lookup
  B->>M: hold fare (no payment)
  P->>Y: fare breaks company policy
  Y->>M: release hold
  Y->>U: one consistent reply, nothing charged
```
<!-- DIAGRAM:deep-dives END -->

---

## 3. Retrieval: a Shared Service or Per-Agent RAG

- **Once retrieval leaves the request path**, you still have to decide how agents reach it.
- **Two defensible positions:**

| Option | What it gives | What it costs |
|---|---|---|
| **A shared retrieval service** | **One place** to enforce **data residency** (keeping data in the region where rules require it) and **guardrails** (rules on what content may be retrieved or returned) | **Every agent depends on that one service**, so its outage or slowdown reaches all of them |
| **Per-agent retrieval** | Each agent wires retrieval as **one of its tools**. Matches how **LangGraph and CrewAI** attach tools per agent; CrewAI's docs give each agent its own `tools` list, so this is **the framework default** | **Without governance**, several copies of the **embedding stack** (the models, indexes and pipelines that turn text into searchable vectors) |

### The mistake an interviewer listens for

- **You can defend either choice.**
- **The real mistake:** drawing **RAG beside the agents as if it were one of them**.
- **Retrieval is infrastructure, or a tool an agent calls.** It doesn't answer the user.

### Where the level calibration puts it

- **Staff level:** shared for residency and guardrails, **or** per-agent **with governance** so embedding infrastructure isn't duplicated.
- **What the Staff answer still misses:** **who owns each regional vector database and the MCP tool registry**.

> **Soundbite:** "Either is defensible. The mistake is drawing RAG as a peer of the agents: it's infrastructure or a tool."

---

## 4. Regional or Global Vector Stores

- **Both the draft and the corrected design** keep separate vector stores for **AMER, EMEA and APJ**.
- **The alternative:** one global store.

| Option | Gains | Costs |
|---|---|---|
| **Stores per region** | **Residency rules are easier to meet** (a region's content and queries stay in that region); **lower retrieval latency** (the store sits near its users) | **Running three stores** and keeping them consistent where they should agree |
| **One global store** | **Simpler to run**; regions stay **consistent automatically** | **Distance for some users**; a **harder residency story** |

### The GDPR caution (from the source)

> **GDPR** = the General Data Protection Regulation, the EU's data-privacy law.

- **GDPR Article 46** allows transfers outside the EU **under appropriate safeguards**.
- So **regional stores help with residency requirements**, but **they aren't what compliance means**.
- And **a global store isn't automatically non-compliant**.

### What even the Principal answer can't supply

- **Principal answer:** make this call **region by region** on an **active-active** footprint.
- **Still missing:** **each region's residency rules** and **the real traffic mix**. Only the customer can give them.

> **Soundbite:** "Regional stores help with residency, but they aren't what compliance means, and a global store isn't automatically non-compliant."

---

## 5. When Another Agent Earns Its Cost

### What every extra agent costs

- **Coordination:** the supervisor must decide whether to start it.
- **A synthesis step you pay for:** the synthesiser must merge and reconcile its output.
- **A single agent with several tools avoids both.**

### When to pay it

- When sub-tasks **differ in their tools or guardrails**, or **must scale on their own**.
- **Booking and Policy plainly do:**

| Agent | Tools | Guardrails |
|---|---|---|
| **Booking** | Payment and flight tools | Must be careful with **actions that spend money** |
| **Policy** | The company's rules | Must be able to **overrule the others** |

- **Merging them into one agent** would mix those tools and guardrails **in one loop**.

### The admission rule

- The level calibration says a **Staff answer still misses** the rule for when a new agent earns its coordination overhead.
- **A workable rule follows from the above:**
  - **Add an agent only when its tools, guardrails or scaling needs differ from every existing agent's.**
  - **Otherwise, give an existing agent another tool.**

> **Soundbite:** "Add an agent only when its tools, guardrails or scaling needs differ; otherwise give an existing agent another tool."

---

## 6. Tools and MCP Discovery

### What "finds tools at run time" really means

- In the **MCP specification**, a client **discovers a server's tools** by calling `tools/list`.
- The server can send a `list_changed` **notification** when its tools change.
- **Those calls only discover and refresh the tools of a server the client is already connected to.**

### A new provider is a new server

- **A new hotel provider is a new server.**
- So the registry must also know **which servers exist and how to reach them**, from **configuration or a server registry**.
- **Once connected**, `tools/list` and `list_changed` let its tools appear **without redeploying every agent**.

### Who calls the registry

- **Any agent that needs a tool calls the registry on its own.**
- **Booking** finds and calls the **Flight and Payment MCP servers** during its own loop.
- The **payment gateway is reached directly by Booking**, not through a shared stage.

### Discovery isn't authorisation (the casebook's caution, not the source's)

> **Caveat:** this point is added in the casebook rather than taken from the source.

- **Discovering a tool doesn't authorise a particular user to use it.**
- **The user's identity from authentication must reach the tool call**, so that:
  - **Booking pays with the right account.**
  - **Policy applies the right company's rules.**
- The MCP spec's **authorisation section for HTTP transports builds on OAuth 2.1**.
  - So a tool server can **require a token issued for that user** instead of trusting whichever agent calls it.

> **Soundbite:** "Discovery tells an agent a tool exists; the user's token decides whether this request may use it."

---

## 7. The Airport Mental Model

- The source compares the corrected design to **an international airport**, stretched to cover the cache gate and the synthesiser.
- The table merges both versions of the comparison.

| Airport | System |
|---|---|
| **Travellers** | Users |
| **Terminal entrance** | Authentication |
| **Security screening and bag scan in a single lane, not two** | API gateway **with rate limiting inside it** |
| **Help desk that asks "have we answered this already?"** | Semantic cache, checked **before any staff member is sent out** |
| **Control tower** | Supervisor agent |
| **Airline crews, each with its own manuals and radios** | Specialised agents, each with **its own retrieval and tool access** |
| **Reference binders kept at each desk** | Vector databases, **used by whichever desk needs them** |
| **Ground handlers, caterers and fuel trucks** | External APIs (flights, hotels, maps, payments) |
| **Dispatcher who writes one departure report from every crew (added)** | Synthesiser agent |
| **CCTV and the operations room** | Monitoring, logging and observability |

### How it maps onto the five fixes

| Fault | Airport picture |
|---|---|
| **1** | Screening happens **in the lane travellers already walk through**, not in a side room they never leave |
| **2** | The **help desk answers repeat questions** before any crew is sent |
| **3** | Crews **consult binders only when they need them** |
| **4** | Crews **use their own radios** rather than queueing for one |
| **5** | The **dispatcher turns many crews' reports into one** |

---

## 8. Sources

> The source checked these references on **27 September 2026**. Each line gives the claim it supports.

| Reference | Claim it supports |
|---|---|
| **OpenID Connect Core 1.0** | OIDC is the identity layer on OAuth 2.0; **OAuth alone doesn't authenticate a user** |
| **MCP specification: Tools** | Clients discover tools with `tools/list` and get `list_changed` notifications: the dynamic discovery the registry relies on |
| **Agents (CrewAI docs)** | Each agent carries its own `tools` list, so **per-agent tool wiring is the framework default** |
| **Semantic caching with Redis LangCache** | Semantic caches match similar questions **by embedding similarity, not exact text** |
| **GDPR Article 46: transfers subject to appropriate safeguards** | GDPR allows safeguarded transfers, so **regional stores help with residency** rather than being what compliance means |

### Supporting references

- **OpenID Connect Core 1.0, section 2** and **RFC 9068:** ID tokens and JWT access tokens.
- **MCP specification: Tools** and **MCP authorisation:** discovery scope and **OAuth 2.1**.
- **Stripe idempotent requests:** safe payment retries.

---

## Quick Recall: Lines to Say in the Interview

- "The synthesiser is the only new box; the rest got a new scope."
- "Send the access token to APIs, not the ID token."
- "A semantic hit before the supervisor skips the whole fan-out, not one model call."
- "Tuesday and Wednesday embed almost the same, so route, date, cabin and company must match exactly."
- "A booking is an action, not an answer: it's never replayed from the cache."
- "Shared or per-agent retrieval are both defensible; drawing RAG as an agent isn't."
- "Regional stores help with residency, but GDPR Article 46 allows safeguarded transfers, so they aren't compliance by themselves."
- "Add an agent only when its tools, guardrails or scaling needs differ from every existing agent's."
- "`tools/list` refreshes a connected server; a new provider is a new server the registry has to know about."
