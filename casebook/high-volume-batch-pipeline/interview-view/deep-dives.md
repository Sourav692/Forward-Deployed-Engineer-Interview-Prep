# High-Volume Batch Pipeline — Technical Deep Dives (Interview Format)

> **The goal:** the mechanisms behind the follow-ups: the job contract, the worker loop's commit order, the cost arithmetic, isolation, the bank variant and the two cost pivots.

## 30-Second Cheat Sheet

- **Contract first:** four decisions belong to the **customer**, not a queue. Store the policy **with the job**.
- **Three durable records:** `BatchJob`, `Partition`, `InferenceResult` (keyed `job_id + record_id + model_version`).
- **Four endpoints:** create (idempotency key), status (not-found hides existence), pause (ETag), replay-failures (privileged).
- **Worker loop order:** lease → read once → batches of **64** → acquire tokens → classify → validate → upsert → checkpoint → complete.
- **Two error branches:** `TransientError` retries with backoff; `ValidationError` retries **once** without backoff, then is a data-quality problem.
- **Cost:** 27B tokens a run; at an illustrative **$0.10** per million tokens, **$2,700** a run, **$27** per million records.
- **Security sits outside the model:** an **immutable snapshot**, opaque IDs in queues, per-tenant scope, versions recorded per run.
- **Cost pivots share one root:** reprocessing what didn't change. **Measure, route, bound, cache safely.**

---

## 1. The Job Contract, Durable Records and API

### Get the output contract before the machinery

- **Four decisions belong to the customer, not to a queue:**
  1. Complete-only or partial publication.
  2. What happens to permanently bad records.
  3. Which fallback models are acceptable.
  4. Who approves changes.
- **Store that policy with the job**, so an operator under pressure can't improvise a new one.
- The job record pins the **snapshot ID**, the **partition manifest**, the **model, prompt and schema versions**, the **deadline** and the **publication rule**.
- Preserve enough lineage to reproduce **one individual result and the whole run**.

### The three durable records

| Record | Key | Fields | Lifecycle |
|---|---|---|---|
| **BatchJob** | `id` | `input_snapshot`, `deadline`, `model`, `state` | queued, running, paused, completed, failed, replaying |
| **Partition** | `job_id + partition_id` | `range`, `lease`, `attempts`, `completed_count`, `checkpoint` | available → leased → completed; retryable on transient failure; abandoned/dead_lettered after too many attempts |
| **InferenceResult** | `job_id + record_id + model_version` | `output`, `status`, `confidence` | pending → validated → committed; quarantined if rejected, pending reconciliation if persistence is uncertain |

- **`input_snapshot`** is an immutable pointer to the exact dataset version.
  - It's the **ownership boundary that makes replay possible**: a retry can name exactly what it is retrying.
- **The result key** follows business identity plus model version, for the reason in walkthrough step 6.

### The job API

- Small surface: **create, status, pause, replay-failures**, each guarded by **authorisation**.

| Endpoint | Contract |
|---|---|
| `POST /v1/batch-jobs` | Authenticated; validates manifest and model reference. **Idempotency key**, so a client retry after a timeout doesn't create two jobs. **Same key with a different payload is a conflict, not a merge** |
| `GET /v1/batch-jobs/{id}` | Read model: progress, partition counts, failure counts, deadline, model version, state, compact error summary. **Unknown id and no access both return not-found**, so a caller can't tell whether a job it may not see exists |
| `POST /v1/batch-jobs/{id}/pause` | Stops new leases and preserves progress. **Optimistic concurrency via ETag**. Already terminal is a **state conflict**, not a pretend success. Retried pauses are harmless |
| `POST /v1/batch-jobs/{id}/replay-failures` | **Privileged**, because replay reconsumes capacity. Selector for all failed, a named subset, or after a checkpoint. A reused key returns the **same replay outcome**, never a second attempt |

### Three details to defend

| Detail | Backed by |
|---|---|
| **Reject a reused idempotency key with a different payload** | IETF idempotency-key draft (section 2.7, now expired) and Stripe's idempotent requests |
| **Return not-found for a job the caller may not see** | Allowed by RFC 9110; the OWASP authorization regression testing cheat sheet notes distinct 403 and 404 answers **leak existence** |
| **ETag on pause** | Makes operator actions conditional: two operators pressing pause at once can't overwrite each other's view of the state |

> **ETag** = an entity version tag. The request succeeds only if the version still matches.

---

## 2. Leases, Commit Order and the Worker Loop

### Why leases make crashes boring

- Partition IDs are **deterministic and bounded**.
- Queue messages contain **only identifiers**; workers fetch the scoped records themselves.
- On a crash, **lease expiration** makes the partition visible again, so **no supervisor has to notice the crash**.
- The **immutable snapshot** means the replaying worker reads **exactly the input the first one did**.

### The worker loop, in order

- The smallest implementation to validate is **one worker loop**. The source draws it as a **flowchart**, not code.

1. `queue.lease(job_id)` claims a partition; `source.read(range)` reads its records **once**.
2. `chunked(records, 64)` splits them into **batches of 64**.
3. `limiter.acquire(tokens)` asks for capacity **before** the call: admission control belongs before the quota breach, not after it.
4. `model.classify_batch(batch)` makes the call; `validate_output(raw)` checks the result at a **typed boundary**.
5. `sink.upsert_many(key=record_id)` writes idempotently.
   - The sketch shows the key as `record_id` because `job_id` and `model_version` are **fixed for the whole job**.
   - The **stored key is still the full triple**.
6. `checkpoints.advance(partition, record_id)` runs **only after the sink write succeeds**, which prevents false progress.
7. `queue.complete(partition)` runs **only after every batch** in the partition succeeds.

<!-- DIAGRAM:deep-dives START -->
```mermaid
sequenceDiagram
  participant Q as Queue
  participant W as Worker
  participant L as Limiter
  participant M as Model
  participant S as Sink
  participant C as Checkpoint
  W->>Q: lease(job_id)
  W->>L: acquire(tokens)
  W->>M: classify_batch(64)
  M-->>W: raw output
  W->>W: validate_output(raw)
  W->>S: upsert_many(key=record_id)
  W->>C: advance(partition, record_id)
  W->>Q: complete(partition)
```
<!-- DIAGRAM:deep-dives END -->

### The two error branches differ on purpose

| Error | Action | Why |
|---|---|---|
| `TransientError` | `queue.retry(backoff=True)` | Throttling and network faults clear with time |
| `ValidationError` | Retry **once** without backoff (`queue.retry(backoff=False)`), then re-raise as a **data-quality problem** | A second malformed answer suggests the **input or prompt is wrong**; waiting longer won't fix that |

### Two required tests

> **Caveat:** these are **described here, not shipped** as executable tests.

| Test | What it does | Pass condition |
|---|---|---|
| **Contract test** | Repeats `POST /v1/batch-jobs` with the same key | One job and one id |
| **Failure-injection test** | Crashes the worker after `upsert_many()` but before `complete()` | On retry, the sink still holds one logical result per `record_id`: the **distinct `record_id` count equals the row count** |

### What the sketch omits on purpose

- Multi-worker contention, logging, metrics, tracing, cancellation, authentication, throttling and dead-letter routing.
- Acceptable in an interview **only when you can name each omission and say where it would go**.

---

## 3. Capacity, ETA and Cost Arithmetic

### ETA

- **ETA = remaining work ÷ observed effective throughput, adjusted for the straggler tail.**
- An average-rate graph alone **hides deadline failure**: the fleet can average **5,320 records/s** while one hot partition still holds the last **2%** of records at **5:55**.
- The MapReduce paper (Dean and Ghemawat, OSDI 2004) made the same observation: **stragglers set the batch finish time**, and **backup tasks** for slow work fix it.

### Plan with distributions, not means

- **p50 and p95 tokens per record**, model latency, batch efficiency, provider throttling, sink throughput and hot partitions.
- A provider's **tokens-per-second or tokens-per-minute quota may be the real ceiling** even when CPU workers look idle.
- The Claude rate-limits documentation describes **separate token quotas** and 429 behaviour of this kind.

### The supplementary cost formula

> **Provenance:** the source chapter treats cost only **qualitatively**. The author of the source's "V2 tutorial" adds a live dollar formula, which the source labels **supplementary perspective**, not chapter content.

| Step | Calculation | Result |
|---|---|---|
| **Sustained token rate** | 5,320 records/s × 270 tokens | ≈ **1.43M tokens/s** |
| **Tokens per run** | 100M records × 270 tokens | ≈ **27B tokens** |
| **Cost per run** | 27,000 million tokens × the provider's price per million tokens | Depends on the price |
| **Cost per million records** | Cost per run ÷ 100, because the run is 100 million records | Depends on the price |
| **Retry overhead** | 5% of calls ran and were retried, re-spending 270 tokens each | ≈ **5% more spend** |

- **Worked example** with an illustrative **$0.10 per million tokens** (**not a quoted rate**):
  - Run: 27,000 × $0.10 = **$2,700**.
  - Per million records: **$27**.
  - A 5% retry rate adds about **$135**.

### Which retries cost money

- A retried inference **may re-spend input and output tokens** under the provider contract.
- **A 429 documents rate limiting, not a universal billing guarantee.** Check usage records.
- Track **rejected attempts**, **completed inference** and **ambiguous timeouts** separately.
- A **retry storm** (failed calls retried fast enough to trigger more failures) **can double the bill**.
- **Headroom vs spend:**
  - Headroom may cost **reserved or idle capacity**.
  - Actual retry tokens and straggler compute are **measured spend**.
  - **Don't add 15% token cost** merely because capacity was provisioned with that margin.
- **So the cost ceiling belongs inside the rate-limit coordinator's backoff behaviour and the degraded-mode rules**, not in a separate finance report.

> **Soundbite:** "Track tokens per record, retry spend, cost per million records, queue age and the deadline forecast together, because a cost change usually shows up in one of the others first."

---

## 4. Security, Isolation and Operations

### The key control sits outside the model

- **Every worker processes a versioned snapshot that can't change beneath it.**
- A retry against a **mutable table can't prove what it retried**.

### Snapshot immutability does three jobs

1. **Removes ambiguity** during retries.
2. Makes **evidence replayable** after an incident.
3. **Limits blast radius:** a malformed or malicious tenant dataset touches **only that tenant's snapshot**, not a global table.

### Keep payloads out of the plumbing

- Messages carry **only** opaque identifiers, snapshot versions, partition keys and lease information.
- **Caveat:** identifiers, tenant tags and volume can **still reveal business metadata**, so queues, retries and dead-letter stores stay **tenant-scoped and access-controlled**.
- **No full customer payloads in logs.**
- Encrypt input and output; scope snapshots and credentials **per tenant**; least privilege on the result and checkpoint stores.
- **Checkpoint state is sensitive too:** it reveals the shape of business data and partial outputs.

### Provenance per run

- Record the **model version, code version, prompt or feature-schema version and deployment identity** for every run.
- Log **operator actions** and **model version changes**.
- That's how the team proves which artifact produced which result when a customer asks **why today's classification differs from yesterday's**.

### Two layers of rate control

| Layer | Protects |
|---|---|
| **Per-tenant coordinator** | Stops one customer from starving the others |
| **Global controls** | Protect the provider quota |

- **Circuit breaking** stops repeated failing calls while **retaining durable pending work**, so pausing a dependency never loses a partition.

### Compliance: ask which framework applies first

> **Provenance:** the source chapter names **no external compliance framework**. The V2 author treats that as a gap; their **supplementary** answer is to ask which framework applies before claiming compliance.

| Situation | What applies |
|---|---|
| **Personal data** | Purpose limitation and data minimisation apply to snapshot and result retention |
| **Covered entities and business associates processing electronic protected health information** | HIPAA's audit-control rule, 45 CFR 164.312(b), applies to the audit trail |
| **Firms and records within their scope** | Financial record-keeping rules such as SEC rule 17a-4 and FINRA 4511, or SOX |
| **Any industry, on customer request** | SOC 2: a **voluntary audit report**, not an industry rule |

> **HIPAA** = the US health-data law (Health Insurance Portability and Accountability Act). **SEC** = US Securities and Exchange Commission. **SOX** = the Sarbanes-Oxley Act on financial-reporting controls.

- They also propose a per-run **"processing basis" field on `BatchJob`**.
- **Without a named framework** to test them against, the controls above are **necessary but not sufficient**.

---

## 5. The Bank Document Platform

### The prompt

- An **OpenAI-style practice prompt**: "A bank processes millions of financial documents and wants to extract structured data using AI."
- **Same spine, different payload:** records become **documents**, and a label becomes a **schema**.
- **The prompt's decomposition:** ingestion, file validation, document classification, OCR or multimodal extraction, schema-constrained output and confidence scoring, validation against business rules, human review, correction feedback, audit storage, and reprocessing with model versioning.
- **It asks you to discuss:** batch vs online processing, idempotency, retry behaviour, data lineage, model versioning and document-format drift.

### Map each stage onto the anchor, don't draw a new system

| Document-processing stage | Where it lives on the anchor | What is new |
|---|---|---|
| **Ingestion, file validation** | Job planner and snapshot | A document hash and file-type check before a document enters the manifest; corrupt files quarantined, never retried |
| **Document classification** | First worker pass | Routes each document to its extraction schema; low confidence goes to review, not to a guess |
| **OCR or multimodal extraction** | Inference workers | Page-level cost dominates, so **partition by page count band**, not document count |
| **Schema-constrained output** | `validate_output()` typed boundary | The schema is the contract; a field that fails type or range is rejected, never stored |
| **Confidence scoring, business-rule validation** | After the typed boundary | Rules such as totals reconciling or dates in range catch **plausible-but-wrong** extraction |
| **Human review, correction feedback** | New lane off the sink | A review queue for low-confidence and rule-failed fields; corrections become labelled evaluation data |
| **Audit storage, data lineage** | `InferenceResult` plus snapshot pointer | Every field traces to document hash, page, model version and reviewer |
| **Reprocessing, model versioning** | `replay-failures` and `model_version` in the key | Reprocess a cohort under a new model **without overwriting the old answers** |

### Why partition by page count

- Document extraction services such as **Amazon Textract charge per page**.
- A **300-page** statement and a **1-page** form are very different units of work.
- **Lineage must point from each output field back to its source page.**

### Batch vs online is per workflow

| Workflow | Path | Why |
|---|---|---|
| **Bulk backfills, nightly statements** | Batch | Buys throughput and quota smoothing |
| **A document a customer uploads while waiting** | Online, with its own latency budget | The customer is waiting |

- The two paths can **share the extraction schema and the typed boundary**.

### The likely follow-up: a new format appears without warning

1. **Detect:** classification confidence drops; schema-validation and business-rule failure rates rise for **one cohort**.
2. **Contain:** fail that cohort to the **review queue** rather than publishing low-confidence fields.
3. **Recover:** add the format to the classifier and schema, then replay **only the quarantined cohort** through `replay-failures`.
4. **Prevent:** monitor confidence and rejection rates **by source and template**.

> **Soundbite:** "Format drift is a data-quality incident, not a model bug."

---

## 6. Cost Pivots: Nightly PDFs and Embeddings

- After a good design, the usual pivot: **"the nightly bill is too high."**
- Both cards share **one root: reprocessing what didn't change**.
- **Guardrail:** whatever shortcut you propose must not **weaken correctness**, **hide permanent failures** or **erase provenance**.

### Nightly PDF summarisation is too expensive

- **Setup:** thousands of PDFs processed nightly; the cost is too high.
- **Ask first:**
  - Are documents new or changed?
  - Is full summarisation required every time?
  - What is the SLA?
  - Can work be batched off-peak?
  - What quality checks are needed?

| Element | Answer |
|---|---|
| **Dominant driver** | Reprocessing unchanged documents on a premium model |
| **Cheapest lever first** | Content hash and change detection; dedupe; cheaper model in batch mode; sampled strong-model audit |
| **Metric that proves it** | Changed ratio; cost per document; queue depth; eval score on the sample |
| **Do not** | Run every PDF through the premium model every night |
| **60-second line** | Never reprocess an unchanged document without a reason. Batch buys throughput not latency, so quality is proven by sampling |

- **The source's strong answer** adds incremental processing, queue budgets and sampled evaluation.
- **The cheaper pipeline:** ingest → hash and dedupe → **unchanged:** reuse last summary / **changed:** parse → queue only changed documents → summarise in batch with a cheaper model → audit a quality sample with a strong model → publish.
- **Hash-and-dedupe is where the money is saved:** an unchanged document never reaches a model.
- **Trade-off:** batch optimises throughput, not interactive latency, so quality is checked by **sampling plus strong-model audits**.

### The batch embedding job became too expensive (scenario 13)

- **Setup:** the nightly embedding bill spikes after a document refresh.
- **Ask:** are all documents re-embedded, or only changed content?
- **Usual causes:** full re-indexing, duplicate documents, no content hash, or a larger embedding model.

| Element | Answer |
|---|---|
| **Dominant driver** | Re-embedding unchanged and duplicate documents on every refresh |
| **Cheapest lever first** | Pause the full job; switch to incremental indexing; deduplicate. Later, a content-hash embedding cache with change detection, and off-peak scheduling |
| **Metric that proves it** | Embeddings generated vs documents changed; duplicate rate; model version; job retries |
| **Do not** | Re-index the whole corpus because the refresh touched it |
| **60-second line** | Embedding should be incremental. Re-embedding unchanged documents is usually a pipeline design issue |

- **The debugging step is one comparison:** changed document count vs embedded document count. **If they differ, the pipeline is the bill.**
- **Prevention:** an indexing budget with anomaly alerts.
- **A silent embedding-model upgrade is also a full re-index**, so the model version belongs in the **cache key**, exactly as it belongs in the anchor's result key.

### Both cards connect back to the anchor

| Cost idea | Anchor idea |
|---|---|
| **Content hash** | Immutable snapshot: know exactly what this run is about, and skip what it isn't |
| **Sampled audit** | Tail-sized evaluation: prove quality on a sample instead of paying the premium model on everything |

### The four verbs of a strong cost answer

1. **Measure:** compare changed against processed; trace cost per document.
2. **Route:** the bulk to a cheaper model, the audit sample to the strong one.
3. **Bound:** queue budgets, an indexing budget and anomaly alerts.
4. **Cache safely:** keyed on **content hash and model version**.

---

## 7. References

- **The three facts the design leans on:**
  - SQS visibility timeouts **don't guarantee single delivery**.
  - OpenAI Batch documents a **24-hour** window.
  - Claude limits distinguish **requests, input and output** quotas.
- **Caveat:** the worker tests are **proposed tests**, not executed code in this casebook.
- The source fact-checked these references on **27 September 2026**.

| Reference | What it supports here |
|---|---|
| **OpenAI API docs: Batch API** | Batch jobs have their own semantics, so a naive retry loop can duplicate work |
| **Dean and Ghemawat, MapReduce (OSDI 2004)** | Stragglers set batch finish time; backup tasks fix it |
| **OpenAI Help Center: Troubleshooting 429 errors** | Rate-limited calls are rejected up front |
| **Claude docs: Rate limits** | Tokens-per-minute quotas can be the real ceiling; 429 behaviour |
| **IETF draft-ietf-httpapi-idempotency-key-header-07 (expired), section 2.7** | The same key with a different payload is an error |
| **Stripe API reference: Idempotent requests** | The same key with different parameters is rejected |
| **RFC 9110 HTTP Semantics, 403 and 404** | A server may return 404 to hide a forbidden resource |
| **OWASP Authorization Regression Testing Cheat Sheet** | Distinct 403 and 404 answers leak existence |
| **AICPA and CIMA: SOC 2** | SOC 2 is a voluntary attestation, not an industry rule |
| **45 CFR 164.312(b) Audit controls** | HIPAA's audit-control requirement |
| **FINRA: Books and Records (SEA 17a-4, FINRA 4511)** | Finance record-keeping rules |
| **Amazon Textract pricing** | Document extraction is priced per page |

---

## Quick Recall: Lines to Say in the Interview

- "The customer decides publication, bad records, fallback models and approvals. The policy is stored with the job."
- "Same idempotency key with a different payload is a conflict, not a merge."
- "Unknown job and no access both return not-found, so existence doesn't leak."
- "Acquire tokens before the call: admission control belongs before the quota breach."
- "A validation error retries once, then it's a data-quality problem. Waiting won't fix a bad prompt."
- "The fleet can average 5,320 a second while one hot partition holds the last 2% at 5:55."
- "A retry storm can double the bill, so the cost ceiling lives in the coordinator's backoff."
- "Format drift is a data-quality incident, not a model bug."
- "Changed count against embedded count: if they differ, the pipeline is the bill."
