# Stage 4: Scale the Application

Alice's supplier-policy workflow now serves a hypothetical wider enterprise rollout. The service must handle an illustrative 100 requests/second peak and still keep saved history, durable jobs and current permission-filtered evidence. App replicas help only if they share the right state, and only if the database and provider can carry the extra demand.

This lesson models capacity and tests cache and history correctness locally. It does not deploy a load balancer, managed database, cluster or autoscaler. All service times, query budgets, hit rates and provider capacities are authored assumptions. Estimated study time: six to eight hours.

## 1. Understand the Problem

**In this part:**

- Recall what Stages 1 to 3 built and what must survive scale-out.
- Explain why one core and one database file cannot take the new peak.
- Explain why caching answers by question text is unsafe.
- Name the five ideas this stage teaches and what each does not promise.

### Preserve the Retrieval Contract

**What you need from earlier stages.** [Stage 1](../01-mvp/guide.html) set the saved-answer contract: one request path, a scoped idempotency key, fixed status codes and success only after the answer commits. It also split capacity into request rate, concurrency and tokens. [Stage 2](../02-distributed-execution/guide.html) added durable jobs and worker epochs. [Stage 3](../03-enterprise-knowledge/guide.html) added versioned ingestion, current and tombstone metadata, trusted permission checks and exact passage citations. [Its snapshot](../03-enterprise-knowledge/architecture-after.md) is the actual before-state, and all of it stays, including the model adapter and the metadata-only Telemetry contract.

What changes now for those revisited modules:

- The same contract and API semantics must hold whichever replica handles a request or its retry.
- The capacity units now compare app, database and provider budgets, and the smallest one wins.
- A cache may reuse passage bytes, but it never skips the Stage 3 permission, version and tombstone check.

```mermaid
flowchart TD
 C[Enterprise users: Alice and readers] --> A[One AI App Service]
 A --> D[Metadata DB: local SQLite baseline]
 A --> S[Versioned Search Index and policy gate]
 A --> M[Hosted-model adapter boundary]
```

Before diagram. One application host owns the local prototype state. The Queue, Workers and source ingestion remain, but they do not add interactive app capacity.

### The New Failure and Its Symptoms

**One core cannot take the peak.** Assume each request uses 25 ms of app CPU on average, separate from time spent waiting for the provider. One core then has an idealised maximum of 40 such requests/second before other overhead, so a 100 requests/second peak cannot fit. Requests queue, latency rises, and browser retries add more load.

**Copying the app is not the fix.** Copy the application and its local database file onto four hosts, and you get four separate histories and four separate duplicate-operation domains.

**Caching answers by question text is not the fix either.** Tenant B can ask Alice's exact words while their permissions or source policy versions differ. A fast wrong or unauthorised answer is not a successful scale-out.

| User-visible need | Formal idea | What it does not promise |
| --- | --- | --- |
| Any healthy app instance can handle the next request | Stateless application replica | Durable history still needs shared authoritative storage |
| Route new work away from an unhealthy instance | Load balancing and readiness | A health probe does not prove every dependency can meet its SLO |
| Reuse exact previously loaded passage bytes | Immutable-content cache | A cache hit cannot establish current access permission |
| Keep spare capacity before the request pile grows | Headroom and autoscaling | Starting replicas takes time and cannot raise a provider quota |
| Find which resource actually limits the pipeline | Bottleneck analysis | A single CPU graph cannot establish end-to-end capacity |

### Coverage and Changed Constraints

| Module | Treatment | Depth and application here |
| --- | --- | --- |
| 6.2 Caching systems | Taught at mapped depth | D2: key scope, immutable version, TTL, bounded LRU eviction, live policy and outage exercise |
| 12.1 Scaling and traffic engineering | Taught at mapped depth | D3: load path, capacity budgets, replicas, health, warmup and drain, autoscaling and failure tests |
| 1.1 Requirements and architecture methodology | Revisited from Stage 1 | D3: change the workload and preserve the saved-answer and security contract |
| 1.2 Estimation and capacity planning | Revisited from Stage 1 | D3: find the minimum app, DB and provider budget rather than repeat the basic units tutorial |
| 2.2 APIs and streaming protocols | Revisited from Stage 1 | D3: preserve key, status and commit semantics across instances and retry paths |
| 7.1 End-to-end AI application design | Revisited from Stage 1 | D3: shared state and provider boundaries across replicas |
| 8.2 Search architecture | Revisited from Stage 3 | D3: cache only what current retrieval authority can safely validate |
| 5.1 Rate limiting and admission control | Context only | Stage 5, D3: identify unserved demand now. Design fair rejection next |
| 16.1 Container and orchestration architecture | Deferred | Stage 9, D2: no Kubernetes implementation needed to reason about a replica |

Terms in this table are explained in Part 2.

By the end you can keep history correct across app instances, choose a safe cache scope, prove that warm hits respect changes, find the limiting budget, and plan warmup and draining without inventing measured throughput.

## 2. Learn and Design

**In this part:**

- Move durable state out of the app and plan the database cutover.
- Compare scaling and caching options and defend the choice.
- Design a cache key, bounds and fallback that can never grant access.
- Explain why autoscaling is a control loop with delay.

### Move the Durable State, Not the User Session

**What stays per request.** Verify identity on every request. Keep durable requests, jobs and source metadata in a shared relational service, never in an in-memory session or a copied SQLite file. Keep tenant, user and key uniqueness and the existing success and error contracts. Sticky routing, which sends a user back to the same replica, can improve locality, but Alice must still find her history after that replica disappears.

**The target database.** Choose a separately operated relational database such as PostgreSQL. The executable shares one SQLite file between two local application objects only to test the invariant. Port and test the locking SQL: SQLite `BEGIN IMMEDIATE` does not become PostgreSQL claim semantics by changing a connection string. [PostgreSQL's locking documentation](https://www.postgresql.org/docs/current/explicit-locking.html) shows the row-lock boundary to review.

**The migration plan.**

1. Inventory requests, jobs, uniqueness rules and source version keys.
2. Prepare the target schema and test the duplicate and lease predicates.
3. Pause writes during cutover, or reconcile them carefully.
4. Copy the data and verify counts and checksums.
5. Route all writers to one authority, resume traffic and compare scoped reads.

Avoid casual dual writes to both databases: two authorities can break job ownership and deduplication. Tie rollback to the chosen writer and the copied state, not to an older independent file.

**Go deeper:** [Migrating Live Data](https://forwarddeployedprep.com/learn/fde-deploying-in-the-estate/releases-cutover-and-recovery/migrating-live-data) covers copying data that keeps changing and reconciling beyond row counts.

### Alternatives for Scaling and Caching

| Option | Where it helps | Cost or failure | Decision |
| --- | --- | --- | --- |
| Larger single app instance | Modest CPU and memory growth, simple operation | One failure domain and a finite vertical ceiling | Baseline alternative, not enough for the modelled peak |
| Stateless app replicas with shared durable state | Independent app CPU and replacement | DB pools, cold starts, load routing, shared dependency limits | Choose for application scaling |
| Per-replica immutable-passage cache | Repeated source bytes with simple local fallback | Duplicated memory, cold misses, does not remove live policy checks | Choose a bounded local cache |
| Distributed cache | Shared hit pool and larger central capacity | Network dependency, key isolation, outage and stampede operation | Defer until measured locality and memory justify it |
| Cache final answers by question alone | Looks fast in an unsafe demo | Cross-tenant leaks, stale policy, user-specific and model-version mismatch | Reject |

**The cache key.** A cache keeps a reusable value under a key. For exact passage bytes the key is `(tenant, document, source version, chunk)`, never a mutable "latest policy" pointer. The current policy, version and tombstone check runs before any cached text is returned. Changed content gets a new key, and a deleted or revoked document makes the old entry unusable even while its bytes stay in memory.

**Bounds: LRU and TTL.** The local cache holds at most two entries, for easy inspection, and expires each after 30 logical seconds.

- **Least recently used (LRU) eviction:** a touched entry moves to the recent end, and the oldest goes when the cache is full. Production bounds should also count bytes.
- **Time-to-live (TTL):** limits how long an entry is reused and held. It is not authorisation: a one-second-old entry can already be forbidden.

**What never to cache.** Cache only immutable body data, never authentication, permission decisions, candidate ranking or final answers. Another user may reuse permitted bytes after passing their own live gate, but tenant identity stays in the key. A permission signature in the key never replaces the live check on every hit. If the cache is down, read the authoritative store with the same check. If the authority is down, the cache never decides access.

**Cache patterns.** This stage uses cache-aside: the application checks the cache, fetches on a miss and fills the entry. Three other patterns exist:

- read-through: a cache service fetches on a miss behind its own interface, which adds a service boundary
- write-through: a write updates the cache and the source together
- write-behind: a write updates the cache now and the source later.

None of them may weaken the saved-history commit contract. Immutable entries never change in place, because a new version gets a new key. A negative-result cache, which remembers "not found", would need its own scope and freshness policy and is not built here.

**HTTP caches are a different layer.** Keep `Cache-Control: no-store` on sensitive request and history responses. [RFC 9111](https://www.rfc-editor.org/rfc/rfc9111.html) defines HTTP caching, which does not govern an application passage entry.

**Go deeper:** [Caching in GenAI Systems](https://forwarddeployedprep.com/learn/production-ai/cost-and-latency/caching-in-genai-systems) builds tenant-, permission- and version-aware keys and clears entries when sources change. Unlike this stage, it also caches answers and retrieval results, and puts a permission signature in the key.

```mermaid
flowchart TD
 C[Client: authenticated requests] --> L[Load-balancing and readiness role]
 L --> A[Stateless AI App replicas]
 A --> D[Shared durable Metadata DB]
 A --> G[Current policy and version gate]
 G --> K[Bounded immutable-passage caches]
 K --> M[Model adapter: fixed dependency budget]
```

After diagram. Each replica retains identity, policy and source-context boundaries. The managed DB and load balancer are proposed roles. Local tests run several application objects on one host.

### Checkpoint 1: Warm Is Not Authorised

Alice loaded a passage one second ago. Her access is then revoked. Does a 30-second cache TTL allow using it for another 29 seconds?

<details><summary>Reveal after answering</summary><p>No. Current trusted policy is checked on every cache use. TTL is not a grant of access. The entry may remain physically cached, but the gate blocks its return after the revocation is observed by authority.</p></details>

### Scale-Out Is a Control Loop With Delay

**Readiness and liveness.** A readiness check keeps a new replica out of routing until its dependencies and configuration work. A liveness check detects a process stuck beyond recovery, not every downstream timeout.

**Cold replicas cost something.** A cold replica can initially be slower than a warm one. Warming caches and opening pools add demand, so aggressive scaling can multiply database misses and connections.

**An illustrative rule.** Scale out gradually when app utilisation stays above 70% with rising admitted-request latency, while database and provider budgets have headroom. Cap replicas and connections, watch warmup, and scale in on a slower stabilisation window.

**Scale-in.** Remove readiness, drain bounded in-flight requests, and leave durable jobs to their lease protocol. Never assume killing a replica's container cancels a charged provider call.

**The delay.** A controller acts only after observation, decision, scheduling and warmup, so keep baseline headroom for shorter bursts. CPU-only autoscaling misses provider-wait saturation. Queue age alone can ask for workers the provider cannot serve. The [Kubernetes Horizontal Pod Autoscaler (HPA) documentation](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/) shows metric-driven scaling. No autoscaler is shipped here.

**Go deeper:** [Choose a Runtime and Scale It](https://forwarddeployedprep.com/learn/engineering-foundations/cloud-containers-deployment/choose-a-runtime-and-scale-it) covers scaling signals and load-balancer timeouts for slow model calls. It suggests sticky sessions for warm state, which this stage never relies on for history.

## 3. Observe and Experiment

**In this part:**

- Trace one request across replicas, a revoked warm entry and a cold replica.
- Work the app, database and provider budgets in the same units.
- Move the bottleneck in the lab and predict each limit.
- Run the cross-replica and cache tests.

### Request Walkthrough

Use the [offline walkthrough](guide.html#request-walkthrough) to compare a healthy shared-state request, revoked access with a warm cache, and a cold replacement replica.

```mermaid
sequenceDiagram
 participant C as Client
 participant L as Load balancer
 participant A as Any ready app replica
 participant D as Shared authority
 participant K as Immutable cache
 C->>L: Scoped request and stable operation key
 L->>A: Route to ready replica
 A->>D: Identity, current policy/version and operation state
 alt Current access allowed
 A->>K: Lookup exact tenant/document/version/chunk
 K-->>A: Cached bytes or authoritative miss fetch
 A->>D: Commit saved result when generating
 A-->>C: Success after durable commit
 else Revoked or deleted
 A-->>C: No restricted content; same refusal contract
 end
```

Sequence diagram. Cache reuse changes byte-fetch cost, not the source of permission or the commit-before-success boundary. Authority can change after a read: this stage claims no instant global revocation.

| Step | Input and owner | Output and possible failure |
| --- | --- | --- |
| Route | Load balancer sees healthy-ready replica set | Request selects a ready instance. Failed instances are drained |
| Establish scope | App verifies caller and operation identity | Trusted scope. Sticky state is not required for history |
| Read authority | App reads current source and policy and durable operation state | Forbidden or stale evidence rejected even if cached |
| Reuse bytes | Cache looks up immutable scoped passage key | Warm hit or trusted-store miss. An outage bypasses only the cache |
| Persist | App shares authoritative requests and jobs database | Committed saved result across replicas. No independent local DB fork |
| Respond | App returns saved answer or original scoped refusal or error | Lost response reuses the same key. It is not a new operation |

### Calculate Three Budgets in the Same Units

Capacity is the smallest of several budgets. Work each in requests per second (RPS) and take the minimum.

**App budget.** At one core and 25 ms CPU per request, raw idealised capacity is `1 / 0.025 = 40 RPS`. At 70% planned utilisation that is `28 RPS/replica`, so four replicas give `112 planned RPS` before DB and provider limits. An illustrative 100 RPS needs at least `ceil(100 / 28) = 4` replicas. That is a model, not a measured p95.

**Database budget without caching.** Assume two authoritative checks plus four passage body fetches per request. At 100 RPS that is 600 queries/second in this deliberately simple query-count model. An illustrative 500-query/second budget permits about `500 / 6 = 83.33 RPS`, and more app replicas cannot remove that limit.

**Database budget with caching.** At an assumed 80% passage hit rate, reads per request fall to `2 + 4 × (1 − 0.8) = 2.8`. Demand drops to 280 queries/second, and the same budget allows `500 / 2.8 ≈ 178.57 RPS`. The two trusted checks are never multiplied by the hit rate. The model counts every query as equal cost, which the real full-text search (FTS) and policy fixture does not validate.

**Provider budget.** With a modelled provider capacity of 120 RPS, the minimum of app 112, DB 178.57 and provider 120 is 112 planned RPS. At a provider capacity of 60 the minimum is 60, however many replicas run. These are hypothetical inputs, not vendor quotas or an expansion of Stage 1's quota.

**Tokens.** At 1,500 expected tokens per request and 100 RPS, demand is 150,000 tokens/second, or nine million tokens/minute, before retries. Check real quotas, cost, variable lengths and concurrent generation limits separately. Stage 5 adds admission and fair scheduling.

**Connection pools.** At 20 connections per replica, eight replicas hold 160. Budget for workers, migrations and spare connections too. More connections can add contention, not throughput: check pool wait, transaction latency and dependency timings.

**Go deeper:** [Finding the Real Bottleneck](https://forwarddeployedprep.com/learn/fde-deploying-in-the-estate/reliability-performance-and-cost/finding-the-real-bottleneck) walks through bigger connection pools that sank a database, and sizing pools from the database outwards.

### Lab: Moving the Bottleneck

Open the [capacity experiment](guide.html#lab). Adjust replicas (1–8), passage hit rate (0–100%), offered request rate (20–200 RPS) and provider capacity (30–120 RPS). The model fixes 25 ms CPU, a 70% app target and a 500-query/second DB budget, with no random arrivals, autoscaler or measured latency.

| Case | Inputs | Planned capacity | Meaning |
| --- | --- | --- | --- |
| Single app | 1 replica, 0% hits, 100 offered, 120 provider | 28 RPS, 72 unserved | App budget limits first |
| More replicas only | 4 replicas, 0% hits, 100 offered, 120 provider | 83.33 RPS, 16.67 unserved | Database becomes the limit |
| Reuse immutable bytes | 4 replicas, 80% hits, 100 offered, 120 provider | 112 RPS, 0 unserved | Modelled demand fits the planned budgets |
| Provider ceiling | 8 replicas, 80% hits, 100 offered, 60 provider | 60 RPS, 40 unserved | More app CPU cannot create provider capacity |

**Unserved offered rate** is `max(0, offered − planned capacity)`: a steady demand shortfall, not a latency percentile or a rejection count. Queued indefinitely, it would grow backlog at that rate until a finite limit stepped in.

Run the Python tests:

```bash
python3 courses/staff-ai-system-design/stages/04-application-scaling/labs/test_scaling.py
```

[scaling.py](labs/scaling.py) adds bounded cache behaviour and capacity arithmetic. The tests run the actual Stage 1 application on a shared SQLite file to check cross-replica history and key replay. They use the actual Stage 3 store to check warm policy checks, update, delete, revocation, tenant key separation, TTL, eviction, cache outage and bottleneck boundaries. None of this is a benchmark or a managed-database migration test.

**Exercises.** For D3, instrument offered versus completed requests and dependency time under a controlled local load, with no paid model calls. Predict the limiting budget first. Swap a warm replica for a cold one and record misses and DB calls, keeping measurements apart from assumed capacity. For D2 caching, say which property comes from the key, the live gate, TTL and eviction.

### Checkpoint 2: Scale What Is Saturated

Eight app replicas are mostly waiting on a provider capped at 60 RPS. Incoming traffic is 100 RPS. Should you double app replicas to recover the missing 40 RPS?

<details><summary>Reveal after answering</summary><p>No. The dependency cap remains 60 RPS. Extra replicas can increase waiting, connections, and retries without increasing completions. Preserve bounded demand now, then use explicit admission and dependency-capacity decisions rather than calling more idle app CPU a fix.</p></details>

## 4. Think Like a Staff Engineer

**In this part:**

- Choose signals that separate app, database, provider and warmup limits.
- Prevent a cache stampede without serving forbidden content.
- Name what is still unchecked before a real deployment.
- Defend the design in four interview questions.

### Operations and Safe Replacement

**What to measure.** Offered, admitted and completed rates separately, app CPU, in-flight requests, DB pool wait and query time, source and policy lookup time, provider latency and limits, and startup and drain time. Count cache hits, misses, evictions and lookups rejected as stale or forbidden: a high hit rate is not a safety metric. Protect per-tenant identifiers in telemetry, and never log cached source text or tokens by default.

**Find the wait before you scale.** If p95 rises, DB pool wait with low CPU points to contention. Provider wait with low CPU points to dependency capacity. A miss spike just after scaling may be warmup. Removing the live authority gate to flatten a latency graph breaks the security contract.

**Cache stampede.** A stampede is many requests missing one entry at once and all fetching it. Bounded single-flight (one fetch per key while others wait), jittered expiry and a controlled stale-safe body strategy may help, but never by serving forbidden or version-mismatched content. The fixture has a bounded LRU and a bypass flag, not a stampede solution. If authority fails, return the established error or refusal. Stale cache never becomes authority.

**Still unchecked.** Database migration, ingress, session identity, real provider deadlines, load generation and autoscaler stability.

**Retries.** A retry reuses the same operation key. A timeout on a generation or side-effecting call is an unknown outcome, never retried automatically.

**Go deeper:** [Retries, Circuit Breakers, and Bulkheads](https://forwarddeployedprep.com/learn/production-ai/scaling-and-reliability/retries-circuit-breakers-and-bulkheads) shows how to stop retries and slow dependencies multiplying load. Its retry-on-timeout example applies only to calls known to be safe to repeat.

### Interview 1: What Does Stateless Mean?

**Prompt:** A reviewer says the app cannot be stateless because users have saved requests.

**Spoken answer:** "Stateless here means a replica does not own the only copy of session, operation, or history state. Requests and jobs remain durable in shared authority. A new ready instance can reconstruct the request from trusted identity and stored state. It may keep an expendable cache, but losing that cache changes cost or latency rather than correctness."

**Trade-off:** Shared authority becomes a dependency. **Changed constraint:** If a regional network partition separates app and database, what response preserves the saved-answer contract?

### Interview 2: Why Not Cache the Whole Answer?

**Prompt:** Most users ask similar supplier questions. Why cache solely by query?

**Spoken answer:** "The same words can refer to different tenants, permissions, source versions, or model configurations. I start with immutable passage bytes under tenant, source, version and chunk identity, and recheck live authority before returning them. Final-answer reuse would need a much richer dependency and scope contract. A fast hit that bypasses current access is a regression, not a scaling success."

**Trade-off:** Narrow caching saves less total computation. **Changed constraint:** If an answer is explicitly public and tied to a frozen corpus and model, describe a safe answer-key scheme.

### Interview 3: Which Replica Count Is Enough?

**Prompt:** Four replicas provide 112 planned RPS. Can you commit to the 100 RPS target?

**Spoken answer:** "Only as an initial model under fixed CPU and 70% planning target. I must check database work, provider and token budgets, burst distribution, warmup, and latency and error SLOs. In the no-cache case the database budget permits about 83.33 RPS, so replicas alone are insufficient. After caching, provider capacity can still become the minimum."

**Trade-off:** Headroom costs resources without proving tail latency. **Changed constraint:** If passage sizes triple, which hit-rate and query-cost assumptions become unsafe?

### Interview 4: How Do You Migrate the Database?

**Prompt:** Can each new replica start with a copy of the SQLite file?

**Spoken answer:** "That creates independent authorities for history, keys, and worker leases. I preserve the schema and invariants in a shared relational design, test transaction and claim semantics, and use a controlled writer cutover with reconciliation. The local two-object test establishes the desired semantics on one file. It does not prove a production PostgreSQL migration or a network-filesystem deployment is safe."

**Trade-off:** Controlled cutover may need a write pause. **Changed constraint:** If downtime must be near zero, specify the additional replication and change-capture checks rather than casually adding dual writes.


## 5. Validate and Carry Forward

**In this part:** recall questions, exit gates, and what the next stage inherits.

### Recall and Exit Gates

1. **What can be lost with a replica?** Its expendable cache, never the only copy of operation or history state.
2. **Why retain two authoritative checks in the hit-rate formula?** A content hit does not remove trusted policy and version work.
3. **What is the limiting capacity?** The minimum compatible app, DB, provider, and other binding budgets, using the same units.
4. **Why are TTL and version different?** TTL bounds reuse time. The version identifies content, and live policy controls access.
5. **What is not measured here?** Actual database throughput, managed migration, load balancing, autoscaling, and production p95.

The 60-second card:

1. Preserve one durable authority.
2. Route only to ready replicas.
3. Cache immutable scoped bytes.
4. Recheck permission.
5. Count DB pools.
6. Model the minimum resource.
7. Keep burst headroom.

Review after about one, seven, and 21 days.

- [ ] Explain replica state, authority, and cache scope without notes in two minutes.
- [ ] Draw retained ingestion and workers plus the new interactive replica path.
- [ ] Defend vertical scaling, replicas, and local or distributed cache choices under changed demand.
- [ ] Diagnose CPU, DB, provider, and warmup limitations with appropriate signals.
- [ ] Run and modify the cross-replica, cache and capacity tests, keeping assumptions separate from measurements.

### Decisions and the Next Pressure

[ADR-004](../../architecture/decisions/ADR-004-stateless-scale-and-cache.md) records the shared-state migration and the immutable-body cache. The [stage snapshot](architecture-after.md) records the resulting system.

Stage 5 tackles one tenant flooding a fixed model budget. It keeps scoped history, retrieval, cache safety and durable worker authority. A scheduler cannot create provider capacity, and this stage builds no fair admission or distributed quotas.

### Primary References

- [PostgreSQL explicit locking](https://www.postgresql.org/docs/current/explicit-locking.html): transaction and locking semantics that must be reviewed during the proposed migration.
- [Kubernetes horizontal pod autoscaling](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/): example of a metric-driven controller, not an installed platform requirement.
- [RFC 9111](https://www.rfc-editor.org/rfc/rfc9111.html): HTTP cache behaviour, distinct from the application passage cache.

Sources checked 2 November 2026. Site deep-dive links checked 21 December 2026. All model budgets are illustrative.
