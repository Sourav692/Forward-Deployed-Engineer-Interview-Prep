# Travel Agent Worked Example — Design Walkthrough (Interview Format)

> **The goal:** take the rigid draft apart fault by fault, redraw it so each agent runs its own loop, and turn the five fixes into questions you can put to any multi-agent diagram.

## 30-Second Cheat Sheet

- **The draft is a rigid pipeline:** five agents fan out, then squeeze through **one cache, one retrieval stage, one LLM step, one tool stage**.
- **Fault 1:** a **rate limiter box that leads nowhere**. Fix: rate limiting **inside the API gateway**.
- **Fault 2:** the **cache after the agents**. Fix: the supervisor **checks the cache first**; a hit spawns **no agent**.
- **Fault 3:** **retrieval forced on every agent**. Fix: each agent retrieves **in its own loop, only when needed**.
- **Fault 4:** **one shared LLM and tool turn**. Fix: a **shared backend** each agent calls on demand.
- **Fault 5:** **no merge step**. Fix: a named **synthesiser** that settles conflicts (Policy overrides Booking).
- **Data flow:** still **ten steps**, new order: the **cache check comes before any agent decision**.
- **Carry out of the room:** the **five review questions**, one per fault.

---

## 1. Read the Draft as a Pipeline

- **Why start from the draft:** principles stay abstract until you watch them repair a real diagram.
- **What the draft was:** a **rigid pipeline**.
  - Five agents fanned out.
  - Then all their work squeezed through, one after another:
    1. A single shared **cache**.
    2. A single **retrieval** stage.
    3. A single **LLM** step.
    4. A single **tool-calling** stage.

### The draft as a picture (casebook's reconstruction)

> **Caveat:** this redraw is an illustration made for the casebook from the source's description, not an original source figure.

**Load balancer → (Rate limiter, no exit) · five agents fan out → shared cache → retrieval → LLM step → tool calling → reply (no named merge)**

| Marker | Fault |
|---|---|
| **1** | A rate limiter with no exit |
| **2** | The cache after the agents |
| **3** | One compulsory retrieval stage |
| **4** | One shared LLM step and one shared tool stage |
| **5** | No named merge before the reply |

### Why study it

- **Most first-pass multi-agent sketches repeat the same five faults**, including the ones you'll draw under time pressure.
- **Keep the habit of spotting them.** The fixed diagram matters less.

### Where the five faults came from

| Review | What it found |
|---|---|
| **Architecture review** of the draft | The first four faults |
| **Separate blueprint**, written independently | The same four, **plus the fifth**: a named synthesiser to fill the missing aggregation step |

- The corrected design **combines all five**.

---

## 2. Fault 1: a Rate Limiter That Leads Nowhere

- **The draft:** a Rate Limiter box hung off the load balancer, **side by side with the gateway**.
  - **No line left it**, so anything sent there went nowhere. A **dead end**.
- **Why that's wrong:** rate limiting is **a rule the gateway applies to every request**, not a route a request takes.
  - A separate box implies a component requests **travel through**.
  - Rate limiting is a **behaviour of the component they already travel through**.
- **The fix:** move it **inside the API gateway**.
  - The gateway becomes the **single policy layer** for routing, request validation and throttling.

> **Throttling** = refusing or delaying requests over a set rate.

- **You can still run rate limiting as its own service** behind the scenes.
- **What the diagram must show:** where it's **enforced**, on the one path every request takes, **with no extra hop**.

> **Soundbite:** "Rate limiting is a rule the gateway applies to every request, not a box that leads nowhere."

---

## 3. Fault 2: a Cache Behind the Work It Should Avoid

- **The draft:** the cache sat **behind the five agents**, consulted only **after they'd all run**.
- **Why that's wrong:** a cache exists to **cut LLM latency and cost**.
  - It can only do that if it comes **before the costly work**.
  - A hit after all five agents have run **avoids nothing**.
- **The fix:** the cache is the **first thing the supervisor checks**.
  - Make the check **plain code that runs before the supervisor's own model call**.
  - Why: if the supervisor is itself an LLM agent, a lookup after it reasons about the query **has already spent one model call**.
- **The two outcomes:**
  - **Hit** → the stored answer goes straight back, **no agent is spawned at all**.
  - **Miss** → the supervisor goes on to choose which specialists to start.

> **Short-circuiting** (the 12-part framework's term) = ending a request early when a cheaper path already has the answer.

- **The placement decides whether the cache saves money or nothing.**

### Trace both paths with the Frankfurt request

| Path | What happens | Cost |
|---|---|---|
| **Equivalent question answered recently** | The cache returns that answer | **One cache lookup** |
| **No match** | The lookup adds a small delay, then the request continues to the supervisor | Lookup + normal run |

- **The cache only stays useful** if the synthesised reply is **written back** at the end (step 6 adds this).

### The open question

- **Which queries may be served from the cache at all?**
  - The source leaves it open.
  - Its level calibration counts it as **a gap in a senior answer**.
  - See the semantic cache deep dive.

> **Soundbite:** "The cache's placement decides whether it saves money or nothing."

---

## 4. Fault 3: Retrieval Forced on Every Agent

- **The draft:** a **single compulsory retrieval box** after all five agents.
  - So **every agent queried the vector database**, whether it needed to or not.
- **Why that's wrong:** the agents' needs differ.

| Agent | Needs retrieval? | Why |
|---|---|---|
| **Search** | Yes | Draws on regional travel content: destination guides, route information |
| **Recommendation** | Yes | Same regional travel content |
| **Booking** | Rarely | Works through booking and payment services |
| **Policy** | Rarely | Applies rules |

> **RAG** (retrieval-augmented generation) = fetch the relevant documents first, then have the model answer from them. It only helps an agent whose task **needs documents**.

- **The fix:** each agent **calls retrieval itself, within its own loop, only when its task calls for it**.
  - Retrieval becomes **a tool an agent can choose**, not a stage the request must pass.
- **Frankfurt trace:** Search queries the **EMEA store**; Booking and Policy **skip it**.

---

## 5. Fault 4: One Shared LLM and Tool Turn

- **The draft:** all five agents passed **in sequence** through a shared LLM box, a shared tool-calling box and a shared **MCP** registry.
  - That reads as **one turn for the whole request**: one model call, then one round of tool calls, for everyone.

> **MCP** (Model Context Protocol) = an open standard for plugging tools and data sources into an AI app, so each tool is written once and reused.

### Agents don't work that way

- **Booking calls the Flight and Payment MCP servers during its own work.**
  - It may call them **several times** as it checks availability and holds a seat.
  - It **can't wait** until four unrelated agents finish.

### Paying is different

- **A later merge step can't take a payment back.**
- So Booking **commits payment only after Policy has cleared the held fare**.
- It uses an **idempotency key**, so a retried call **can't charge twice**.
- The synthesiser's Policy override then chooses between **keeping and releasing a hold**, **never between charging and refunding**.

> **Idempotency key** = a unique ID sent with a request so that repeating it has the same effect as sending it once.

### The fix: a shared backend

- The **LLM, MCP registry, external APIs and vector databases** become a **shared backend** each agent calls **on demand**.
- **"Shared"** means many agents may use the same service. It **doesn't mean they take turns** through one stage.
- Each agent runs **its own loop in parallel** and reaches into the backend whenever its next step needs it.

### Parallel doesn't mean independent

- **Booking needs a fare from Search and Pricing** before it can hold one.
- So the supervisor starts work **in dependency order**:
  1. **Search, Pricing and the Policy rules lookup** run together.
  2. **Booking's hold** follows the fare it depends on.

> **Soundbite:** "Shared means many agents use the same service, not that they take turns through one stage."

---

## 6. Fault 5: No Step That Merges the Results

- **The draft:** nothing explained how five parallel results became one reply.
  - The flow carried on **as one line**, as though merging took care of itself.
- **Merging is real work with real decisions.** Someone must:
  1. **Collect** the outputs of the agents that ran.
  2. **Notice** when two disagree.
  3. **Decide** which one wins.
- **The classic example:** **Policy overrides Booking.** Booking found a fare; Policy says the traveller may not take it.

### The fix: a named Synthesiser Agent

- It **gathers the output of each agent that ran**.
- It **settles any clash** between them.
- It **writes one grounded reply** before the user sees anything.
- The reply goes to the user. **When it holds no user-specific or live-priced content**, a copy is **written to the semantic cache** for the next similar query (see the semantic cache deep dive).

### The second open question: a spawned agent fails or times out

- The source leaves it open; its level calibration also counts it as **a senior-level gap**.
- **The answer depends on what the missing agent supplies:**

| Missing agent | What the synthesiser may do | Why |
|---|---|---|
| **Recommendation** | Leave it out and **label** the gap | The reply is still safe without it |
| **Policy** | **Can't leave it out** | The reply might then break the company's rules |

- **Treat this as a design decision to state**, not a detail to skip.

> **Soundbite:** "Merging is real work with real decisions, so it gets a named owner: the synthesiser."

---

## 7. Redraw the Corrected Architecture

- **What stays:** every component and the **regional footprint** of the first draft.
- **What changes is the structure:**
  - A **cache hit is now cheap**.
  - **Each agent uses its tools within its own loop.**
  - **All results pass through one accountable step** before the reply leaves.

### How to read the source's figure

| Line or box | Meaning |
|---|---|
| **Solid lines** | The request path and the agents, each running its own loop in parallel |
| **Dashed lines** | The shared backend, called only when needed |
| **Synthesiser Agent** | The **one component new** in this version |

### The corrected architecture, box by box

1. **API Gateway:** routing, auth check, rate limiting.
2. **Semantic Cache:** checked by the Supervisor **before any agent spawns**; can return the response to the user.
3. **Supervisor Agent:** spawns **only the specialists it needs**.
4. **Specialised agents:** Search, Booking, Pricing, Recommendation and Policy, **each owning its retrieval and tool calls**.
5. **Shared backend (dashed), called on demand:**
   - Foundation LLM.
   - Vector DBs for **AMER, EMEA and APJ**.
   - MCP Tool Registry.
   - External APIs for flights, hotels, maps and payment.
6. **Synthesiser Agent:** merges every agent that ran and resolves conflicts, such as **Policy overriding Booking**.
7. **Response to user**, with the hit path and the **cache write-back**.
8. **Monitoring and Logging** spanning every stage: latency, token usage, per-agent execution traces, cache hit rate, alerts.

<!-- DIAGRAM:walkthrough START -->
```mermaid
flowchart LR
  A[Auth + load balancer] --> G{API gateway: rate limit inside}
  G --> C{Semantic cache: checked first}
  C -- hit --> H[Cached reply: no agent spawned]
  C -- miss --> S[Supervisor: spawn only needed agents]
  S --> SE[Search]
  S --> PR[Pricing]
  S --> PO[Policy]
  SE --> B[Booking: hold fare]
  PR --> B
  SE -.-> BK[(Shared backend: LLM, regional vector DBs, MCP registry, external APIs)]
  B -.-> BK
  B --> Y{Synthesiser: settle conflicts, Policy over Booking}
  PO --> Y
  Y --> P[Payment: idempotent, only after Policy clears]
  P --> R[Reply + cache write-back]
```
<!-- DIAGRAM:walkthrough END -->

### The three rules the figure carries

1. **A cache hit returns before the supervisor spawns any agent.** On a miss, the supervisor spawns **only the agents this query needs**.
2. **Each spawned agent calls the shared backend on its own** (Foundation LLM, regional vector DBs, MCP registry, external APIs) for **only what its task requires**.
3. **The synthesiser combines whatever ran into one reply**, and that reply is **written back to the cache** so the next similar query can reuse it.

- **Now redraw it from memory** before reading on, and compare.

---

## 8. Follow the Data Flow in Order

- The draft had **ten steps** in its data flow.
- The corrected design keeps **ten steps** in a new order: the **cache check comes before any decision about agents**.

1. A user sends a request from the **web or mobile client**.
2. **Authentication** confirms who they are, the **load balancer** sends the request to a free API instance, and the **gateway enforces rate limits** before handing the request to the supervisor.
3. **Before any decision about agents**, the supervisor **looks up the semantic cache**.
4. A **hit** returns the stored answer at once, and **no agent is spawned**.
5. On a **miss**, the supervisor starts **only the agents this query calls for**, from Search, Booking, Pricing, Recommendation and Policy.
6. **Inside its own loop**, an agent that needs context makes a **tool call to the matching regional vector database**.
7. **In that same loop**, it calls the external APIs it needs (flights, hotels, maps, payment) **through the MCP tool registry**.
8. The **synthesiser** gathers every agent's output, **settles conflicts** and writes **one grounded reply**.
9. The user receives the reply, and **a copy goes into the semantic cache** so later queries can reuse it.
10. Across the whole request, **monitoring and logging** capture latency, token counts and **a trace per agent**.

| Steps | What they are |
|---|---|
| **6 and 7** | Happen **inside each agent**, possibly several times, and **in parallel across agents** |
| **3 and 4** | **The short-circuit** |
| **9** | What makes step **4** possible **for the next user** |

---

## 9. Meet the Non-Functional Requirements

> **Non-functional requirements** = the qualities the system needs beyond the right answer: how it scales, stays up, performs, stays secure, costs, and can be observed and changed.

- **They're the same as in the first draft.**
- **What changes:** the new order makes the **cache-first rows true in practice**.
  - In the draft, "semantic cache" sat in the performance and cost rows, but **its position meant it saved nothing**.

| Requirement | Source's example solution |
|---|---|
| **Scalability** | Scale out horizontally, autoscale and balance load |
| **Reliability** | Run in several regions, retry and fail over |
| **Availability** | Regions run in **active-active** mode |
| **Performance** | A semantic cache **placed ahead of the fan-out**, Redis, a CDN and tuned vector search |
| **Security** | OAuth, JWT, encryption, RBAC and managed secrets |
| **Cost optimisation** | A **cache-first design where the cache decides whether agents spawn**, small models for easy tasks, routing by region |
| **Observability** | Metrics, logs, a **distributed trace for each agent**, dashboards and alerts |
| **Maintainability** | Microservices, **modular agents that each own their tools**, CI/CD and infrastructure as code |

### Terms in those rows

| Term | Meaning |
|---|---|
| **Active-active** | Every region serves live traffic at the same time, so losing one region **shifts load** rather than switching a standby on |
| **CDN** (content delivery network) | Keeps static content close to users |
| **RBAC** (role-based access control) | Grants permissions by role |
| **CI/CD** (continuous integration and continuous delivery) | The automated pipeline that tests and ships every change |

### The cost row's three levers

1. **The cache gate** avoids whole fan-outs.
2. **Smaller models** handle easy tasks.
3. **Routing by region** keeps traffic near its data.

### The number that proves the cost row works

- The source's observability row names **a trace per agent**.
- Its key takeaways and the corrected figure's monitoring box **add cache hit rate** to latency and token usage.
- **Cache hit rate is the number that tells you whether the cost row is working.**
- **The source sets no target** for it or for **p95 latency**.
  - Both stay **open until the customer supplies traffic and regional constraints**.

> **p95 latency** = the latency 95% of requests beat.

---

## 10. Turn the Fixes into Review Questions

- **Each fix becomes a question** for any multi-agent diagram, your own included.
- **This is the part to carry into an interview.**

| # | Question | Fault it catches |
|---|---|---|
| 1 | Is each box a real component, or a **policy that should live inside another one**? | Fault 1, the rate limiter |
| 2 | Does the cache come **ahead of the costly work** it's meant to avoid? | Fault 2 |
| 3 | Are agents **made to retrieve** when they have no need to? | Fault 3 |
| 4 | Does every agent **loop and call tools by itself**, or must the whole request squeeze through a single shared stage? | Fault 4 |
| 5 | **Where do the parallel results meet**, and who settles disagreements between them? | Fault 5 |

- **A diagram that passes all five still needs:**
  - Its **trade-offs defended** (the deep dives cover them).
  - Its **open numbers named** (the level calibration in the full casebook shows them).

> **Soundbite:** "Five fixes, five questions I can put to any multi-agent diagram, including my own."

---

## Quick Recall: Lines to Say in the Interview

- "The draft is a rigid pipeline: five agents squeeze through one cache, one retrieval stage, one LLM step and one tool stage."
- "Rate limiting is a rule the gateway applies to every request, not a route a request takes."
- "Make the cache check plain code before the supervisor's own model call; a hit spawns no agent."
- "Retrieval is a tool an agent can choose, not a stage the request must pass."
- "Booking pays only after Policy clears the hold, with an idempotency key, so the override is keep-or-release, never charge-or-refund."
- "Parallel doesn't mean independent: Booking's hold follows the fare from Search and Pricing."
- "A missing recommendation can be labelled and left out; a missing Policy ruling can't."
- "Still ten steps, new order: the cache check comes before any decision about agents."
- "Cache hit rate tells me whether the cost row works, and its target stays open until the customer gives traffic numbers."
