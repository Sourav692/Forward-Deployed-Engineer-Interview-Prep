# High-Volume Batch Pipeline — Design Walkthrough (Interview Format)

> **The goal:** a replayable, cost-controlled nightly batch that finishes by 6 a.m., never duplicates or silently drops a result, and follows a pre-agreed policy when it falls behind.

## 30-Second Cheat Sheet

- **Restate it as recovery:** "Complete a **replayable, cost-controlled batch by deadline** with clear recovery decisions when behind schedule."
- **Ask first:** can the batch be **partial**, or is it **all-or-nothing**? It sets retry, checkpoint cadence and the spend on the last 10%.
- **Size it live:** 100M / 21,600 s ≈ **4,630 rps**; **5,320 rps** with 15% headroom; **270 tokens** a record ≈ **27B tokens** a run.
- **Orchestration owns the workflow:** snapshot, manifest, leased queue, workers behind a **rate coordinator**, typed validation, **idempotent sink**.
- **Commit order:** **sink write → checkpoint → lease ack**. Key on (`job_id`, `record_id`, `model_version`).
- **Failure policy before the run:** **fail closed, degrade, queue, human intervention**, with five rehearsed drills.
- **The 4 a.m. answer:** find the **bottleneck**, pull the **smallest lever**, use a contingency mode that already has a **named owner**.
- **Roll out by ladder:** representative benchmark → **1%** → **10%** → deliberate failure drills.

> **Opening line (source's):** "Complete a replayable, cost-controlled batch by deadline with clear recovery decisions when behind schedule."

---

## 1. Restate the Throughput Prompt as a Recovery Problem

### The prompt and the three voices

- **The prompt:** classify **100 million records** every night before **6:00 a.m.**
- Three people want different things at once:
  - **Business owner:** "We just need classifications ready by morning."
  - **Data platform lead:** "Only if it doesn't break the warehouse."
  - **On-call engineer:** "Only if we can rerun it safely when the model or upstream feed fails."
- **That disagreement, more than the throughput number, is the problem to solve.**

### Restate before drawing

- Lead with this sentence **as written**: **"Complete a replayable, cost-controlled batch by deadline with clear recovery decisions when behind schedule."**
- Interviewers use it as a **checkpoint**: are you solving the business problem or only the throughput problem?

> **Spoken answer (the source's longer, technology-neutral opening):** "We need a nightly batch inference system that classifies about 100 million records and finishes before 6:00 a.m. The design has to account for model rate limits, cost constraints, and downstream capacity so the output is usable by morning. I'd first clarify who consumes the results, what happens if we're behind schedule, and what replay and audit requirements exist before choosing the execution architecture."

### Weak vs corrected opening

| Version | What it says | Why |
|---|---|---|
| **Weak** | "We should build a batch classifier with a fast inference service and a scheduler." | Names tools |
| **Corrected** | "The customer needs reliable nightly classification results delivered before business users need them, with predictable cost and a clear recovery path when the batch falls behind." | Names value |

### The case in one sentence

- Classify **100 million records** overnight, finish within a **six-hour window**, recover predictably from failures, and know what can be published if the deadline can't be met.
- **The first design choice** is the customer's answer to one question: **partial results, or all-or-nothing?**

### Map the stakeholders

| User | Workflow | Current pain | What the system gives them | Owns which decision |
|---|---|---|---|---|
| **Morning operations team** (end user) | Consumes classifications before planning and outreach | Output late or untrusted | Usable results by 6 a.m., with explicit status | **Not** retry semantics |
| **On-call data platform engineer** (operator) | Restarts failed jobs, checks lag, judges whether a partial run is safe | Alert fatigue, manual cleanup, unclear rerun safety | Bounded replay, a forecast, a runbook | **Not** whether stale output is acceptable for a campaign |
| **Model owner** | Versions and approves the model | Input contract drift, wrong artifact in production | Version pinning, the approved artifact per run | **Not** the downstream SLA |
| **Security owner** | Reviews access to source records, outputs, logs | Sensitive data in queues and checkpoints | Opaque identifiers, encryption, audit trail | Access and retention |
| **Business sponsor** | Justifies the recurring cost | A nightly fire drill | A predictable process at a known unit cost | The contingency policy, jointly with operations |

> **SLA** = service level agreement: the promise to the customer, usually with penalties.

- **Read the last column carefully.**
  - The business doesn't decide batch retry semantics.
  - The on-call engineer doesn't decide whether a stale classification is acceptable.
  - The model owner doesn't own the downstream SLA.
- That division stops **one enthusiastic stakeholder** from steering the whole design.

---

## 2. Ask the Partial-Result Question First

- The brief is **incomplete on purpose**. The interviewer may confirm volume and deadline, then stop. **The gap is the test.**
- **Ask first:** can the batch be **partial**, or must it be **all-or-nothing**?
  - A **late but correct** job can be rerun or explained.
  - A job that **silently drops or duplicates** records is much harder to trust.
  - The answer sets the **retry strategy**, the **checkpoint cadence** and how much to spend on the **last 10%** of records.

> **RPM** = requests per minute. Providers often cap requests and tokens per minute **separately**.

### The questions to ask in the room

| Question to ask | What it's really asking | What you then decide |
|---|---|---|
| Is 6 a.m. a hard publication deadline? Is partial output acceptable? | If we miss 6 a.m., do we publish 90% of scores or hold everything? | Reconciliation, fallback, and publication policy |
| What is the record-size and token distribution, beyond the mean? | Are most records 200 tokens, or is there a fat tail of 8k-token files? | Throughput, batching, and cost forecast |
| Is inference deterministic and which model/prompt/schema versions must be replayable? | If we rerun Tuesday's job, must we get the same labels from the same model snapshot? | Snapshot and idempotency key |
| What provider quotas, tenant limits and regional restrictions apply? | Does the provider cap us at 2k RPM, and must EU records stay in the EU? | Rate coordination and worker pool |
| Which errors are transient versus permanent? | Is a 429 a retry, or is bad JSON a quarantine forever? | Retry vs quarantine and review |
| Who owns a missed deadline and which fallback model is approved? | At 4 a.m., who can switch to the cheaper model, and is that model allowed at all? | The 4 a.m. runbook |
| Must output be complete, ordered, auditable or available incrementally? | Can downstream start reading finished partitions, or must the file be whole and ordered? | Sink and publication contract |

### The fuller map of design axes

- Adds downstream capacity, residency, pre-partitioned data, native batch APIs, ordering and a cost ceiling.

| Question | Design axis it unlocks |
|---|---|
| Who consumes the output, and what breaks if it is late? | **SLA:** whether the deadline is hard, soft or tiered by segment |
| Can the batch be partial, or must it be all-or-nothing? | Retry strategy, checkpointing, downstream handoff |
| What happens when the job is behind at 4 a.m.? | **Recovery decision:** speed up, reduce scope, fallback model, or partial results |
| How often does the model change, and who approves it? | Version pinning, validation and rollout control |
| What downstream system receives the classifications, and what can it absorb? | **Sink capacity**, so inference finishing doesn't overwhelm the consumer |
| What audit, retention or residency constraints apply? | Storage, logging and data movement |
| Are records pre-partitioned by tenant, region or date? | Whether ingestion becomes part of the design |
| How many tokens per record, and is the tail heavy? | Batching, rate limiting, throughput planning and cost exposure |
| Native batch APIs? Global and per-tenant rate limits? | A simple worker pool versus a submission scheduler |
| Does downstream need ordering, or only exactly-once logical results? | Checkpointing, output naming, safe partition replay |
| Is there a hard cost ceiling, and which degraded mode is preferred? | Keeps the design from becoming an uncontrolled compute bill |

### When the interviewer withholds an answer

- **State the assumption and keep moving.**

> **Spoken answer (source's reusable form):** "Given the missing details, I'm going to assume the records are independently partitionable, partial results are only useful if they're explicit and auditable, and the highest-risk constraint is finishing by the deadline without duplicates. That means I'll prioritise shardable work, checkpointed progress, idempotent writes, and rate limiting before I optimise for cost or advanced scheduling. If any of those assumptions are wrong, the design changes in specific ways, so I'd want to validate them early."

### Each assumption carries a risk

| Assumption fails | What breaks |
|---|---|
| One record depends on another record's result | **Naive parallelism** breaks correctness |
| A tenant expects strict completion | A **degraded mode** that skips low-priority work breaks the contract |
| The provider's batch API has different semantics from synchronous calls | A **naive retry loop** can duplicate output |

- The batch API's **turnaround must also fit the deadline**.
  - The OpenAI Batch API documented at this review offers a **24-hour** completion window.
  - So it **can't by itself guarantee** this case's six-hour publication target.
  - Use a **contracted compatible service** or a separately **capacity-tested synchronous/self-hosted** path.

---

## 3. State Requirements as Testable Constraints

- Separate **what the system must do** from **how well**, and keep **mechanisms** out of both lists.
  - "Batch the model calls" is a **feature**.
  - "Finish by deadline" is a **constraint**.
  - "Scale workers up and down" is a **mechanism**, not an outcome.

### Functional requirements

- **In plain terms:** create, inspect, pause and replay jobs; freeze the input and model configuration; partition and process records; validate typed outputs; write once logically; retry transient failures and quarantine permanent ones; reconcile and publish by the agreed policy.

| # | Requirement |
|---|---|
| **F1** | Freeze a nightly input snapshot, partition it, classify every record under quota, and publish usable output before the deadline |
| **F2** | Partition work into independent, balanced units so the system scales by parallelism rather than by heroics |
| **F3** | Schedule and autoscale workers, batching model calls where the provider supports it |
| **F4** | Rate-limit globally and per tenant, so retries never stampede the provider into self-inflicted throttling |
| **F5** | Checkpoint progress and write idempotently, so a replay never produces duplicate logical results |
| **F6** | Forecast completion continuously and invoke a pre-agreed contingency mode when the deadline is at risk |
| **F7** | Retry transient errors with backoff; quarantine permanent ones with triage context |
| **F8** | Expose pause and replay-failures as authorised, idempotent operations |

### Non-functional requirements

- Each row is phrased so a **test can pass or fail it**.
- **The formula to write on the board:** `required rate = (N_records / T_window) × (1 + h)`, where `h` is the headroom fraction.

| Constraint | Stated so it can be tested |
|---|---|
| **Deadline and latency** | Six-hour window. 100M records in 6 hours ≈ **4,630 records/s**, or **5,320** with 15% headroom. The budget covers queueing, batching, writeback, validation and reconciliation, not only inference |
| **Availability** | Accepts and processes work throughout its window, sized against the **tail** of large or slow records, not the mean, because the slowest few percent (**stragglers**) decide when the batch finishes |
| **Correctness** | No missing or duplicate logical results; bounded replay from durable checkpoints after any crash |
| **Reliability** | Durable checkpoints and recoverable workers; queue messages carry **opaque IDs, not payloads** |
| **Quality** | An agreed error rate, confidence threshold or validation pass rate before publishing |
| **Freshness** | Results available downstream within an agreed time after the source closes |
| **Security** | Tenant isolation; records and results secured; authorisation on job APIs and data paths; inputs, prompts and outputs protected per the customer's access and retention rules across every hop |
| **Compliance** | An auditable record of which snapshot, model version and partition produced every classification |
| **Operability** | Observable ETA and explicit incident ownership |
| **Cost** | Bounded spend and provider calls; cost per million records measured. Retries re-spend full tokens (5% retries ≈ 5% more spend; a retry storm can double it), and stragglers keep workers warm, so both are watched as cost lines |

### Prioritise with a strict ladder

- **Must:** independent partitioning, deadline protection, idempotent writes, restartable execution.
- **Should:** autoscaling, batching where it helps, global plus per-tenant limits.
- **Could:** ranking low-value records, richer per-customer scheduling, manual override tooling.

### Fence the MVP

> **MVP** = minimum viable product: the smallest version that real users actually use.

- **Excluded:**
  - Cross-job optimisation across unrelated workloads
  - Any per-record interactive feedback loop
  - A training pipeline in the batch path
  - Arbitrary ad hoc queries
  - Optimal cost in every failure mode
- **Why:** each extra responsibility makes **deadline risk harder to reason about**.

### Trace every requirement to a design element

- If a box on the whiteboard has **no row here**, ask why it exists.

| Requirement | Design element |
|---|---|
| Partition work independently | Input sharding, partition metadata, and per-shard task queues |
| Schedule and autoscale workers | Queue depth monitoring, worker pool, and autoscaling policy |
| Batch model calls where appropriate | Request bundling layer and provider batch submission path |
| Rate-limit globally and by tenant | Central admission controller and tenant quota enforcement |
| Checkpoint progress and write idempotently | Durable checkpoint store and idempotent output sink |
| Forecast completion and invoke contingency plans | Progress estimator and alerting / fallback controller |
| Finish by deadline | Scheduling policy that favors the critical path |
| No missing or duplicate logical results | Idempotency keys, replay-safe writes, and reconciliation checks |
| Bounded cost | Spend guardrails, batch sizing policy, and degraded-mode rules |
| Restart without full replay | Partition-level checkpoints and resumable task state |

> **Spoken answer (to "What are the requirements?"):** "Functionally, freeze the job, process partitions, validate, write once, retry or quarantine, then publish by policy. Non-functionally, hit the six-hour window, isolate tenants, and know at 4 a.m. whether partial output is allowed."

---

## 4. Size From the Deadline and the Tail

- The first design that comes to mind (a queue, a few workers, a model endpoint) works **at average load**.
- It ignores the **deadline**, the **retry rate** and the **hard last 5%** of records. So **derive the numbers live**.

### The rate arithmetic

1. **Window:** 6 × 3,600 = **21,600 s**.
2. **Base rate:** 100,000,000 / 21,600 ≈ **4,630 records/s**. That's the **floor**.
3. **Planning rate:** + 15% headroom for retries, stragglers and reconciliation → 4,630 × 1.15 ≈ **5,320 records/s**.

| Scenario | Records | Window | Base rate | With 15% headroom |
|---|---|---|---|---|
| **Current batch** | 100M | 6 hours | ~4,630 rps | ~5,320 rps |
| **10x growth** | 1B | 6 hours | ~46,300 rps | ~53,200 rps |

- **The 10x row is a design test, not a forecast.** Nobody expects a billion records tomorrow. It shows whether the design is **fragile** or **absurdly overbuilt**.
- **Keep headroom and growth apart.**
  - **Headroom** covers noise inside one batch.
  - **Growth** covers next quarter's larger batch.
  - Mixing them hides both. State **average, peak, growth and headroom** separately, not one point estimate.

### Tokens, not records, set the real load

| Quantity | Arithmetic | Result |
|---|---|---|
| **Tokens per record** | 250 input + 20 output, before retries | **270** |
| **Tokens per run** | 100M × 270 (records × tokens, not a rate × one hour) | **27 billion** |
| **Sustained token rate** | 5,320 × 270 | ≈ **1.43 million tokens/s** |
| **Requests** | ~5,320 records/s packed 64 per request | ≈ **83 requests/s**, or **4,988 RPM**, before retries |
| **Input tokens/minute** | Under the 250-in assumption | ≈ **79.8M** |
| **Output tokens/minute** | Under the 20-out assumption | ≈ **6.38M** |

- Include **retries, long-tail records and output variance** in the estimate.
- Let the **token figure**, not the record count, drive partitioning and component choice.
- **Quota is often the real ceiling:** the provider's tokens-per-second (or per-minute) quota.
  - Input and output limits must **fit separately**.
  - **Request packing doesn't remove token quota.**
  - CPU workers can **look idle** while the run is **throttled at the provider**.
- **All of these are illustrative planning numbers.** Replace them with the customer's measured **p50 and p95 tokens per record**, model latency, batch efficiency, provider throttling, sink throughput and hot partitions.

> **p50 / p95** = the value half / 95% of records fall under.

> **Spoken answer (source's):** "At 100 million records, I would plan for about 4,630 records per second before retries. If the average prompt is smaller than expected, model throughput becomes easier; if the tail of large records is heavier, we need more headroom or more aggressive partitioning. I would size the system around the tail, not the mean."

### Cost follows from the same arithmetic

- The capacity deep dive works it through. The short version:
  - Retries of calls that **actually ran** re-spend their full **270 tokens**.
  - An up-front **429** doesn't establish that useful inference completed; billing follows the **provider contract**.
  - The **15% headroom reserves capacity**. It doesn't automatically add 15% billed tokens to a hosted run.
- **So the cost ceiling belongs inside the rate-limit coordinator's backoff behaviour**, not in a separate finance conversation.

---

## 5. Draw the Architecture End to End

### Division of labour

- **The model** (a classifier or an **LLM**, a large language model that reads and writes text) performs classification or extraction.
- **Deterministic orchestration** owns partitioning, deadlines, retries and publication.
- **No autonomous agent needed:** the next task is always "the next partition in the manifest".

### Follow one partition through

1. The **scheduler** accepts an **idempotent job request** and records its deadline, publication policy, and model, prompt and schema versions.
2. The **planner** freezes an **immutable input snapshot** and creates the **partition manifest**. The **ETA forecaster** starts watching remaining work.
3. **Durable leases** assign **opaque record IDs** to autoscaled workers. Workers fetch the scoped input themselves and batch calls where the provider allows it.
4. A shared **rate coordinator** applies provider and per-tenant quotas **before any worker calls the model**.
5. Workers **validate** the typed output, then **upsert** it under (`job_id`, `record_id`, `model_version`) so a replay can't duplicate a result.
6. **Only after a successful sink write** does the worker advance the durable checkpoint and acknowledge the lease.
   - Advance only across a **contiguous range** of committed or policy-finalised records, not past the highest ID returned by an out-of-order batch.
   - Track **completion ranges or a bitmap** so one failed earlier record can't be skipped.
7. **Transient** errors retry; **permanent** errors enter **quarantine**.
8. **Reconciliation** compares results, failures and the manifest. Publication follows the customer's **pre-agreed complete-or-partial rule**.

<!-- DIAGRAM:walkthrough START -->
```mermaid
flowchart LR
  A[Job API: idempotent request] --> B[Planner: snapshot + manifest]
  B --> C[Durable leased queue]
  C --> D[Autoscaled workers]
  D --> E{Rate coordinator}
  E --> F[Model endpoint]
  F --> G{Typed validation}
  G -- invalid twice --> Q[Quarantine]
  F -- 429 / transient --> R[Retry with backoff]
  G -- valid --> H[Idempotent sink]
  H --> I[Checkpoint, then ack]
  I --> J{Reconcile vs manifest}
  J -- on time --> K[Publish complete]
  J -- behind --> L[Pre-agreed policy: partial or hold]
```
<!-- DIAGRAM:walkthrough END -->

### Each layer owns a different kind of truth

- **Planner:** what "this batch" means.
- **Queue:** coordinates delivery. A **manifest lease epoch** records current ownership.
  - Visibility timeouts **don't prevent every duplicate delivery**, or a paused worker resuming after its lease expires.
  - **Fence** sink and checkpoint updates with the current lease epoch and **reject stale workers**.
- **Sink:** what has been published.
- When two components **disagree after a crash**, that ownership tells you which to believe.

> **Lease epoch** = a counter that rises each time a partition is re-leased, so writes from an older holder can be rejected.

### Control plane and data plane

- **Control plane** (coordinates the run): scheduler, job planner, partition manifest, ETA forecaster, operations console.
- **Data plane** (moves records into durable output): durable work queue, rate-limit coordinator, inference workers, checkpoint store, result sink, external model.
- They **scale and change at different rates**, which is why they're drawn apart.

**Control-plane detail:**

- Scheduler or API with an **idempotency key** → planner freezes snapshot, model version, deadline and policy → manifest tracks ranges, attempts and checkpoints, with the ETA forecast and operations console beside it.
- **Freeze the snapshot before leasing any work.**
- Only **opaque lease IDs** cross into the durable queue (visibility timeout, retry and dead letter).

**Data-plane detail:**

- Workers read each range once → chunk into **batches of 64** → ask the rate and concurrency coordinator → call the external model with deadlines → validate typed output → quarantine bad output / upsert valid output keyed by `job_id`, `record_id`, `model_version` → advance the checkpoint after the write → acknowledge or release the lease.
- **The coordinator owns every grant-or-delay decision, so it owns backpressure.**
- **The external model is untrusted** in the operational sense: it can time out, return 429s or return invalid output. The worker is written to **expect all three**.

### The nine components

> **"Closed"** = stops the run rather than guess. **"Degrades"** = keeps working at reduced capacity.

| # | Component | Responsibility | State owned | Fails how |
|---|---|---|---|---|
| 01 | **Job planner** | Accepts the nightly run, freezes the input snapshot, creates the batch plan | Run metadata, snapshot pointer, deadlines | **Closed:** a broken snapshot hash or unknown model version stops the run |
| 02 | **Partition manifest** | Lists balanced work units and their status | Partition IDs, ranges, attempts, checkpoints | **Closed:** a corrupted manifest is never guessed around |
| 03 | **Durable work queue** | Hands out partitions to workers with leases | Lease state, visibility timeout, retry eligibility | **Degrades:** an expired lease is reissued; dead-letter after too many attempts |
| 04 | **Rate-limit coordinator** | Shapes outbound calls to stay under quota | Token budget, concurrency budget | **Degrades:** slows leases rather than letting retries stampede |
| 05 | **Autoscaled inference workers** | Batch records and call the model | Ephemeral execution state | **Degrades:** a crash loses no committed work; the lease expires |
| 06 | **Checkpoint store** | Persists completed ranges and partial progress | Last successful offset, result hashes | **Closed:** a corrupted checkpoint fails the partition, never skips it |
| 07 | **Idempotent result sink** | Writes final classifications once per record | Final output by record key | **Degrades:** bounded buffer and backpressure, then circuit-break |
| 08 | **ETA forecaster** | Estimates completion and lag risk | Progress rate, remaining work, backlog | **Degrades:** a missing forecast is itself an alert |
| 09 | **Operations console** | Shows run status, warnings, intervention controls | Human-facing incident and rollout state | **Degrades:** runbook and pager still work without it |

### The seven-step happy path

1. **Snapshot** the input and build the manifest, recording the dataset version, deadline and run policy.
2. **Split into partitions balanced by processing cost.** Tenant, payload-size band or historical latency beats record count alone: two partitions with the same row count can take very different times.
3. **Lease** work to workers through the durable queue, so the planner never waits on any worker.
4. **Batch** records and ask the rate-limit coordinator for capacity before calling the model.
5. **Write** rows to the idempotent sink, and **only after the write succeeds**, checkpoint the completed range.
6. **Retry** transient errors per policy; **quarantine** permanent ones with triage context.
7. **Reconcile** the manifest and publish the completed dataset.

- The source's figure labels step 5 by its checkpoint alone; **the sink write comes first**, as the data-plane figure shows.
- A checkpoint that ran ahead of the write would record **progress that doesn't exist**.

### Three trust boundaries

1. **After the planner freezes the snapshot**, the run can't drift if upstream data changes.
2. **The model call is external**, so the worker assumes timeouts, throttling, malformed responses and partial failures.
3. **Publication must be idempotent**, so replays can't create duplicate classifications.

### MVP vs later

- **MVP:** planner, manifest, queue, worker fleet, checkpointing, idempotent sink, a basic ETA panel.
- **Later:** smarter rebalancing, historical throughput prediction, tenant-aware scheduling.
- **Common mistake:** presenting those later items as the architecture itself.
- **Draw the flow, but speak in obligations:** every component protects the deadline, cost, replayability or operator confidence.

---

## 6. Make Duplicate Work Harmless

- A crashed worker **will** redo some work. You can't prevent that. The choice is whether a repeat is **dangerous or harmless**.
- A unique key prevents duplicate rows, but a **replayed model call can produce a different value**.
  - **Preserve the first validated commit** with insert-if-absent or a conditional write.
  - **Compare the result hash** on a repeat and **record a conflict** rather than silently replacing an accepted label.
  - Here "**upsert**" means that **immutable logical-result contract**, not unconditional last-write-wins.

### Be precise about the claim

- Workers **may run more than once**.
- Leases + idempotent sink + checkpoint-after-write give an **exactly-once effect**: one logical result per key.
- **Avoid claiming physical exactly-once execution**: the model may still be called twice for the same record.

### The ordering rule

**commit the output → advance the checkpoint → acknowledge the queue lease**

> This table is an **authored trace** of the source's ordering rule.

| Crash point | What survives | What happens on replay | Cost |
|---|---|---|---|
| **Before the model call** | Lease only | Lease expires; another worker reads the range from the last checkpoint | None beyond the delay |
| **After the model call, before the sink write** | Nothing new | The record is reprocessed from the checkpoint | One repeated model call |
| **After the sink write, before the checkpoint** | The result row | Reprocessed; the upsert by the same key changes nothing | One repeated model call |
| **After the checkpoint, before the lease acknowledgement** | Result and checkpoint | The lease expires; the replay starts after the checkpoint | Little or none |

- Every crash point **replays safely**, but may still **pay for another model call**. Track **replay cost** as its own number.

### The key

- **Business identity plus model version:** (`job_id`, `record_id`, `model_version`). **Never the worker or the attempt.**
- **"Why not just `record_id`?"** Without the model version, a rerun under a new model **silently overwrites yesterday's answer**, and replay loses its meaning.

### Idempotency at every write boundary

- [ ] A duplicate **create** doesn't create a second job.
- [ ] A duplicate **lease renewal** doesn't invalidate the original lease.
- [ ] A duplicate **result write** overwrites the same logical record.
- [ ] A duplicate **pause or replay** request is harmless.

### Versioning

- When the **model, schema or validation policy** changes, old and new results must stay **distinguishable**.
- The job contract deep dive gives the three durable records and the API; the worker-loop deep dive gives the required ordering and two tests.
- **Caveat:** this case supplies a **flowchart and test descriptions**, not executable worker code or evidence that those tests ran.

---

## 7. Decide the Failure Policy Before the Run

- A failure policy goes beyond "we retry". It answers **what to retry, for how long, against which snapshot, with what evidence, and who is paged**.
- **Every external dependency and every irreversible action** needs one.

### The basic split

| Error class | Examples | Policy |
|---|---|---|
| **Transient** | Throttling, network failure, temporary sink outage | Retry with **exponential backoff**, **jitter** and a **cap on attempts** |
| **Permanent source error** | An invalid file under the frozen input contract | **Quarantine** with reason and lineage |
| **Malformed model output** | Can be **stochastic**, not permanent | **One bounded validation retry**, then quarantine or review. Never loop until a lucky answer appears |

> **Jitter** = a random delay so retries don't arrive in lockstep.

- **The one-liner:** a **429 is a retry**; **bad JSON goes to quarantine** rather than looping forever.

### The four failure policies

| Failure policy | Example triggers |
|---|---|
| **Fail closed** | Broken snapshot hash, unauthorised worker, corrupted checkpoint, unknown model version |
| **Degrade** | Transient downstream throttling, temporary feature store slowness, short-lived queue depth spikes |
| **Queue** | Quota reduction, noncritical partition backlog, scheduled maintenance window |
| **Human intervention** | 45% complete at 4 a.m. with no plausible path to deadline, repeated sink throttling, repeated crash loop, or any case where delayed output is worse than no output |

- **Memorise one trigger per row.** An interviewer who invents a novel failure wants you to **classify it into this table on the spot**.

### Five failure drills

- Each drill runs **detect → contain → recover → prevent**. Read across a row for the full response.

| Drill | Detect | Contain | Recover | Prevent |
|---|---|---|---|---|
| **1. The 4 a.m. incident** | Progress metrics, partition completion, deadline projection, **not the pager at 5:59** | Freeze risky retries, preserve the checkpoint, snapshot evidence: lease holder, active partitions, error budget, queue depth, sink health, quota state | Raise concurrency within safe limits if reachable; otherwise degraded mode | Tighter scheduling assumptions, earlier canaries, a forecast visible long before the final hour |
| **2. Provider quota reduction** | Spike in rate-limit responses, drop in successful calls per minute | Immediate backoff and a circuit breaker | Rebalance across remaining capacity, smaller batches, defer low-priority partitions | Quota-aware scheduling, preflight capacity checks, a runbook naming which tenant classes pause first |
| **3. Hot partition, stragglers** | Partition duration histograms, worker idle time | Split the hot partition or reassign workers if the snapshot model allows | Redistribute load; cap retries per shard | Partition keys with better cardinality; detect "elephant" tenants before the run |
| **4. Worker crash after the model call** | Lease expiry | Nothing is marked complete until every row is durable | Resume from the immutable snapshot; overwrite identical results or skip finalised rows | Deterministic record keys; complete only after all rows are written |
| **5. Result sink throttles** | Sink latency, queue age | Bounded retries with jitter, then circuit-break the sink and slow intake upstream | Past the retry budget, move partitions to a dead-letter path or durable retry queue and page a human | Escalation policy in the runbook before launch |

- **The same shape across all five:** never push harder against a failing dependency.
  - **Slow the arrival rate** at the coordinator.
  - **Preserve evidence** before repair.
  - **Escalate** when the deadline is no longer recoverable.

> **Circuit breaker** = a switch that stops calling a dependency after repeated failures. The pending work stays durable in the queue.

### Reconciliation is the last line

- Compares the **manifest count**, the **successful unique results** and the **quarantined records**.
- **Publish only when the manifest ID sets and stored policy agree:**
  - Every input ID has **exactly one** selected validated result **or** an explicitly permitted terminal failure.
  - **No unknown IDs** and **no overlapping states**.
- **Counts alone can hide** one missing and one duplicated ID.
- Write an **immutable publication manifest** with model-cohort and completeness metadata, then **atomically promote its version pointer**, so consumers never see a half-published run.

> **Soundbite (the ownership statement):** "This design contains blast radius by tenant, region, workflow, and dependency; it retries only within a bounded policy; it preserves evidence before repair; and it escalates when the deadline is no longer recoverable."

---

## 8. Answer the 4 a.m. Question Before It Is Asked

- **The signature follow-up:** the job is **45% complete at 4 a.m.**
- The forecaster should **already have flagged it**. If this is the first anyone hears of it, **the monitoring failed before the job did**.

### Compute what is still required

> **Illustrative assumption:** the window opened at midnight.

| Quantity | Arithmetic | Result |
|---|---|---|
| **Observed rate** | 45,000,000 done ÷ 14,400 s (four hours) | ≈ **3,125 records/s** |
| **Remaining work** | 55 million records in 7,200 s | Needs ≈ **7,640 records/s** |
| **Gap** | 7,640 vs 3,125 observed, and vs the 5,320 plan | Roughly **2.4×** the observed rate, well above plan |

- **That gap tells you whether adding workers can possibly be enough.**

### The console answers three questions, not just turns red

1. Can we still finish by **6:00 a.m.**?
2. Which **lever** do we pull first?
3. What is the **blast radius** if we keep going?

### Find the bottleneck first

- It's one of four: **compute saturation**, a **hot partition**, **provider throttling** (quota pressure), or **downstream backpressure** from the sink.

### Then the smallest intervention that restores schedule confidence

| Lever | Condition / caveat |
|---|---|
| **Raise concurrency** | Only if the provider quota **and** the sink both have headroom. More workers against a throttled provider just produce **more 429s** |
| **Split slow partitions** | The split must keep **deterministic IDs** so the work stays replayable |
| **Switch remaining work to an approved fallback model** | A fallback **changes what the output means**, so it's approved and versioned in advance. Put it in a **distinct execution cohort** and select **one accepted result per input ID** in the publication manifest. The key includes `model_version`, so two versions can coexist; their presence alone doesn't say which one downstream should use |
| **Publish only the subset that meets the bar** | Only if partial publication is allowed |

### Temporary vs persistent

- **Temporary throttling:** the coordinator reduces concurrency and keeps the run stable.
- **Persistent, or success impossible:** stop taking new leases → checkpoint everything → page the customer with a recovery plan and the **exact incomplete count**.
- **Never silently publish a partial dataset.**

### Both branches preserve state

- **ETA forecaster detects miss risk.**
  - **Still reachable** → coordinator reduces concurrency → workers continue on safe partitions.
  - **Not reachable** → planner stops leasing → checkpoint store preserves completed, in-flight and quarantined partitions → console pages the customer → sink rejects duplicates on replay.
- Even the "give up" branch is an **orderly stop**: no partition is lost, and on resume the idempotent sink absorbs the replays.

### Contingency modes: business decisions agreed before launch

- The **product owner and operations lead** agree them **before the first run**, not after the first miss. Each has a **named owner**.
  - Continue at full accuracy until the cutoff.
  - Switch to a cheaper or smaller model.
  - Reduce low-value record classes.
  - Narrow scope to the highest-priority segments.
  - Pause nonessential enrichment.

### When partial results are publishable

- **Only under a partial-acceptance policy the customer defined.**
- **Partial regime:** completed partitions publish when each unit is independently valid and clearly labelled.
- **All-or-nothing regime:** downstream can't handle **mixed vintages**.
- State which regime applies. If partial, define the **exact publish gate** and the **completeness metadata** that travels with the file.

> **Mixed vintages** = records labelled by different runs or models side by side.

### Two more probes in this part of the round

- **Rebalance a hot partition:**
  - **Detect** early through lag, runtime histograms and queue age.
  - **Split** with a deterministic key so the work stays replayable.
  - If in flight, move **only the unprocessed remainder** and record the new ownership in the manifest.
- **Avoid paying twice after a timeout:**
  - Treat the timeout as **ambiguous**: the call may or may not have completed.
  - Idempotency keys, durable checkpoints and write-side deduplication protect the **logical result**, but can't guarantee a repeated inference call is free.
  - **Reconcile the provider request ID or batch status** before resubmission, when that API supports it.

---

## 9. Defend Four Trade-Offs With a Verdict First

- State each **verdict in one sentence** before you justify it.
- Slogans such as "always batch bigger" **cost you more than a missing detail**: they show you haven't thought about when the slogan fails.

| Trade-off | Verdict |
|---|---|
| **Larger batches vs tail latency** | Batch as large as needed for throughput, but small enough that a failed or slow partition can be retried without jeopardising the window. **Batch size is a risk-control knob** |
| **Provider API vs self-hosting** | Provider when time-to-value and operational simplicity dominate; self-hosting when latency control, cost predictability or data residency justify the burden |
| **Dynamic repartitioning vs manifest simplicity** | Start with a **static manifest** (easier to replay and audit) and explain how skew is detected and the offending slice split manually |
| **Full quality vs fallback model at deadline risk** | Switch remaining work to a cheaper, faster fallback only if the output is still useful and clearly marked, under a **publishability policy the business owns** |

- **The same verdicts govern scale, latency and cost:**
  - Shard the immutable manifest and autoscale workers to the **measured** records per second.
  - Batch calls while respecting output size and tail latency.
  - Use **global rate control**, so a local increase in workers can't overload the provider.

### The riskiest assumption

- The backlog is **evenly distributed** and model runtime is **stable**.
- When challenged, **agree rather than defend**.

> **Spoken answer (source's):** "If skew is worse than expected, I would treat partition imbalance as the first-class risk, because a few hot shards can dominate the batch window. I would size the system so that we can split or retry those shards without restarting the entire job."

---

## 10. Measure Deadline, Duplicates and Stragglers

- **"The job finished" proves little.** A batch can finish and still have published duplicates, spent twice its budget, or been rescued by one operator at **5:50**.
- The scorecard separates **throughput, correctness and cost**, and gives each metric an **owner**.

| Metric | What it proves | Calculation and source | Strong threshold | Owner |
|---|---|---|---|---|
| **Completion forecast vs deadline** | The run will land before 6 a.m. | Completed work / remaining work plus observed throughput | Never crosses the deadline without a contingency activated | Operations |
| **Duplicate logical result count** | Replay is safe and the sink truly idempotent | Comparing **logical keys**, not storage rows | Zero duplicate committed logical results; duplicate attempts tracked separately | Data engineering |
| **Records per second** | Sustained throughput meets the required rate | Worker telemetry and sink acknowledgments | At or above the forecast needed to finish | Platform |
| **Tokens per second** | Explains cost and quota pressure better than records | Request logs, model client instrumentation | Doesn't rise faster than the representative distribution | ML platform |
| **Straggler age** | No single partition monopolises the fleet | Partition timestamps and duration histograms | Oldest active partition within the recovery budget | Batch platform |
| **Retry rate** | Failures are transient, not systemic | Retry counters and failure taxonomy | Within the normal band by failure class | On-call |
| **Cost per million records** | Unit economics hold under retries and stragglers | Cloud billing plus model usage logs | Inside the approved budget envelope | Finance / platform |

- **Also track:** predicted vs actual ETA, partition skew, duplicate-key conflicts, quarantine rate and reasons, typed-output validity, provider quota errors and throttles, lease retries, the oldest queued partition, unique committed records, sink p95 latency and replay spend.

### Build the dashboard top-down

| Layer | Shows | Who reads it |
|---|---|---|
| **Headline** | Will the batch complete by 6:00 a.m.? Forecast, remaining partitions, contingency mode | Business user: is it on track? |
| **Levers** | Records/s, tokens/s, retry rate, straggler age, queue depth, sink lag | Operator: which subsystem is slowing it? |
| **Correctness** | Duplicates, rejected inputs, checkpoint freshness, replayed partitions | Engineer: trace a retry spike to a quota cut or a bad input cohort |

### Four layers of evaluation, kept distinct

1. **Technical health**
2. **Model quality** from sampled evaluation
3. **Adoption** by downstream teams
4. **Business outcome**

- **A green pipeline says nothing about whether the labels are right.**

### Recovery needs its own evidence

- Test on **representative token sizes**.
- **Deliberately crash a worker** after the sink write but before the acknowledgement.
- **Inject** provider quota exhaustion and a sink outage; show restart and reconciliation under each.
- **A clean demo run doesn't prove recovery.**

---

## 11. Roll Out Through a Load-Test Ladder

- The customer's real question is **"when can this be trusted in production?"**, harder than "does it work?".
- Treat launch as a sequence of **controlled reductions in uncertainty**, each with a **gate and an owner**.

| Stage | Gate | Owner |
|---|---|---|
| **Week 0-1** | Agree who consumes the output, whether partial results have value, and the cost ceiling | FDE with the business sponsor |
| **Week 1-2** | Benchmark the **representative token distribution**: short records, long records, edge cases, known skew, not a toy sample | Platform / ML infrastructure; data owner confirms representativeness |
| **Week 2-3** | **1% load test:** parsing, auth, model invocation, sink writes and checkpointing hold under real concurrency | Engineering, operations and business jointly |
| **Week 3-4** | **10% load test:** retry behaviour, throttling and downstream capacity still fit the deadline envelope. A failed 1% gate **blocks** it, not "a little delayed" | Same joint gate |
| **Week 5** | **Practise failure on purpose:** crash a worker, cut quota, kill a downstream dependency, drain and restore a queue | Batch platform (crash), dependency owner (quota), on-call (incident log) |
| **Week 6-8** | Confirm bounded replay, durable checkpoints and graceful degradation rather than retry-storm oscillation | Batch platform |
| **After pilot** | Define contingency modes with named owners **before the job is ever late** | Product owner and operations lead |

- **The benchmark comes first:** a wrong input distribution makes every later estimate wrong (throughput, queue pressure, quota burn, downstream lag).
- Before launch, also **assign the contingency owner** and **write down the missed-deadline decision**.

### Risk register

| Risk | Owner | Mitigation | Trigger |
|---|---|---|---|
| **Quota shrinks unexpectedly** | Dependency owner | Lower-rate contingency mode | Sustained throttling or forecast slippage |
| **Duplicate logical results rise** | Data engineering | Stricter idempotency checks and replay review | Duplicate count above tolerated threshold |
| **Sink latency spikes** | Platform ops or downstream team | Buffering and backpressure | Queue age exceeding the recovery window |
| **Worker crash loop** | On-call owner | Rollback or reduced concurrency | Repeated restarts in the canary slice |

### The go/no-go gate

- [ ] Stable throughput
- [ ] Rehearsed crash recovery
- [ ] An available contingency owner

- **Without all three, don't expand.** It sounds conservative until the batch misses one deadline because nobody wanted to say no.

### Complete the launch plan

- Canarying, rollback, migration, training, support and documentation.
- **Canary:** a slice of the nightly work runs on the new path; the old path stays as the fallback.
- **Rollback:** stop new work, preserve checkpoints, resume on the stable path.

### Reusable value vs delivery work

| Category | What goes there |
|---|---|
| **Configuration** | Thresholds, deadlines, model choice, contingency policy |
| **Adapters** | Warehouse, queue and identity integrations |
| **Common service** | Retry, checkpoint and rate-limit wrappers |
| **Core product** | Partition orchestration, replay semantics, the push/degrade/stop policy engine |

---

## Quick Recall: Lines to Say in the Interview

- "Throughput is not the hard part. The decision at 4 a.m. is."
- "Can the batch be partial? That one answer sets retry, checkpointing and the spend on the last ten percent."
- "4,630 records a second is the floor. 5,320 with headroom. Size from the tail, not the mean."
- "Tokens, not records, set the load: 270 a record, 27 billion a run."
- "Backpressure lives in the rate-limit coordinator. Quota tightening slows leases, it does not trigger a retry storm."
- "The checkpoint advances only after the sink write succeeds."
- "Upsert on job, record and model version. Duplicate work becomes harmless instead of dangerous."
- "Fail closed on the snapshot hash, the model version and the checkpoint. Degrade on everything else."
- "The contingency mode has a named owner before launch, not after the first miss."
