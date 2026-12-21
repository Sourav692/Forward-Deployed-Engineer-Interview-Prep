# Stage 2: Distributed Execution

Alice in Tenant A can already ask for a supplier-email draft and reopen its saved answer. She now supplies a document pack whose text preparation takes an illustrative 20 seconds. Keeping the browser request open that long would break the Stage 1 waiting budget. Losing the process would lose in-memory progress. This stage adds durable execution for the longer path, meaning work saved so it survives a crash, and keeps the short drafting API.

This is the same hypothetical procurement platform. Numbers are planning examples. The runnable exercise uses SQLite and logical clocks, not a deployed broker, document parser, identity provider or hosted model. Study budget: six to eight integrated hours. Learner mastery is unassessed.

## 1. Understand the Problem

**In this part:**

- Recall what Stage 1 built and what it left out.
- Explain why a background thread or an early acknowledgement loses work.
- Match five of Alice's experiences to their formal names.
- List the modules this stage teaches and their depths.

### What Stage 1 Actually Built

**What you need from earlier stages.** [Stage 1](../01-mvp/guide.md) gave the platform trusted tenant and user scope, a short synchronous drafting path, request-key duplicate suppression, and an answer commit before completed success. Its API and tests stay unchanged under [ADR-001](../../architecture/decisions/ADR-001-synchronous-mvp.md). It has no worker recovery, background execution or exactly-once provider calls.

```mermaid
flowchart TD
 C[Client: Alice] --> A[AI App Service]
 A --> D[Metadata DB: saved requests]
 A --> M[Model adapter: short draft]
```

Before diagram. Alice waits while the application generates and saves a short draft. Identity and telemetry stay inside the application and are not drawn.

### New Pressure and Failure Walkthrough

Assume six document jobs arrive per minute, each needing 20 seconds of mostly external I/O. Alice should get a durable job identifier within an illustrative 300 ms, an acceptance target rather than a completion promise, and return later for the result. Directly supplied text keeps the short API.

Three crash positions break naive designs:

1. The application starts a thread and returns at once. A restart erases the task.
2. A worker removes a message before saving its result. A crash erases the only execution record.
3. A worker saves its result, then crashes before acknowledging delivery. Another worker may receive the same job.

Design for these positions before choosing a queue product.

| Alice's experience                                  | Formal term            | Boundary                                                                                |
| ---------------------------------------------------- | ---------------------- | --------------------------------------------------------------------------------------- |
| Several documents are waiting or running at once     | Concurrency            | Overlapping work is not necessarily simultaneous CPU execution                          |
| Another worker takes over after one stops responding | Lease                  | Temporary authority expires; an expired worker may still be alive                       |
| A job returns after a lost acknowledgement           | At-least-once delivery | Repeat delivery is possible; side effects still need protection                         |
| The same submission returns the existing job         | Idempotent acceptance  | Scope the key by tenant, user and payload; do not claim every external call happens once |
| A task records how far it got                        | Checkpoint             | Only committed state survives; it cannot recover an unsaved provider answer             |

### Learning Contract and Coverage

| Module                                      | Treatment              | Depth and evidence                                                                         |
| ------------------------------------------- | ---------------------- | ------------------------------------------------------------------------------------------ |
| 4.1 Concurrency fundamentals                | Taught at mapped depth | D3: overlapping workers, atomic claims, stale-worker rejection, capacity exercise          |
| 4.2 Messaging and event streams             | Taught at mapped depth | D3: durable handoff, acknowledgements, redelivery, queue and log alternatives              |
| 4.3 Background execution systems            | Taught at mapped depth | D3: job states, leases, bounded retry, deadline, dead and unknown outcomes                 |
| 7.3 Agentic application system architecture | Taught at mapped depth | D3: bounded tool loop, durable checkpoint, allowlist and side-effect boundary              |
| 6.1 Database architecture                   | Revisited from Stage 1 | D2: apply short transactions to atomic claim and completion; no repeated database tutorial |
| 5.3 Backpressure and overload management    | Context only           | First taught Stage 5, D3; this stage estimates capacity but does not teach fair admission  |
| 3.2 Distributed state and transactions      | Deferred               | First taught Stage 7, D3; no consensus or cross-service transaction implementation         |

After this stage you can:

- explain durable acceptance versus completion
- implement a race-safe claim and reject a stale completion
- diagnose a crash and its redelivery
- bound a tool workflow

You need Stage 1's persistence and scoped access contracts.

## 2. Learn and Design

**In this part:**

- Design a job API that acknowledges only after a durable commit.
- Choose between a thread, a database queue, a broker and an event log.
- Use a lease and an ownership counter so a stale worker cannot overwrite newer work.
- Bound an agent workflow with trusted tool checks and a durable checkpoint.

### Separate Acceptance From Execution

Add a new job path rather than silently changing `/requests`. The proposed `POST /jobs` facade works in three steps:

1. Validate an allowed job kind, a bounded payload or reference, and a scoped operation key.
2. Create a `queued` row in one transaction.
3. Only after commit, return `202` with a job ID and a status location.

`202` means accepted for processing, not that generation finished (see [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110.html)). A status read takes tenant and user from trusted identity, never from owner fields in the JSON. Proposed `GET /jobs/<id>` returns state, attempt count, and the saved result once it exists. Unknown and out-of-scope IDs return the same not-found outcome.

Keep public error codes bounded: invalid input `400`, unauthenticated `401`, conflicting key `409`, unavailable durable store `503`. The executable tests only the store behind this route, not the route itself.

**One row, no gap.** Here the job record is also the queue row, so nothing can fall between saving and publishing a job. A later broker would need an **outbox**: the job transaction also records the message, and a publisher sends it afterwards, safe to repeat. A database commit never confirms broker delivery.

**Go deeper:** [Idempotent Writes and Long-running Jobs](https://forwarddeployedprep.com/learn/engineering-foundations/apis-and-backend/idempotent-writes-and-long-running-jobs) covers jobs that outlive a request, polling and idempotency keys. It lets an in-progress key expire and be retried. This stage instead holds a job that started an external call as unknown.

### Alternatives and Operational Cost

| Design                                                  | When it wins                                     | Failure or cost                                                       | Choice                                             |
| ------------------------------------------------------- | ------------------------------------------------ | --------------------------------------------------------------------- | -------------------------------------------------- |
| Thread or asynchronous coroutine inside web process     | Short overlapping network waits within a request | Restart loses unsaved work; no durable ownership                      | Not the durable job mechanism                      |
| SQLite job table, separate worker processes on one host | Small pilot with low claim and write rate        | Serial writer, polling load, shared host failure domain               | Choose for the representative slice                |
| Durable broker plus relational job state                | Independent worker fleet and delivery controls   | Two persistence boundaries; publication and acknowledgement recovery  | Credible next deployment choice, not required here |
| Append-only event log                                   | Independent consumers need replayable history    | Retention, offsets, partition ordering, and consumer state to operate | Defer; this workload needs work distribution first |

**Queue or log.** A queue hands each job to one of several consumers. A replayable log keeps an ordered history, within each partition, that independent consumers read at their own position. Neither grants end-to-end exactly-once effects. Publisher confirmation covers publication, and consumer acknowledgement covers delivery handling, separate boundaries in [RabbitMQ's acknowledgement documentation](https://www.rabbitmq.com/docs/confirms). Our local queue's acknowledgement is the committed terminal state.

**Overlap is not durability.** Async functions and threads overlap waiting I/O but own nothing durably. Processes add CPU cores, so profile CPU-heavy parsing as process work, yet all still share one database, provider quota and memory limit. Never hold a write transaction open for a 20-second task.

**Go deeper:** [Queues, Topics and Acknowledgements](https://forwarddeployedprep.com/learn/engineering-foundations/distributed-systems-essentials/queues-topics-and-acknowledgements) explains when to acknowledge and what each delivery guarantee means. Its exactly-once effect covers writes in your own database, not an external model call. [Keeping a Message Pipeline Healthy](https://forwarddeployedprep.com/learn/engineering-foundations/distributed-systems-essentials/keeping-a-message-pipeline-healthy) covers the log's partition ordering and replay.

### Claim, Lease, and Completion

**Revisit: database transactions (6.1).** [Stage 1](../01-mvp/guide.html) kept each transaction short and the model call outside it. Here the claim and the completion are each one short transaction, with the 20-second work between them.

`claim(now)` runs one short transaction:

1. Start `BEGIN IMMEDIATE`, which starts a write transaction at once.
2. Find one eligible row.
3. Increase its **epoch**, a counter that only goes up and names the current owner, and its attempt count.
4. Set a lease and commit.

That transaction stops two workers winning the same current claim here. SQLite allows one writer at a time, so it is no shared-file answer for a multi-host fleet. [SQLite isolation](https://www.sqlite.org/isolation.html) documents this local write boundary.

**Fencing by epoch.** Completion must match the job ID, epoch, active state, unexpired lease and deadline. If Worker 1 pauses, its lease expires and Worker 2 claims epoch 2, Worker 1 cannot overwrite Worker 2's result with epoch 1. This fences database writes only. Worker 1 can still make an external call unless that system also checks a key or token.

**The state machine.** A job moves `queued → leased → completed`. A safe failure returns it to `queued` after backoff, a growing wait before the next try. Attempts stop at three. Deadline expiry or exhausted safe attempts make the job `dead`. The dead-letter area is a state in the same table, not a second broker. An expired lease marked as having started an external effect becomes `unknown`, and is never retried automatically.

```mermaid
flowchart TD
 C[Client: durable job ID] --> A[AI App Service: job acceptance]
 A --> Q[Metadata DB and Queue: committed job]
 Q --> W[Workers: atomic leased claim]
 W --> X[Bounded tool/model adapter]
 X --> R[Metadata DB: result plus completion]
 R --> P[Client: scoped status read]
```

After diagram. API and worker roles are separate on one host-local SQLite store. The model stays external and stubbed.

**Go deeper:** [Transactions, Locking and Isolation](https://forwarddeployedprep.com/learn/engineering-foundations/sql-and-data-modelling/transactions-locking-and-isolation) explains the locks behind an atomic claim. [Durability and Idempotency](https://forwarddeployedprep.com/learn/production-ai/agentic-workflow-platforms/durability-and-idempotency) shows why a lease needs a fencing token like the epoch.

### Checkpoint 1: Choose the Acknowledgement Boundary

Should a worker acknowledge (remove) a delivery before saving its output?

<details><summary>Answer before revealing</summary><p>No. A crash after removal but before result commit can lose the result and the recovery signal. Commit the durable result first. If delivery acknowledgement can then be lost, redelivery must recognise the saved completion and avoid repeating work.</p></details>

### The Bounded Agent Workflow

Alice's document workflow can plan a short tool sequence: `extract` text, `validate` required supplier fields, `draft` a review note. The model may suggest the next action. Trusted code then checks:

- the tool is on the allowlist
- its parameters match the schema
- the tenant scope is correct
- time remains
- no more than three tool steps run

The next step and latest safe output are stored durably as a checkpoint, which a restart reads.

**Two designs.** An open-ended loop on the model's conversation memory gives the most autonomy, but a restart loses progress and only the model stops an unapproved tool. The bounded loop chosen here keeps progress in a durable checkpoint and enforces tools and budgets outside the model, at the cost of autonomy.

**The allowlist** permits only those three tools and rejects `send_email`: Alice still reviews and sends the email herself. A later irreversible action would need human approval, an operation identity and unknown-outcome reconciliation, kept apart from the model's text. A checkpoint before an external call proves intent, not whether the call ran.

**The tested slice** in the lab implements these checks with immutable job input and step, time and attempt budgets. It saves only the latest tool output and step index, with no full agent engine or transcript store. Rich output retention and cancellation acknowledgement need future design.

**Go deeper:** [Approvals and Spend Caps](https://forwarddeployedprep.com/learn/production-ai/agentic-workflow-platforms/approvals-and-spend-caps) runs a policy decision on every agent step and treats steps and spend as separate limits.

## 3. Observe and Experiment

**In this part:**

- Step through one job, including a worker crash and an unknown external outcome.
- Size workers from the arrival rate and job time.
- Count polling and state writes in the capacity estimate.
- Predict how the lease length and crash position change recovery, then run the tests.

### Request Walkthrough

The [offline walkthrough](guide.html#request-walkthrough) shows success, a worker crash before any external effect, and an unknown external outcome. At each step, read the owner, input, output and failure.

```mermaid
sequenceDiagram
 participant C as Client
 participant A as AI App Service
 participant D as Metadata DB and Queue
 participant W as Worker
 C->>A: Submit scoped operation key
 A->>D: Commit queued job
 A-->>C: 202 and job ID after commit
 W->>D: Atomic claim with lease and epoch
 W->>W: Execute bounded tool steps
 alt Safe worker crashes
 D->>W: Lease expiry permits a newer epoch
 else External outcome unknown
 W->>D: Preserve unknown, no automatic retry
 end
 W->>D: Guarded result completion
 C->>A: Scoped status read
 A-->>C: Durable state and saved result
```

Sequence diagram. Acceptance commits before `202`, and completion is a later event. Redelivery never gives a stale worker authority over newer state.

| Step     | Input and responsible component                 | Output and possible failure                                            |
| -------- | ----------------------------------------------- | ---------------------------------------------------------------------- |
| Accept   | API receives trusted scope, key, and payload    | Queue row commits; unavailable DB means no acceptance success          |
| Claim    | Worker asks durable Queue for eligible work     | Epoch and lease commit; racing worker gets no active duplicate claim   |
| Execute  | Worker reads immutable input and budgets        | Bounded checkpoint or tool result; unsafe external ambiguity is preserved |
| Recover  | Queue examines expiry and external-start marker | Pure work may redeliver; started external work becomes unknown         |
| Complete | Worker submits result with current epoch        | Completed commit or rejection of stale or expired authority            |
| Inspect  | API reads scoped job state                      | Saved output or explicit queued, leased, dead or unknown state         |

### Calculate the Required Concurrency

**Little's Law** says average work in progress equals arrival rate times time in the system. At six jobs/minute and 20 seconds/job, the arrival rate is `0.1 jobs/s`. In a stable regime the average in-flight work is `λW = 0.1 × 20 = 2 jobs`.

- **Two workers**, each finishing one job in 20 seconds, provide exactly six jobs/minute. That leaves no nominal headroom.
- **Three workers**, used for this discussion, provide nine jobs/minute at about 67% utilisation, before dependency quotas or runtime variability.

These are workload calculations, not fixture measurements.

**A burst.** If 12 jobs arrive together and three workers each take exactly 20 seconds, four waves finish at 20, 40, 60 and 80 seconds. This ignores claim and commit overhead and external contention. A 90-second job deadline leaves only 10 seconds of margin for the last wave. A 30-second browser timeout should not govern this job's lifetime. Return the durable identifier, and let the client poll at a bounded interval with backoff.

**Writes and polling.** Assume five state writes per job: six jobs/minute gives about 30 writes/minute, or 0.5 writes/s, before polling and retries. One hundred clients polling every second add 100 reads/s even when worker throughput is small. Count polling in capacity estimates. More generation workers never fix a status-query bottleneck.

**Go deeper:** [Capacity, Latency, and Cost at Scale](https://forwarddeployedprep.com/learn/production-ai/scaling-and-reliability/capacity-latency-and-cost-at-scale) applies Little's Law to replicas and rate limits. [Latency, Queues and Load Tests](https://forwarddeployedprep.com/learn/fde-deploying-in-the-estate/reliability-performance-and-cost/latency-queues-and-load-tests) shows how a queue behaves as utilisation rises.

### Lab: Crash Position Changes Recovery

Open the [lease experiment](guide.html#lab). Its two controls are the lease interval (5 to 30 logical seconds) and the crash position. The worker stops at time zero. No real time passes and no provider is called.

| Case              | Lease | Failure position            | Expected result                                                               |
| ----------------- | ----- | --------------------------- | ----------------------------------------------------------------------------- |
| Healthy           | 10 s  | None                        | Completed; no replacement attempt                                             |
| Recoverable crash | 10 s  | Before an external effect   | Earliest replacement at 10 s; pure work redelivers; stale completion rejected |
| Longer lease      | 30 s  | Before an external effect   | Earliest replacement at 30 s; slower failure recovery                         |
| Ambiguous call    | 10 s  | After external-start marker | Unknown; no new worker attempt authorised automatically                       |

A shorter lease recovers faster but can cause false takeovers during pauses. A real worker that outlives its lease needs a bounded heartbeat, a periodic lease renewal. This slice instead rejects expired completions and uses logical-clock experiments. The epoch protects state writes, not duplicate billing.

Run the tests from the directory containing `courses/staff-ai-system-design/`:

```bash
python3 courses/staff-ai-system-design/stages/02-distributed-execution/labs/test_jobs.py
```

The tests use real SQLite commits in a temporary database with a simulated clock. They recreate worker stores, race two claimers, expire a lease, attempt a stale completion, record an external start, exhaust safe retries, enforce a deadline and reject an unapproved tool. They start no HTTP endpoint or broker. Read [jobs.py](labs/jobs.py), change a lease or deadline, and say which test should fail before you rerun it.

### Checkpoint 2: Lease Expiry Is Not Proof of Failure

A model call started, its worker stopped answering, and its lease expired. May the replacement call the model immediately?

<details><summary>Answer before revealing</summary><p>No. A timeout or dead worker does not prove the provider stopped. The job enters unknown and requires reconciliation. Automatic redelivery is appropriate only for the defined safe portion of this exercise. An epoch fences local writes, not remote execution.</p></details>

## 4. Think Like a Staff Engineer

**In this part:**

- Choose the signals that show a job system falling behind.
- Diagnose a growing queue before adding workers.
- Handle dead and unknown jobs without hiding them.
- Defend the design in four interview questions.

### Operate the Boundaries You Introduced

**Signals to track:** accepted jobs, queue age, claim latency, lease expiries, attempts, unknown and dead counts, tool rejections and completion age. Report acceptance latency apart from turnaround. Metadata-only traces join request ID, job ID and epoch, with no source text or tokens. Exporters and alerts are proposed, not installed.

**When the oldest job gets older:**

1. Compare arrival and completion rates.
2. Check available workers and provider quotas.
3. Inspect database lock time and slow tools.

A growing queue with idle workers points to a claim or configuration failure. Busy workers at a dependency limit need demand control, not more claimers. Stage 5 teaches those admission and fairness controls.

**Dead and unknown jobs.** For a dead job, fix the poison input (one that fails on every attempt) or tool bug before replay. For unknown work, keep its operation identity and provider evidence. Never delete the row to make dashboards green. Cancellation should prevent unstarted actions and report whether a started one is still uncertain.

**Not built here:** cancellation, heartbeat renewal, an outbox and provider reconciliation. Deployment also needs durable storage, backup and restore, real identity, process supervision and bounded tool networking.

**Go deeper:** [Recovering Half-finished Work](https://forwarddeployedprep.com/learn/fde-deploying-in-the-estate/reliability-performance-and-cost/recovering-half-finished-work) covers retry rules, dead-letter queues and reconciling provider truth before any retry.

### Interview 1: Why Not Use Async in the Web Server?

**Prompt:** A teammate says `async` solves the 20-second task. Defend the new path.

**Spoken answer:** "Async lets a process overlap waiting work. It does not make a task survive that process. The customer needs a durable identifier and eventual inspection after a restart. I commit a job before acknowledging acceptance, then let a worker claim it with bounded authority. I keep the original short drafting route. The extra queue state costs operations, but it addresses lost work rather than merely reducing blocked threads."

**Trade-off:** More recoverable state versus simpler request handling. **Changed constraint:** If all tasks take 100 ms and can be safely abandoned, when would you remove this queue?

### Interview 2: Can You Promise Exactly Once?

**Prompt:** Result commit succeeds but delivery acknowledgement is lost.

**Spoken answer:** "The delivery can repeat, so I use the saved job state and scoped key to avoid repeating already completed work. A stale epoch cannot overwrite current state. None of that proves a separate provider executed once: a crash after its call but before our commit leaves uncertainty. I expose unknown state and require a reconciliation policy before retrying that boundary."

**Trade-off:** Conservative unknown states need operator work. **Changed constraint:** The provider supports a documented durable idempotency key. Explain what guarantee it adds and its retention limits.

### Interview 3: How Many Workers?

**Prompt:** Six arrivals/minute, 20 seconds each, two workers. Is capacity adequate?

**Spoken answer:** "Two workers yield six jobs/minute only under constant runtimes and no overhead. That is full nominal utilisation, with no margin for bursts or retries. Three workers give nine jobs/minute in the simplified model. I would validate the runtime distribution and provider budget before scaling. Polling and persistence can independently saturate the API and the database."

**Trade-off:** Headroom costs capacity. **Changed constraint:** If 80% of time is CPU parsing, compare thread concurrency with process workers and memory limits.

### Interview 4: Where Is the Agent Boundary?

**Prompt:** The model suggests sending the supplier email as a fourth tool call.

**Spoken answer:** "The current customer requirement keeps sending with Alice. Trusted code rejects that tool regardless of model instructions. The workflow has a three-step budget, scoped inputs, and durable progress. A new product requirement for sending would need a separate approval and external-effect contract. A checkpoint alone cannot prove whether an irreversible call happened."

**Trade-off:** Bounded workflows sacrifice open-ended autonomy. **Changed constraint:** If approval arrives after the job deadline, what must be revalidated before resuming?

## 5. Validate and Carry Forward

**In this part:**

- Answer five recall questions and say the 60-second card aloud.
- Check yourself against the five exit gates.
- See what Stage 3 inherits.

### Recall and Exit Gates

1. **What does 202 establish?** Only the defined durable acceptance, not completed generation.
2. **Why keep a transaction short?** Do not hold a write lock over slow external work. Commit authority before execution.
3. **What does an epoch protect?** Guarded local writes against a stale owner, not external actions.
4. **When is retry safe here?** In the explicitly safe pre-external, pure-work region, with bounded attempts and deadline.
5. **What stops an agent loop?** Trusted tool policy plus step, time and attempt budgets and persistent state.

The 60-second card:

1. Accept durably.
2. Claim atomically.
3. Separate overlap from durability.
4. Commit results before acknowledgement.
5. Fence stale writers.
6. Preserve external ambiguity.
7. Bound every tool loop.

Review at about one, seven, and 21 days.

- [ ] Explain acceptance, execution, and completion without notes in two minutes.
- [ ] Draw the retained short API and the new job, queue and worker path.
- [ ] Defend the DB queue and a broker alternative under changed workload.
- [ ] Diagnose crash-before-effect and crash-after-effect with state and signals.
- [ ] Run, modify, and debug the claim, retry and checkpoint tests. Learner completion remains unassessed.

### Decisions, Package, and Next Dependency

[ADR-002](../../architecture/decisions/ADR-002-durable-execution.md) adds durable background execution without replacing Stage 1's short request contract. The [stage snapshot](architecture-after.md) records the educational after-state, apart from the changing [current system](../../architecture/current-system.md). The stage package includes earlier guides and labs, and its clean extraction runs the local tests and link checks. No production readiness is inferred.

Stage 3 uses these durable jobs for document ingestion and versioned indexing. It must keep trusted scope, replay-safe writes, job status and the uncertainty boundaries.

### Primary References

- [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110.html): HTTP accepted-response semantics used in the proposed job facade.
- [RabbitMQ consumer acknowledgements and publisher confirms](https://www.rabbitmq.com/docs/confirms): separate publication and delivery boundaries, cited as a broker example rather than an installed dependency.
- [SQLite isolation](https://www.sqlite.org/isolation.html): serialised local writes underlying the claim experiment.

Sources checked 2 November 2026. Workloads, clocks, deadlines, and tool responses are authored assumptions. See validation for actual execution evidence.
