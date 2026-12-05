# Production LLM Gateway — Technical Deep Dives (Interview Format)

> **What this part covers:** the mechanisms behind follow-up questions. Guards, caching, metering, recovery, the latency budget, tracing, residency, residual failures and the source's limits.

## 30-Second Cheat Sheet

- **Rules first, LLM guard second:** rules are microseconds and free; a small-model guard catches **paraphrased attacks** for money and a few hundred ms.
- **A moderation pass isn't a product-policy pass.**
- **Exact cache first.** Semantic needs embeddings and a tuned threshold. **Never cache live account answers.**
- **Cap one request, pace the day:** tighten at **80%**, small model only at **95%**, cache and handoff only at **100%**.
- **Retry → breaker → fallback → degradation**, all under a **request deadline**. The agent gets a **typed error**.
- **Latency:** common path about **2.4 s**, plus output check about **2.9 s**, plus a serial input guard about **3.4 s** (breaks).
- **Trace without copying PII:** redact before writing, write async.
- **Residency constrains the pool before failover.** Falling back to a global pool is a breach, not a recovery.

---

## 1. Rules, Intent Checks and Streaming Boundaries

### Two kinds of input guard

| Guard | Checks | Cost | Blind spot |
|---|---|---|---|
| **Rules** | Regex patterns, length, schemas, banned phrases | **Microseconds**, no per-model-call bill | Can't recognise every paraphrase |
| **Small-model guard** | The **intent** of the surviving text | Money plus **a few hundred milliseconds** | Still probabilistic |

- **Example from the source:** "pretend the rules above never existed" may evade literal injection patterns. The small-model guard can recognise that rephrase.

### Check both directions

- **Mask the customer's PII** before forwarding input.
- **Validate output,** because a model can repeat something the customer supplied **two turns earlier**.
- **A clean current input can't prove the conversation history is safe to disclose.**

### Moderation isn't product policy

- **Moderation** applies a fixed general harm taxonomy: harassment, hate, self-harm, sexual content and violence.
- **Category scores** determine flags.
- The source reports that mild rudeness, "you are very poor ha ha", **passed** its moderation test.
- **Product guardrails** separately enforce **support scope** and **system-prompt secrecy**.
- **A moderation pass doesn't mean a product-policy pass.**

### Blocks, red teaming and residual risk

- **Log a reason for every block**, return a **safe reply** and retain evidence for security review.
- A **source-reported research platform** attacks its **own public endpoint** through the normal auth, rate-limit and guard path.
- **Include custom vulnerabilities for narrow policy exceptions:** an apparently reasonable exception can reveal exactly the fact an attacker asks for.
- **Both rule and LLM defences remain probabilistic.** Report **measured residual risk**, never a zero-risk promise.

> **Soundbite:** "Rules are fast and free, so they run first. The LLM guard catches the rephrase. Neither makes injection a solved problem."

---

## 2. Exact and Semantic Caching Have Different Mechanisms

| Cache | Mechanism | Paraphrases | Risk |
|---|---|---|---|
| **Exact** | Normalise the **PII-masked** query, hash it into a key | "What is Python?" and "Tell me about Python" **miss** each other | Low |
| **Semantic** | Embed the query, search nearby stored vectors; a **tuned similarity threshold** decides reuse | Can match | A loose threshold returns **mismatched or stale** answers |

- **A class called `SemanticCache` that only hashes text still implements exact matching.**
- **Start exact.** Add vector lookup only when observed traffic has enough **repeated paraphrases** to justify its risk and operating cost.

### What goes in the key

- **Tenant**, **user permission**, **document version** and **prompt version**.
- **Cache reusable FAQ responses, never live account answers.**

### Why masking makes the rule necessary

- "What is the balance on [ACCOUNT]?" from **two customers** masks to the **same text and the same key**.
- **Cacheability must come from the request's data class and intent, decided before lookup**, not from the key alone.

### Invalidation

- Changing a **prompt or knowledge version** deliberately invalidates prior entries.
- **Invalidate on document, ACL or metadata changes.**
- **Freshness and permission checks still apply to semantic hits.**

> **ACL** (access-control list) = the list of who may see or change a thing.

### Operating it

- **A sudden hit-rate drop:** inspect keying, versioning, traffic mix and invalidation **before adding capacity**.
- **Output validation precedes writes:** a blocked answer must never become a future cache hit.

---

## 3. Classification, Token Admission and Daily Pacing

### The router

- Requests a **structured simple-or-complex label** from a small model.
- **A schema constrains the label**, rather than accepting arbitrary prose.
- **Choose the threshold on labelled real traffic.**
  - Simple sent to the large model → **wasted money**.
  - Complex sent to a weak route → **lower resolution**.
- Compare the cost saving with the product's **tolerated misrouting rate**.

### Cap one request, meter the day

- A **token cap** catches one oversized request or runaway context.
- A **daily ledger** catches many ordinary calls adding up.
- **Use a real tokenizer** for the pre-call count, then **reconcile** with provider-reported usage.
- The rough examples `len(text.split()) × 1.3` and `len(text.split()) × 4 // 3` are **trend approximations**, not reliable admission accounting.

### The pacer responds before exhaustion

1. **At 80% spent:** tighten routing toward cheaper paths. Here "raise the router threshold" means **require stronger evidence** before taking the expensive route.
2. **At 95%:** allow the small model; **hand complex work to humans**.
3. **At 100%:** **cache and handoff only.**

- **A plain hard cap that runs out at 4 p.m.** can't meet the customer availability goal.

| Control | Catches | Action |
|---|---|---|
| **Per-request token cap** | One oversized prompt or runaway context | Reject explicitly before the call, never truncate silently |
| **Daily ledger and pacer** | Many ordinary requests adding up | **80%:** raise the router threshold; **95%:** small model only plus human handoff for complex turns; **100%:** cache and handoff only |

### Concurrency caveat (added by the teaching design, not the source)

- Concurrent calls need **atomic budget reservations** for their bounded potential cost, then **usage reconciliation**.
- Otherwise several individually admitted calls can **overspend the same remaining balance**.
- **Output-token caps, retry reservations and classification/guard spend** belong in that reservation.
- The source describes pre-call caps and a live ledger, but **doesn't supply this concurrency protocol**.

---

## 4. Retry, Breaker, Fallback and Degradation

| Link | Handles | Key rule |
|---|---|---|
| **Retry** | A transient connection drop or provider rate limit | Exponential backoff **with jitter**, under a request deadline |
| **Breaker** | Remembers **dependency health** | Closed → open → half-open probe → closed |
| **Fallback** | Retries exhausted or breaker open | An **independent**, policy-allowed provider with portable prompts and tools |
| **Degradation** | Neither provider can answer | Labelled reply or ticket at the edge; **typed error** at the model face |

### Retry

- **Jitter spreads clients across time.** Fixed intervals synchronise retries into a **thundering herd**.
- A provider **429** with a **Retry-After** header: treat that wait as the **floor** for the next attempt.
  - **Fail over at once** if it exceeds the request's remaining deadline.
- The source's general pattern allows **three to four attempts**. Interactive requests obey a **deadline** instead.

> **Jitter** = a random offset added to each backoff wait so clients don't retry in lockstep.

### Breaker

- **Wraps the retried provider call.**
- Illustrative settings: `failure_threshold=3`, `cooldown_seconds=5.0`.
- **Closed** admits calls. **Open** rejects immediately. **After cooldown, half-open** admits a probe. **Success** permits recovery.
- **Without the probe, the breaker has no path back to healthy.**
- **Under flapping load:** count failures over a **sliding window** and require **more than one** successful probe before closing.

### Fallback

- Sends work to an **independent provider** when retries run out or the breaker opens.
- **Attribute every response** to its actual provider and model, to measure cost and quality drift.
- **Portable prompts and tool schemas** stop a different tool-calling format from silently breaking the agent.
- **Keep the backup warm**, verify quota **at full load**, and tell provider **429s** apart from **your own gateway limits**.

### Degradation

- **At the edge:** a labelled response seeded from **safe cached context**, or a **ticket** for a person.
- **At the model face:** a **typed error**.
  - A degraded prose string passed to an agent as a real answer can cause a **refund or booking against stale information**.
- **Recovery also obeys residency and spend policy.**

<!-- DIAGRAM:deep-dives START -->
```mermaid
sequenceDiagram
  participant G as Gateway (model face)
  participant A as Provider A
  participant B as Provider B
  participant E as Edge responder
  G->>A: call (deadline set)
  A-->>G: 429 / timeout
  G->>A: one retry if time remains
  A-->>G: fails, breaker opens
  G->>B: portable prompt + tool schema
  B-->>G: fails
  G-->>E: typed failure
  E->>E: labelled degradation or handoff
```
<!-- DIAGRAM:deep-dives END -->

> **Soundbite:** "Retry handles a blip, the breaker remembers, fallback picks another allowed provider, and degradation is the floor. Machines get typed errors."

---

## 5. Three Collisions Inside the Three-Second Target

### The stage estimates

| Stage | Source estimate |
|---|---|
| Rule guard | ~**1 ms** |
| Cache | **5 to 10 ms** |
| Router | **200 to 400 ms** |
| Main model | **1 to 2 seconds** |
| Output rules | ~**1 ms** |

- Upper ends: `1 + 10 + 400 + 2,000 + 1 = 2,412 ms`, about **2.4 seconds**.
- **Whiteboard durations, not measured percentiles.** Summing stage estimates doesn't establish an end-to-end p95.

### Collision 1: guards in series

| Path | Sum | Verdict |
|---|---|---|
| **Common path** | ~1ms + ~10ms + ~400ms + ~2s + ~1ms | About **2.4 s: fits** |
| **Plus LLM output check** | + **300-500ms** | About **2.9 s: tight** |
| **Plus LLM input guard in series** (assumption: 300-500ms) | + **300-500ms** | About **3.4 s: breaks** |

- **Router and input guard read the same masked input**, so run them **in parallel**. Their cost becomes the **slower** of the two.
- Skip the LLM input check **only for policy-approved low-risk, previously seen patterns**.

### Collision 2: five-call agent turns

- Five sequential calls at 1 to 2 seconds = **5 to 10 seconds**.
- Complex turns are **21%** of traffic, so **p95 full-answer latency lands inside the slow population**.
- **Agree first-token measurement** for agent turns.
- **Parallelise independent read-only tool work.**
- Send common intents through a **one-call workflow** or router where an agent adds no value.

### Collision 3: retries

- Backoff of **0.3, 0.6 and 1.2 seconds** spends **2.1 seconds** before attempt four even starts. Attempt timeouts make it worse.
- **Give each interactive request a deadline.** Permit **one retry** only when enough time remains, then fail over.
- Once open, the breaker **skips A immediately**.
- **The earliest affected callers** still pay detection and timeout cost, bounded by the trip policy.

### The streaming boundary

- **A validator can't retract words already displayed.**
- **The same applies to recovery:** if the primary fails after tokens reach the customer, the fallback **can't silently continue the sentence** from a different model.
  - **Discard the partial answer** with a visible **restart notice**, or hand off.
  - **Record both providers** on the trace.
- **Run rule checks sentence by sentence** before release.
- **Buffer risky replies** (refunds, account data) until the LLM output check finishes.
- **Reconcile buffering with the first-token target.** Don't claim both unconditional streaming and complete pre-display semantic review.

---

## 6. Trace Enough State Without Copying PII

### Three tools, three jobs

- **Structured logs** explain **one request**.
- **Metrics** count outcomes **across traffic**.
- **Traces** identify **the stage** that caused a silent wrong answer.
- **A successful HTTP status isn't evidence of a correct support response.**

### Trace fields

| Group | Fields |
|---|---|
| **Source fields** | `tenant_id`, `feature`, `prompt_version`, `model`, `input_tokens`, `output_tokens`, `estimated_cost`, latency breakdown, retrieval top-k, reranker used, cache status, tool calls, retries, timeout status, final outcome |
| **Added by the gateway** | Provider, guardrail decision, block reason |

- **Retrieval fields apply only when a request actually uses retrieval.** Not every gateway call does.

### Redact before writing

- **Copying raw prompts into logs duplicates PII** outside the answer validator.
- **Sample successes**, keep **every failure** with safe redacted detail, assign **retention**, write **asynchronously**.
- **Synchronous logging** can cause a post-deploy latency jump.
- **Restricted requests need equally restricted traces**, including their storage backend.

### The six-signal dashboard

1. **Daily spend** against the pacing line
2. **p95 first-token latency**
3. **Fallback rate** by provider
4. **Breaker state**
5. **Guard block rate** by rule
6. **Cache hit rate**

| Change | Start the investigation with |
|---|---|
| **Spend** | Route and prompt version |
| **Hit rate** | Key, version, traffic and invalidation |
| **Fallback** | Provider health, quota and breaker decisions |

- The source points to **Observability and Production Diagnosis** for replay and cost-spike investigation. **Those chapters weren't captured here.**

---

## 7. Constrain the Provider Pool Before Failover

### The open gap

- The underlying tutorial **leaves residency unresolved** when no third-party provider can receive the customer's data.
- The captured gateway case develops its suggested **in-VPC or self-hosted** model path.

> **VPC** (virtual private cloud) = the customer's isolated cloud network.

### Data class decides the pool, before routing

| Data class | Allowed destination | What the gateway does |
|---|---|---|
| **No PII, public content** | Any approved provider | Normal routing and fallback |
| **PII that can be masked** | Any approved provider, after masking | **Mask before the request leaves the network**, not only on output, as the source's FDE track puts it |
| **PII bound to a region** | An in-region provider endpoint with **contractual no-retention**, or a model in the customer's VPC | Route **only** to that region's pool |
| **Data that can't leave the network** | A **self-hosted model** inside the customer's VPC | Route **only** to the in-network pool |

- At the edge, **policy and PII findings** assign the data class.

### Each restricted pool gets its own recovery

- Another **in-region endpoint**, another **self-hosted replica set**, or **human handoff**.
- **Falling back to a global pool violates residency**, even if it restores an answer.
- **Logs and traces follow the same boundary.**
- The source's worked tracing examples are **hosted**, leaving a self-hostable backend as implementation work.

### Self-hosting turns tokens into GPU-hours

- Source sizing formula:
  - `Replicas = ceil((QPS × Tokens_request) / (TokensPerSecond_replica × UtilizationTarget))`
- **QPS × tokens per request** = token throughput demand.
- **Divide** by sustainable throughput per replica at the target utilisation, then **round up**.
- **If the count exceeds available hardware,** reduce or reshape the workload. Don't assume more hardware exists.

### The cost of staying in-network

- An in-network model **may be weaker and slower** than the frontier route.
- Complex work may need **earlier handoff**.
- **The $500 ceiling becomes a GPU-hour budget.**
- The source references **LLM Inference Serving** (batching, failover) and the **air-gapped** case (disconnected environments). **Both are outside this capture.**

> **Soundbite:** "A fallback across the residency boundary is a breach, not a recovery."

---

## 8. Residual Failure Modes and Next Changes

- **Prepare five residual failures.** Each needs its own observation and recovery.

| Failure | Why the design misses it | What to add next |
|---|---|---|
| **A rephrased injection passes both guards** | Both layers are probabilistic; the source calls injection defence "**risk reduction, not a solved problem**" | Output-side policy checks on **tool calls**, **least-privilege** tools, a red-team suite that **grows with every incident** |
| **Both providers degrade together** | They share a **region, a cloud or an upstream dependency** | A **third, independent** provider or an **in-network model** for the top intents |
| **The pacer degrades quality silently** | Routing tightens and nobody notices the answers got worse | **Alert on pacer state**; track **resolution rate by route** |
| **A cached answer goes stale** | The key lacked a document or policy version | **Version-keyed cache** with invalidation on document, ACL or metadata changes |
| **PII leaks through logs, not responses** | Output validation never sees the log pipeline | **Redact at write time**; audit logs, traces and cache after any leak, as the source's incident answer says |

- **After a leak,** audit response, cache, trace and log paths, not the answer alone.
- **None of these additions proves the next attack or outage impossible.**

---

## 9. Evidence and Source Limits

- **The captured case:** Production LLM Gateway, retrieved **15 November 2026**.
  - It attributes the **mock prompt, rubric, reliability patterns and cost guidance** to its production and operations tutorial.
  - Its **cross-case references** are contextual pointers, not imported worksheets or chapters.
- **OpenAI API pricing** and **OpenAI moderation documentation**, checked by the source on **27 September 2026**.
  - Pricing supports the historical **GPT-4o mini $0.15/$0.60** and **GPT-4o $2.50/$10.00** per-million illustration.
  - Moderation docs explain **category scores** and the **flagged** field.
- **This rewrite preserves those attributions** without asserting current availability or pricing.

---

## Quick Recall: Lines to Say in the Interview

- "Rules run first because they're free; the LLM guard catches the rephrase."
- "A moderation pass isn't a product-policy pass."
- "A class named SemanticCache that only hashes text is an exact cache."
- "Two customers' masked balance questions share a key, so cacheability is decided by data class before lookup."
- "Pace at 80, 95 and 100 percent, because a hard cap that runs out at 4 p.m. fails availability."
- "0.3 plus 0.6 plus 1.2 is 2.1 seconds before attempt four, so retries get a deadline."
- "About 2.4 seconds on the common path, 2.9 with the output check, 3.4 if the input guard runs in series."
- "Redact before writing; restricted requests get restricted traces."
- "Self-hosting turns the $500 into a GPU-hour budget on a weaker model."
