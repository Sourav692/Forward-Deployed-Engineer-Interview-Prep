# Scale a Prototype to Production — Design Walkthrough (Interview Format)

> **The goal:** take an assistant that worked for 100 volunteers to 100,000 employees by sizing the jump, walking it in tenfold steps, and putting identity, limits, evaluation, rollout, ownership and adoption in place before each step.

## 30-Second Cheat Sheet

- **Attack "works" first:** 100 volunteers prove usefulness, not cost, tail latency, abuse or the users who never volunteered.
- **Demos hide four things:** traffic shape, tail latency, usage expansion, governance cost. Plus drifting prompts, pilot-sized quotas and one-person support.
- **State requirements as tests:** **20 requests/s** at peak, first token **< 2 s p95**, **zero** forbidden citations, fairness **≤ 20%**, budget **±10%**, rollback **< 5 minutes**.
- **Size it aloud:** 100,000 licensed → 30,000 active → **240,000 requests a day** → **≈ 20/s** peak → **≈ 7.8M tokens/minute** → naive **≈ $122,000 a month** vs **$400** for the pilot.
- **Tenfold steps:** identity breaks first, capacity second, fairness and organisation last.
- **Admit, assemble, answer, learn:** gateway, retrieval, model path, control plane. Identity, permissions and personal data **fail closed**; speed and convenience **degrade**.
- **Rebuild the eval set** from real traffic, gate on slices, hold security at **zero**.
- **Cohort rollout** with a **pointer-flip rollback**, named owners, and adoption measured by **week-4 retention** and **override rate**.

> **Opening line (source's spoken version):** "A hundred volunteers proved the idea is useful. A hundred thousand employees will test everything the volunteers forgave: cost, the slow tail, permissions, abuse and whether anyone changes how they work."

---

## 1. Ask What "Successful" Meant Before Scaling It

- **"Works" is the word to attack first.** A prototype is usually judged on a demo and a few enthusiastic users.
- That evidence says **the idea is valuable**. It says nothing about cost, tail latency, abuse, or the users who never volunteered.
- The question bank's own list of biggest mistakes includes **"Treating a prototype as a production system."**
- **Ask before sizing anything.** Each answer below is an assumption carried through the case, and each decides part of the design.

| Question | Assumed answer | What it decides |
|---|---|---|
| What does the prototype do? | An internal assistant: answers from company documents and calls **two read-only tools** | **RAG** plus light tool use, not a free-form agent |
| Who are the 100,000? | Employees of one enterprise, across departments and **three regions** | **SSO**, departments as tenants, residency questions |
| How was "success" measured? | Thumbs-up rate and a manager's impression from **100 volunteers** | **No real eval set exists yet**; build one |
| What must stay true at scale? | Answers cite sources; no user sees a document they cannot open | Permission-aware retrieval is **a gate, not a feature** |
| What latency is acceptable? | First token **under 2 s at p95**; full answer **under 10 s** | Streaming, queueing and routing budgets |
| Is there a budget? | Yes, but **nobody has priced it yet** | The sizing in step 4 is part of the answer |
| When, and how fast? | Company-wide **within a quarter** | A staged rollout by cohort, not a launch day |

> **RAG** = retrieval-augmented generation: fetch the relevant documents first, then have the model answer only from them. **SSO** = single sign-on: one company login for every app, and where you get the user's identity to enforce permissions.

### Two answers reshape the design

- **"Thumbs-up from 100 volunteers"** → there's no evaluation set to trust, so **building one is work in the plan**.
- **"No user sees a document they cannot open"** → permission filtering becomes a **release gate**: a single failure blocks the release.

### Weak vs strong opening

| Answer | What it says |
|---|---|
| **Weak** | Draws autoscaling and a load balancer. Treats the jump as a **compute problem**. |
| **Strong** | Says three things in the first two minutes: the **evidence of success doesn't transfer**, the **bill scales with request shape** rather than with users, and **adoption is a deliverable** |

> **Request shape** = how many tokens each request carries and how many model calls it triggers. It can grow even when the user count doesn't.

> **Soundbite:** "A hundred volunteers proved the idea is useful. A hundred thousand employees will test everything the volunteers forgave."

---

## 2. Name What the Prototype Was Hiding

- A prototype hides problems **by construction, not by accident**.

### The four things demos hide (cost cram sheet)

| Hidden thing | Demo | Production |
|---|---|---|
| **Traffic shape** | One user, a warm cache, clean data | Concurrent users, spikes, messy inputs |
| **Tail latency** | Shows the average | Users feel **p95 and p99**, the slow requests queueing creates |
| **Usage expansion** | Short questions | Longer questions, bigger documents, so **tokens grow faster than requests** |
| **Governance cost** | Never paid | Security review, audit logging, evaluation, human review and support all cost money and time |

### Six axes: prototype vs production

*Middle column is the cram sheet's wording; the right column is what it means for this assistant.*

| Axis | Prototype → production (cram sheet) | What that means here |
|---|---|---|
| **Dataset** | curated/static → large, messy, multi-tenant, churning | The eval set built from demo questions is **biased toward what already worked** |
| **Security** | mocked → OAuth/OIDC/SAML, RBAC/ABAC, permission filtering, audit | A shared API key and an unfiltered index become a **data-exposure incident** |
| **Load** | one user → concurrency, spikes, batch, retries | Provider rate limits appear at the **Monday 9 a.m. spike** |
| **Observability** | console logs → traces, token metrics, cost dashboards, alerts | **Nobody can say why** a bad answer happened |
| **Latency** | one happy path → tail latency, queueing, cold starts | The demo's **3 s** answer becomes a **12 s p95** under queueing |
| **Cost** | small bill → budget ownership, allocation, anomaly detection, procurement | **Nobody owns the invoice** until it arrives |

> **RBAC/ABAC** = role-based / attribute-based access control: permissions decided by a user's role, or by attributes of the user and the document.

### Three gaps the table misses

- **Prompts drift:** the builder still edits the live prompt by hand.
- **Provider quotas** are sized for a pilot account.
- **Support** is a chat message to the one engineer who built it.
- At a thousand times the users, **that engineer becomes the outage**.

### The neighbouring notebook prompt

- Verbatim: "A team has a successful notebook-based AI prototype. How do you productionise it?"
- **Its discussion list (verbatim):** reproducibility, CI/CD, evaluation gates, model and prompt versioning, secrets management, monitoring, cost controls, security, SLAs, rollback, ownership and support.
- **Answer it with this case.** The notebook variant adds one first step: **turn the notebook into versioned, tested code** before any of the rest applies.

> **CI/CD** = continuous integration and continuous delivery: the automated pipeline that tests and ships every change. **SLA** = service level agreement: the promise to the customer, usually with penalties; looser than the SLO.

---

## 3. State Requirements as Testable Constraints

- **A requirement that cannot fail a test is a wish.**
  - "Scalable" is a wish.
  - "Sustains **20 requests a second** at p95 first-token **under 2 s**" is a constraint, because a load test can fail it.
- **The functional core doesn't change:** answer from company documents with citations, call the two read-only tools, keep a short conversation history.
- **Everything around the core changes:** identity, limits, fairness, failure handling, evaluation, rollout and support.

| Constraint | Stated so it can be tested |
|---|---|
| **Throughput** | **20 requests/s** sustained at peak, **40 requests/s** burst for **10 minutes** |
| **Latency** | First token **under 2 s p95**; full answer **under 10 s p95**; measured **per stage** |
| **Availability** | **99.9%** for the assistant's own service; a provider outage **degrades, never errors** |
| **Isolation** | **Zero** answers citing a document the user cannot open, tested before every release |
| **Fairness** | One department's burst cannot raise another's p95 by **more than 20%** |
| **Cost** | Cost per daily active user tracked by department; monthly spend within the approved budget **±10%** |
| **Quality** | **No regression** against the production-derived eval set on any intent slice |
| **Operability** | Every page has a runbook; rollback in **under 5 minutes** without a redeploy |
| **Adoption** | **Week-4 retention** and task success reported per department cohort |

### Why some rows read the way they do

- **Latency per stage:** streaming can hide a slow full answer behind a fast first token.
- **Availability for our own service only:** the provider's uptime is outside our control. The failover deep dive says what to promise instead.
- **Fairness is testable:** replay one department's burst while measuring another department's p95.
- **These are case bars to agree with the customer.** The prototype established none of them.

### Every constraint needs an owning component

| Constraint | Primary component(s) |
|---|---|
| **Throughput and latency** | Gateway queue, model router, streaming, provider capacity |
| **Availability** | Retry, circuit breaker, fallback provider, graceful degradation |
| **Isolation** | SSO at the gateway, permission filter in retrieval, scoped cache keys |
| **Fairness** | Per-user token buckets, weighted fair queue per department |
| **Cost** | Budget meter before the call, routing, caching, batch path |
| **Quality** | Eval gate in CI, sampled online evaluation |
| **Operability** | Prompt registry with a live pointer, runbooks, on-call |
| **Adoption** | Cohort waves with onboarding, department champions, per-cohort usage and retention metrics |

- **Adoption is the one constraint kept true by people and process**, not a box on the diagram: cohort rollout (step 8), a named owner (step 9) and per-cohort measurement (step 10).

---

## 4. Size the Thousandfold Jump from Users Down to Tokens

- **Say the arithmetic aloud.** It turns "scale" into three numbers the customer must approve: **requests per second, tokens per minute and dollars per month**.
- **Every figure is an assumption; the method is what gets scored.**

| Step | Assumption | Result |
|---|---|---|
| **Licensed users** | 100,000 | (starting point) |
| **Daily active share** | 30% once adoption settles | **30,000** daily active users |
| **Requests per active user** | 8 a day | **240,000** requests a day |
| **Business-hours concentration** | 80% of traffic in 8 hours | **≈ 6.7 requests/s** during working hours |
| **Peak** | 3× the working-hours average | **≈ 20 requests/s** |
| **Input per request** | 6,000 tokens: 1,500 system and tools, 3,500 retrieved, 1,000 history | **1.44B** input tokens a day |
| **Output per request** | 500 tokens | **120M** output tokens a day |
| **Concurrency** | Little's Law: 20/s × 5 s average | **≈ 100** requests in flight at peak |
| **Peak token rate** | 20/s × 6,500 tokens | **≈ 130,000 tokens/s ≈ 7.8M tokens/minute** |

### Follow the chain once

1. 30% of 100,000 → **30,000** active people × 8 requests = **240,000 a day**.
2. 80% of those, **192,000**, arrive in 8 working hours (**28,800 seconds**) → about **6.7 a second**.
3. Traffic is lumpy inside those hours → a **3× peak** gives about **20 a second**.
4. Input: 240,000 × 6,000 = **1.44 billion** tokens. Output: 240,000 × 500 = **120 million**.
5. Peak: 20 a second × 6,500 tokens = **130,000 tokens a second**, about **7.8 million a minute**.

### Little's Law

> **Little's Law** (cost additions): `concurrency = throughput × latency`.

- 20 requests a second × 5 seconds average → about **100 in flight**.
- Each holds a connection, a queue slot and a share of the provider's limits.
- **It turns latency work into capacity work:** halving average latency halves the in-flight slots to provision.

### Price it (the source's September 2026 prices)

| Item | Figure |
|---|---|
| **Pilot** | About **$400 a month** |
| **Naive design** (every request on one mid-tier model) | About **$4,080 a day**, roughly **$122,000 a month** |
| **After three cheap levers** | About **$67,000**, nearly half off |

- **The bill went up about 300 times, not 1,000 times**, because only 30% of licensed users are active. **Adoption is a cost variable.**
- **The three levers:**
  - Route **70%** of requests to a smaller model.
  - Cache the stable prompt prefix.
  - Cap output length.
- They cut the bill **without touching quality on the hard 30%** that still goes to the mid-tier model.
- The cost deep dive works each row and its caveats.
- **Prices change constantly:** in the interview, state the mechanism and say "I'd check current pricing" for the digits.

### The agent multiplier

- Rule of thumb (cost additions): a real agent request can become **5–20 sub-requests**: planning, tool calls, retries and checks each call the model.
- This assistant makes few calls per question today.
- **If the tools grow into an agent, multiply the call count before trusting any of this.**

### Check the provider's limits

- **7.8 million tokens a minute** at peak must fit the account's **tokens-per-minute and requests-per-minute** limits.
- **Split by model after routing**, because each model has its own limit.
- **Anthropic meters input and output tokens per minute separately**, and tokens read from the prompt cache **don't count** toward the input limit.

| Traffic at peak (1,200 requests a minute) | Uncached input per request | Per minute |
|---|---|---|
| **840 small-model requests** | 6,000 (Haiku 4.5 won't cache the 1,500-token prefix) | About **5.0M** input tokens |
| **360 mid-tier requests** | 4,500 once the prefix is cached | About **1.6M** input tokens |
| **Output, both models** | n/a | About **600,000** tokens |

- **Anthropic's published Scale tier:** each of these models gets **10M input** and **2M output** tokens a minute, and a **$200,000** monthly spend cap that covers even the naive **$122,000**.
- **Plan for twice the peak:** retries during an incident and the Monday spike stack on each other.
  - At twice the peak the small model needs about **10.1M** input tokens a minute, **just over the published limit**, so the account needs **custom limits**.
- **A sudden jump can return 429s below those limits**: the provider caps how fast per-minute usage may grow. One more reason to **ramp traffic through cohort waves**.
- **That headroom is a procurement conversation** with the provider, and it starts **weeks before launch**.

> **Soundbite:** "Scale is three numbers the customer approves: requests per second, tokens per minute and dollars per month."

---

## 5. Walk Each Tenfold Step and Name What Breaks

- **Each tenfold step breaks something different.** A plan that jumps from 100 to 100,000 finds all of them **on the same morning**.
- Read left to right: what breaks first, the first signal, and the fix to have in place before the next step.

| Step | What breaks first | First signal | Fix before the next step |
|---|---|---|---|
| **100 → 1,000** | Shared API key and no per-user identity; the demo eval set; prompt edited live; support is one engineer's inbox | Complaints reach the builder directly; answers wrong on documents the demo never touched | SSO and per-user identity; versioned prompts; structured logs and traces; first eval set from real logs |
| **1,000 → 10,000** | Provider 429s at peak; the bill becomes visible; queueing inflates p95; retrieval exposes documents across departments | 429 rate; invoice; **p95 rising while p50 stays flat**; a permissions complaint | Gateway with rate limits, retry, breaker and fallback; permission-filtered retrieval; routing and caching; budgets per department |
| **10,000 → 100,000** | Department bursts starve each other; provider capacity; multi-region and residency; eval cost; incident blast radius; adoption stalls | One department's p95 degrades during another's peak; eval bill spikes; week-4 retention flat | Weighted fair queue; capacity commitment and a warm fallback; sampled online eval; on-call and runbooks; cohort rollout with change management |

### Read the p95-vs-p50 signal

- **p95 rising while p50 (the median) stays flat:** most requests are as fast as before and **a growing minority is waiting**.
- That points to **queueing behind a limit**, not to a slower model.

### How to use the steps

- **Expected order:** identity first, capacity second, fairness and organisation last.
- **Each fix is cheap before its step and expensive during it.**
- **The user counts are a planning device, not exact triggers:** a heavy department can hit the capacity problems at **5,000 users**.
- **Cohort rollout (step 8) is what lets each step happen on purpose.**

---

## 6. Draw the Architecture End to End

### The organising rule: admit, assemble, answer, learn

| Verb | Part of the system | The one decision it makes |
|---|---|---|
| **Admit** | Gateway | Who may use a model, and how much |
| **Assemble** | Retrieval | What the answer may see |
| **Answer** | Model path | What it costs and how it fails |
| **Learn** | Control plane | What changes reach users, and on what evidence |

### The interactive answer path (top to bottom)

**Client over SSE → gateway (SSO, user token bucket, budget, input guard, fair department queue) → orchestrator → permission-filtered retrieval before search → read-only tools (step caps, timeouts) → cache keyed by prompt version, model and permission scope → on a miss, model router → primary small or medium model (bounded retry, breaker) → warm fallback provider → labelled degraded answer → output PII and citation checks → stream back to the client**

> **SSE** = server-sent events: a one-way stream from server to browser that lets the answer appear as it's written.

### The two paths that never make a user wait

- **Async lane:** async queue → report, summary and reindexing workers → the provider's **batch API**.
- **Ingestion:** sources → parse → chunk and embed → index **with ACL metadata**, so the permission filter has something to filter on.

> **ACL** = access control list: who is allowed to see or change a thing.

### Two pieces across both paths (not drawn as boxes)

- **Control plane:** versions the **prompt registry and its live pointer**, routing rules, department quotas, the CI evaluation gate, budgets, anomaly alerts and cohort flags.
- **Observability:** traces each request's **tokens, cost, stage timings and outcome**.

### The same system in four planes

| Plane | What's in it |
|---|---|
| **Control plane** | Prompt registry and live pointer, eval gate in CI, budgets and quotas per department, feature flags per cohort |
| **Gateway** | Client, SSO check, token bucket and budget meter, input guard, fair queue per department |
| **Answer path** | Orchestrator, retrieval with permission filter first, read-only tools with step cap, cache keyed by prompt version, model and scope, model router, primary provider with retry inside breaker, warm fallback provider, output check (with pass, block, hit and miss branches) |
| **Async lane** | Queue, workers, batch API |

<!-- DIAGRAM:walkthrough START -->
```mermaid
flowchart LR
  C[Client over SSE] --> G{Gateway: SSO, token bucket, budget}
  G -- refused --> X1[Closed on auth / waits or refused]
  G --> IG{Input guard} --> Q[Fair queue per department]
  Q --> O[Orchestrator, prefix-stable order]
  O --> R{Retrieval: permission filter first}
  R -- no filter --> X2[Closed: no results]
  R --> K{Cache: version, model, scope}
  K -- hit --> OC
  K -- miss --> RT[Model router]
  RT --> P{Primary: retry inside breaker}
  P -- breaker open --> F{Warm fallback}
  F -- fails --> D[Labelled 'try again shortly']
  P --> OC{Output check: PII, citation}
  F --> OC
  OC -- fails --> W[Withheld, says why]
  OC --> S[Stream back + trace]
```
<!-- DIAGRAM:walkthrough END -->

### Follow one request (the source's illustrative example)

1. **A finance analyst asks:** "What is the limit for client dinners in the travel policy?"
2. **Gateway:** validates her SSO token, checks her **token bucket** and **department budget**.
3. **Input guard** screens the text.
4. **Fair queue** places the request by her department's weight.
5. **Orchestrator** assembles the **frozen system prompt first**, so the provider's prefix cache can reuse it.
6. **Retrieval** returns only policy chunks **her groups may open**.
7. **Cache misses** → the **router** classifies it as an easy lookup → **small model**, inside retry and a breaker.
8. **Output check** confirms a citation is present and no personal data leaks → the answer **streams back**.
9. **Trace** records tokens, cost, stage timings, the model that answered and the outcome.

### Components in request order: each has a defined way to fail

| # | Component | Responsibility | Fails how |
|---|---|---|---|
| 01 | **Client** | Streams the answer, shows citations | Degrades: shows a labelled partial or degraded answer |
| 02 | **Gateway** | SSO token validation, per-user token bucket, budget meter | **Closed on auth**; sheds the async lane first under load |
| 03 | **Input guard** | Rule-based screen first, model-based screen second | **Closed for known attacks**; logs and allows on timeout for low-risk intents |
| 04 | **Fair queue** | Orders admitted work by department weight | **Never drops** an admitted request silently |
| 05 | **Orchestrator** | Assembles context in a prefix-stable order, calls tools under a step cap | Degrades: answer without the tool, say so |
| 06 | **Retrieval** | Filters by the user's permissions **before** vector search | **Closed: no filter, no results** |
| 07 | **Cache** | Serves repeated safe answers; key carries prompt version, model and permission scope | Degrades to a miss; **never serves across scopes** |
| 08 | **Model router** | Sends easy intents to the small model | Degrades to the mid-tier model |
| 09 | **Primary provider** | Answers under retry-with-backoff inside a breaker | Breaker opens; traffic moves to the fallback |
| 10 | **Fallback provider** | Warm second provider or region with its own validated prompt | Degrades to a labelled "try again shortly" answer |
| 11 | **Output check** | PII scan, citation presence | **Closed: withholds the answer and says why** |
| 12 | **Async lane** | Non-interactive work through a queue and the batch API | Delays; users see job status |
| 13 | **Ingestion** | Incremental indexing with ACL metadata | Stale but safe; freshness alert |
| 14 | **Observability** | One trace per request with tokens, cost, stages and outcome | Degrades: request still served, gap logged |
| 15 | **Control plane** | Versioned prompts, routing, quotas, flags, eval gate | Changes blocked until the gate passes |

> **PII** = personally identifiable information: name, email, phone, account number. It needs masking, access control and care in logs.

### Closed vs degrades: the deliberate pattern

- **Closed** = the component refuses when it can't do its check.
- **Degrades** = it serves a reduced but **labelled** result.
- **Anything guarding identity, permissions or personal data fails closed.** Anything guarding speed or convenience degrades.

### Point at three boundaries while the diagram is up

| Boundary | Where | Rule |
|---|---|---|
| **Admission** | The gateway | Nothing reaches a model without identity, a quota and a budget check |
| **Isolation** | Retrieval and the cache key | Both carry the user's permission scope |
| **Change** | The control plane | A prompt edit is **a release with a gate**, never a hot edit |

- The gateway and failover deep dives explain the admission and model-path mechanisms.

---

## 7. Rebuild the Eval Set from Production, Not the Demo

- **The prototype's eval set, if it exists, is the demo questions.** It measures what already worked on the questions the builder thought to ask.
- **That's survivorship, not evaluation:** the set contains only cases that survived the builder's own selection.
- The Evaluation and Release Gating case designs the full release gate; this step names what the scale-up changes.

### Build it from the first cohorts' real traffic

- **Sample by intent and by department:** 100,000 users ask questions the 100 never did.
- **Label with the customer's subject-matter experts, not the builder.** Only they know whether a policy answer is right.
- **Add adversarial cases** for permissions and prompt injection, and **hold that security slice at zero failures**.
- The source's phrase for the safety gate: **"A hard block, not a review comment."**

### Gate on slices, not on the aggregate

> **Slice** = one subset of the eval set, such as one department's questions of one intent.

- **Section 8** of the Evaluation and Release Gating case: an **average can rise while one department's intent collapses**.
- Report each slice against a **named baseline**: the version currently serving.

### Keep evaluating after launch

- Run a **sampled online evaluation** on live traffic.
- Read user signals beside it: **thumbs, regenerates and escalations**.
- **The new bill:** LLM-as-judge is inference too, and at **240,000 requests a day** it isn't free.
  - **Stratify the sample** so small slices are still covered.
  - Use a **cheaper judge with a periodic strong-judge audit**.
  - **Cache judge calls** on unchanged question-and-answer pairs.
- **Section 14** of the Evaluation and Release Gating case has the full cost card.

> **LLM-as-judge** = using a model to grade answers.

---

## 8. Roll Out by Cohort with a Pointer-Flip Rollback

- **Never launch to 100,000 people on one day.** Roll out by cohort, so each tenfold step in step 5 happens **on purpose**, to a group that can be supported.
- **Shadow, canary, promote**, and know the risk each puts on a real user:
  - **Shadow** puts none: users never see the new version.
  - **Canary** puts it on a small slice.
- The source adds **cohort waves** between canary and promote.

*Shadow and canary are quoted from the source's release notes; the cohort-wave row is the source author's addition for this design.*

| Stage | What happens | Gate to move on |
|---|---|---|
| **Shadow** | "The new version runs alongside the live one on real traffic; both outputs are logged; compared offline" | Eval gate passed; **zero isolation failures** in shadow |
| **Canary** | A small slice of real users sees it; "the same metrics are watched live" | p95, error rate and cost per request within limits for **48 hours** |
| **Cohort waves** | In this design, **1% → 10% → 50% → 100%**, one department wave at a time | Each wave: support tickets per 1,000 users, week-1 retention, no open severity-1 incidents |
| **Promote** | Repoint the live pointer | **Executive sponsor signs** on the success metrics |

- **The cohort-wave gate uses adoption and support signals**, not just system metrics.
- **A wave that keeps p95 green but floods the helpdesk is not ready** for the next wave.

### Two rules for splitting

- **Split per user, never per request.** One person's experience must not flicker between versions mid-conversation.
- **Hold the safety gate identical across arms**, so the new version can't pass a looser security check than the old.

### Rollback is a pointer flip

- The source's rule: **"If rollback requires a build, it is not a rollback; it is a hot-fix under pressure."**
- The version that was live **five minutes ago stays deployed**, ready to take traffic. Rollback moves the live pointer back to it.
- That's how **rollback in under 5 minutes** is met.
- **Test the rollback before the first wave:** make `rollback_tested` a gate that **blocks limited production**.

> **Soundbite:** "If rollback requires a build, it is not a rollback; it is a hot-fix under pressure."

---

## 9. Assign Owners Before the First Page

- **At 100 users**, the builder is the owner, the on-call and the support desk.
- **At 100,000**, that arrangement is the **single point of failure**.
- **Name the owners before the first cohort**, not after the first incident.

| Area | Owner | What it owns |
|---|---|---|
| **Platform and gateway** | AI platform team | SLOs, capacity, provider relationships, on-call |
| **Product behaviour** | Product owner | Prompts, intents, routing policy, release decisions |
| **Knowledge content** | Department content owners | Source freshness, document permissions |
| **Security review** | Security team | The review gate, red-team results, incident response for leaks |
| **Budget** | Finance partner plus product owner | Department budgets, anomaly thresholds |
| **Support** | IT helpdesk (L1), app team (L2), platform (L3) | Tickets, known issues, escalation |
| **Adoption** | Product owner, with the executive sponsor and department champions | Cohort onboarding, the adoption metrics in step 10, the stalled-adoption investigation |

> **SLO** = service level objective: the target you commit to internally, such as "95% of answers in under 3 seconds".

### The support ladder

1. **L1, IT helpdesk:** first contact.
2. **L2, application team:** behaviour problems.
3. **L3, platform team:** serving problems.

- **The builder's inbox is no longer on it.**

### Runbooks for the incidents that will happen

- The cost cram sheet lists **fifteen**; four matter **from week one**.

| Incident | What to do |
|---|---|
| **Cost 5× after rollout** | The sheet's diagnosis: "The increase is likely from request shape, not just user count." Look at tokens per request, retries and call counts **before blaming headcount**. |
| **Latency 2 s to 20 s after a deploy** | Roll back the prompt or reranker, and activate the fallback provider |
| **One tenant over-using** | "Distinguish healthy adoption from runaway automation": a department that adopted the tool is good news; **a script calling it in a loop is not** |
| **Cache hit rate dropping** | Look for a **silent prefix invalidator**, such as a timestamp or user name at the top of the prompt, which makes every request's prefix different |
| **Permissions leak** (the source adds this fifth) | Owned by **security** |

### Security review against evidence, not a checkbox

- A gate can be structurally real and **still accept free text as evidence**, so a reviewer ends up approving a sentence that says "tested".
- **Require adversarial testing and permission-boundary probes as listed artefacts** before the review passes.

---

## 10. Measure Adoption, Not Only Uptime

- **A system can be technically ready and still fail**, because nobody uses it.
- Adoption is the **last item on the bank's list**, and it's where the follow-up goes.
- Measure it with **numbers a launch email can't fake**. Start with two.

### The two starting metrics

- **Override rate:** how often a person who reviews an answer before acting on it **edits, rejects or corrects** it.
  - **Falling over time** → trust is being earned.
  - **Flat** → the assistant isn't ready for less supervision.
- **Week-4 retention:** "Whether the thing deployed is still the thing being used a month later."

### Reading override rate for a read-only assistant

- The tools are read-only, so **there's no action to approve**. The override is a person changing or discarding an answer before using it.
- **Measure it in the workflows where answers are reviewed.**
- **Read a falling rate beside outcome audits**, since reviewers can also stop checking.

### Add three more

- **Active users** as a share of licensed users.
- **Task success** by intent.
- **Cost per successful task.** The cost additions insist on it: a cheaper model that needs a retry or a human correction **isn't cheaper**.

### The bank's follow-up (verbatim)

> "The system is technically ready but users are not adopting it. What do you investigate?"

**Its answer list (verbatim):**

- Whether the problem is important enough
- Workflow fit
- User trust
- Response quality
- Latency
- Training and onboarding
- Incentives
- Integration friction
- Whether the product solves the user's actual pain point

### Order the nine causes into an investigation

1. **Start with data, not opinions.** Segment usage by department and intent; find where users **try once and stop**.
2. **Read those sessions.**
   - **Drop after the first answer** → quality or trust.
   - **Drop before any answer** → latency or onboarding.
   - **Low first use** → workflow fit and integration friction: the assistant lives in a separate tab while the work lives in another tool.
3. **Only then talk to users**, and ask about their pain rather than the product. That's where importance, incentives and the actual pain point come out.

### What adoption depends on

- The cost cram sheet's executive table: **"Perceived latency, workflow fit, reliability, explainability."**

| Factor | Part of the design |
|---|---|
| **Perceived latency** | Streaming |
| **Workflow fit** | Integration |
| **Reliability** | Failover |
| **Explainability** | Citations |

> **Spoken answer (source's version):** "Adoption is a deliverable. I would measure it per cohort, and treat a flat week-4 retention as a bug with a root cause, not a marketing problem."

---

## Quick Recall: Lines to Say in the Interview

- "Treating a prototype as a production system is the bank's own biggest mistake."
- "The bill scales with request shape, not with users."
- "20 requests a second at p95 first token under 2 seconds is a constraint; 'scalable' is a wish."
- "30% of 100,000 times 8 is 240,000 requests a day, about 20 a second at peak."
- "The bill goes up about 300 times, not 1,000, because only 30% are active. Adoption is a cost variable."
- "p95 rising while p50 stays flat means queueing behind a limit, not a slower model."
- "Identity, permissions and personal data fail closed; speed and convenience degrade."
- "Split cohorts per user, never per request, and test the rollback before the first wave."
- "Flat week-4 retention is a bug with a root cause, not a marketing problem."
