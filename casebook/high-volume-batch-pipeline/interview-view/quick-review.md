# High-Volume Batch Pipeline — Quick Review (Interview Format)

> **One sentence:** design for safe replay and deadline recovery. An immutable manifest feeds leased workers behind shared rate limits, outputs are validated and upserted before checkpointing, and a live ETA plus a pre-agreed publish policy decide what happens when the window is at risk.

## 30-Second Cheat Sheet

- **Ask first:** is **6 a.m. hard**, and can we **publish partial results**?
- **Restate:** a **replayable, cost-controlled batch by deadline** with clear recovery decisions when behind schedule.
- **Orchestration owns the workflow;** the model only classifies or extracts.
- **Checkpoint only after the sink write succeeds.**
- **Derive:** 100M / 21,600 s ≈ **4,630/s**; **5,320/s** with 15% headroom; **270 tokens** a record ≈ **27B** a run.
- **4 a.m. at 45%:** find the bottleneck, smallest lever, **pre-approved** fallback or labelled partial only if policy allows.
- **Key:** (`job_id`, `record_id`, `model_version`) gives **one logical result** under retries.

---

## 1. Open With the Contract and Draw the Path

### Ask first

1. "Is **6 a.m. a hard deadline**, and can we **publish partial results**?"
2. Then the **token distribution**.
3. **Provider quotas**.
4. **Permanent errors**.
5. **Fallback approval**.
6. **Replay or version requirements**.

### Restate the target

- A **replayable, cost-controlled batch by deadline** with **clear recovery decisions when behind schedule**.

### The whiteboard path

**job API → immutable snapshot + partition manifest → durable leases → workers → rate coordinator → classifier model or LLM → typed validation → idempotent sink → checkpoint + ack → reconcile + publish**

### Two rules

- **The model classifies or extracts; deterministic orchestration owns the workflow.**
- **Checkpoint only after the sink write succeeds.**

---

## 2. Numbers to Derive, Not Recite

| Item | Derivation | Value |
|---|---|---|
| **Base rate** | 100M / 21,600 s | ≈ **4,630 records/s** |
| **Planning rate** | + 15% headroom | ≈ **5,320/s** |
| **At 10x** | 1B records, with margin | ≈ **53,200/s** |
| **Tokens per record** | 250 in, 20 out | **270** |
| **Tokens per run** | 100M × 270, before retries | ≈ **27B** |
| **Token rate** | At the planning rate | ≈ **1.43M tokens/s** |
| **Retry spend** | 5% retries | ≈ **5% more spend** |
| **Up-front 429** | Rejected before inference | **Generally costs nothing** |

- **Confirm everything** against **measured token and latency distributions**.

---

## 3. Failure Answer and Five Anchors

### At 4 a.m. with 45% complete

1. **Forecast** the remaining capacity needed.
2. **Inspect** quota, hot shards, compute and the sink.
3. **Increase concurrency only with headroom.**
4. Use an **approved fallback** or **explicitly labelled partial output** only if policy allows.
5. **If the deadline is impossible:** preserve checkpoints, stop leasing and page the owner.

### The four failure policies

| Policy | Example |
|---|---|
| **Fail closed** | Snapshot hash, model version, checkpoint |
| **Degrade** | Transient downstream throttling |
| **Queue** | Quota reduction, noncritical backlog |
| **Human intervention** | 45% at 4 a.m. with no path to deadline |

### Five anchors

1. An **immutable snapshot** and pinned **model, prompt and schema** make replay meaningful.
2. A unique (`job_id`, `record_id`, `model_version`) key gives **one logical result** under retries.
3. **Transient** failures retry with **backoff and jitter**; **permanent** failures go to **quarantine with lineage**.
4. Watch the **ETA**, the **oldest partition**, **throttles**, **cost per million records** and **reconciliation counts**.
5. For **document variants**, add OCR, typed extraction, human review and versioned reprocessing.

> **Spoken answer (sixty-second close, from the source):** "I design for safe replay and deadline recovery. The immutable manifest feeds leased workers behind shared rate limits; outputs are validated and upserted before checkpointing. A live ETA and a pre-agreed publish policy determine the response when the window is at risk."

---

## 4. Key Takeaways

| Topic | Takeaway |
|---|---|
| **Framing** | A throughput problem on the surface, a **4 a.m. recovery decision** underneath. Restate it as a replayable, cost-controlled batch by deadline |
| **Discovery** | The **partial-result question** comes first: it sets retry, checkpointing and the spend on the last ten percent |
| **Requirements** | Split into features and constraints, prioritised must, should, could, each **traced to a component** |
| **Sizing** | Starts at **4,630 records/s**, plans for **5,320** with headroom, driven by the **tail** and the **270 tokens** a record |
| **Architecture** | One diagram separates the **control plane** (coordinates the run) from the **data plane** (moves records), with **three trust boundaries** |
| **Duplicates** | Made harmless by keying on job, record and model version and **checkpointing only after the sink write** |
| **Security** | Workers read immutable snapshots, queues carry opaque identifiers, every run records its model, code and schema versions |
| **Failure policy** | Decided before launch: fail closed, degrade, queue or human intervention, with **five rehearsed drills** |
| **4 a.m.** | Find the bottleneck, pull the smallest lever, use a contingency mode that **already had an owner** |
| **Trade-offs** | Four defended with a **verdict first**; skew treated as the riskiest assumption |
| **Scorecard** | Completion forecast, duplicates, straggler age, retry rate and cost per million records, **not "the job finished"** |
| **Rollout** | Representative benchmark → **1%** and **10%** gates → deliberate failure drills |
| **Bank variant** | Same spine: a schema at the typed boundary, a review lane, **format drift as a data-quality incident** |
| **Delivery** | Open with the outcome, spend the middle on failure and trade-offs, close on the **first rollout gate** |
| **Cost pivots** | Both answered with **change detection**: never reprocess or re-embed what didn't change |

---

## Flashcard Drill

<!-- DIAGRAM:quick-review START -->
The HTML version has an interactive flashcard deck built from this page. Cards marked "added" come from the full casebook's Practice follow-ups; every other card's answer appears in the sections above.
<!-- DIAGRAM:quick-review END -->

---

## Quick Recall: Lines to Say in the Interview

- "Is 6 a.m. hard, and can we publish partial results? I ask that first."
- "The model classifies; deterministic orchestration owns the workflow."
- "4,630 a second is the floor, 5,320 with headroom, 27 billion tokens a run."
- "A 429 rejected up front generally costs nothing; 5% retries cost about 5% more."
- "Checkpoint only after the sink write succeeds."
- "Job, record and model version: one logical result, however many retries."
- "If the deadline is impossible: preserve checkpoints, stop leasing, page the owner."
- "Never reprocess or re-embed what didn't change."
