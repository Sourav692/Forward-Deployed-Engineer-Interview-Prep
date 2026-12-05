# Observability and Production Diagnosis — Technical Deep Dives (Interview Format)

> **The goal:** have the mechanism ready for every follow-up: redaction, sampling, failure drills, the two incidents, the neighbouring prompts and the cost and latency pivots.

## 30-Second Cheat Sheet

- **Classify before storage.** A classifier after storage protects nothing. A **keyed hash (HMAC)** keeps correlation without content; a **missing key is an error**, never a silent plain hash.
- **Three executable contracts:** idempotent ingestion, the privacy invariant, failure visibility via a `finally` block.
- **Queues carry only what their schema includes.** Serialise trace context, idempotency key and tenant scope, or spans go **orphan**.
- **Audit has its own path**, so an access event can't be sampled away.
- **Sampling drops the only bad trace:** fix with error-class overrides, always-on exemplars and incident escalation. **A missing trace isn't proof of health.**
- **Latency incident:** p95 **22.18 s** against **7 s**, several small changes stacked. **Cost incident:** requests **+7%**, input tokens **+351%**, cache **67% → 4%**, and a lost `role_scope`.
- **Pivot pattern:** **measure → route → bound → cache safely.**

---

## 1. Redaction, keyed hashing and data boundaries

- **A classifier that runs after storage protects nothing:** the raw value is already written, and every system that reads the store has it.
- So **classification happens before a value can reach a trace**. A keyed hash then preserves correlation without retaining content.

### The data model

| Record | Carries | Never carries |
|---|---|---|
| `Request` | Tenant ID, prompt, optional user ID | |
| `ExportedTrace` | A bounded, structured attribute dictionary: correlation ID, tenant ID, prompt classification, query hash, spans, result status | Raw prompt text (by default) |

- **The prompt enters on the request side and stops at the classifier.** Only its classification and fingerprint cross.

### Why the hash must be keyed

- **HMAC-SHA256** combines the value with a **secret key** before hashing.
- Same prompt + same key → **same fingerprint**, so it can deduplicate and correlate repeated queries across the store.
- **A plain unkeyed hash does that too, but** anyone can hash a list of common prompts and match the results: a **dictionary attack**.
- Without the secret key, nobody can brute-force common prompts back out of an HMAC.
- **RFC 2104, section 3:** HMAC keys must be random (or from a cryptographically strong generator) and **periodically refreshed** to limit the damage of an exposed key.

**Key handling rules**

- [ ] The key lives in a **vault** and is **rotated**, because a leaked key re-enables the dictionary attack.
- [ ] A **missing key raises an error**. Never fall back silently to a plain unkeyed hash: it looks like success while removing the protection.
- [ ] Store a **key version** beside each fingerprint.

- **Rotation has a cost:** a fingerprint under the old key never matches one under the new key.
  - Expect correlation across the rotation boundary to **break**, unless lookups try **both keys during an overlap window**.

### Three executable contracts

Three tests that fail when the code drifts.

| Test | What it proves |
|---|---|
| **Idempotent trace ingestion:** post the same trace twice | The second post returns "deduplicated", so a retry never double-counts |
| **Privacy invariant:** a request containing person@example.com | The address never appears in the exported JSON; the query hash is present; the classification is "sensitive" |
| **Failure injection:** the retriever raises a timeout after acceptance | The failure is still observable; the trace summary is written in a `finally` block with an `outcome="partial_failure"` field |

- **The last test guards the central failure drill:** sampling and redaction must never hide a failure.
- A `finally` block emits the summary **whether the request succeeds or throws**.

### Schema, cardinality and queue boundaries

- Telemetry attributes are **schema-validated at ingestion**.
- **Unknown high-cardinality fields** are rejected or collapsed into a bounded "other" bucket.
- Ingestion is **idempotent**, so retries don't double-count.
- **Queue serialisation contracts** carry **trace context, idempotency key and tenant scope** explicitly.
  - Instrumented HTTP clients and servers carry trace context in the W3C `traceparent` header.
  - **A queue message carries only what its schema includes.**
  - If correlation and tenant scope aren't serialised into it, the consumer starts a **fresh trace**, and spans after the handoff become **orphan spans** with no parent.

> **Idempotency key** = an ID that lets the receiver recognise a repeat of the same message, so processing it twice has the effect of processing it once.

### Two paths: debug traces and access audit

| Path | Records | Properties |
|---|---|---|
| **Trace store** | What failed where | Sampled, short-lived |
| **Audit store** | Who viewed which trace, when and why | Stricter durability |

- **If audit lived in the trace store**, it would inherit trace sampling and short retention, and an access event could be **sampled away**.
- Global dashboards **aggregate across tenants**; support views are **tenant-scoped by role**.
- **Test the access gateway for leakage** and **audit every break-glass use**.

---

## 2. Sampling toward failures and the missing-evidence drill

- **The case's signature phrase:** "sampling drops the only bad trace."
- Uniform sampling keeps a fixed fraction of everything. **A fixed fraction of a rare thing is often zero.**
- **Example (illustrative, not a source figure):** at a 5% uniform rate, a failure that happens three times in an hour has about an **86%** chance of leaving no trace at all (0.95 cubed).
- **Expect the interviewer to inject this mid-round.** Have the answer ready.

### The policy that survives rare failures

- **Head sampling** is cheap but can't know a request's final outcome.
- **Tail-biased retention** costs more buffering but preserves slow and failed traces.
- Combine four mechanisms:
  1. **Normal low-rate sampling** for ordinary traffic.
  2. **Error-class overrides:** every request with a given error class is kept.
  3. **Always-on exemplars**, whose linked traces are always kept, plus a **low-rate stream** of kept traces for each path even when nothing looks wrong.
  4. **Temporary tenant or route escalation** during an incident, raising fidelity for just the affected slice.
- **Monitor trace coverage against complaints and request errors.** Never read a missing trace as proof of health.

### The "sampling drops the only bad trace" drill

| Step | Sampling drops the only bad trace |
|---|---|
| **Detection** | Compare complaint intake, request errors and anomaly signals against sampled trace volume. Complaints rising while traces for that workflow fall is a **blind spot, not a healthy system**. |
| **Containment** | Switch the affected tenant, route or error class to higher-fidelity sampling temporarily; preserve the raw event envelope in a protected quarantine store if policy allows |
| **Recovery** | Reconstruct from neighbouring evidence: API gateway logs, model gateway errors, dependency spans, support tickets. **Mark the missing trace explicitly** in the incident record. |
| **Prevention** | Never let one global sampling rule govern all error paths. Use error-class overrides, low-rate always-on exemplars and per-tenant incident escalation hooks. |

- **The strong first move:** contain impact, preserve evidence and make the failure legible, recording the uncertainty that reconstruction leaves.
- **The weak move:** defending the sampler or arguing about probability.

---

## 3. Failure drills, the abuse case and chaos practice

- The failure policy (walkthrough step 6) says what each layer does when a dependency disappears.
- Four more named failures get the full drill.

| Failure | Detection | Containment | Recovery | Prevention |
|---|---|---|---|---|
| **Tenant ID has a high-cardinality bug** | Cardinality budgets and exporter rejections; a spike in unique tenant labels is itself an incident | Strip or normalise untrusted attributes at ingestion; collapse unknowns into "other" | Fix the mapper; backfill only the minimal aggregates for the review | Schema-validate attributes; reject unknown high-cardinality fields before export |
| **Logs store a raw prompt** | Scanners and red-team tests search logs, traces and support transcripts for PII and secret formats | Revoke sink access, rotate exposed credentials, quarantine the log set | Delete or redact per retention policy and contract; notify owners | Enforce redaction in code, in the collector and in review |
| **Trace context breaks at a queue** | A trace starts, then vanishes after async handoff; orphan spans; a spike in "unknown root" events | Propagate a minimal correlation envelope through the queue | Stitch spans by correlation ID and timestamp; **mark the join as reconstructed** | Queue contracts carry trace context, idempotency key and tenant scope, and are tested |
| **Quality metric improves while adoption falls** | Pair technical metrics with completion rate, retries, abandonment, support contacts | Treat it as a **product problem, not a hotfix** | Product review, metric reset, possibly roll back the latest change | Track task completion and business outcome, not usage volume alone |

- **A raw-prompt export is a privacy incident, not a logging bug.**
  - Contain access to the sink.
  - Rotate exposed credentials if necessary.
  - Delete or redact according to the contract.
  - Fix the exporter guardrail.

### The abuse case

1. A developer adds a **raw prompt field to a debug span** to speed up triage.
2. It works once.
3. Then it becomes the **easiest way to move PII into every downstream system** that reads traces.

**The fix has three layers:**

- [ ] A **redaction policy**.
- [ ] An **exporter guardrail** that strips the field.
- [ ] A **test that fails** whenever exported telemetry contains raw sensitive strings.

### The remaining operational rules

| Situation | Rule |
|---|---|
| Repeated downstream timeouts | **Breakers** stop them |
| Buffer overflow | Enters **restricted quarantine** with an incident marker |
| Audit sink failure | **Blocks the audited action** or requires a human |
| Retrieval failure | May **retry once**, then return a clearly reduced answer |
| Model limits | May **queue briefly** or return a retry instruction |

### Chaos practice

- **Inject in staging:** sampler loss, queue-boundary breakage, redaction regressions and dependency timeouts.
- It proves the failure policy works **before production forces the discovery**.

<!-- DIAGRAM:deep-dives START -->
```mermaid
sequenceDiagram
  participant D as Developer debug span
  participant E as Exporter guardrail
  participant C as Classifier + HMAC
  participant S as Trace store
  participant T as CI test
  D->>E: span with raw prompt field
  E-->>D: field stripped
  E->>C: structured attributes only
  C->>S: classification + keyed fingerprint
  T->>S: scan exported JSON for raw strings
  S-->>T: none found, test passes
```
<!-- DIAGRAM:deep-dives END -->

---

## 4. The latency spike after a reranker and model-routing change

- **A slow pipeline is rarely one slow component.** No single span explains this incident, and every small change looked safe on its own.

### Setting and symptom

- **Product:** a **B2B** (business-to-business) SaaS support copilot inside a live support console.
- **Expectation:** agents want answers in **under 5 seconds**, because the customer is waiting in chat.
- **Path:** Support Console → RAG API → query rewrite → hybrid retriever → cross-encoder reranker → context compressor → LLM gateway → model provider → response evaluator → UI stream.
- **Target:** **7-second p95** with a **12-second hard timeout**.

> **Cross-encoder reranker** = reads the query and each candidate document together to re-score them. More accurate than the first-stage retriever, much slower per candidate.

- **Symptom (2026-07-08, peak European hours):**
  - Agents saw the spinner for **18 to 35 seconds**.
  - Some answers arrived after the human agent had already replied.
  - Handle time rose **21%**.
- **Not an outage:** success rate stayed acceptable, but **p95 and p99 broke the SLO**.

### Telemetry

| Signal | Value |
|---|---|
| **p50 / p95 / p99** (eu-central-1, 5-minute window) | 5310 ms / 22180 ms / 34890 ms |
| **Timeout rate** | 12.8% against a 1.1% baseline, over 1842 requests |
| **Retrieval p95** | 4200 ms |
| **Reranker** | 3100 ms; `cross_encoder_large_v4`; 80 candidates in, 12 out; batch size 1; GPU queue depth 29; light-reranker fallback off |
| **LLM gateway queue** | 2800 ms; primary provider degraded; 1 retry, retry-after 750 ms |
| **Provider latency** | 9360 ms, routed to us-east-1 from eu-central-1 |
| **Context compression** | 740 ms |
| **Tokens** | 18500 in, 610 out |
| **First token / total** | 14120 ms / 23840 ms against a 12000 ms timeout budget |

**How to read it**

1. **p50 of 5.3 s is near normal; p95 and p99 are far above it.** The tail broke, not the median, which already hints at **queueing**.
2. **Add the stage figures:** 4,200 + 3,100 + 2,800 + 9,360 + 740 ms ≈ **20.2 s**, before query rewrite, evaluation and streaming.
   - Stage percentiles don't add exactly, so treat it as a **budget check**.
   - It shows the 22.18 s p95 is **several moderate delays stacked**, not one broken service.
3. **First token at 14.1 s is already past the 12 s budget.** That settles one tempting fix in advance.
4. **A 12-second hard timeout and a 22.18 s p95 coexist** only because they sit at different boundaries: the timeout fires at the gateway while the console keeps waiting and measuring.
   - **Confirm where each timeout is enforced and measured** before using either number in an alert.

### What changed and why

- **Two changes landed within 24 hours:**
  1. The reranker moved from `cross_encoder_small_v2` to `cross_encoder_large_v4`.
  2. The router moved standard answers from a faster mid-tier model to a larger one after a quality experiment.
- **Process failure:** the canary ran only in **low-traffic hours** and never tested **peak GPU queue depth**.
- **Root cause = compounded latency:** a larger candidate set, a slower reranker, a bigger context, gateway queueing and cross-region routing stacked up.
- The pipeline broke its budget because **several "small" changes landed together**.

### Debugging path

1. **Decompose the trace into spans** and compare each stage's p95 with its baseline.
2. Check **candidate count, context tokens, queue time, provider latency and regional routing**.
3. Compare **canary with control** and **peak with off-peak**.
4. Check whether timeouts land **before or after the first token**.
   - A 14-second first token means **streaming can't rescue the experience**: the user sees nothing until then.

### Fix

**Now**

- [ ] Roll back the **model route**.
- [ ] Cap reranker candidates at **30**.
- [ ] Enable the **light reranker** when GPU queue depth exceeds **10**.
- [ ] Reduce **max context tokens**.
- [ ] Route **EU traffic to an EU-capable endpoint**.

**Later**

- [ ] A **latency budget per stage**, and load-test gates for reranker queue depth.
- [ ] **Context caps per workflow** and **circuit breakers** for provider degradation.
- [ ] Quality experiments must pass **latency and cost SLOs**, not only answer quality.

### Abuse angle

- **Latency becomes a safety risk** when users abandon the assistant or bypass review.
- Broad queries that trigger **large candidate sets and expensive reranking** are a cheap **denial-of-wallet** or denial-of-service vector: the attacker spends little to make the system spend a lot.

### The answer to give

> **Spoken answer (source):** "I would start with span-level latency decomposition. The trace shows retrieval at 4.2s, reranker at 3.1s, LLM queue at 2.8s, and provider latency at 9.3s, with 18.5k input tokens. That means this is a pipeline-budget failure, not just one slow API. I would roll back the model route, cap reranker candidates, enforce context compression, add queue-depth fallback, and make future quality experiments pass p95 latency and timeout-rate gates."

- **The weak answer:** "increase the timeout and maybe use a faster model." It never reads a span.

---

## 5. The cost spike from a prompt-template and cache-key regression

- Production generative AI systems **fail economically as well as technically**.
- This incident produced **no quality complaint at all**. The only symptom was a **budget alert**.

### Setting and symptom

- **Product:** an executive dashboard copilot summarising revenue, pipeline, customer-risk notes and operational metrics.
- **Path:** UI → metrics API → CRM-note retrieval → prompt assembler → semantic cache → LLM gateway → cost attribution.

> **CRM** (customer relationship management) = the sales system of record.

- **The cache key should include:** tenant, dashboard type, date range, normalised query and data snapshot ID.
- **The router** picks a mid-tier or a larger model by context size and sensitivity.
- **Symptom (2026-07-08):** the daily budget alert fired at **14:20**.
  - The **CFO** (chief financial officer) asked why the assistant had used almost four days of budget before lunch.
  - **$912 against a $240 daily budget = 3.8 days.**

### Telemetry

| Signal | Value |
|---|---|
| **Spend** | $240 daily budget; $912 actual; $1680 projected by end of day |
| **Deltas** | Cost +280% (3.8×); requests +7%; input tokens +351% |
| **Prompt template** | `exec_summary_v6`; average context 4200 → 19000 tokens |
| **Context contents** | `all_notes_90d` instead of `top_20_notes_30d`; 500 table rows instead of a cap of 80; compression disabled |
| **Cache** | Hit rate 4% against a 67% baseline; key v5 = `[tenant_id, query_text]`; missing date range, snapshot ID, role scope |
| **Routing** | GPT-4-class because `context_tokens>12000`; 21384 tokens in, 1288 out; about 4.6× the per-request cost of before ($1.44 against $0.31) |

**How to read it**

1. **Requests grew 7%**, so users didn't cause a 3.8× bill.
2. **Input tokens grew 351%**, so the cost is in the **shape of each request**.
3. **Template row:** context grew from **4,200 to 19,000** tokens.
4. **Routing row:** that growth pushed requests over the **12,000-token threshold** into an expensive model.
5. **Cache row:** the system **stopped reusing answers**.

### What changed and why

- `exec_summary_v6` added "more supporting context" after executives asked for richer explanations.
- **The same release** changed cache-key normalisation, dropped the date-range and snapshot fields, and **disabled compression** while debugging a formatting issue.

**Root cause = three effects multiplying**

1. The template **expanded context**.
2. The larger context **crossed the routing threshold** into the expensive model.
3. The cache-key regression **collapsed the hit rate**, so every large prompt paid full price.

- **The two key changes pulled in opposite directions:**
  - Keying on raw `query_text` instead of a normalised query **fragmented the keys**, and the new template started from a **cold cache**. Together they explain **67% → 4%**.
  - Dropping date range, snapshot and role scope made each key **match more requests**. On its own that would raise the hit rate, and it created the over-sharing risk below.
- Each effect alone would be a moderate increase. **Together they compound.**

### Debugging path

1. Start with **cost per workflow**, not global provider spend.
2. Compare **request count, input and output tokens, model route, cache hit rate and prompt version** before and after the deploy.
3. **Sample traces** to see what was assembled.
4. Check whether the added context **improved answers enough to justify its cost**.

### The hidden correctness bug

- The key also lost `role_scope`.
- One user's executive summary could be **served to another role** whenever the query text matched.
- **A cost incident turned out to be a permission incident too.**
- Cache changes need a **security review as well as a cost review**: a cache key defines **who may receive a stored answer**.

### Fix

**Now**

- [ ] Roll back `exec_summary_v6`.
- [ ] Restore **compression**.
- [ ] Cap **CRM notes and table rows**.
- [ ] Force the **mid-tier model** for routine summaries.
- [ ] **Invalidate every cache entry** written under `cache_key_version=v5`, because any might have been served across roles.

**Later**

- [ ] **Cost regression tests in CI** and per-workflow **token budgets**.
- [ ] **Cost and latency approval** for template upgrades.
- [ ] Track **hit rate by version**.
- [ ] **Budget-aware routing** with graceful degradation.

### The answer to give

> **Spoken answer (source):** "The telemetry shows usage grew only 7%, but input tokens grew 351%, cache hit rate dropped to 4%, and requests started routing to a GPT-4-class model. I would roll back the prompt template, restore compression, cap context, fix the cache key, and add CI gates for token and cost regression. I would also audit cache safety because missing role_scope can create data exposure."

- **The weak answer:** "ask users to make shorter queries or switch to a cheaper model." It blames usage that grew only 7%.

---

## 6. Neighbouring prompts read from the same traces

- The full design combines a group of interview prompts into one read: the anchor, the two incidents, three neighbouring prompts, then a card for every cost and latency pivot.

| Case in the group | What it contributes here |
|---|---|
| **Observability for a Customer-Facing AI Application (anchor)** | Discovery, no-capture list, requirements, sizing, architecture, redaction, sampling, failure policy, triage, rollout and delivery (walkthrough steps 1 to 8, the redaction and sampling deep dives, and the fifty-minute plan in Practice) |
| **Incident: latency spike** after a reranker and model-routing change | The latency spike deep dive |
| **Incident: cost spike** from a prompt-template and cache-key regression | The cost spike deep dive |
| **OpenAI practice prompt: Latency Regression in an LLM Application** | This deep dive, and pivot card 15.3 |
| **OpenAI practice prompt: RAG System with Poor Answer Quality** | Walkthrough step 7 and this deep dive |
| **Reported OpenAI prompt: diagnose high latency in an LLM inference pipeline** | This deep dive |
| **Playbook drill: LLM costs exploded after launch** | Pivot card 15.1 |
| **Scenarios 1, 2, 6, 7, 10, 11, 12** | Pivot cards 15.2 to 15.8 |
| **Rate limits throttling at peak, users abandon mid-stream** | Pivot cards 15.9 and 15.10 |

- **Caveat:** the sizing numbers in walkthrough step 4 come from the V2 tutorial's "My Perspective on the Gaps" note: **supplementary, not chapter content**.
- The pivot cards live in the full casebook's Practice section.

### Latency regression in an LLM application

**Prompt:** "An enterprise customer reports that responses have become slow."

1. **Clarify which latency:** time to first token, time between tokens, total completion time or user-perceived latency.
2. **Decompose across ten stages:**
   - Client and network
   - Authentication
   - Middleware
   - Retrieval
   - Prompt construction
   - Model prefill
   - Token generation
   - Tool calls
   - Post-processing
   - Streaming
3. **Check** input and output token counts, and retrieval p95 and p99.
4. **Then check** retry rates, rate-limit throttling and traffic patterns.
5. **Finish with** model version, prompt changes, cache hit rates and regional routing.

- The latency incident is **this prompt with real numbers**.

**Follow-up: "it only happens at peak traffic."**

- **Peak-only latency points at queueing, not a slower model.** Separate **queue wait** from **service time**.
- Queueing delay climbs steeply as utilisation nears 100%.
  - For a simple single queue, the wait is about `ρ/(1−ρ)` × service time at utilisation ρ.
  - That's **4× at 80%** and **9× at 90%**.
- **A rising p99 with a flat p50** usually means queueing.
- **Fix:** add admission control and shed non-interactive work to batch.
- **Sourcing:** the utilisation point comes from the source's additions file, section D; the multiples are simple single-queue arithmetic.
- **Related trap:** a synchronous evaluator or logger on the hot path can **cancel the benefit of streaming**.

### RAG with poor answer quality

- **Separate seven failure classes**, and measure each separately:
  1. Retrieval
  2. Context assembly
  3. Reasoning or synthesis
  4. Prompt or instruction
  5. Output format
  6. Evaluation
  7. User experience

| Layer | Metrics |
|---|---|
| **Retrieval** | `recall@k`, `precision@k`, and ranking metrics such as MRR or nDCG |
| **Context assembly** | Citation correctness, context sufficiency |
| **Generation** | Answer faithfulness, answer relevance, abstention quality |
| **Whole application** | End-to-end task success |

> **recall@k** = fraction of all relevant documents that appear in the top k. **precision@k** = fraction of the top k that are relevant. **MRR** (mean reciprocal rank) averages one divided by the rank of the first relevant result. **nDCG** = normalised discounted cumulative gain.

- The triage flowchart in walkthrough step 7 is the **first cut**; these metrics are the **second**.

**Follow-up: "would you fine-tune the model?"** Classify the problem first.

| Problem type | Usual fix |
|---|---|
| **Knowledge** | Retrieval or data access |
| **Behaviour** | Prompting, fine-tuning or structured output |
| **Freshness** | Indexing and the data pipeline |
| **Permission** | Access-control-aware retrieval |

- **Fine-tuning mainly helps the behaviour problem.** It's a poor fix for missing knowledge, stale indexing or unauthorised retrieval.
- **Ovadia et al. (2023)** found unsupervised fine-tuning a weaker way to add knowledge than retrieval, on their benchmarks.

### High latency in an LLM inference pipeline

- **The layer below the application.** Walk the full stack: tokenisation, network, batch size, KV cache and post-processing.
- **Two facts carry the answer** (source's additions file, section B):

| Phase | What it does | Sets | Scales with |
|---|---|---|---|
| **Prefill** | Processes the whole prompt in parallel | Time to first token | Input tokens |
| **Decode** | Generates one token at a time | Tokens per second | Output tokens |

- **Frozen UI** → prompt size, retrieval and queueing.
- **Fast start that drags** → output length.

**Applied to the latency incident**

- Most of the **14.1 s** first-token time accrued **before the provider started**: retrieval, reranking, compression and gateway queueing account for about **10.8 s**, and **18,500** input tokens add prefill on top.
- The **9.7 s** from first token to completion for **610** output tokens is slow decode, cross-region round trips and streaming.
- **Both halves need attention.**

**The rest of the stack**

- **Batch size** trades throughput for per-request latency. With **continuous batching** nothing waits for a batch to fill, but each decode step slows as more sequences share it.
- **KV cache** (key–value) holds attention state for tokens already processed, so the model doesn't recompute the prompt for every new token.
  - Its memory **caps how many sequences fit on a GPU** at once.
  - A full cache forces **queueing or preemption**.
  - Kwon et al. (2023) and the vLLM tuning guide describe these limits.
- **Post-processing** is usually small, but a synchronous evaluator or logger on the hot path isn't.
- The same stack walk anchors the **LLM Inference Serving** case, so prepare it once.

---

## 7. The cost and latency pivot pattern

- **Ten members of this prompt group** are the same system asked a cost or latency question.
- Every strong answer runs through **four verbs, in order:**

1. **Measure.** Attribute cost and latency per stage, tenant, workflow, model and prompt version first. Segregate batch and evaluation spend from interactive traffic so they can't hide inside it.
2. **Route.** Match model and path to risk: simple tasks go to smaller models.
3. **Bound.** Cap output length, context, top-k, retries, agent steps, timeouts and budgets.
4. **Cache safely.** Cache only with **tenant, permission scope and version in the key**.

### Three recurring situations

| Situation | Move |
|---|---|
| **Peak HTTP 429** (rate-limit) errors | Separate the provider's limits from your own gateway's; shed non-interactive work |
| **Abandoned streams** | Cancel generation and in-flight tools. Saves spend only where the provider stops generating on cancel: some hosted providers keep billing after a client cancels, while self-hosted engines such as vLLM's OpenAI-compatible server abort generation on disconnect. |
| **Sudden cache miss** | Inspect normalisation, prompt prefix bytes, TTL and version **before adding capacity** |

> **TTL** (time to live) = how long a cached item stays valid.

### Prompt cache versus response cache

- **Prompt caching is a byte-exact prefix match.** One changed byte invalidates everything after it.
- **Silent-miss causes:** a timestamp in the system prompt, unsorted JSON keys, a reordered tool list or a model swap.
- The Claude and OpenAI prompt-caching documentation both describe this exact-prefix behaviour.

| Cache | What it reuses | Saving | Watch for |
|---|---|---|---|
| **Provider prompt cache** | The processed prefix; the model still generates | Input cost and first-token time | Any changed prefix byte causes a silent miss |
| **Application response cache** (as in the cost incident) | The whole answer; skips the model call | The full call | Key must carry **tenant, permission scope and data version** |

### The pivot cards

- Each pivot gets a card: **the dominant driver, the cheapest lever, the metric that proves it, the move to refuse and the line to say**.
- **Shared customer-communication sentence:** "Acknowledge impact, show measured cause, provide immediate mitigation, then explain long-term prevention and success metric."
- The ten cards are in the full casebook's Practice section, so you can attempt each before revealing it.

---

## 8. References

**Primary references**

- [OpenTelemetry sampling concepts](https://opentelemetry.io/docs/concepts/sampling/)
- [Tail sampling processor README](https://github.com/open-telemetry/opentelemetry-collector-contrib/blob/main/processor/tailsamplingprocessor/README.md)
- [OpenTelemetry metrics data model on exemplars](https://opentelemetry.io/docs/specs/otel/metrics/data-model/#exemplars)
- [W3C Trace Context](https://www.w3.org/TR/trace-context/)

**Fact-check sources from the original case** (checked 27 September 2026)

| Source | Supports |
|---|---|
| [Grafana Tempo docs: Manage trace ingestion](https://grafana.com/docs/tempo/latest/operations/manage-trace-ingestion/) | Typical span size (~500 bytes) behind the storage sizing |
| [RFC 2104: HMAC, section 3 Keys](https://www.rfc-editor.org/rfc/rfc2104) | HMAC keys must be random and periodically refreshed |
| [OpenAI API docs: Deprecations](https://developers.openai.com/api/docs/deprecations) | GPT-4-class list prices. A 21,384-token prompt exceeds the 8K GPT-4 context, so the 32K model's list prices of $60 per million input and $120 per million output tokens apply: 21,384 in and 1,288 out cost about $1.44. |
| [Ovadia et al. 2023, Fine-Tuning or Retrieval? (arXiv 2312.05934)](https://arxiv.org/abs/2312.05934) | Fine-tuning is a weak way to add knowledge compared with retrieval |
| [Kwon et al. 2023, Efficient Memory Management for LLM Serving with PagedAttention](https://arxiv.org/abs/2309.06180) | Continuous batching and KV-cache limits |
| [vLLM docs: Optimization and Tuning](https://docs.vllm.ai/en/latest/configuration/optimization.html) | Batch size, preemption and chunked prefill trade-offs |
| [GDPR (Regulation 2016/679), Recital 26](https://eur-lex.europa.eu/eli/reg/2016/679/oj) | Pseudonymised data is still personal data |
| [EDPB Guidelines 01/2025 on Pseudonymisation](https://www.edpb.europa.eu/system/files/2025-01/edpb_guidelines_202501_pseudonymisation_en.pdf) | Keyed hashes as pseudonymisation, not anonymisation |
| [GDPR Article 17: Right to erasure](https://gdpr-info.eu/art-17-gdpr/) | Deletion requests reach linked fingerprints |
| [Claude docs: Prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) | Exact prefix match; timestamps, unsorted JSON, tool changes and model swaps break the cache |
| [OpenAI API docs: Prompt caching](https://developers.openai.com/api/docs/guides/prompt-caching) | Exact prefix match and minimum cacheable length |
| [OpenRouter help: Which providers stop billing when a stream is cancelled](https://openrouter.zendesk.com/hc/en-us/articles/51691588409883-How-do-I-cancel-a-streaming-request-and-which-providers-stop-billing-when-I-do) | Cancelling a stream stops billing only on some providers |
| [vLLM docs: OpenAI-compatible server](https://docs.vllm.ai/en/stable/serving/openai_compatible_server/) | Self-hosted engines abort generation on client disconnect |

---

## Quick Recall: Lines to Say in the Interview

- "A classifier after storage protects nothing; a missing HMAC key is an error, never a plain hash."
- "A queue message carries only what its schema includes, so trace context and tenant scope go in the contract."
- "Audit has its own durable path, so an access event can't be sampled away."
- "A fixed fraction of a rare thing is often zero. A missing trace isn't proof of health."
- "A raw-prompt export is a privacy incident, not a logging bug."
- "Retrieval 4.2, reranker 3.1, queue 2.8, provider 9.36 seconds: a pipeline-budget failure, not one slow API."
- "Requests up 7%, input tokens up 351%: the cost is in the shape of each request."
- "A cache key defines who may receive a stored answer."
- "Measure, route, bound, cache safely."
