# High-Volume Batch Pipeline — Case Brief (Interview Format)

> **The case in one line:** classify 100 million records overnight, publish by 6 a.m., and when the run is behind, let a policy agreed in advance decide what ships.

## 30-Second Cheat Sheet

- **The job:** classify **100 million records** overnight and publish the labels by **6 a.m.**, inside a **six-hour window**.
- **The reader:** the **morning operations team** plans the day's work and outreach from those labels. A late or untrusted file costs them a morning.
- **The visible problem is throughput.** The **hard problem is recovery**: crashes, throttling, malformed output and a job that is behind at **4 a.m.**
- **The decision before the run:** may a clearly labelled **partial result** be published, or is everything held?
- **The shape:** **snapshot → partition → infer → validate → checkpoint → publish or hold**. Deterministic orchestration around a model call, no chat agent.
- **The dangerous constraint:** meet the deadline or handle it by **policy**, and never produce **duplicate results** or a **silently partial dataset**.
- **The variant:** a **bank document platform** reuses the same spine and adds OCR, schema-constrained extraction, human review and reprocessing by model version.

---

## 1. Finish 100 Million Records Before 6 a.m., or Know Exactly What Ships

### The product

- A catalogue team must **classify 100 million records** overnight.
- The labels are published by **6 a.m.**, inside a **six-hour window**.
- The **morning operations team** reads them to plan the day's work and outreach.
- A late or untrusted file **costs them a morning**.

### Throughput is visible, recovery is hard

- Workers **crash**.
- The model provider **throttles**.
- Some model output is **malformed**.
- At **4 a.m.** the job may be **behind**.
- **Before the run starts**, the customer decides: may a **clearly labelled partial result** be published, or is **everything held**?

### The terms that carry the whole case

| Term | Meaning |
|---|---|
| **Batch inference** | Runs a model over a large, fixed set of records offline, rather than answering live requests one at a time |
| **Snapshot** | A frozen, versioned copy of the input, pinned with the model, prompt and output-schema versions. Nothing in it changes during the run. |
| **Partition** | A bounded slice of the snapshot |
| **Partition manifest** | Lists every partition and its status |
| **Lease** | A time-limited claim a worker holds on a partition. If the worker dies, the lease expires and the partition becomes available again. |
| **Idempotency key** | Makes repeating a write produce the same single result. Here it is the triple (`job_id`, `record_id`, `model_version`). |
| **Checkpoint** | A durable record of how far a partition has progressed. It advances **only after the result write succeeds**. |
| **Quarantine** | A holding area, with a reason and lineage, for records that retrying will never fix |
| **ETA** | Estimated time of arrival: the live forecast of when the job will finish |

### The core idea in five boxes

**freeze the snapshot → leased workers classify → validate → write each result once → on time?**
- **Yes** → publish everything.
- **No** → apply the **policy agreed in advance**.

- **Freeze** the job, process it in **replayable pieces**, and let a **pre-agreed policy** decide what gets published.
- **The diamond is the important part.** When the run is not on time, **nobody improvises**: the branch leads to a rule the customer already signed off.

### The same spine, a bank variant

- A bank extracts structured data from **millions of documents** on the same spine.
- It adds:
  - **OCR** (optical character recognition: turning scanned pages into text, often where document pipelines quietly lose accuracy).
  - **Schema-constrained extraction.**
  - **Human review.**
  - **Reprocessing by model version.**

---

## 2. Follow Tuesday's 6 a.m. Catalogue Job

- One night, end to end, as the source tells it.
- **No chat agent picks the next task anywhere.** Every step is ordinary, deterministic orchestration around a model call.

1. **Create and freeze.** Operations creates Tuesday's job. The input and the model, prompt and schema versions **freeze**, so nobody can make a silent prompt tweak mid-run.
2. **Partition and lease.** The planner partitions the snapshot and queues the work. Workers pull partitions **under leases**.
3. **Label and validate.** The model labels a record. **Typed validation** checks the output's shape and accepts or rejects it.
4. **Retry or quarantine.**
   - A provider **429** (HTTP "Too Many Requests") is **retried later**.
   - **Garbage JSON** goes to **quarantine** instead of an infinite retry loop.
5. **Write once, then checkpoint.** Each success is written **once** under its idempotency key. **Only then** does the checkpoint advance.
6. **4 a.m., behind.** The **named owner** either publishes the **90%** that is done or holds everything, **exactly as agreed before the run**.

**snapshot → partition → infer → validate → checkpoint → publish or hold**

### One record through the night

> The record ID and timings are **illustrative**; the steps and rules are the source's.

| Moment | What happens to r-1042 | What is written durably |
|---|---|---|
| **Job creation** | Belongs to snapshot `snap-tue`, frozen with model, prompt and schema versions | Job record with deadline and publish policy |
| **Partition lease** | Its partition is leased to worker 7; the queue message carries **only IDs** | Lease with a visibility timeout |
| **First model call** | Provider returns 429; nothing ran, so nothing is written | Retry scheduled with backoff |
| **Second model call** | Model returns a label; typed validation accepts it | Result upserted under (`job_id`, r-1042, `model_version`) |
| **After the write** | Checkpoint advances past r-1042, **then** the lease is acknowledged | Checkpoint offset |
| **Worker 7 crashes later** | Lease expires; another worker replays the partition from the checkpoint | Same key, so the upsert changes nothing |
| **4 a.m.** | Reconciliation counts r-1042 as a unique committed result | Counted toward the agreed publish rule |

### What is out of scope, and the human's narrow job

- **Interactive question answering is out of scope.**
- The human responsibility is **narrow and deliberate**: a named owner chooses among contingency options **agreed before launch**.
- They **do not invent a new option at 4 a.m.**

---

## 3. What You Need to Design

### The task

- Design the pipeline **starting from its dangerous constraint**:
  - The **6 a.m. deadline** must be met **or handled by policy**.
  - Retries and crashes must **never** produce **duplicate results** or a **silently partial dataset**.
- Explain the system **end to end at interview depth**.
- Then take follow-ups on:
  - Capacity arithmetic
  - Idempotency and replay
  - Retry and quarantine policy
  - The 4 a.m. runbook
  - Cost
  - Rollout

### Who it's for

- Engineers preparing for **Forward Deployed Engineer**, solutions or applied-AI interviews.
- Especially a round that asks for a **batch inference** or **document-processing pipeline**.

> **FDE** = an engineer who sits with the customer, finds the real problem and ships a working system in their environment.

### What it assumes you know

- Queues and worker pools
- Idempotent writes
- Rate limits
- Calling a model through an API

### The four prompts this case covers

- The source consolidates **four related prompts** into one read.
- The **nightly classification batch is the anchor**; every other prompt is a change on top of it.

| Prompt | What it contributes | Where it is taught |
|---|---|---|
| **High-Volume Batch Inference System**, 100M records before 6 a.m. (anchor) | Design, requirements, sizing, failure policy, evaluation, rollout and delivery | Design walkthrough, Practice (full casebook) |
| **OpenAI-style practice prompt: Enterprise Document-Processing Platform** (a bank, millions of documents) | Extraction schema, confidence, human review and format drift on the same spine | Bank document platform deep dive |
| **Nightly PDF summarisation is too expensive** (cost drill) | Change detection and sampled quality audits | Cost pivots deep dive, first card |
| **Batch embedding job became too expensive** (scenario 13) | Incremental indexing and the changed-versus-embedded comparison | Cost pivots deep dive, second card |

### How the sections divide the work

- **Design walkthrough:** read in order; it is the answer you talk through.
- **Technical deep dives:** the follow-up mechanics.
- **Practice** (in the full casebook): test yourself before reopening the walkthrough.
- **Quick review:** the night before the interview.

---

## Quick Recall: Lines to Say in the Interview

- "Throughput is the visible part. Recovery is the hard part."
- "Before the run, the customer decides: labelled partial result, or hold everything."
- "Snapshot, partition, infer, validate, checkpoint, then publish or hold."
- "The checkpoint advances only after the result write succeeds."
- "One result per job, record and model version, however many times a worker retries."
- "A 429 is retried later. Garbage JSON goes to quarantine."
- "At 4 a.m. the named owner picks an option agreed before launch. Nobody invents one."
