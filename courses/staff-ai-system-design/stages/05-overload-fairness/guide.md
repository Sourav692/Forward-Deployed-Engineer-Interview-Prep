# Stage 5: Handle Overload and Fair Scheduling

Tenant A's automated supplier workflow floods a model provider shared with Tenants B and C. App replicas are available, but their shared dependency is finite. Keep requests and token work bounded, give tenants explicit service shares, and stop retrying work that cannot finish within its deadline.

The same hypothetical procurement platform now has three hypothetical tenants. Workload rates, weights, quotas and deadlines remain authored assumptions. The runnable guard uses SQLite and logical time, and the scheduler uses equal one-second jobs. Neither deploys a gateway, broker, distributed quota service or GPU scheduler. Estimated study time: seven to nine hours.

## 1. Understand the Problem

**In this part:**

- Recall what Stages 2 and 4 built and what this stage must keep.
- Explain why a backlog grows when work arrives faster than it leaves.
- Explain how one shared queue starves smaller tenants.
- Name the six overload mechanisms and what each does not do.

### Inherit the Actual Scale-Out Contract

**What you need from earlier stages.** These guarantees carry forward:

- [Stage 2](../02-distributed-execution/guide.html): long work is durable. The Queue, Workers, leases and epochs decide who owns a job, and one atomic database transaction lets only one worker claim it.
- [Stage 4](../04-application-scaling/guide.html): stateless app replicas over shared authority, and a bounded immutable-body cache behind a live policy gate. Planned capacity is the smallest budget. [Its snapshot](../04-application-scaling/architecture-after.md) and [ADR-004](../../architecture/decisions/ADR-004-stateless-scale-and-cache.md) are the before-state.
- Earlier stages: short drafting and history, stable operation keys, versioned ingestion, authorised retrieval and citations, and the model adapter all stay.

What changes now for those revisited modules:

- The same atomic-claim idea now protects budgets: many callers may race for the last provider slot (one permitted simultaneous call), and one transaction wins.
- Workers gain prefetch and retry limits, without any change to job ownership or completion.
- A cache hit saves database reads but not the generation budget, so admission counts the full model call.
- The provider is now the smallest budget, so more replicas cannot raise throughput.

```mermaid
flowchart TD
 C[Tenants A B C] --> A[Ready app replicas]
 A --> G[Trusted policy and version gate]
 G --> K[Immutable content cache and shared DB]
 K --> M[Model provider: fixed capacity]
```

Before diagram. App scaling and cache reuse add no model-provider slots or token quota.

### The Failure Is Work Piling Up Faster Than It Leaves

**Backlog growth.** Suppose a shared path can finish six equal-cost jobs/second but receives ten/second. Accept everything, and backlog grows by four jobs/second in a simplified steady fluid model, one that treats jobs as a continuous flow. Waiting work takes memory and connections. Long waits cross client deadlines, and clients retry, adding demand. A bigger queue delays the failure without adding capacity.

**Starvation.** A single global first-in-first-out (FIFO) queue can let A's large burst fill the whole useful waiting window while B and C miss their deadlines. The overall completion rate can look healthy while smaller tenants get no timely service. So define both the safety limits and the sharing policy.

| Observable need | Formal mechanism | What it does not do |
| --- | --- | --- |
| Refuse work the service cannot afford now | Admission control | Rejected work is not finished later |
| Bound incoming requests or tokens over time | Rate limit or token bucket | It does not bound how many long requests remain in flight |
| Bound simultaneous provider calls | Concurrency limit | It does not by itself cap requests/minute or tokens/minute |
| Store only a finite amount of waiting work | Bounded queue | It cannot increase downstream throughput |
| Give other tenants turns even while A is busy | Fair scheduling | It allocates existing service, not new provider capacity |
| Tell callers to slow down instead of hiding backlog | Backpressure | It requires callers and ingestion workers to respect the signal |

### Coverage and Outcomes

| Module | Treatment | Depth and evidence |
| --- | --- | --- |
| 5.1 Rate limiting and admission control | Taught at mapped depth | D3: separate request, token and concurrency budgets and atomic guard tests |
| 5.2 Queuing and queueing theory | Taught at mapped depth | D2: backlog growth, stability, bounded wait, Little's law limitations |
| 5.3 Backpressure and overload management | Taught at mapped depth | D3: finite queues, rejection, deadline and retry policy, failure exercises |
| 5.4 Fair scheduling and workload prioritization | Taught at mapped depth | D2: FIFO, strict priority, RR, WRR, starvation and cost-normalised trade-offs |
| 5.5 AI workload management | Taught at mapped depth | D3: token reservation, provider slots, workload classes and explicit unknown outcomes |
| 4.1 Concurrency fundamentals | Revisited from Stage 2 | D3: apply atomic authority to simultaneous budget reservations |
| 4.2 Messaging and event streams | Revisited from Stage 2 | D3: queue, prefetch and retry limits preserve durable completion and ownership |
| 6.2 Caching systems | Revisited from Stage 4 | D2: hits save body work without bypassing admission or permission |
| 12.1 Scaling and traffic engineering | Revisited from Stage 4 | D3: provider capacity stays binding while app replicas increase |
| 7.2 AI gateway and provider management | Context only | Stage 9, D3: the guard protects a provider boundary. Routing and fallback are not retaught here |
| 9.3 Inference performance optimization | Deferred | Stage 9, D1: no kernel, batching-engine, or GPU optimisation implementation |

Terms in this table are explained in Part 2.

By the end you can tell apart the five budgets (tenant requests, global requests, tokens, concurrent calls, and queue size with deadline), enforce a race-safe provider reservation, reproduce noisy-neighbour outcomes, expire waiting work, and explain why retries and extra replicas cannot create capacity.

## 2. Learn and Design

**In this part:**

- Place admission checks before the expensive provider call.
- Explain why request, token and concurrency limits use different units.
- Combine bounded queues, deadlines, backpressure and safe retries.
- Choose and defend a policy for sharing existing service.

### Put Safety Limits Before the Expensive Boundary

**Check before generating.** Authenticate and validate the caller, request size, operation identity, estimated input and output budget, and deadline before expensive generation. Then each route admits work its own way:

- **Short interactive route:** rejects work whose remaining waiting and execution budget cannot fit.
- **Durable job route:** commits acceptance only into an explicitly bounded waiting policy, then reserves provider resources before dispatch. Durable `202` acceptance is still not saved-answer completion.

**Four last-hop budgets.** A tenant request limit stops one noisy caller. A global request limit protects shared endpoints. A token budget covers variable model work. A concurrency cap limits simultaneous provider calls. The executable guard reserves these last-hop budgets in one transaction before a simulated provider call. Only a fresh `accepted` reservation authorises a new call: `duplicate:active`, `duplicate:completed` and `conflict` do not.

**What the caller sees.** A proposed HTTP facade returns `429` for a caller or tenant rate or budget rejection, with a bounded reason and optional `Retry-After` guidance. Global unavailability can use the established `503` contract. Neither means acceptance or later completion, and `Retry-After` reserves no capacity. [RFC 6585](https://www.rfc-editor.org/rfc/rfc6585.html) defines `429`. The local guard returns policy outcomes, not HTTP responses.

### Token Buckets and Slots Use Different Units

**The token bucket.** Imagine a bowl that holds up to `b` request credits and refills at `r` credits/second. A request spends one credit and is rejected when none is left. This token bucket permits a bounded burst and a sustained average rate. Fixed windows are simpler but can allow a double burst at adjacent window edges. Sliding windows follow recent traffic more closely, at greater state and update cost.

**Model tokens need their own bucket.** Keep separate buckets for request counts and model tokens. Before generation, reserve known input plus an upper bound on output tokens, not one credit per request. Reject or reduce a prompt that can exceed that bound. A real adapter must count tokens properly and reconcile usage under the provider's actual quota rules. The fixture spends a supplied positive integer estimate conservatively, with no tokeniser or refund protocol.

**Concurrency slots.** A semaphore-like budget counts calls that may still be running. Release a slot when termination is known, not when the app stops waiting, because a local timeout does not prove the provider stopped computing or billing. In the fixture an unknown outcome keeps its reservation until reconciliation, trading automatic recovery for safety.

**One transaction.** The guard's transaction reads operation state, checks concurrency and every bucket, then spends credits and records the reservation together. A rejection never partly spends another budget. Production replicas must share one authority and configuration, or per-instance counters multiply the limit as Stage 4 scales out. The SQLite exercise shows serialised local reservations, not a distributed quota algorithm or a vendor's exact token accounting.

**Go deeper:** [What a Model Gateway Owns](https://forwarddeployedprep.com/learn/production-ai/scaling-and-reliability/what-a-model-gateway-owns) shows where per-tenant quotas live when every team shares one provider path.

### Queue Bounds, Deadlines, and Backpressure

**Bounded queues and deadlines.** Choose finite per-tenant queues, not only a global memory cap. Keep metadata and references in the hot queue, not full document bodies. Expire unstarted work whose deadline has passed, because running it spends scarce service on a caller that can no longer use the result. Carry one overall deadline through waiting and execution instead of restarting a full timeout at every hop.

**Backpressure in ingestion.** When downstream capacity is unavailable, slow new source-job admission, or pause consumption within source cursor and retention limits. Bound worker prefetch and in-flight claims so one worker cannot hoard queued jobs. [RabbitMQ consumer prefetch](https://www.rabbitmq.com/docs/consumer-prefetch) is a primary example of limiting outstanding deliveries. It is not a global provider-concurrency guard.

**Retries.** Blind retries turn backpressure into amplification. For failures known safe to retry, keep the same operation key, cap attempts, respect the remaining deadline, and back off with jitter (a random spread in the wait). Retry at one controlled layer, not at every nested hop. Never auto-retry after a timeout or other unknown outcome, such as the Stage 2 unknown external region. [AWS's retry guidance](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/) explains the load and side-effect risks. The fixture uses deterministic logical time and does not test a production jitter distribution.

**Degradation.** [Google SRE's overload chapter](https://sre.google/sre-book/handling-overload/) motivates explicit limits, rejection and degradation. Here, degrading may trim optional context or output, keeping citations and authorisation, or return a clear refusal. It never bypasses policy and version checks, reveals another tenant's cached answer, or weakens saved-success semantics.

**Go deeper:** [Latency, Queues and Load Tests](https://forwarddeployedprep.com/learn/fde-deploying-in-the-estate/reliability-performance-and-cost/latency-queues-and-load-tests) works through drain time and backpressure with numbers. It suggests `429` or `503` with `Retry-After`. This course's status rules are in "What the caller sees" above. [Retries, Circuit Breakers, and Bulkheads](https://forwarddeployedprep.com/learn/production-ai/scaling-and-reliability/retries-circuit-breakers-and-bulkheads) covers jittered backoff and breakers. Its retry-on-timeout example applies only to calls known to be safe to repeat.

### Choose How to Share Existing Service

| Policy | How it chooses | When it helps | Failure or trade-off |
| --- | --- | --- | --- |
| FIFO | Oldest accepted arrival first | Simple within one workload or class | A large earlier burst can occupy everyone's waiting window |
| Strict priority | Highest class first, FIFO within class | Explicit urgent or control work | Sustained higher-priority demand can starve lower classes |
| Round-robin (RR) | One eligible job per tenant turn | Equal request-count shares for equal-cost work | Equal job counts are not equal token or compute shares |
| Weighted round-robin (WRR) | Repeated tenant turns according to weight | Contracted relative shares | More policy and configuration. Still not cost-fair for variable jobs |

**The choice.** Use bounded tenant queues and WRR for the equal-cost teaching workload, with weights A:B:C = 2:1:1. When all three are continuously backlogged, expected dispatch shares are 50%, 25% and 25%. An idle tenant's empty queue is skipped so others use the service: the policy is work-conserving. Weights are explicit hypothetical entitlements, not a reward for A being noisy.

**Unequal job sizes.** When token cost or duration varies, request-count fairness can mislead. One 20,000-token job per turn consumes far more than one 200-token job. Before promising token-normalised shares, compare estimated-cost credits, per-class concurrency, token reservations and deficit round-robin, which carries unused credit across turns so a larger job can eventually fit. This D2 comparison implements no GPU scheduler and proves no latency guarantee for arbitrary job sizes.

**Go deeper:** [Fair Sharing Between Tenants](https://forwarddeployedprep.com/learn/production-ai/security-tenancy-prompt-injection/fair-sharing-between-tenants) separates the rate-limit ceiling from the fair-queue order and adds per-tenant spend caps. Its project uses a fixed-window limiter, while this stage uses token buckets.

```mermaid
flowchart TD
 C[Trusted tenant requests] --> A[Admission Controller: budgets and deadline]
 A --> Q[Bounded per-tenant Queues]
 Q --> S[Weighted scheduler: ready eligible jobs]
 S --> G[Atomic provider request token slot guard]
 G --> M[Model adapter: fixed provider capacity]
 M --> D[Guarded result commit and scoped history]
```

After diagram. Admission and scheduling are logical trusted roles. The executable has a local reservation store and a separate deterministic queue model, not a deployed distributed dispatcher.

### Checkpoint 1: A Queue Is Not Capacity

At ten arrivals/second and six completions/second, does increasing a queue from 12 to 1,200 jobs make the system stable?

<details><summary>Reveal after answering</summary><p>No. In the simple sustained model backlog still grows by four jobs/second. A larger queue increases how long overload can hide and often how long callers wait. Reduce admitted work, increase real downstream service, or change the workload. Apply a deadline and rejection policy rather than treating stored backlog as throughput.</p></details>

## 3. Observe and Experiment

**In this part:**

- Trace one request through admission, scheduling and the guard.
- Work backlog, Little's law, the three caps and retry amplification.
- Predict each policy's outcome in the noisy-tenant lab.
- Run the guard tests and break their boundaries.

### Request Walkthrough

Use the [offline walkthrough](guide.html#request-walkthrough) to compare an accepted dispatch, an admission rejection, and a started call with uncertain termination.

```mermaid
sequenceDiagram
 participant C as Tenant client
 participant A as Admission controller
 participant Q as Tenant queue and scheduler
 participant G as Provider budget guard
 participant W as Worker/model adapter
 C->>A: Scope, key, payload, token estimate, deadline
 alt Queue/admission budget unavailable
 A-->>C: Explicit rejection; not accepted
 else Work accepted durably
 A->>Q: Bounded queued operation
 Q->>G: Eligible job under fair turn
 G->>G: Atomic request/token/slot reservation
 G->>W: Fresh grant only; current epoch and policy required
 W->>W: Execute within remaining deadline
 alt Outcome known and result committed
 W->>G: Settle known completion; release slot
 else Remote outcome unknown
 W->>G: Preserve unknown reservation; no blind retry
 end
 end
```

Sequence diagram. The job store and quota guard are separate local transactions. A crash between reservation and execution can hold a slot until reconciliation.

| Step | Responsible input | Output and possible failure |
| --- | --- | --- |
| Validate | Identity/Policy and API validate scope, key, tokens, deadline | Invalid or expired work stops before provider execution |
| Admit | Controller checks tenant and global queue and request budgets | Bounded acceptance or explicit rejection. Never a fake 202 |
| Select | Scheduler chooses an eligible tenant turn | Fair dispatch opportunity. Expired queued work is dropped |
| Reserve | Guard checks current request, token and concurrency budgets | Fresh atomic grant or no provider call. Duplicates are inspected or replayed |
| Execute | Worker and model adapter uses remaining deadline and epoch | Known result or explicit external ambiguity |
| Settle | Durable state records outcome and reservation knowledge | Known completion frees slot. Unknown retains safety evidence |

### Work the Units and Waiting Budget

**Backlog growth.** With sustained equal-cost arrivals `λ=10 jobs/s` and capacity `μ=6 jobs/s`, unbounded backlog grows at `λ−μ=4 jobs/s`. From empty, a 12-job buffer fills in roughly three seconds in the fluid approximation, and then finite queues force rejection or upstream waiting. A finite burst that ends can still drain.

**Little's law.** In a stable regime, `L=λW`: the average number in the system equals throughput times mean time in the system. At an admitted 4 jobs/s and 1.5 seconds mean time, `L≈6 jobs`. It says nothing about tail latency or fairness, does not hold when arrivals exceed departures indefinitely, and generates no capacity.

**Three caps.** Each limit caps throughput on its own. If a request quota allows six jobs/s, 12 simultaneous two-second calls also give only six jobs/s in an idealised occupancy model. A 10,000-token/s quota at 2,000 expected tokens/job caps average throughput near five jobs/s. Variable lengths, burst windows and reservation rules can lower these. Check request rate, token rate, concurrency and remaining deadline independently.

**Waiting time.** A rough global wait at queue length `Q` is `Q/μ` for equal service times. A tenant with a 25% share of six jobs/s gets a nominal 1.5 jobs/s while everyone is backlogged, so its queue of six jobs is roughly four seconds of wait before service-time variation. This is a planning estimate, not a hard WRR latency bound, especially when long calls that cannot be interrupted hold the slots.

**Retry amplification.** Nested retries multiply. If three layers each make three attempts per parent attempt, one request can cause up to `3³=27` downstream attempts. Bound the total attempt budget and keep stable keys. Backoff spreads timing but does not make repeated side effects safe.

### Lab: A Noisy Tenant in a Fixed Service Window

Open the [fair-scheduling experiment](guide.html#lab). It varies policy, Tenant A burst (0–60 jobs), provider slots (1–6 one-second jobs), unsafe retry copies (0–2) and a common deadline (1–10 seconds). B and C each offer six jobs. All arrive at time zero in A-then-B-then-C insertion order, which FIFO keeps. Priority serves B before C before A.

This is a simplified provider-call class, separate from Stage 2's illustrative 20-second document preparation and 90-second durable-job deadline. Mixed production classes need separate cost and deadline analysis before mapping them to service shares.

**Model rules.**

- Each tenant queues at most 12 jobs. Excess is rejected before queueing.
- Every admitted job costs one second and shares one absolute deadline. A dispatch at second `t` completes at `t+1`.
- No work starts after expiry.
- Queues are sampled after each second's service and deadline sweep, over a ten-second horizon.
- Weights are fixed at 2:1:1, and empty tenant turns are skipped.

| Policy or case | A/B/C completed by the 4-second deadline | Other default outcomes |
| --- | --- | --- |
| FIFO | 12 / 0 / 0 | 18 rejected, 12 expired, peak queue 24 |
| Strict priority B then C then A | 0 / 6 / 6 | Same total capacity. A misses the finite waiting window |
| RR | 4 / 4 / 4 | Equal request shares, 12 total completions |
| WRR 2:1:1 | 6 / 3 / 3 | Weighted request shares, 12 total completions |
| WRR, two unsafe fresh-key retry copies | 6 / 3 / 3 | 78 rejected instead of 18. No extra service capacity |
| WRR, one-second deadline | 2 / 1 / 0 | Only three completions fit. Another 21 admitted jobs expire |
| WRR, six fixed slots | 12 / 6 / 6 | 24 completions fit four seconds because physical capacity was changed explicitly |

**Reading the defaults.** Defaults are A=30, B=6, C=6, three slots, no retry copies and a four-second deadline. Admitted work is 12+6+6=24, but the window permits at most `3×4=12` completions. Queue history is `21,18,15,0,0,0,0,0,0,0`, and the remaining 12 expire at time four. A policy changes the allocation, not that bound.

**Unsafe retry copies** are clients minting new operation identities, multiplying A's offered work before admission. The real guard deduplicates same-key retries. The simulator omits variable token cost, random timing, provider cancellation, dynamic weights and distributed scheduling, so its counts hold only under its stated rules.

### Implement the Guard, Then Break Its Boundaries

Run from the directory containing `courses/staff-ai-system-design/`:

```bash
python3 courses/staff-ai-system-design/stages/05-overload-fairness/labs/test_overload.py
```

[admission.py](labs/admission.py) uses real SQLite transactions for shared fixture reservations, request and token buckets, per-tenant request buckets and concurrency. [scheduler.py](labs/scheduler.py) separately computes finite-burst queues and service shares. The tests race concurrent reservations, separate request and token limits, refill logical buckets, reject conflicting and replayed keys, retain unknown slots, reject expired work, isolate a noisy tenant, compare four policies, exercise deadlines, empty queues and retry amplification, and integrate a grant with Stage 2's actual durable worker store.

**Fixture defaults.** A two-request burst with one request credit/second refill, a 2,000-token burst with 1,000 token credits/second refill, and two simultaneous calls. These are local demonstration settings, not vendor quotas. Every gate sharing the store needs the same authoritative configuration and a consistent monotonic clock. Completed reservations release slots but refund no consumed credits. Unknown states have no automatic expiry or reconciliation method, by design.

**Exercises.**

- **D3 guard:** make a call expire after reservation but before the provider starts, and explain which durable evidence would safely release its slot. Then inject loss after the external call starts, and show why that release rule is now unsafe. Never "fix" saturation by deleting reservations.
- **D2 fairness:** compare normalised shares with the weights, and explain why equal request counts do not prove equal compute for mixed lengths.
- **D2 queueing:** using `Q/μ`, find the largest queue a tenant at 1.5 jobs/s can hold within a four-second deadline, then name two things that estimate ignores.

### Checkpoint 2: Retry Amplification Is Not Recovery

A rejected client creates a new operation key and immediately retries twice. Is it helping recover service for the original request?

<details><summary>Reveal after answering</summary><p>It creates three separately admissible operations rather than one inspected and replayed operation. Under overload this increases offered work and can repeat generation. Preserve the original key, use a bounded retry and deadline policy only where safe, and treat rejection as a demand signal rather than free capacity.</p></details>

## 4. Think Like a Staff Engineer

**In this part:**

- Choose per-tenant signals that expose starvation.
- Separate workload classes without unlimited starvation.
- Find the binding resource before changing weights.
- Defend the design in four interview questions.

### Protect Per-Tenant Outcomes and Authority

**What to measure.** By tenant and workload class, track offered, admitted, rejected, expired and completed counts, oldest waiting age, service share, queue bytes, active and unknown slots, reserved versus observed tokens, provider errors and retry amplification. A healthy global throughput graph can hide B or C getting zero timely service. Record protected IDs and reservation reasons, never raw source text, prompts or credentials.

**Workload classes.** Interactive queries, long document preparation and periodic ingestion may need separate classes with their own deadlines and minimum shares. Reserve interactive headroom without giving strict priority an unlimited starvation path. A batch class may borrow idle capacity within its bounds, but entitlements return as other queues fill.

**Find the binding resource.** If token limits bind, trimming approved context and output limits or changing the request mix may help. More replicas cannot change a fixed provider quota, and a cache hit still needs a full generation budget. Never drop tenant checks or use stale permission authority to degrade.

**The production dispatcher.** It must coordinate six things:

1. Fair selection.
2. Durable claims.
3. Budget grants.
4. Policy revalidation.
5. Deadlines.
6. Settlement and reconciliation.

The slice tests these together on one happy path and separately under guard races, with no atomic distributed dispatch. A crash between claim, grant, start and commit can strand capacity or leave an unknown outcome. Failing conservatively beats repeating a charged call, but needs an operational recovery policy.

### Interview 1: Why Limit More Than Requests?

**Prompt:** Every tenant is allowed ten requests/minute. Why are long queries still causing outages?

**Spoken answer:** "Request counts hide token cost and time occupying a provider slot. Ten small queries and ten huge generations can consume very different resources. I separately bound request rate, reserved tokens, simultaneous calls, queued bytes and jobs, and the deadline. A global dependency budget still applies across all tenants and app replicas. The limits need shared authority rather than multiplying per replica."

**Trade-off:** Conservative reservations can waste capacity. **Changed constraint:** If actual output is much shorter than reserved, design a safe usage-reconciliation rule tied to the provider's quota model.

### Interview 2: Which Scheduling Policy?

**Prompt:** B and C time out behind A, but overall provider throughput looks good.

**Spoken answer:** "A global FIFO can allocate the useful waiting window to the earlier large burst. I would bound each tenant's queue and choose explicit shares, using RR for equal request entitlements or WRR for known weights. Strict priority is appropriate only for justified classes with starvation controls. These policies allocate the same provider capacity. They cannot repair sustained total demand beyond it."

**Trade-off:** Fair shares may reduce the largest tenant's immediate throughput. **Changed constraint:** With variable token costs, compare dispatch-count fairness against deficit or cost-based credits.

### Interview 3: Do Bigger Queues Improve Reliability?

**Prompt:** Increase the queue 100 times so fewer callers receive rejection.

**Spoken answer:** "It can absorb a bounded burst if the backlog drains within useful deadlines. Under sustained arrivals above service, it stores more waiting and delays visible failure. I would track oldest age and admitted completion, not just rejection count. A finite queue and clear deadline policy protect memory and useful work, and callers need honest backpressure."

**Trade-off:** Early rejection sacrifices some potentially recoverable burst work. **Changed constraint:** Show how you would size a buffer for a measured ten-second burst that is followed by a long idle period.

### Interview 4: When Can You Release an Unknown Slot?

**Prompt:** A worker disappears after starting generation. Its lease has expired, and all concurrency slots are occupied.

**Spoken answer:** "Lease expiry fences our local completion authority but does not establish that the remote model stopped. Releasing every slot immediately can oversubscribe the provider and duplicate work. I preserve the operation and unknown reservation, then reconcile using provider evidence or an explicit policy with a documented uncertainty bound. The conservative local fixture requires that reconciliation. It does not invent an automatic cancellation guarantee."

**Trade-off:** Safety can temporarily reduce availability. **Changed constraint:** If the provider exposes a reliable terminal-status API, define how job and reservation states converge after a lost response.

## 5. Validate and Carry Forward

**In this part:** recall questions, exit gates, and what the next stage inherits.

### Self-Test and Memory Card

1. **What changes in WRR?** The allocation of existing eligible service, not physical provider throughput.
2. **Why are per-tenant queues bounded?** One caller cannot occupy all waiting storage. Deadlines still limit useful backlog.
3. **What makes a token estimate safe?** It must cover the actual allowed input and output envelope under the real provider's counting rules. The fixture integer is not a tokeniser.
4. **What does an unknown reservation mean?** External termination is not established, so release or retry requires reconciliation.
5. **Why is a finite burst not the same as an unstable steady queue?** A burst may stop and drain. Persistent arrivals above departures keep growing backlog absent rejection.

The 60-second card: authenticate first, deduplicate operations, budget requests, tokens and slots separately, bound each queue, schedule entitlements, expire old work, apply backpressure without blind retries, and reconcile unknown effects. Review at about one, seven, and 21 days.

- [ ] Explain rate, concurrency, queueing, and scheduling without notes in two minutes.
- [ ] Draw inherited retrieval and history plus the new admission, scheduler and guard path.
- [ ] Defend FIFO, priority, RR, and WRR with workload and cost assumptions.
- [ ] Diagnose tenant starvation, token saturation, retry storms, and unknown slots with concrete signals.
- [ ] Run and modify the quota, scheduler, and durable-worker integration tests.

### Decision and Stopping Point

[ADR-005](../../architecture/decisions/ADR-005-bounded-fair-dispatch.md) accepts bounded fair dispatch under fixed dependency budgets. The [snapshot](architecture-after.md) records the resulting system.

Stop after Stage 5. Stage 6 expands enterprise identity, isolation, audit, private connectivity and retrieval governance. It inherits the current tenant and policy gates and every execution and overload uncertainty boundary.

### Primary References

- [RFC 6585](https://www.rfc-editor.org/rfc/rfc6585.html): the HTTP `429` response used by the proposed admission facade.
- [RabbitMQ consumer prefetch](https://www.rabbitmq.com/docs/consumer-prefetch): example of limiting outstanding deliveries, separate from global provider slots.
- [Google SRE: handling overload](https://sre.google/sre-book/handling-overload/): resource limits, degradation, and rejection as operating choices.
- [AWS: timeouts, retries, and backoff with jitter](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/): retry load and side-effect boundaries.

Sources checked 2 November 2026. Site deep-dive links checked 21 December 2026. Workloads and model outputs are illustrative.
