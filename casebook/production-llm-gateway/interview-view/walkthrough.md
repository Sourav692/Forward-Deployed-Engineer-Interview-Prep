# Production LLM Gateway — Design Walkthrough (Interview Format)

> **The goal:** a gateway that sits on both sides of a support agent, turns each constraint into a test, prices the day at about $245 against $500 and names which component owns each failure.

## 30-Second Cheat Sheet

- **Two faces:** the **edge face** screens customer input and final output. The **model face** sits under **every** agent or evaluator call.
- **Why both:** one user request can become **5 to 20 sub-requests**. Edge-only budgeting misses most of the spend.
- **Ask five questions** before drawing. Assume **10,000 users a day, 3 turns each**, one customer in several regions.
- **Every constraint fails a test:** zero customer-visible errors in a single-provider outage, p95 **under 3 s**, under **$500/day**, an **8,000**-token input cap.
- **The day costs about $245** (49% of budget). Complex turns are **21%** of traffic and **96%** of spend.
- **Naive design:** **$1,125**, or **2.25×** the cap.
- **Fourteen components**, each with a **fails how** column: closed, degrades or rolls back.
- **Validate on the real path** with the versioned red-team suite before shipping configuration.

---

## 1. Place the Gateway on Both Sides of the Agent

### The two faces

| Face | Where it sits | What it does |
|---|---|---|
| **Edge face** | Between the customer and the agent | Screens **customer input** and **final agent output** |
| **Model face** | Between **every** agent or evaluator call and its provider | Admits, meters, routes and recovers **each** call |

- The source playbook estimates **one user request can become 5 to 20 sub-requests**.
- **Edge-only budget enforcement** therefore misses most of an agent's spend.
- It also leaves later failures **unrecovered**.

### The shared function-to-model layer

- One **source-reported research platform** uses a **shared sidecar**.
  - Agents ask for a **function**. Configuration maps that function to a **provider**.
  - When a provider changes, the team changes **one mapping**, not provider code in five places.
- This is the shared **function-to-model layer** a platform can extend to further agents.

### Not the action gateway

- The **action-authorisation gateway** in the source's Customer Support Automation reference has another job: deciding **which actions an agent may take**.
- A real support product may need **both**.
- **This model traffic gateway does not grant refund or booking authority.**

### Ask the five questions before drawing

| Question | Why it matters | Assumption for this page |
|---|---|---|
| How many conversations a day, and how many turns each? | Sets the spend the $500 must cover | **10,000 users a day** (borrowed from the playbook's support-chatbot case), **3 turns** each |
| Is 3 s the time to first token or to the full answer? | An agent turn with several tool steps usually **can't finish in 3 s** | **First streamed token** for agent turns; **full answer** for one-call turns |
| One tenant or many? | Decides whether budgets, caches and residency are **per tenant** | **One customer, several regions** |
| Can data leave the customer's network or region? | **The source's named gap**; changes which providers are legal | **Unknown**; the residency deep dive covers both cases |
| What must never happen? | Sets which checks **fail closed** | **PII leaks** to a customer or a provider it shouldn't reach |

- **Residency stays an explicit discovery question.**
- Use first token for multi-step turns and full answer for one-call turns **only after agreeing that reading with the interviewer**.

> **Fail closed** = when the check can't decide, it blocks rather than lets traffic through.

---

## 2. Make Each Constraint Fail a Test

- Turn **each requirement into a test** and assign an **owning component**.

### Availability, latency and spend

- **During a single-provider outage,** every customer response is **answered, labelled as degraded, or handed off**.
  - A useful availability test.
  - It **doesn't** establish that every outage can produce an equivalent model answer.
- **Latency:** p95 **under three seconds** to first token on every turn, and to full answer on one-call turns.
- **Daily spend:** enforce the **$500 ledger before admission**.
- **Per-call cap:** the illustrative input cap is **8,000 tokens**. Reject an oversized call **explicitly**, never silently truncate context.

### Injection, PII and replay

- **Version the red-team suite.** Block release when a **known attack** passes input or output checks.
  - This is a **finite regression requirement**.
  - It **can't establish zero residual injection risk**.
- Apply **PII policy to responses and logs**.
- **Tag every answer** with model and provider.
- Retain enough trace to reconstruct **guard decisions, route, tokens and cost**.

### What makes these operable

- **Safe caching**, **region routing**, **real-path red teaming** and **versioned configuration**.

### Constraints stated so they can fail

| Constraint | Stated so it can be tested |
|---|---|
| **Availability** | A single-provider outage produces **zero customer-visible errors**; every response is answered, degraded with a label, or handed to a human |
| **Latency** | p95 **under 3 s to first token** on every turn; p95 **under 3 s to full answer** on one-call turns |
| **Daily spend** | **Under $500/day**, enforced by a **live ledger**, never discovered on the invoice |
| **Per-request spend** | Rejected **before the paid call** if it exceeds a token cap (assumption: **8,000 input tokens** per call) |
| **Injection** | Every attack in the red-team suite blocked at input or at output; **no release if one passes** |
| **PII** | No PII from one turn appears in a response or a log **unless policy allows it** |
| **Attribution** | Every response tagged with the **model and provider** that produced it |
| **Replay** | Any request reconstructable from its trace: guardrail decisions, route, model, tokens, cost |

### Who enforces each requirement

| Requirement | Primary component(s) |
|---|---|
| **Screen input** | Rule-based input guard, then LLM input guard |
| **Screen output** | Rule-based output validator, then optional LLM output check |
| **Cheapest capable model** | Complexity router |
| **Survive outage** | Provider adapters with retry and breaker, fallback provider, degradation responder |
| **Stay under budget** | Token-budget check, spend ledger and pacer |
| **Replay** | Tracer, structured logs, metrics collector |
| **Residency** | Data-class policy and region-bound provider pool |

> **Soundbite:** "A requirement that can't fail a test is a preference. Each of these has a test and an owner."

---

## 3. Calculate the $500 Day

### The traffic model

1. **30,000 turns a day** = 10,000 users × 3 turns.
2. **30% cache hit rate** removes **9,000** generation paths.
3. Of the **21,000 misses:**
   - **70% simple:** one call to the small model.
   - **30% complex:** five calls to the large model.
4. **Five calls** is the **low end** of the source's 5 to 20 sub-request rule.
5. Each call: **2,000 input** and **250 output** tokens.

- **The flat 2,000 assumes bounded context per step.** If every step re-sends the conversation plus earlier tool results, input tokens **climb step by step**.
- **Measure per-step growth** before trusting the complex-turn price.

### Unit costs

- **Small model** at $0.15 in and $0.60 out per million tokens:
  - `(2,000 × 0.15 + 250 × 0.60) / 1,000,000 = $0.00045` per call.
- **Large model** at $2.50 in and $10.00 out:
  - **$0.0075** per call.
  - Five calls: **$0.0375** per complex turn.

### The total

- **Simple:** 14,700 turns × $0.00045 = **$6.615**, shown as $6.62 in the table.
- **Complex:** 6,300 turns × $0.0375 = **$236.25**.
- **Router:** 21,000 classifications × $0.00005 = **$1.05**.
- **Guards:** 15,000 input checks × $0.00005 + 6,000 output checks × $0.0001 = **$1.35**.
- **Total: $245.265**, reported as **about $245**, or **49%** of budget.
- **Cache hits** cost no generation tokens here, but still need **gateway infrastructure and safety processing**.

### Sensitivity

| Change | Result |
|---|---|
| **No caching or routing** (30,000 five-call large-model turns) | **$1,125**, or **2.25×** the cap |
| **Complex share** | 21% of all traffic, about **96%** of modelled spend |
| **Complex share of misses 30% → 40%** | Daily spend rises to about **$323** |
| **All rates and proportions held constant** | $500 buys roughly **61,000 turns** |

- **61,000 is a sensitivity estimate, not a capacity promise.**

### Assumptions

| Assumption | Value |
|---|---|
| **Customer turns per day** | 10,000 users × 3 turns = **30,000** |
| **Cache hit rate** | **30%** of turns, so **9,000** turns avoid generation cost |
| **Router split of the 21,000 misses** | **70% simple, 30% complex** |
| **Simple turn** | One call to the small model |
| **Complex turn** | An agent path of **5 calls** to the large model, the low end of the playbook's 5 to 20 rule of thumb |
| **Tokens per call** | **2,000 in, 250 out** |
| **Small model price** | **$0.15 in, $0.60 out** per million tokens (illustrative: the captured source's September 2026 GPT-4o mini pricing example, not a current offer) |
| **Large model price** | **$2.50 in, $10.00 out** per million tokens (illustrative: the captured source's September 2026 GPT-4o pricing example, not a current offer) |
| **Router classification** | About **$0.00005** per call on the small model |
| **LLM input guard** | Fires on **half** of turns, about **$0.00005** each |
| **LLM output check** | Fires on **6,000** turns, about **$0.0001** each |

### The bill

| Line | Arithmetic | Per day |
|---|---|---|
| **Cache hits** | 9,000 × $0 | **$0** |
| **Router** | 21,000 × $0.00005 | **$1.05** |
| **Simple turns** | 14,700 × $0.00045 | **$6.62** |
| **Complex turns** | 6,300 × $0.0375 | **$236.25** |
| **Guards** | 15,000 × $0.00005 + 6,000 × $0.0001 | **$1.35** |
| **Total** | | **About $245, 49% of the budget** |

> **Soundbite:** "About $245 a day against $500, and 96% of it is the five-call agent path."

---

## 4. Trace Components and Failure Ownership

### One system, many diagrams

- The source diagrams show the **same request path** in several arrangements, with a **versioned control plane** above it.
- **Read them as one system**, not competing designs.
- **The control plane holds:** guard rules, banned phrases, routes and thresholds, prompts, provider and residency registry, budgets, pacing and red-team versions.
- **Bad configuration rolls back atomically.** Half the workers must never sit on unsafe policy.

### The input path

**authenticate → rule guard masks PII → cache lookup → token check → router ∥ LLM intent guard**

- **Auth and rate limits** reject unauthorised traffic **before it can spend money**.
- The **microsecond rule guard** blocks injection patterns and masks PII.
- **Cache lookup follows masking.** A cache failure becomes a **miss**.
- The **token check** rejects oversized calls.
- The **complexity router** picks a capable model and defaults to a **safe route** on failure.
- The **LLM intent guard** may be skipped **only for policy-approved low-risk, previously seen patterns**.

### The model face

**spend ledger and pacer → provider A (retry inside breaker) → provider B → typed failure**

- **Every agent call** reaches the spend ledger and pacer.
- **Adapters** wrap providers in **deadline-bounded retry** and a **breaker**.
- If A fails, B gets a **portable prompt and tool schema**.
- If both fail, the **edge responder** labels degradation or hands off.

### The output path

**rule validator (PII, banned content) → semantic check on risky replies → release → cache write**

- **Output rules always** validate PII and banned content.
- A **semantic check** runs for risky replies.
- **A cache write happens only after output validation passes.**

### Screen, meter, route, recover

- The phrase names **responsibilities**. It isn't permission for an **unmetered** router or guard call.
- **All paid classifier, guard, retry and fallback calls need admission too.**
- **Telemetry writes asynchronously:** request traces, metrics, JSON events, cost tags and model tags.

<!-- DIAGRAM:walkthrough START -->
```mermaid
flowchart LR
  A[Auth + rate limit] --> B[Rule input guard: mask PII]
  B --> C{Safe cache hit?}
  C -- Yes --> V[Rule output validator]
  C -- No --> D{Token cap}
  D -- Over --> R[Explicit rejection]
  D -- OK --> E[Router + LLM intent guard in parallel]
  E --> F{Spend ledger + pacer}
  F --> G[Provider A: retry in breaker]
  G -- Fails --> H[Provider B: portable schema]
  H -- Fails --> I[Typed failure / labelled degradation or handoff]
  G --> V
  H --> V
  V --> W[LLM output check on risky replies]
  W --> X[Validated answer + cache write]
```
<!-- DIAGRAM:walkthrough END -->

### Components and how each fails

| # | Component | Responsibility | Fails how |
|---|---|---|---|
| 01 | **Auth and rate limit** | Identifies user and session, tags the **data class**, applies per-user limits | **Closed:** unauthenticated traffic never reaches a model |
| 02 | **Rule-based input guard** | Injection regex, PII detection and masking, in **microseconds** | **Closed:** a match blocks with a logged reason |
| 03 | **Cache** | **Exact match first**, semantic only if traffic shows paraphrase-heavy repeats | **Degrades:** a cache outage is a miss, never an error |
| 04 | **Token budget** | Rejects an oversized request **before the paid call** | **Closed:** explicit rejection, never silent truncation |
| 05 | **Complexity router** | Small model labels the turn simple or complex | **Degrades:** on router failure, default to the safe route |
| 06 | **LLM input guard** | Small model classifies intent, catching **rephrased attacks** | **Degrades by policy:** skip only for low-risk, previously seen patterns |
| 07 | **Spend ledger and pacer** | Charges every call's real tokens to the day; tightens routing as spend climbs | **Closed at 100%:** no new paid calls; cache and handoff only |
| 08 | **Provider adapter A** | Retry with backoff inside a per-provider breaker | **Degrades:** breaker trip sends traffic to B at once |
| 09 | **Provider adapter B** | Same pattern, **portable prompts and tool schemas** | **Degrades:** both down reaches the degradation responder |
| 10 | **Degradation responder** | Labelled answer from cached context, or a human handoff | Returns the labelled fallback; if the **gateway itself** is unavailable, the channel must offer a **separate human-contact path** |
| 11 | **Rule-based output validator** | Re-runs PII detection, checks banned phrases | **Closed:** block with a logged reason |
| 12 | **LLM output check** | Semantic policy check on risky replies | **Degrades:** off for low-risk replies to save latency |
| 13 | **Telemetry** | JSON logs, metrics, one trace per request, cost and model tags | **Degrades:** async, sampled; never on the hot path |
| 14 | **Control plane** | Rules, routes, prompts, providers, budgets as **versioned config** | **Closed:** a bad config rolls back, never half-applies |

> **Circuit breaker** = a wrapper that remembers a provider is unhealthy and rejects calls to it at once instead of waiting on timeouts.

---

## 5. Validate Before Shipping Configuration

### Test the real path

- [ ] Exercise the **actual authenticated endpoint**, rate limits and guard path with the **versioned red-team suite**.
- [ ] **Primary outage.**
- [ ] **Fallback quota exhaustion.**
- [ ] **Both providers unavailable.**
- [ ] **Cache outage.**
- [ ] **Each budget threshold.**
- [ ] A **region-bound request never escapes its pool**, including during recovery.
- [ ] A **model-face typed failure** can't be mistaken for a successful tool response.

### Measure what matters

- [ ] Compare **routing cost** with **misrouting and resolution rate** on labelled traffic.
- [ ] Measure **first-token and full-answer latency separately**, by route.
- [ ] Test **PII redaction** in cache, responses, logs and traces.
- [ ] **Replay a bad run:** it must identify the prompt version, guard reason, selected model, retries and final outcome.

### Ship as configuration

- Ship prompts, policy and routes as **versioned configuration with rollback**.
- **Keep the fallback warm** with the source's illustrative **1% live traffic** share.
- **Verify the fallback can accept full-load quota** before an outage.
- This validation and rollout sequence is an **authored synthesis** of the source's tests and control-plane requirements.

---

## Quick Recall: Lines to Say in the Interview

- "The edge face screens the customer; the model face sits under every agent call, because one request can become 5 to 20."
- "This gateway routes model traffic. It doesn't grant refund or booking authority."
- "30,000 turns, about $245 a day, 49% of the budget, and 96% of it is complex turns."
- "Without caching or routing it's $1,125, two and a quarter times the cap."
- "Reject an oversized call explicitly; never truncate silently."
- "A cache outage is a miss, never an error."
- "Validate output before writing the cache, so a blocked answer never becomes a hit."
- "A bad config rolls back atomically. It never half-applies."
- "Keep the fallback warm at 1% and prove it takes full-load quota."
