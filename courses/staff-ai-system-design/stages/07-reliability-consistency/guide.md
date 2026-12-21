# Stage 7: Reliability and Consistency

Alice receives a saved supplier answer, refreshes the page, and sees no result. The next read reached a lagging replica: a database copy that receives committed changes after a delay from the primary, the database that accepts writes. The client retries. Meanwhile a provider timeout and a policy-authority outage tempt the application to regenerate blindly or use an old cached permission. Reliability must recover useful service while saved success still means saved and access still follows current authority.

This continues the same hypothetical platform. The executable uses two SQLite files with explicit event delivery to model a primary and a projection (a read copy built from delivered events), logical failures, and a local circuit breaker, a switch that stops calls to a failing dependency. It is not database replication, consensus, leader election, real failover or a production telemetry deployment. Workloads and timings are illustrative, and neither the fixture's availability nor a labelled objective proves production reliability. Estimated study time: eight to ten hours.

## 1. Understand the Problem

**In this part:**

- Recall which earlier guarantees this stage must keep.
- Trace how a saved answer seems to vanish on a lagging copy.
- Explain why a stale permission is a worse fallback than an error.
- Name the five terms behind the incident.

### Inherit Security and Execution Before Adding Recovery

**What you need from earlier stages.** These guarantees carry forward. The coverage table says what changes for the seven revisited ideas.

- [Stage 1](../01-mvp/guide.html): scoped idempotency keys and transactions that exclude the model call.
- [Stage 2](../02-distributed-execution/guide.html): worker epochs and "unknown" remote outcomes.
- [Stage 3](../03-enterprise-knowledge/guide.html): source versions and tombstones on derived entries.
- [Stage 4](../04-application-scaling/guide.html): immutable bodies reused after a current permission check.
- [Stage 5](../05-overload-fairness/guide.html): admission, bounded queues and provider budgets.
- [Stage 6](../06-enterprise-security/guide.html) and [ADR-006](../../architecture/decisions/ADR-006-trusted-enterprise-boundaries.md): verified scope, current policy and audit before disclosure.

```mermaid
flowchart TD
 C[Client: saved answer and stable key] --> A[App and verified current policy]
 A --> D[Shared authoritative state]
 D --> Q[Durable workers and bounded dispatch]
 Q --> M[External model with uncertain failures]
```

Before diagram. Shared authority is a logical contract. No earlier stage deployed or measured its availability, replication or recovery.

### Walk Through the Incident

1. The primary commits and acknowledges Alice's answer.
2. A history copy without that commit, read with no freshness rule, returns "not found" for a durable answer.
3. Regenerating under a new operation key can charge again.
4. A lost response leaves the client unsure whether the commit happened.

**Policy is worse.** A stale replica may still list Alice in Tenant A after policy authority fails. Serving protected context from it is an access regression. Recovery rules follow the data class, not whether another server responds.

| Concrete observation | Term | Consequence |
| --- | --- | --- |
| Two copies temporarily disagree after a commit | Replication lag | A readable replica need not contain the acknowledged write |
| Alice's next read must include her saved result | Read-your-write contract | Carry a trusted minimum version or route to authority |
| The result and its notification must agree | Transactional outbox | Commit intent with local state. Delivery can still repeat |
| Stop calling an unhealthy dependency repeatedly | Circuit breaker | Limits attempts. It does not repair the dependency or prove remote cancellation |
| Follow one request across services and waits | Distributed trace | Correlated timings explain a path, not every unsampled failure |

### Learning Contract and Coverage

| Module | Treatment | Depth and evidence |
| --- | --- | --- |
| 3.1 Distributed system fundamentals | Taught at mapped depth | D3: lag, partition, leader authority, quorum and availability trade-offs and fault exercise |
| 3.2 Distributed state and transactions | Taught at mapped depth | D3: local atomicity, conditional writes, outbox, duplicate and order handling and external gap |
| 12.2 Resilience and fault tolerance | Taught at mapped depth | D3: deadlines, bounded retries, circuit breakers and probes, bulkheads, failover and recovery boundaries |
| 12.3 Latency and performance | Taught at mapped depth | D3: critical-path budgets, pool, queue and dependency waits and diagnosis |
| 15.2 SRE and production operations | Taught at mapped depth | D3: service indicators, error budget, incident roles, runbook, restore and failover evidence |
| 15.3 Performance and incident diagnosis | Taught at mapped depth | D3: symptom-to-boundary reasoning, traces, hypothesis and recovery checks |
| 2.2 APIs and streaming protocols | Revisited from Stage 1 | D3: lost response and minimum-version read. Same operation identity |
| 5.3 Backpressure and overload management | Revisited from Stage 5 | D3: retry and probe limits preserve finite downstream capacity |
| 6.1 Database architecture | Revisited from Stage 1 | D2: transaction and constraint boundaries under injected failure |
| 6.2 Caching systems | Revisited from Stage 4 | D2: immutable body reuse does not become stale authority |
| 8.1 Document ingestion and indexing | Revisited from Stage 3 | D3: derived publication may lag but versions and tombstones remain authoritative |
| 8.3 Enterprise retrieval governance | Revisited from Stage 6 | D3: failover cannot silently widen policy freshness |
| 13.1 Identity and access control | Revisited from Stage 6 | D3: authority outage denies protected access, even when history can be read |
| 15.1 Observability systems | Context only | Stage 8, D3: use diagnostic signals now. Version-aware telemetry architecture follows |
| 3.3 Distributed architecture patterns | Deferred | Stage 12, D2: no catalogue of unrelated architectures |
| 16.2 Cloud networking and deployment | Context only | Stage 11, D2: regional recovery needs a later deployment contract |

Terms in this table are explained in Part 2.

## 2. Learn and Design

**In this part:**

- Choose a consistency rule for each kind of data.
- Explain replication, partitions and quorums, and what each does not promise.
- Keep one operation intact across a lost response with an outbox.
- Bound deadlines, retries, probes and fallbacks.

### Choose Consistency by Consequence

| Data class | Required observation | Failure policy |
| --- | --- | --- |
| Membership, permission, current tombstone and version authority | Current authoritative decision within the declared freshness contract | No stale allow fallback during authority outage |
| Provider budgets and worker ownership | Atomic shared reservation and conditional ownership | Do not create a second authority or release unknown effects blindly |
| Just-completed saved history | At least the acknowledged result version | Use primary or a replica proven past the minimum. Retain authorisation and audit checks |
| Search and projections | May be derived asynchronously | Recheck current versions and policy before context. Disclose freshness appropriately |
| Immutable passage bodies | Exact named version | Reuse bytes only after the current trusted gate |
| Audit decision | Durable acknowledgement required by Stage 6 | Block disclosure or use a separately designed durable buffer contract |

**Replication.** A primary is the authorised writer, not just a machine named "primary". Replication copies its committed changes to another node.

- **Asynchronous:** the primary confirms first, so losing it can strand acknowledged but unreplicated changes.
- **Synchronous:** the primary waits for a specified durable remote acknowledgement, costing latency and availability.

The [PostgreSQL standby documentation](https://www.postgresql.org/docs/current/warm-standby.html) describes real choices, none of which this fixture implements.

**Partitions.** In a network partition, two sides are alive but cannot coordinate. If both accept conflicting writes with no reconciliation or ownership protocol, keys, quotas and permissions diverge. For protected current authority, reject when coordination fails rather than claim unrestricted availability and the same consistency. CAP is often summarised as "pick any two, all the time", but that is not an operational contract. The conflict arises under partition, for specified meanings of consistency and availability.

**Quorums.** With three voting nodes a majority is two, and any two majorities share a node, which leader election (choosing the single node allowed to accept writes) and commit protocols rely on. A quorum count alone does not give linearizability (each read sees the latest completed write, as if one copy existed). Epochs, ordering, durable acknowledgement and the read protocol matter too. Do not build home-made consensus. Know which managed protocol you rely on and which failures it tolerates.

**Go deeper:** [Jepsen's consistency models map](https://jepsen.io/consistency/models) places linearizability, snapshot isolation and read-your-writes on one chart and shows which models can stay available when the network fails.

### Preserve One Operation Across a Lost Response

**Same key, same operation.** Keep tenant, user and key uniqueness and immutable intent. If the result committed but the response was lost, the same key returns the saved answer with no new result or notification intent. If no durable result exists after an external call, that does not prove the call never ran. Keep the unknown-outcome rule. Do not regenerate to look available.

**The outbox.** An outbox row records "this event must be sent" in the same local transaction as the change. The fixture commits a computed result with its outbox row: failure before commit rolls both back, failure after commit loses only the response. No model runs, so this is not exactly-once model execution. [AWS's transactional outbox guidance](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html) describes the dual-write problem and duplicate consumers.

**Duplicates and gaps.** Delivery can repeat an event after a lost acknowledgement, so the consumer commits event identity with its projection update. A watermark here means every event up to that sequence is applied, not the largest seen. Event 2 before event 1 must not declare catch-up to 2. Reconcile the gap and never advance the watermark by hand. Pruning and checkpoint seeding need a further protocol, not built here.

**Limits of local transactions.** They protect local invariants, never a hosted provider.

- Conditional updates and uniqueness prevent lost ownership and duplicate operation identities.
- Snapshot isolation (each transaction reads one consistent snapshot) misses some multi-row rules, because two concurrent decisions can each see a permissive snapshot. Use documented constraints, locks and isolation, and test the real invariant.
- Two-phase commit across services (prepare, then commit) adds coordination and blocking.
- A saga chains local steps with business-defined compensations. "Undo the email" or "refund a model computation" is not a generic rollback.

**Go deeper:** [Transactions, Locking and Isolation](https://forwarddeployedprep.com/learn/engineering-foundations/sql-and-data-modelling/transactions-locking-and-isolation) works through the read-check-write race and isolation levels. [Duplicates in Both Directions](https://forwarddeployedprep.com/learn/engineering-foundations/distributed-systems-essentials/duplicates-in-both-directions) deduplicates by event ID and shows the "outcome unknown, reconcile" path. [Recoverable Data Syncs](https://forwarddeployedprep.com/learn/engineering-foundations/distributed-systems-essentials/recoverable-data-syncs) explains why a checkpoint advances only after commit.

### Alternatives and Recovery Trade-Offs

| Choice | Benefit | Cost or limit | Decision |
| --- | --- | --- | --- |
| Always read protected results from primary | Simple freshness boundary | Primary load and outage dependence | Valid baseline. Preserve for unknown minimum-version cases |
| Replica reads with minimum-version fallback | Offload eligible reads while preserving read-your-write | Version tracking and primary fallback load | Demonstrate for saved-history data leg |
| Serve stale authorisation during outage | Apparently higher response rate | Can disclose revoked or foreign resources | Reject |
| Local result plus outbox and duplicate-safe consumer | Atomic local intent, recoverable async propagation | Delivery lag, replay and retention operations | Choose representative slice |
| Blind retry or failover of an uncertain provider call | May produce an answer eventually | Duplicate work, billing or effects | Reject without a documented safe provider contract |

The minimum history version comes from the trusted acknowledged write, never a client claim. Without a usable minimum, a just-completed lookup uses authority. A stale read leg never skips Stage 6 identity, resource and audit checks. The simulator models only the data-read decision.

```mermaid
flowchart TD
 C[Client: stable key and minimum version] --> A[Verified app and current policy]
 A --> P[Primary: result plus outbox transaction]
 P --> D[Duplicate-safe delivery and projection]
 D --> R[Replica: contiguous applied watermark]
 R --> F[Read gate: sufficient version or primary]
 F --> C
```

After diagram. Add projection, version and recovery policies while retaining every security, quota and external-ambiguity boundary. The two local files represent controlled state copies, not actual failover or independently writable leaders.

### Checkpoint 1: A Large Sequence Can Hide a Gap

A projection has received event 2 but not event 1. May it claim watermark 2 and serve every minimum-version-2 history request?

<details><summary>Reveal after answering</summary><p>No. The watermark must represent a contiguous applied prefix under this protocol. Record the out-of-order event, keep the watermark at zero, and advance it only when the missing predecessor is applied. A maximum observed sequence is not evidence all earlier state is present.</p></details>

### Bound Failure Recovery and Latency

**One deadline.** Carry one remaining deadline across queue wait, policy, retrieval, provider work, and commit and audit. Per-hop timeouts that restart the full budget can overrun the user's limit. Reserve time for final persistence and audit, and with no useful allowance left, reject or expire before a new provider call.

**Retries.** Retry only transient failures known to be safe. Stay inside the shared budget, keep the same operation identity, and back off with jitter (growing, randomised waits).

**Circuit breakers.** A breaker has three states:

- closed: calls pass through
- open: after repeated failures, calls stop for a cooldown
- half-open: after the cooldown, a bounded number of probe calls test the dependency.

The local breaker allows one lock-guarded half-open probe per breaker object. It does not handle late results, and it is not shared across replicas. When one replica's breaker resets, Stage 5 budgets still decide what may run.

**Bulkheads and fallbacks.** A bulkhead stops one dependency or tenant from taking every worker, thread or connection, as Stage 5 queue and slot bounds partly do. A fallback must keep the answer's meaning: smaller approved context or an explicit refusal fits, a stale permission or blind alternate-provider replay does not. Cancelling a local wait does not prove remote cancellation.

**No failover after an unknown outcome.** A call that timed out after dispatch keeps its unknown outcome. Only a new operation may use another provider, and only on an approved, evaluated route.

**Go deeper:** [Retries, Circuit Breakers, and Bulkheads](https://forwarddeployedprep.com/learn/production-ai/scaling-and-reliability/retries-circuit-breakers-and-bulkheads) builds jittered retries, a breaker that does not flap and a bulkhead. [Failover, Graceful Degradation, and Kill Switches](https://forwarddeployedprep.com/learn/production-ai/scaling-and-reliability/failover-graceful-degradation-and-kill-switches) degrades one layer at a time and tells the user. Unlike this course, both fall back to a backup provider when the primary call fails, including after a timeout on the same request.

## 3. Observe and Experiment

**In this part:**

- Step through commit, lost response, delayed projection and a freshness-aware read.
- Find the dominant delay on a modelled latency path.
- Work error-budget, burn-rate and recovery-objective numbers.
- Run the read-and-budget lab and the fault tests.

### Request Walkthrough

The [offline walkthrough](guide.html#request-walkthrough) follows commit, lost-response handling, delayed projection and a freshness-aware read. Branches expose normal catch-up, lag requiring primary, and unavailable current authority.

```mermaid
sequenceDiagram
 participant C as Client
 participant A as App with current policy
 participant P as Primary result and outbox
 participant D as Delivery consumer
 participant R as Read projection
 C->>A: Same scoped key and payload
 A->>P: Commit result and notification intent together
 P-->>A: Durable ID plus minimum sequence
 A-->>C: Saved response or transport loss
 P->>D: Outbox event may repeat
 D->>R: Apply event and contiguous watermark transactionally
 C->>A: History read with acknowledged minimum
 alt Replica covers minimum and current policy allows
 R-->>A: Saved result
 else Replica behind
 A->>P: Primary fallback within remaining budget
 end
 A-->>C: Result after inherited disclosure checks or explicit error
```

Sequence diagram. A lost response never grants a new provider attempt automatically. Primary unavailability cannot be solved by substituting a stale policy snapshot.

| Step | Responsible input | Output and possible failure |
| --- | --- | --- |
| Verify authority | App checks identity, current policy and audit prerequisites | Current decision or deny. A history replica is not policy authority |
| Commit | Primary receives stable scoped operation and computed result | Result and outbox intent commit together or both roll back |
| Acknowledge | App returns durable ID and minimum sequence | Lost response leaves uncertainty to inspect under the same key |
| Deliver | Consumer receives potentially repeated or out-of-order events | Projection and applied identity commit. Gaps cannot fake catch-up |
| Read | Read gate compares required minimum with contiguous watermark | Eligible replica or primary fallback, bounded by remaining time |
| Recover | Operator or controller inspects failures and evidence | Reconcile or restore without deleting unknown effects or widening policy |

### Worked Latency and Reliability Budgets

**A serial path.** Take modelled, unmeasured spans: identity and policy 20 ms, retrieval 80 ms, cache and body 10 ms, queue wait 500 ms, provider 600 ms, final commit and audit 10 ms, for 1,220 ms in total. Queue wait is over six times retrieval, so a new database index may miss the dominant delay.

**Parallel spans.** The critical path, the chain of steps that must run in sequence, sets end-to-end time. With independent parallel subtasks it nears the slowest branch plus join overhead, not the sum of overlapping spans. Nor do component p95 values (95th-percentile latency) sum to an end-to-end p95. Correlate per-request spans and inspect the tail. [OpenTelemetry traces](https://opentelemetry.io/docs/concepts/signals/traces/) defines spans and context propagation.

**Error budgets.** An error budget is the failure allowance a service level objective (SLO) leaves. The same illustrative 99.9% target gives different allowances for different indicators and populations:

| Indicator | Population | Allowance at 99.9% |
| --- | --- | --- |
| Successful eligible requests | one million eligible requests | 1,000 failures |
| Time available | 30 days | 43.2 minutes |

Define valid requests, dependency errors, timeouts and policy denials explicitly. Do not exclude all rejected traffic from customer impact, or overload can hide. Keep safety, security and quota-rejection indicators separate.

**Burn rate.** Burn rate is spending speed against the sustainable pace. At a 1% observed error fraction, a 0.1% allowance burns ten times too fast for that window. Short windows catch spikes. Long windows confirm persistence and avoid reacting to a tiny sample alone. [Google SRE's SLO guidance](https://sre.google/workbook/implementing-slos/) gives the framework, but real thresholds and paging need workload calibration.

**Recovery objectives.** Recovery time objective (RTO) is how long recovery may take. Recovery point objective (RPO) is how much committed data may be lost. Promoting an async replica (making it the new primary) can lose unreplicated acknowledged writes. Zero-loss claims need the real acknowledgement, storage and quorum protocol under tested failures, not a standby box. The local exercise measures neither objective.

**Go deeper:** [SLOs and Alerts that Match Impact](https://forwarddeployedprep.com/learn/fde-deploying-in-the-estate/operating-after-go-live/slos-and-alerts-that-match-impact) works error-budget arithmetic and pages on burn. [Backups, RTO, RPO and Restore Drills](https://forwarddeployedprep.com/learn/fde-deploying-in-the-estate/releases-cutover-and-recovery/backups-rto-rpo-and-restore-drills) chooses a recovery design and proves it with a drill. [Finding the Real Bottleneck](https://forwarddeployedprep.com/learn/fde-deploying-in-the-estate/reliability-performance-and-cost/finding-the-real-bottleneck) measures where the time goes before adding capacity.

### Lab: Select the Right Read and Remaining Budget

Open the [consistency and deadline experiment](guide.html#lab). Choose saved history or current authority, replica lag (0–10 logical seconds) and remaining overall time (0–5,000 ms). The model reserves 200 ms for inherited required work and assumes a reachable primary. Python and the walkthrough cover outages.

| Case | Inputs | Expected decision |
| --- | --- | --- |
| Caught up history | History, lag 0, remaining 1,000 ms | Replica covers minimum, with an 800 ms dependency allowance |
| Lagged history | History, lag 5, remaining 1,000 ms | Primary fallback, with the same 800 ms allowance |
| Authority | Authority, lag 0 or 10, remaining 1,000 ms | Primary current authority only |
| Exhausted | Either class, remaining 200 ms | No new read or generation, and zero dependency allowance |

Lag zero stands for a proven minimum version in this toy model, since wall time alone cannot measure replication freshness. Disclosure still needs Stage 6 gates, and an authority outage denies it even when old bytes exist elsewhere.

```bash
python3 courses/staff-ai-system-design/stages/07-reliability-consistency/labs/test_reliability.py
```

[reliability.py](labs/reliability.py) builds separate primary and projection files, explicit event delivery and a logical breaker. Twelve tests cover outbox rollback, lost acknowledgement and replay, payload conflict and tenant scope, lag fallback, duplicate and out-of-order projection, unavailable authority, durable recreation, breaker opening and recovery, a failed probe and concurrent probes. The saved result is a fixture and no hosted model runs, so no test shows exactly-once provider generation.

**D3 practice.**

1. Fail before commit, after commit, and between delivery and apply acknowledgement. Keep the operation key and inspect result, outbox and projection separately.
2. Introduce a missing sequence and show why advancing the watermark by hand is unsafe.
3. Write a deployment experiment for database promotion, backup restore and provider reconciliation, which remain unproven.

### Checkpoint 2: Availability Without Authority

The membership primary is unavailable, but the replica says Alice was allowed five minutes ago. May the app use that value to keep its success rate high?

<details><summary>Reveal after answering</summary><p>No. This protected path requires current authority within its declared freshness contract. A stale allow cannot replace it. Report the authority failure without restricted disclosure. Fix the availability architecture without quietly changing the security guarantee.</p></details>

## 4. Think Like a Staff Engineer

**In this part:**

- Run a bounded incident procedure from symptom to evidence.
- Diagnose a missing answer, a stuck projection, high latency and an outage.
- Defend replica reads, the outbox, failover limits and latency diagnosis in interview answers.

### Diagnose With a Bounded Incident Procedure

**First.** Classify the symptom: missing saved answer, stale source, denied identity, rising queue wait, provider timeout or audit failure. Protect customer data, freeze the suspect change, and assign coordination, diagnosis and communication roles. Share request, job, reservation and event IDs, never raw prompts.

- **Missing answer:** check the primary commit for the same key, then the acknowledged minimum, watermark and gaps. Fall back only where the data class allows. Never regenerate because a lagging replica returned empty.
- **Stuck projection:** check outbox age, delivery attempts and consumer failures. Replay idempotently before cursor repair.
- **High latency:** split ingress, pool wait, policy, retrieval, tenant queue, provider service, and commit and audit. Check offered, admitted and completed rates and concurrency and token budgets. A timeout spike with normal provider time may be queue or connection setup. Traces are samples, so add counters and histograms.
- **Dependency outage:** keep deadlines, open a bounded breaker, shed excess work and reconcile unknown calls. Before promotion, block old writers (fencing), establish the replacement and assess lost commits. Then verify scoped history, keys, worker epochs, quota reservations and current policy.

**The runbook ends with evidence.** A runbook, the written recovery procedure, closes on restored authority and version, a reconciled outbox, no unexpected duplicates, recovered errors and latency, and a documented customer-impact window. A post-incident review names causal conditions and measurable fixes, rather than merely blaming a slow model. A restart alone is not a runbook. The fixture has no paging, dashboards, drills or failover.

**Go deeper:** [Diagnosing Production Incidents](https://forwarddeployedprep.com/learn/production-ai/observability-and-diagnosis/diagnosing-production-incidents) follows the same steps every time, starting from what changed. [Incidents with a Customer Watching](https://forwarddeployedprep.com/learn/fde-deploying-in-the-estate/operating-after-go-live/incidents-with-a-customer-watching) covers severity, ownership and the first 15 minutes.

### Interview 1: Which Reads May Lag?

**Prompt:** Read replicas improve availability and latency. Should every read use them?

**Spoken answer:** "No. Current membership, permissions, worker ownership and quota reservations need their authoritative contract. A saved-history read can use a replica only when it covers the acknowledged minimum version, otherwise I use the primary within budget. Derived search can lag behind a current-version gate. An immutable body cache can reuse exact bytes after live permission checks."

**Trade-off:** Stronger current reads concentrate dependency load. **Changed constraint:** If primary reachability fails, identify which customer-visible operations must stop rather than silently use old authority.

### Interview 2: What Does the Outbox Solve?

**Prompt:** The database result commits, but notification publication fails.

**Spoken answer:** "I commit result and notification intent together locally. A delivery process can later publish the retained intent, and the consumer records event identity with its projection change. Publication may repeat. The outbox does not grant exactly-once external effects. A missing projection should trigger replay or reconciliation, not blind regeneration."

**Trade-off:** Async delivery introduces lag and retention operations. **Changed constraint:** If messages arrive out of order, explain why maximum observed sequence is not a contiguous applied watermark.

### Interview 3: Is Failover Always Safer Than Failure?

**Prompt:** A provider times out after starting. Immediately retry through another provider?

**Spoken answer:** "The first provider may still be computing or have charged. Another provider is a new external attempt, possibly with different approved data-handling and answer behaviour. I preserve the operation's unknown outcome and budget reservation until the provider or reconciliation contract permits another attempt. Failover is safe only under explicit semantics, not because a second endpoint responds."

**Trade-off:** Conservative ambiguity handling reduces availability. **Changed constraint:** A provider exposes reliable terminal status and durable idempotency. Specify what additional evidence permits retry.

### Interview 4: Where Would You Look First?

**Prompt:** End-to-end latency rises, app CPU remains low, and provider execution time is unchanged.

**Spoken answer:** "I inspect waiting time: admission and tenant queues, DB pool acquisition, identity and audit calls, and connection setup. I correlate request traces with offered, admitted and completed counts and dependency histograms. Adding app replicas can worsen pool pressure and cache misses if the bottleneck is shared. I test one hypothesis against the critical path and compare the affected population before changing capacity."

**Trade-off:** More diagnostics cost telemetry, storage and operator time. **Changed constraint:** If only 1% of traces are sampled, explain what aggregate signals prevent a false diagnosis of the tail.

## 5. Validate and Carry Forward

**In this part:** recall questions, exit gates, and what the next stage inherits.

### Recall and Exit Gates

1. **Why can a saved answer be absent on a replica?** Its commit may not be applied there yet. Use the trusted minimum or primary.
2. **What is atomic in the outbox fixture?** Result and local notification intent, not external delivery or model execution.
3. **What does a contiguous watermark exclude?** Missing earlier events despite later observations.
4. **Why retain unknown provider state?** A lost response is not proof of no external work.
5. **Which recovery claims are untested?** Real consensus, replication, database promotion, restore and production error and latency objectives.

The 60-second card: consistency per class, one authoritative writer, minimum-version reads, transactional intent, duplicate-safe contiguous projection, bounded attempts and probes, critical-path diagnosis, recover with evidence. Review at about one, seven and 21 days.

- [ ] Explain lag, local atomicity and external uncertainty without notes in two minutes.
- [ ] Draw primary, outbox, projection and protected-authority read paths.
- [ ] Defend current authority versus eligible replica reads and a recovery alternative.
- [ ] Diagnose rollback, lost response, lag, outage and latency with concrete state and signals.
- [ ] Run and modify the fault and probe tests and write a deployment recovery drill.

### Decisions and Next Dependency

[ADR-007](../../architecture/decisions/ADR-007-consistency-and-recovery.md) and the [stage snapshot](architecture-after.md) record the decision.

Stage 8 adds versioned quality evaluation and release controls. It inherits these telemetry, transaction and recovery boundaries, and must roll back a model or retrieval change without reviving stale permissions or overwriting durable operation identity.

### Primary References

- [PostgreSQL standby documentation](https://www.postgresql.org/docs/current/warm-standby.html): real replication and acknowledgement choices absent from the fixture.
- [AWS transactional outbox](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html): local dual-write intent and duplicate delivery boundaries.
- [OpenTelemetry traces](https://opentelemetry.io/docs/concepts/signals/traces/): span and context vocabulary for the proposed diagnostic path.
- [Google SRE SLO guidance](https://sre.google/workbook/implementing-slos/): objectives and error-budget reasoning, not a claim of measured attainment.

Sources checked 2 November 2026. Timings, populations and fault clocks are authored examples.
