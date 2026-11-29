# Scale a Prototype to Production — Technical Deep Dives (Interview Format)

> **What this part covers:** the mechanisms behind the scale-up. One gateway that admits, queues and routes; a failover chain that buys margin; the priced cost levers; and the seventeen-item check with the failure modes to volunteer.

## 30-Second Cheat Sheet

- **One gateway for every model call:** identity first, then limits, a fair queue, metering, routing, safe caching, streaming and an async lane.
- **Limits and fairness are two mechanisms:** a **token bucket** says whether a request may proceed; a **weighted fair queue** says in what order.
- **Meter before the call:** reserve the input estimate plus the output ceiling, then **settle** against reported usage.
- **Routing is the biggest cost lever**, but a three-model cascade means **three cold prefixes**.
- **Failover chain:** retry with backoff **inside** a circuit breaker → warm fallback with its own eval → labelled degradation.
- **Never promise more uptime than the provider gives.** Fallback buys margin, not a guarantee.
- **Cost levers:** naive **$122,000** → routing **$80,000** → prefix cache **$74,000** → output cap **$67,000** a month (about **55%** of naive).
- **Check against the bank's seventeen items**, then volunteer **eight failure modes** with the signal that catches each.

---

## 1. Admit, Queue and Route at One Gateway

- **Put every model call behind one gateway.**
- The prototype's direct calls leave **no single place** to enforce identity, limits, fairness or cost, so each rule would be repeated in every caller.
- The Production LLM Gateway case designs it in depth, in its **sections 5 to 10**. This section names only what the scale-up adds.

### Identity first

- **Authorisation logic assumes identity is already established.**
- Validate the customer's own **SSO token** → map their groups to internal roles → derive the user's **permission scope once per request**.
- **The prototype's shared key can't tell 100,000 people apart**, so it can't enforce a single rule about them.

### Limits and fairness are two mechanisms

| Mechanism | Question it answers |
|---|---|
| **Rate limit** (per-user token bucket) | "May this request proceed at all?" |
| **Fair queue** (weighted, per department) | "In what order do requests get served under load?" |

> **Token bucket** = a budget that refills at a fixed rate. Each request spends from it; a request that would overdraw it **waits or is refused**.

- **Size the bucket in tokens, not only requests:** one request with a **50-page upload** can cost as much as **fifty** short questions.
- **Weighted fair queue per department:** instead of first come, first served, it serves departments **in proportion to their weights**. A bursting department gets its share but can't take everyone's.
- **Illustration (the source's):**
  1. Finance submits **500 requests in a minute** at quarter-end; HR submits **20**.
  2. A single queue makes HR wait behind all 500.
  3. The fair queue keeps serving **HR's 20 at their share** while Finance's burst waits for its own.
- **Section 7** of the Secure Multi-Tenant AI Platform case has the full argument.

### Meter before the call

- The production guide's rule: **"The cap has to fire before the API call, not after — checking cost post-hoc only tells you what you already spent."**

1. **Estimate** the request's tokens with a **real tokeniser**.
2. **Check** the user's and department's budget.
3. **Reserve** the input estimate **plus the request's output ceiling** (output is unknown before the call).
4. **Call** the provider.
5. **Settle** the reservation against the usage the response reports.

- **Without the settle step**, every bucket drifts by the gap between the ceiling and the real output.
- **Why a real tokeniser:** the guide shows a **word-count heuristic underestimating** token counts and letting expensive requests through.

### Route by intent

- The production guide: routing is **"The single biggest cost lever in a production LLM system."**
- A router classifies each request and sends **easy intents**, such as a policy lookup, to the small model.
- **Pick the routing threshold from a labelled sample of real traffic**, not intuition.
- **Measure the misroute rate against the cost saved.**

**The cascade warning (cost additions):**

- **Prompt caches are scoped to a model**, so a three-model cascade means **three cold prefixes**, each paying full input price until it warms.
- **Measure one strong model at lower effort before building a cascade.** It may be cheaper overall once caching is counted.

### Cache what is safe

- The cram sheet's rule: caching is acceptable **only when the key includes tenant and permission boundaries** and **invalidation respects document and access changes**.
- Otherwise a cached answer built from a document one user may see is **served to another who may not**.

| Cache | What it stores | Why it's safe | Order |
|---|---|---|---|
| **Provider prefix cache** on the frozen system prompt and tool list | No answer; only the provider's processing of an identical prompt start | **Can't leak content** between users | **First: the cheapest win** |
| **Answer cache** | Finished answers | Key carries the **user's permission scope, prompt version and model** | Second |

### Stream, and move slow work off the critical path

- **Streaming buys perceived latency, not real latency:** the first words arrive sooner, but the full answer takes as long.
- **Report generation and document summaries don't need a waiting user.**
  - Send them through a queue to the **batch API**, which the cost additions put at **50% of standard cost**.
- **Workers scale by queue depth, not by CPU** (the cram sheet's infrastructure section): they spend their time **waiting on the provider**, not computing.

> **Soundbite:** "A rate limit says whether a request may proceed; a fair queue says in what order. You need both."

---

## 2. Fail Over Before the Provider Fails the Users

- **At 100 users**, a provider outage is an anecdote. **At 100,000**, it's an incident with a headcount.

### The chain, in order (production guide)

| Layer | What it handles | Rule |
|---|---|---|
| **Retry with backoff** | A single failed call | Wait and try again. On a **429**, wait at least as long as the provider's **retry-after** header says, when one is sent. |
| **Spend-cap 429** | A reached **monthly spend cap** | Carries **no retry-after** and **won't clear with retries**: send it to an **alert, not the retry loop** |
| **Circuit breaker** | A bad dependency | Wraps the retried call. After enough failures it **opens** and stops traffic for a while, so retries don't pile onto a provider that's already down. |
| **Fallback provider** | The breaker is open | Takes the traffic |
| **Graceful degradation** | All of that fails | The floor |

- The guide's one-liner: **"Retries handle one bad call; a circuit breaker handles a bad dependency — you want both, with the breaker wrapping the retried call."**

<!-- DIAGRAM:deep-dives START -->
```mermaid
sequenceDiagram
  participant G as Gateway
  participant R as Retry (backoff)
  participant B as Circuit breaker
  participant P as Primary provider
  participant F as Warm fallback
  participant U as User
  G->>B: call (breaker closed)
  B->>R: retried call
  R->>P: request
  P-->>R: 429 + retry-after
  R->>P: wait, retry
  P-->>R: failures pile up
  B->>B: opens, stops traffic to primary
  B->>F: route to fallback (own prompt, own eval)
  F-->>U: answer, tagged with the model that answered
  Note over F,U: if the fallback also fails: labelled "try again shortly"
```
<!-- DIAGRAM:deep-dives END -->

### Set the reliability target honestly

- The guide's **FDE** track answers the **"99.9% uptime"** request directly:
  - "Separate your infra's uptime from the upstream provider's: you can't promise more than your dependency provides, and fallback/circuit-breaker design is how you buy margin, not a guarantee."
- **Say that sentence to the customer before the contract says something else.**
- **One limit to add:** a fallback buys nothing against a dependency **both paths share**, such as the customer's SSO. **Name those dependencies in the agreement too.**

> **FDE** = Forward Deployed Engineer: sits with the customer, finds the real problem and ships a working system in their environment.

### Keep the fallback warm and validated

- **A fallback that has never served real traffic fails at the worst moment.**
- The guide's agent track names the trap: **tool schemas and structured-output contracts aren't portable across models**.
  - So the fallback needs **its own prompt and its own eval run**.
- **Route a small, steady share of traffic to it** so its latency and quality stay measured.
- **Tag every response with the model that answered**, because cost and quality shift silently when traffic moves.

### Degrade in front of people, fail loudly in front of machines

- That's the guide's own trade-off line.

| Audience | Behaviour | Why |
|---|---|---|
| **A person** | Shows a **labelled degraded answer** | They can judge it |
| **The async lane** | **Stops and alerts** | A half-finished report would be trusted by a downstream process |

> **Spoken answer:** "I can't promise more uptime than the provider gives. Fallback and the breaker buy margin, not a guarantee."

---

## 3. Price the Sizing and Cut the Bill

- **Tiers the source uses** (cost additions, checked **September 2026** on Anthropic's pricing page):

| Model | Input per million tokens | Output per million tokens |
|---|---|---|
| **Claude Sonnet 5** (mid-tier) | **$2.00** | **$10.00** |
| **Claude Haiku 4.5** (small) | **$1.00** | **$5.00** |

- **These are source-reported inputs for the worked example, not current offers.** Recheck prices, cache minimums and routing quality before procurement.

### The cost scenarios (each row adds one lever)

| Scenario | Daily cost | Monthly |
|---|---|---|
| **Prototype:** 100 users × 8 requests, one mid-tier model | ≈ **$14** | ≈ **$400** |
| **Naive scale:** 240,000 requests on one mid-tier model | $2,880 input + $1,200 output = **$4,080** | ≈ **$122,000** |
| **+ route 70%** of requests to the small model | ≈ **$2,650** | ≈ **$80,000** |
| **+ cache the 1,500-token stable prefix** (read price 10% of input; only the mid-tier 30% benefits, because Haiku 4.5 won't cache a prompt under 4,096 tokens) | ≈ **$2,460** | ≈ **$74,000** |
| **+ cap average output at 350 tokens** | ≈ **$2,220** | ≈ **$67,000** |

### Rebuild each row on a whiteboard

1. **Prototype.**
   - One mid-tier request: `6,000 × $2/M + 500 × $10/M = $0.012 + $0.005 = $0.017`.
   - **800** requests a day ≈ **$14**, about **$400 a month**.
2. **Naive scale.**
   - `1.44 billion input × $2/M = $2,880`, plus `120 million output × $10/M = $1,200` → **$4,080 a day**, about **$122,000 over 30 days**.
   - About **300 times** the pilot, not 1,000, because **only 30% of licensed users are active**.
3. **Routing.**
   - Small-model request: `6,000 × $1/M + 500 × $5/M = $0.0085`, **half the mid-tier price**.
   - Average with 70% small: `0.7 × $0.0085 + 0.3 × $0.017 ≈ $0.011` → about **$2,650 a day**.
   - **Caveat:** the worked figures use one token count for both models, but counts depend on the tokenizer. Anthropic says **Claude 4.7 and later** produce about **30% more tokens** for the same text than earlier models such as Haiku 4.5. **Measure each model's real counts** before trusting the split.
4. **Prefix caching.**
   - Cached input is read at **10%** of the input price.
   - Minimum cacheable lengths: **1,024 tokens** for Sonnet 5, **4,096** for Haiku 4.5 → the 1,500-token prefix caches **only on the mid-tier model**.
   - Each of the **72,000** mid-tier requests that reads the cache saves `1,500 × $2/M × 0.9 = $0.0027`.
   - **Writing the entry** costs **1.25 times** the input price: **$0.00375** for the 1,500 tokens.
   - The entry **lives five minutes**, refreshed on each read.
   - The prefix is identical for every user and mid-tier traffic runs at several requests a second in working hours, so the entry **stays warm**: rewritten at most once per five-minute gap, **no more than 288 writes a day**, **under $1.10 a day** including the write premium.
   - **Net saving ≈ $193 a day** → about **$2,460**.
5. **Output cap.**
   - Average output **500 → 350 tokens** saves **150 output tokens** per request.
   - **Lower the average through the prompt and answer format.** The output ceiling only truncates, cutting an answer mid-sentence, so **set it above the target** and watch how often answers stop at it.
   - Saving ≈ **$126 a day** on the small model and **$108** on the mid-tier → about **$2,220**, or **$67,000 a month**.

### The assumption to say aloud

- **The last row is about 55% of the naive bill**: the "nearly half" saving.
- **The routing row assumes the small model answers its 70% well enough.**
  - If misroutes cause retries or human corrections, **cost per successful task rises even while the invoice falls**.
- **These are approximate scenarios.** Real savings depend on **measured cache hits** and **quality-preserving routing**.
- The cost pivot that follows in an interview is worked in Practice, in the full casebook.

> **Soundbite:** "Route easy intents, cache the frozen prefix, cap output: $122,000 to $67,000 a month, if the router keeps quality."

---

## 4. Failure Modes and the Seventeen-Item Check

- **The prompt lists seventeen things to cover.** Check the answer against them, in the order given.

| Item (verbatim) | Where this casebook covers it |
|---|---|
| **Traffic and capacity modelling** | Walkthrough step 4, sizing |
| **Multi-tenancy** | Step 1 and the gateway: departments as tenants, permission scope |
| **Rate limits** | Step 4 and the gateway: provider limits and per-user buckets |
| **Queuing** | The gateway: fair queue per department |
| **Caching** | The gateway: prefix cache first, scoped answer cache second |
| **Model routing** | Step 4 and the gateway |
| **Batch processing** | The gateway: async lane and the batch API |
| **Streaming** | The gateway |
| **Cost controls** | Step 4, the gateway, the cost deep dive and the cost pivot (full casebook) |
| **Autoscaling** | The gateway: workers by queue depth |
| **Observability** | Step 6 and step 9; the Observability and Production Diagnosis case for the full design |
| **Reliability targets** | Step 3 and the failover deep dive |
| **Rollbacks** | Step 8 |
| **Security review** | Step 9 |
| **Support model** | Step 9 |
| **Change management** | Step 8 and step 10: cohort waves, onboarding, champions |
| **Adoption measurement** | Step 10 |

- **Champions** (change-management row) = people in each department who help colleagues adopt the tool. The source lists them here **without a fuller treatment**.

### Volunteer failure modes before the interviewer asks

- **Each with the signal that catches it.** A failure with no signal is one you learn about **from a user**.

| Failure | Signal | Mitigation |
|---|---|---|
| **Bill grows faster than users** | Cost per active user rising | Request-shape breakdown; routing, prefix cache, output cap |
| **Monday-morning 429 storm** | Provider 429 rate at peak | Capacity commitment, **jittered retry**, fallback, shed async lane |
| **Department A's burst slows department B** | Per-department p95 divergence | Weighted fair queue |
| **Answer cites a forbidden document** | Isolation test failure; user report | Filter before search; scope in cache key; release gate at zero |
| **Prompt edit silently regresses quality** | Slice score drop on the online sample | Prompt registry, eval gate, pointer-flip rollback |
| **Fallback fails when needed** | Fallback error rate on first real use | Keep it warm with a steady traffic share and its own eval |
| **Eval bill triples** | Judge spend per release | Stratified sample, cheaper judge with audits, cached judge calls |
| **Launch succeeds, usage decays** | Flat week-4 retention | Step 10's investigation, per cohort |

> **Jittered retry** = each client waits a slightly random time before retrying, so thousands of clients that failed together don't all retry in the same instant and cause a second spike.

---

## 5. References and Source Boundaries

- **The source has talking points, not a worked design:** the prompt, the seventeen items and one follow-up come from the question bank.
- The rest is assembled from the **cram sheets, the production guide and the notes** listed in the brief.
- **The workload, thresholds, prices and cohort sizes are whiteboard assumptions.**
- **Related cases** teach their mechanisms in more depth: Secure Multi-Tenant AI Platform, Evaluation and Release Gating, Observability and Production Diagnosis, Consumer-Scale Chat Service, LLM Inference Serving, Production LLM Gateway.

### Fact-check sources (checked 27 September 2026)

| Source | What it confirms |
|---|---|
| **Anthropic pricing** | Claude Sonnet 5 at **$2/$10** and Claude Haiku 4.5 at **$1/$5** per million tokens; cache reads at **0.1×** input; Batch API at **50% off** |
| **Anthropic prompt caching** | Minimum cacheable prompt length of **1,024 tokens** for Sonnet 5 and **4,096** for Haiku 4.5 |

---

## Quick Recall: Lines to Say in the Interview

- "Every model call goes through one gateway, or every rule gets repeated in every caller."
- "Size the bucket in tokens: one 50-page upload can cost as much as fifty short questions."
- "The cap fires before the call: reserve input plus the output ceiling, then settle."
- "A three-model cascade means three cold prefixes. Measure one strong model at lower effort first."
- "The prefix cache stores no answer, so it can't leak between users."
- "A spend-cap 429 goes to an alert, not the retry loop."
- "Fallback buys margin, not a guarantee, and nothing against a dependency both paths share."
- "Degrade in front of people; fail loudly in front of machines."
- "$122,000 to $67,000 a month is about 55% of naive, if the small model keeps quality."
