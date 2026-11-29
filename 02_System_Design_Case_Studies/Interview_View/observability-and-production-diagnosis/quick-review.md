# Observability and Production Diagnosis — Quick Review (Interview Format)

> **One sentence (the source's sixty-second close):** correlate every request, collect structured evidence without raw content, retain anomalies preferentially, and let support trace a complaint to a cause within its tenant. Prove both privacy and low overhead before widening rollout.

## 30-Second Cheat Sheet

- **Ask first:** what is slow, what is wrong, which tenants, what is forbidden to collect, who may diagnose, what overhead and retention.
- **Two paths:** the request path serves; the **span path** describes it and **never blocks the user**.
- **No-capture by default:** full prompts, raw documents, secrets, unbounded labels.
- **Redact before storage;** a **missing HMAC key is an error**.
- **Keep rare failures** with error overrides, exemplars and incident sampling.
- **Fail closed** on missing auth, cross-tenant lookup and required audit evidence.
- **Two incidents:** latency p95 **22.18 s vs 7 s** (stacked delays); cost **+7% requests, +351% input tokens**, cache **67% → 4%**, lost `role_scope`.
- **Pivots:** measure, route, bound, cache safely.

---

## 1. Recall the path, the rules and the incidents

### Ask first

1. What is **slow**?
2. What is **wrong**?
3. Which **tenants**?
4. What content is **forbidden to collect**?
5. Who may **diagnose**?
6. What **overhead and retention** are acceptable?

### The whiteboard path

- **Request:** auth/tenant → retrieval → LLM → tools → response.
- **Spans:** async collector → classify/redact/HMAC → error-and-slow-biased sampling → bounded store → global aggregate and tenant-scoped support views.
- **Access audit is separate.**
- **Telemetry export never blocks the user.**

### Four rules

1. **No** full prompts, raw documents, secrets or unbounded labels **by default**.
2. **Redact before storage;** a missing HMAC key is an error.
3. **Keep rare failures** with error overrides, exemplars and incident sampling.
4. **Missing auth, cross-tenant lookup and required audit evidence fail closed.**

### Numbers and incidents

*Sizing is illustrative, from the supplementary V2 gap note.*

| Item | Value |
|---|---|
| **Raw span rate** | 500 requests/s × six spans ≈ **3,000 raw spans/s** |
| **Kept** | Errors and slow traces, plus about **5%** of normal traffic |
| **Storage** | About **110–155 GB** for **30 days** at **200 bytes** a span |
| **Real constraint** | **The classifier, not disk** |
| **Latency incident** | p95 **22.18 s** against **7 s**, from stacked retrieval (**4.2 s**), reranker (**3.1 s**), queue (**2.8 s**) and provider (**9.36 s**) delays; the canary **never tested peak** |
| **Cost incident** | Traffic **+7%**, input tokens **+351%**, cache **67% → 4%**, routing threshold crossed; missing `role_scope` **also risked leakage** |

### Diagnosis

1. **Start at the user outcome**, then stage spans.
2. **Empty or stale retrieval** → upstream.
3. **Good evidence contradicted by the answer** → model or prompt.
4. **One tenant** → configuration, access or integration.
5. **First-token versus total time** separates prompt and prefill from a long decode.

- **A missing trace is not proof of health.**

### Rollout

1. SLOs.
2. One critical path.
3. The support workflow.
4. Quality and cost signals with sampling.

- [ ] **Go/no-go** on trace coverage and overhead.
- [ ] **Roll back** on lost propagation, a quality-event spike or an unsustainable cost slope.

### Pivots

- **Measure, route, bound, cache safely.**
- **Contain, attribute, then diagnose.**

### Key takeaways

| Topic | Takeaway |
|---|---|
| **The complaint** | "Slow and sometimes wrong" is three problems (latency, correctness, diagnosability), each made measurable before any design |
| **No-capture list** | The first design decision: full prompts, raw documents, secrets and unbounded labels stay out by default |
| **Requirements** | Stated so a test can fail them; the support workflow is the functional core and overhead is a budget |
| **Sizing** | Telemetry cost is set by collection policy; storage is small and the classifier is the real constraint |
| **Architecture** | Tracing-first; the observability path can't block the request path and nothing raw crosses the trust boundary |
| **Redaction** | Classification and keyed hashing before storage; three tests pin idempotency, privacy and failure visibility |
| **Sampling** | Tail-biased with error overrides and exemplars, because uniform sampling drops the only bad trace |
| **Failure policy** | Every layer has one; audit evidence fails closed where user answers can degrade |
| **Diagnosis** | Dashboard built top down from the complaint; wrong answers triaged by comparing evidence with output |
| **Latency incident** | Compounded latency from several small changes, found only by comparing each span with its baseline |
| **Cost incident** | Prompt growth, a routing threshold and a broken cache key multiplying, hiding a permission leak |
| **Neighbouring prompts** | Three practice prompts are the same traces at different depths: stage decomposition, the seven RAG failure classes, the inference stack |
| **Rollout** | Four phases with named owners, an eight-metric scorecard, explicit go/no-go gates and a risk register |
| **Delivery** | The fifty minutes go to the no-capture list, the dropped-trace drill and the support test |
| **Pivots** | Every cost and latency pivot answered with a card built from measure, route, bound and cache safely |

> **Sixty-second close (source):** "Correlate every request, collect structured evidence without raw content, retain anomalies preferentially, and let support trace a complaint to a cause within its tenant. Prove both privacy and low overhead before widening rollout."

---

## Flashcard Drill

<!-- DIAGRAM:quick-review START -->
The HTML version has an interactive flashcard deck built from this page. Every card's answer also appears in the sections above, except the three marked "added", which come from the full casebook's Practice follow-ups.
<!-- DIAGRAM:quick-review END -->

---

## Quick Recall: Lines to Say in the Interview

- "What's slow, what's wrong, which tenants, and what am I forbidden to collect?"
- "Telemetry export never blocks the user."
- "Redact before storage; a missing HMAC key is an error."
- "Missing auth, cross-tenant lookup and required audit evidence fail closed."
- "3,000 spans a second, 110 to 155 GB for 30 days: the classifier, not disk, is the constraint."
- "22.18 seconds against 7 was several delays stacked, and the canary never tested peak."
- "Traffic up 7%, input tokens up 351%, and the cache key lost role_scope."
- "A missing trace is not proof of health."
