# Secure Multi-Tenant AI Platform — Design Walkthrough (Interview Format)

> **The goal:** a cost-efficient shared AI platform for 500 enterprise tenants with defensible isolation, fair performance, regional controls and a dedicated path for the exceptions.

## 30-Second Cheat Sheet

- **Open with the outcome, not the topology:** a cost-efficient shared platform with defensible isolation, plus a dedicated path for exceptions.
- **Size the shape:** 500 tenants, 50,000 active users, **200 QPS** peak, **20x skew**. The 0.4 QPS average tenant hides concentration.
- **Control plane decides, data plane enforces:** policy, region, quota and key come from the control plane; every gate and store enforces them.
- **Tenant context once:** from verified identity, **never the request body**, then **immutable**.
- **Seven layers that don't trust each other:** row, object, cache, queue, log, vector index, key. A missing predicate **fails closed**.
- **Meter before the call, share fairly:** token bucket for rate, **weighted fair queuing** for order, reserved lanes for contracts.
- **Failure pattern:** security defects fail closed, capacity pressure degrades, metadata leaks quarantine.
- **Release gate:** an adversarial isolation suite; **zero** confirmed cross-tenant incidents; roll out internal tenants first, dedicated tier last.

> **Opening line (source's version):** "Support 500 enterprise tenants preserving isolation, predictable performance and regional controls. I'd clarify shared versus dedicated tenants, cross-region data limits, and success criteria per stakeholder. Default: a shared control plane with tenant-aware data and inference paths, strong authorisation at every boundary, and an escape hatch for premium tenants that need dedicated infrastructure."

---

## 1. Separate the feature from the business result

### Feature versus result

- **Feature asked for:** one AI application for 500 enterprise tenants.
- **Business result:** a cost-efficient shared platform with **defensible isolation**, plus a **dedicated path for the exceptions**.
- Opening with Kubernetes, a vector database and a model gateway signals **feature-first thinking**. An FDE interviewer listens for exactly that.

> **FDE (Forward Deployed Engineer)** = sits with the customer, works out the real problem and ships a working system in the customer's environment.

### Map the four stakeholders before drawing boxes

- The headline ask hides a **disagreement** about what isolation and success mean. Each stakeholder judges the platform by a different result.

| Stakeholder | Job to be done | What they want |
|---|---|---|
| **Tenant end user** | Summarise internal content and answer questions without exposing anyone else's data | Fast, reliable, useful, no cross-tenant exposure |
| **Tenant administrator** | Configure policy once and roll it out safely | Control over access, configuration, usage and regional placement; onboarding without platform tickets |
| **Platform operator** | Run one shared fleet without noisy neighbours dominating it | A control plane that is observable, supportable and cheap at scale |
| **Security and compliance auditor** | Prove access and residency constraints are enforced consistently | Evidence: policies, logs, boundaries, retention rules, isolation guarantees that hold under failure |

### Weak, average and strong answers

| Answer | What it does | What's missing |
|---|---|---|
| **Weak** | Microservices and Kubernetes, a `tenant_id` column on every row, row-level security | Starts from the solution, names no customer outcome, treats one row label as the whole enforcement stack |
| **Average** | Shared platform with per-tenant authorisation, quotas, regional routing, audit logging, per-tenant latency monitoring | Never says where tenant context comes from, never makes the isolation layers agree, never defines when a customer graduates to dedicated |
| **Strong** | Shared by default (pooled economics across 500 tenants); context derived once from verified identity, never the request body, and immutable; control plane decides policy, region, quota and key, data plane enforces at gateway, services and every store; seven independent layers; a missing predicate fails closed; an adversarial isolation suite gates every external tenant | Nothing: this is the target |

### Assumptions when the interviewer withholds answers

- Pick assumptions that protect against the **most dangerous failure**:
  - Tenants bring their **own identity provider**.
  - Regional restrictions apply to **stored data and inference logs**.
  - Premium customers **may pay for dedicated capacity**.
  - **Model selection is already approved.**

> **Line for interviewer silence:** "If we do not know tenant variability yet, I will assume the shared tier must support most customers, but I will design an explicit dedicated path for customers with stricter residency or performance needs."

---

## 2. Ask the questions that change the architecture

- Only **about six questions** fit a forty-five-minute interview. Choose the ones whose answers **change the design**.
- Each answer should produce **scope, an assumption, a risk or an owner**.
- The table merges the interview guide's questions with the full design's discovery list.

| Question to ask | What it's really asking | What the answer decides |
|---|---|---|
| Which tenant data classes and AI tasks are in scope, and which are explicitly out for the first release? | Chat over tickets only, or also embeddings of contracts and logs of prompts? | Storage, inference and logging design; the trust surface of the first release |
| Are residency rules hard requirements, soft preferences or customer-specific exceptions? Do logs and backups count? | If a German tenant's data can't leave Frankfurt, do chat logs and backups count too? | Regional placement, routing, storage, backup and logging design; what must stay local |
| Which tenants may share infrastructure, and what qualifies for dedicated capacity, keys or clusters? | Can tenant A sit next to tenant B on the same GPU, or do banks get their own cluster? | One topology with tiered isolation, or a hybrid with an explicit premium tier; how much isolation you pay for |
| What does "predictable performance" mean per tenant: throughput, latency, queue time or fairness? Workload shape, peak skew, noisy-neighbour tolerance? | If one tenant sends 20 times the traffic, do the other 499 get slow? | Capacity, quotas or a fair scheduler: quotas, admission control, queue isolation and reserved lanes |
| Do customers federate identity or bring their own keys? Is deletion hard or best-effort, and what does verified deletion require? | When a customer leaves, can we prove every copy, keys included, is gone? | Identity federation and membership mapping, key management, data inventory, offboarding workflow |
| Which budgets are contractual, and can tenants choose model tiers? | Can a tenant burn $10k overnight on a frontier model, or do we stop them before the call? | Pre-call admission, model routing, metering and billing |
| What proof must an auditor or incident commander see: logs, policy snapshots, access reviews or data lineage? | After a suspected leak, can we show tenant B's documents never entered tenant A's context? | Isolation tests, the audit pipeline's schema, tenant-scoped audit and retention |
| Which failure is most expensive: leakage, unavailability, slow inference or misrouted regional traffic? | Where would one bad hour hurt the provider most? | Where the interview hour, and the engineering effort, is spent |

### The two answers that matter most

1. **Residency** decides whether logs and backups need regional storage. That's far harder to retrofit than a database.
2. **The definition of "predictable"** decides whether you build more capacity, quotas or a fair scheduler: three different mechanisms (steps 4 and 8).

---

## 3. State requirements as testable constraints

- **Four buckets:** functional (what it does), non-functional (how well, under what constraints), explicit exclusions, hard constraints.
- **The trap is premature certainty:** the interviewer usually answers only half the questions.

### Functional requirements, in value order

1. **Tenant-aware control plane.** Onboard tenants, assign policies, provision configuration, manage keys, record administrator actions.
2. **Isolated data-plane request path.** Stamp immutable tenant context from verified identity on every request. Carry tenant identity, policy context and authorisation through the whole call chain, so data, cache, queues, retrieval and inference are scoped to that tenant.
3. **Per-tenant policy, quotas, keys, regions, retention and configuration,** without bespoke code paths per customer.
4. **Regional routing and retention controls.** Send requests and artifacts to the correct region; retain or delete them under the tenant's policy.
5. **Auditable administration.** Who changed what, when, under which tenant context.
6. **Dedicated deployment tier where justified,** as an explicit escape hatch.
7. **Coordinated export and deletion** when a tenant leaves.

- The control plane is the **foundation**. The dedicated tier is an **escape hatch, not a default**.

| Priority | What's in it | Why |
|---|---|---|
| **Must-have** | The first five above | Each protects against a highest-risk failure |
| **Should-have** | Richer quota tuning, broader automation | Useful once the core is trusted |
| **Could-have** | Advanced tenant analytics, convenience workflows | Never expands the core design or delays launch |

- A tenant whose must-have the shared tier **can't meet safely** is the justification for the dedicated path.

### Out of the first release (unless the interviewer pushes)

- Each widens the **trust surface** or the **support burden**:
  - arbitrary tenant-managed plugin execution inside the core platform
  - cross-region active-active writes for every tenant
  - fully custom per-tenant runtime stacks
  - unlimited per-request model swapping; tenants choose from **platform-approved models**
  - manual exception handling for every onboarding request
  - ad hoc shared-secret administration outside the control plane

> **SLO (service level objective)** = an internal target such as "95% of answers in under 3 seconds". **p95** = the latency that 95% of requests meet.

### Safety goals and operating constraints, stated so a test can fail them

| Constraint | Stated so it can be tested |
|---|---|
| **Zero cross-tenant reads or writes** | No exposure of another tenant's data, prompts, embeddings, outputs, logs or admin state through authorised or accidental paths. Context from verified identity, never the request body. Zero confirmed exposure; security failures fail closed |
| **Bounded resource contention (fairness)** | One tenant's workload can't cause unbounded latency or throughput collapse for neighbours. Shared infrastructure shares constraints |
| **Tenant-scoped blast radius** | A failed deploy, bad policy or revoked credential affects only the minimum necessary set of tenants |
| **Latency** | Per-tenant p95 measured and alerted separately, not only as a fleet average. A 2-second budget forces fewer hops and more caching; a 15-second workflow permits durable queues and async work |
| **Availability** | Sized for load shape, not the average. 200 queries per second at peak with 20 times skew makes any uniform-tenant assumption unsafe |
| **Observability** | p95 and cost measured by tenant, not only across the fleet |
| **Compliance and audit** | Append-only audit of tenant, actor, action, resource and decision, retained per tenant policy; control-plane changes are auditable |
| **Cost** | `C_tenant = C_fixed/N + C_usage + C_isolation`. Share when safe; pay the isolation premium only for residency, risk or performance |

### Give every requirement a component

- **No component** → the requirement probably isn't real yet.
- **No requirement** → the component is probably scope creep.
- Say that aloud while presenting the table.

| Requirement | Primary component or mechanism |
|---|---|
| Tenant-aware control plane | Tenant registry, provisioning workflow, admin API |
| Isolated data-plane request path | Auth gateway, request context propagation, policy enforcement point |
| Per-tenant policy, quotas, keys and configuration | Policy store, quota service, secrets management, config service |
| Regional routing and retention controls | Traffic router, region-aware storage, retention scheduler |
| Auditable administration | Append-only audit log, admin event pipeline |
| Dedicated deployment tier | Separate cluster or namespace boundary with tenant-specific capacity |
| Zero cross-tenant reads or writes | Authorisation checks, row-level or object-level isolation, test gates |
| Bounded resource contention | Quotas, admission control, queue isolation, autoscaling limits |
| Tenant-scoped blast radius | Deployment partitions, scoped rollout, tenant-level feature flags |
| Safe onboarding and offboarding | Provisioning workflows, deletion jobs, verification checks |

> **Spoken answer (requirements in one breath):** "Functionally, derive tenant once and enforce it at every store and model call. Non-functionally, zero cross-tenant leaks, per-tenant p95 and cost, fail closed, and isolation you can prove to an auditor."

---

## 4. Size for the load shape, not the average

### The illustrative numbers

- A design plausible at average traffic **fails exactly when customers feel pain**. Size for average, peak, growth and skew.
- The source's numbers are **round and illustrative**; their only job is to force decisions.

| Assumption | Value |
|---|---|
| Tenants | **500** |
| Active users | **50,000** |
| Peak | **200 QPS** (queries per second) |
| Workload skew | **20 times** |
| Naive average per tenant | 200 ÷ 500 = **0.4 QPS** |

### Why the average lies

- With 20 times skew, **a few large tenants drive a material share of the peak**.
- No uniform-tenant assumption is safe for **queue sizing, cache partitioning, rate limiting, retry policy or noisy-neighbour protection**.
- **The estimate that matters most:** peak concurrency **after retries, fan-out and long-tail inference latency**, not raw QPS.
- A design sized exactly to the naive peak is **already broken**. Reserve headroom for:
  - tenant concentration
  - retried requests
  - failover overhead
  - capacity lost during deploys
  - growth before the next tuning cycle

### Four per-tenant controls beside pooled capacity

| Control | What it does |
|---|---|
| **Token quota** | Caps hourly or monthly usage to protect spend and fairness |
| **Concurrency quota** | Stops one tenant from saturating worker pools or model backends |
| **Burst quota** | Allows short spikes without immediate throttling |
| **Reserved capacity** | Protects contractual performance for premium tenants |

- **Name the trade-off:**
  - Too tight → **artificial failures** customers see.
  - Too loose → one tenant's burst **consumes the shared budget** and lands on its neighbours.

### Anchor SLOs in the customer's workflow

- **Availability:** successful requests or job completions over a window.
- **Latency:** end-to-end response time or completion time.
- **Freshness:** time from a source update to the model seeing it.
- **Quality:** task success rate and grounded-answer rate.
- **Security indicators:** authorisation failures, policy denials, blocked cross-tenant attempts.
- **Cost:** per request, per tenant and per successful task.
- **Tie one target to a workflow aloud.** If the platform powers support agents, the latency budget must preserve the agent's interaction loop. A technically successful response that arrives too late isn't useful.

### Unit economics settle shared versus dedicated

```
C_tenant = C_fixed / N + C_usage + C_isolation
```

| Term | What it is |
|---|---|
| `C_fixed / N` | Shared platform cost spread across N tenants |
| `C_usage` | Variable cost the tenant drives: tokens, storage, retrieval, egress, compute |
| `C_isolation` | Premium for stronger separation: dedicated pools, stricter network boundaries, regional duplication, customer-specific encryption, extra compliance controls |

- **Pooled economics win** when most tenants can share safely. Pay the isolation premium **only where a requirement demands it** (worked example in the unit economics deep dive).

### Size the 10x case too

- The **dominant risk changes**, not only the numbers.

| Assumption | Current illustrative case | 10x growth case |
|---|---|---|
| Tenants | 500 | 5,000 |
| Active users | 50,000 | 500,000 |
| Peak QPS | 200 | 2,000 |
| Skew | 20x | 20x or worse |
| Shared capacity strategy | pooled plus quotas | pooled plus stricter partitioning |
| Isolation posture | shared by default, dedicated for exceptions | more dedicated pools, more explicit regional controls |

- At 10 times, **noisy neighbours, cache churn and operational complexity** move the design from one shared tier with guardrails to **tiered tenancy with explicit partitioning**, more regional partitions and more dedicated pools.
- **One bigger inference pool won't cover it.**

### Define two things before the happy path

1. **Per-region recovery objectives.** Together they decide replication, failover routing and queue durability.
   > **RPO (recovery point objective)** = how much data, measured in time, you can afford to lose in a disaster. **RTO (recovery time objective)** = how long you can afford to be down.
2. **The missing-tenant-predicate drill.** Can a request, query, export, cache lookup or admin action cross a tenant boundary if a filter is omitted? A design without that test is **incomplete**.

> **Spoken answer:** "I will size for average, peak, and growth; reserve headroom for skew and failover; give each tenant token and concurrency quotas; and tie latency and availability targets to the customer's workflow. I prefer pooled economics for the common case, but I will pay for stronger isolation when the risk, performance, or regional requirement justifies it."

---

## 5. Draw the control plane and the data plane

### The organising split

| Plane | What it does | How it changes |
|---|---|---|
| **Control plane** | Decides who may do what, where and under which limits | Slower, more privileged, more auditable |
| **Data plane** | Does the work for each request and enforces those decisions | Per request |

- Moving a tenant to the dedicated tier is a **controlled configuration change in the control plane**, not an ad hoc code path.

### The whole-platform view

- **Control plane (left):** customer identity federation, tenant directory, policy decision point, regional scheduler, per-tenant key context, quota and model-routing policy.
- **Regional data plane (right):** API gateway → immutable context → policy check → pre-call quota → tenant-aware service → vector retrieval with chunk-tenant check → fair LLM inference → typed output check → audit and usage ledger, with **fail-closed** and **over-limit** branches.

### Maya's request through the data plane, in eight steps

1. The **API gateway** validates the identity token and maps the principal through the tenant directory. It **ignores any tenant ID in the request body**.
   > **Principal** = the verified user or workload.
2. The platform creates **immutable actor, tenant, role and region context**, then evaluates policy for the specific action and resource. Tenant, action or region not allowed → **fail closed and audited**.
3. The request is routed **only to an allowed region** and to the shared or dedicated tier. Tenant-specific keys and retention policy are selected.
4. Tokens, concurrency and budget are **metered before inference**. A tenant over quota is **queued or rejected without stalling its neighbours**.
5. **Tenant-aware services** read and write scoped database rows, object namespaces, cache keys, queue envelopes and vector indexes. A missing scope **fails closed**.
6. **Vector retrieval** applies a tenant filter at ingestion and at query time, then independently checks `request.tenant_id == chunk.doc_tenant_id` before building the prompt. A request that needs no retrieval goes straight to inference.
7. The permitted request goes to **fair shared or reserved LLM inference**. **Typed model output** is validated before any persistence or downstream action.
8. **Tenant-scoped audit and usage events** are emitted; the answer is returned only within the verified context.

<!-- DIAGRAM:walkthrough START -->
```mermaid
flowchart LR
  A[API gateway: verify token, ignore body tenant] --> B[Tenant directory: immutable context]
  B --> C{Policy decision point}
  C -- not allowed --> X[Fail closed + audit]
  C -- allow --> D{Regional scheduler: allowed region and tier}
  D -- disallowed region --> X
  D --> E{Pre-call quota}
  E -- over quota --> Q[Queue or reject that tenant only]
  E -- admit --> F[Tenant-aware service]
  F -- missing predicate --> X
  F --> G[Tenant-scoped stores]
  G --> H{Vector retrieval + chunk-tenant check}
  H -- mismatched chunk --> X
  H --> I[Fair LLM inference]
  I --> J{Typed output check}
  J --> K[Audit + usage ledger]
  K --> L[Answer in verified context]
```
<!-- DIAGRAM:walkthrough END -->

### The platform's agent role is narrow

- It hosts **RAG assistants and bounded agents**, not one universal autonomous agent.
- Every prompt, retrieval, tool call, cache hit, output and trace **inherits the same immutable tenant context**.
- An agent's plan is a **proposal that platform policy checks**.
- **Model output can never establish identity or authority.**

### The three other views the source draws

- **Control-plane view:** customer IdP → identity federation → tenant directory → immutable tenant context, and → policy decision point → regional scheduler (allowed region and tier) and per-tenant key selection.
- **Data-plane view (top to bottom):** gateway validates shape and rejects early → authorise by role, tenant, action and region → route to region and tier → admit within concurrency, token and budget quotas → tenant-aware service → tenant-scoped stores, audit event, answer.
  - Missing tenant predicate → **fail closed** with a rejection, a **404** or no result.
  - Each gate runs **before expensive work**.
- **Both planes, every store:** dotted lines carry the immutable context into the gateway and authorisation step. The tenant-aware service fans out to:
  - partitioned database
  - queue with a tenant envelope
  - vector index scoped at ingest and query
  - cache with the tenant in its key
  - audit pipeline (feeding a per-tenant usage ledger and dashboards)
  - fair-queued inference workers
  - namespaced object store
  - plus a "fail closed" branch on a missing predicate.

### What each plane holds

- **Control plane:** central policy definition, regional enforcement, group sync through SCIM, per-tenant retention, quotas, keys, tenant registry, provisioning.
  > **SCIM (System for Cross-domain Identity Management)** = the standard an IdP uses to push user and group changes to other systems. A removal arrives on the **next push**, not instantly.
- **Downstream services never re-derive tenant context.**
- **Data plane:** tenant scope in physical layout and every predicate: database partitions, object namespaces, cache keys, queue envelopes and dead letters, vector ingestion and query, envelope-encryption keys.
- **Inference:** fair queues and reserved lanes where required. **Residency** comes from the scheduler.
- **Monitoring:** p95 per tenant, quota rejections, cost per tenant, cross-tenant retrieval count, isolation tests, failover time.

### If time is short: the compressed whiteboard

- **Control side:** identity federation, tenant directory, policy decision point, key manager, regional scheduler.
- **Data side:** API gateway, tenant-aware services, quota service, one partitioned store, cache, queue and vector index.
- **Plus:** an audit pipeline and the **fail-closed exit** on a missing tenant predicate.

### Components in dependency order

- The order they must exist in, and the order they fail in. **Fail closed** = the request is refused. **Degrade** = service continues with reduced capability.

| Component | Responsibility | Trust boundary | Plane | Fails how |
|---|---|---|---|---|
| **Identity federation** | Authenticate the caller through the customer's IdP; deliver verified claims | External customer boundary to platform boundary | Control | Closed: no verified token, no request |
| **Tenant directory** | Map identity to tenant membership, posture and allowed regions | Platform authority boundary | Control | Closed: unresolved membership is denied |
| **Policy decision point** | Decide whether the action is permitted for this tenant, principal and region | Privileged policy boundary | Control | Closed: no decision, no admission |
| **API gateway** | Admit, shape and route; reject malformed or disallowed traffic early | Edge boundary | Data | Closed on auth, degrades on capacity |
| **Tenant-aware services** | Execute business logic using immutable tenant context only | Service boundary inside the shared platform | Data | Closed on a missing predicate |
| **Partitioned databases and indexes** | Persist tenant-scoped records with tenant-aware keys and predicates | Storage boundary | Data | Closed: the store refuses an unscoped read |
| **Quota service** | Enforce concurrency, token and budget limits per tenant or tier | Shared-resource governance boundary | Control with data-plane hooks | Degrades that tenant only; closed if the quota system is compromised |
| **Per-tenant key manager** | Select or issue tenant-specific encryption context | Key-management boundary | Control | Closed: no key, no read |
| **Regional scheduler** | Place workload into an allowed region and tier | Placement and residency boundary | Control | Closed for sensitive writes; queue or reroute otherwise |
| **Audit pipeline** | Capture immutable tenant-scoped events for investigation and billing | Observability and compliance boundary | Data | Degrades: the action completes, the gap is alerted |

### Three boundaries to point at

1. **Sync/async boundary (after audit).**
   - **Synchronous:** authentication, authorisation, quota admission, region selection.
   - **May be async:** reporting, logging, offline enrichment.
   - Anything that could **cross a trust boundary or consume scarce capacity** is never deferred blindly to a background task.
2. **Systems of record.**
   - Tenant directory → membership. Partitioned database → tenant data. Quota service → usage. Audit pipeline → traceability.
   - A boundary mistake among them is a **security incident**.
   - **Caches** improve latency and are **never the source of truth** for membership or authorisation.
3. **Queues carry tenant identifiers and policy context explicitly.** Backpressure is only safe when the worker knows **which tenant it's slowing down**.

### The MVP

> **MVP (minimum viable product)** = the smallest version real users can rely on.

- One policy service, one gateway, one tenant-aware application tier, one partitioned data store, one quota service, one regional control plane, one audit stream.
- Enough to prove **isolation, performance shaping and regional routing**.
- **Extensions, not prerequisites:** dedicated customer clusters, per-service SLOs, richer workload classification, a more granular policy language.

---

## 6. Derive tenant context once and make it immutable

### Verified identity, never the request body

| Source of tenant | Trust it? | Why |
|---|---|---|
| Signed token, verified claim, server-side session | **Yes** | Can be authenticated and logged |
| Header or JSON field the client sets | **No** (unless a trusted gateway sets it) | Can be spoofed, replayed or forwarded across tenants by accident |

- That one choice governs everything downstream. Row filters, object ownership, cache keys, queue partitions, log redaction and vector-index lookups **all consume the same verified context**.

### The strict dependency order

- **Why each position:** identity must come first; context must become immutable early; policy must run before expensive work; region is a **control-plane decision, not a late optimisation**; audit happens after the action but close to it.

1. **Identity federation** authenticates the human or workload through the customer's IdP.
2. **Tenant directory** maps the principal to tenant membership and allowed deployment posture.
3. **Policy decision point** evaluates principal, action, resource and region together.
4. **API gateway** admits, shapes and routes into the correct service tier.
5. **Tenant-aware services** execute only after receiving immutable context.
6. **Partitioned databases and indexes** carry the tenant key in physical layout and every predicate.
7. **Quota service** tracks concurrency, token and budget limits.
8. **Per-tenant key manager** selects the encryption context for tenant and tier.
9. **Regional scheduler** decides which region and cluster class may serve the request.
10. **Audit pipeline** records tenant-scoped activity.

### Narrate the happy path with a customer reason per step

| Step | Customer reason |
|---|---|
| Authenticate through federation | The customer keeps its own identity source |
| Derive immutable tenant context | One company may have several subsidiaries; the platform must decide which one is acting |
| Authorise against policy | Authorisation must be explainable and centrally governed |
| Route to the allowed region and tier | Location control is part of the product promise |
| Apply quota before inference | Shared must not mean noisy neighbour |
| Read and write only tenant-scoped resources | Isolation |
| Emit a tenant-scoped audit event | Enterprise buyers need traceability |

### The same order as a sequence

- **Happy path:** gateway validates identity → receives immutable context from the directory → "Allow" from the policy decision point → placement decision from the scheduler → "Admit" from the quota service → forwards the request.
- **Failure branch:** the tenant-aware service queries **without a tenant key** → the store rejects it or returns no result → a **failed-access audit event** records the reason → the user gets a **denied** response.
- If your diagram doesn't make the missing-predicate case obvious, **the design is still too vague**.
- The strongest signal is **how you narrate identity, data, state and failure** moving through the diagram, more than the drawing.

### Three production identity problems (none is authorisation)

| Problem | What to do |
|---|---|
| **Token validation** | Check the signature against the IdP's published keys, the issuer, the expiry and the **audience** (issued for this application), before any permission logic |
| **Group mapping** | The customer's Okta or Microsoft Entra ID (formerly Azure AD) groups are the source of truth, mapped into the platform's role vocabulary. That mapping is configuration and **drifts silently** when a group is renamed: alert on renamed groups and mapping drift |
| **Just-in-time provisioning** | Create the first local user record from the token's claims, scoped to the customer, granting the **minimum local role** by default |

- The data model that holds this context is in the tenant context deep dive.

---

## 7. Enforce isolation at seven layers that do not trust each other

### Why one row label isn't enough

- Easy to omit in application code, ad hoc queries, background jobs and admin tools.
- Covers nothing in backups, object storage, search indexes, caches, analytics pipelines or service-to-service authentication.
- So **seven layers enforce independently**: one missed check doesn't become a full breach.

| Layer | What must be true | Enforced rule |
|---|---|---|
| **Row** | Every query includes the tenant predicate; the database enforces it where possible | DB or session policy refuses an unscoped query, with a **non-owner app role** that has neither superuser nor BYPASSRLS; FORCE ROW LEVEL SECURITY also subjects an owner to the policy; app convention alone isn't enough |
| **Object** | Files, blobs and embeddings namespaced or separately authorised by tenant | Blob and embedding namespaces are tenant-scoped |
| **Cache** | Every key includes the tenant ID; a shared cache never returns data with ambiguous authorisation context | Key includes **tenant, permission signature and version**; a cross-tenant hit is an incident |
| **Queue** | Messages never expose payload metadata across tenants, especially in shared dead-letter and retry channels | Envelope and dead-letter path preserve tenant scope |
| **Log** | Logs never expose secrets, raw prompts or cross-tenant identifiers that let someone reconstruct another customer's state | No raw prompt, secret or other tenant's identifiers in shared telemetry |
| **Vector index** | Tenant scoping at ingestion and at query time; semantic search otherwise surfaces neighbouring content | Tenant-scoped at ingestion and search, with a **post-retrieval tenant invariant** |
| **Key** | Tenant-scoped encryption keys with envelope encryption, so one compromise doesn't span the fleet | Raw storage yields only ciphertext; a leaked tenant key opens one tenant, not all; crypto-shredding requires destroying **all recoverable tenant decryption paths** |

### The tenant predicate: the mechanism this case owns

> **RLS (row-level security)** = the database returns only the rows the current session may see.

- **The store itself refuses** to return a row unless the request is already scoped to one tenant.
- RLS does that when **bound to the verified session context**.
- **PostgreSQL precondition:**
  - Use a **non-owner app role** without superuser or BYPASSRLS privilege.
  - FORCE ROW LEVEL SECURITY subjects a table owner to the policy. It **doesn't constrain** superusers or BYPASSRLS roles.
- Isolation then never depends on every engineer remembering `WHERE tenant_id = …`. A future API that forgets the clause **returns nothing**, not another company's data.
- **Partitioning by tenant helps only** if each tenant's partition sits behind its own credentials.

### The same predicate in retrieval and cache

- The predicate is compiled into the **vector-search filter** and into the **cache key** (tenant, permission signature, version).
- The **Enterprise Knowledge Assistant** case's two-layer retrieval pattern applies unchanged:
  - **Layer 1:** the tenant predicate in the search (pre-filter, makes search cheap).
  - **Layer 2:** the post-retrieval invariant `request.tenant_id == chunk.doc_tenant_id` (post-check, makes it authoritative).
- The cross-tenant leak incident (deep dives) shows what happens when layer 2 is skipped.
- Tenant isolation must also extend to **every path that doesn't involve retrieval**.

### Pick a tenancy level and justify it

| Level | What it means | When |
|---|---|---|
| **Shared infrastructure, tenant ID on every row** | One database, one set of tables; every row tagged, every read and write includes the tag | The default: cheapest, fastest to ship |
| **Separate schema or namespace per tenant** | Same cluster; one tenant's tables aren't another's | Stronger isolation without an extra deployment |
| **Dedicated deployment per tenant** | Separate cluster, region and encryption keys | Contracts or risk policy rule out sharing, often in banking and healthcare |

- **Start at level 1** and make that default honest with two follow-ups:
  1. The **database enforces** the tenant, not the application.
  2. Regulated customers get a **named escalation path** from a tagged row to their own keys, region or deployment.
- The tenancy tiers deep dive traces one tenant through each level.

### Per-tenant keys

- **The question they answer:** "what happens if someone gets raw read access to the storage layer?"
- Per-tenant data keys wrapped by a master key → storage access alone yields **only ciphertext**.
- A leaked tenant key opens **one tenant, not the fleet**.
- **Cryptographic erasure** requires destroying every recoverable decryption path, not deleting one wrapped data-key record.
  - A backup containing that wrapped key **can still be decrypted** while its shared wrapping key remains usable.
- **One platform-wide key:** a single leak exposes every customer at once.
- The master key still guards everyone, so it lives in the **KMS (key management service)** and never leaves it.

### Two more principles for the board

- **Least privilege:** each service identity sees only the tenant scope it needs, only for the operation it performs.
- **Blast radius as the design unit:** measure what a failure can reach by tenant, region, workflow and dependency.
- **Negative isolation tests matter more than positive ones.** Prove the wrong tenant **can't read, infer, cache, dequeue or search** another tenant's data.

> **Spoken answer:** "I'd start with shared infrastructure and a tenant id on every record, that's the right default. The filter has to live in the data layer, not in application code: the store should refuse to return a row unless the request is tenant-scoped. For regulated customers I'd escalate to a separate schema or a dedicated region and keys, not just a different tag in the same table."

---

## 8. Meter before the call and share fairly

### Budgets before the call

- Apply quota and budget **before** inference, storage growth or batch fan-out, never after.
- **A budget checked after the call is a bill, not a control**, and here budgets are contractual.
- The **quota service** enforces token, concurrency, burst and monetary limits per tenant or tier.
- The **usage ledger** attributes every request to a tenant.
- Quota alerts fire **before the limit**, not at it.

### Rate limiting and fairness are different problems

| Mechanism | Question it answers | How |
|---|---|---|
| **Rate limit** | May this request proceed at all? | A ceiling on one tenant's own allotment; a **token bucket** per tenant caps rate |
| **Fair queue** | In what order are requests served when workers are busy? | **Weighted fair queuing** across per-tenant queues feeding a shared pool; throughput shared proportionally, not first come, first served |
| **Reserved lanes** | Does a premium tenant's contract survive contention? | Held capacity, without forcing a dedicated cluster |

- **Without fairness**, a large tenant's burst can make a small, well-behaved tenant wait, even though the small tenant **never exceeded any limit**.
- The admission and fairness deep dive traces both with numbers.

### Contain a noisy neighbour in two steps

1. **Per-tenant controls:** quotas, rate limits, concurrency caps, workload classification.
2. **Isolate the expensive parts:** admission control before inference, queue partitioning, reserved capacity for premium tenants, circuit breakers when a tenant goes past its envelope.

- **Noise from a bug** → fast detection and a **kill switch**.
- **Legitimate burst demand** → fairness, **not punishment**.
- **Autoscaling alone doesn't solve it:** it adds capacity without deciding who gets it.

### One tenant's usage is unusually high: diagnose before throttling

- **Segment by:** API key, user, feature, time, model route, prompt version, tokens per request, batch jobs, agent steps.
- **Decide:** healthy adoption, a loop, abuse or a missing quota?
  - Healthy adoption → **capacity planning**.
  - Loops and abuse → **throttle or pause**.

### When to move a customer to dedicated

- When shared tenancy **no longer satisfies risk, performance or operational requirements at acceptable cost**.
- **Triggers:**
  - regulatory residency constraints
  - unusually strict latency SLOs
  - high-value workloads with low tolerance for contention
  - a customer policy demanding a harder boundary
- **Avoid "big customers get dedicated":** define measurable thresholds and an exception review path.

---

## 9. Route by region and keep policy central

### Central definition, regional enforcement

- Regional controls reshape **routing, storage, backup and logging**. Settle early: hard requirement or customer exception?
- **Balanced answer:** central policy definition with regional enforcement, unless residency or availability forces local control.

| Option | Gain | Cost |
|---|---|---|
| **Central control plane** | Consistent policy | Can become a latency and residency problem |
| **Fully regional** | Better locality | Duplication, rollout complexity, policies drifting apart |

### Residency covers every artifact

- The **regional scheduler** places work in an allowed region and tier as a **control-plane decision**.
- A tenant's residency rule includes **data, prompts, outputs, inference traces, logs, backups and derived indexes**. They follow the tenant's policy, not the platform's convenience.
- **Retention is part of the data model:** it attaches to the tenant record or a versioned policy the record references. No service rediscovers policy from scattered flags or brittle configuration.

### Control-plane outage: serious, not always a full outage

- Policy distribution, deployment coordination and config updates may be impaired **while requests still flow**.
- Monitor control-plane health **separately** from the data plane; alert when the **local authority source stops refreshing**.

| During the outage | Action |
|---|---|
| Safe reads with locally held verified policy and preloaded keys | **Keep serving** |
| Sensitive changes | **Fail closed** |
| Non-critical writes | **Queue** where safe, or reroute |
| Irreversible action on stale control state | **Never silently continue** |

- **Recover:** restore the regional controller, reconcile queued changes, confirm sync with the authoritative policy source.
- **Prevent:** design for tolerance of stale control state, cache the minimum policy state locally, rehearse regional failover, keep distinct emergency access paths.

### Export and deletion across regions

- A **tenant inventory and deletion workflow** span every store: relational rows, blobs, embeddings, caches, queues, logs, backups and derived artifacts.
- **Export** assembles a complete package with clear ownership and time bounds.
- **Deletion** is a coordinated job with verification, **named retention exceptions** and an auditable completion record.
- **A database delete alone is not offboarding.**
- Backup deletion follows **retention windows and restore controls**, not ad hoc surgical erasure (the offboarding deep dive explains why).

---

## 10. Fail closed on security, degrade on capacity

### Memorise the pattern, not the table

- **Security defects fail closed:** the request is refused.
- **Capacity pressure degrades:** slower or with less, for the affected tenant only.
- **Metadata leaks quarantine** the affected path and escalate to a human.
- **Control-plane loss** depends on whether local enforcement still holds.

| Scenario | Recommended behaviour | Why |
|---|---|---|
| Missing tenant predicate, or a request routed to a disallowed region | Fail closed immediately; reject, audit and stop the affected path | An unscoped read or write is a security defect, not a transient error |
| Cache key omits tenant ID | Fail closed: disable the path, invalidate affected entries, inspect what was served | A shared cache hit can leak across tenants even when the database is safe |
| Shared queue leaks payload metadata | Fail closed, quarantine the queue, investigate, rotate credentials if needed | Message metadata can reveal customer identity or workflow state |
| One tenant exhausts model quota | Throttle or degrade that tenant only; keep service fair for the rest | Shared capacity should protect neighbours and preserve fairness |
| Regional control-plane outage | Queue, reroute or degrade by dependency criticality | Control-plane loss shouldn't take down data-plane operations if local enforcement still works |
| Key or policy authority unavailable | Fail closed for protected data or actions | No verified key or decision means no safe read or change |
| Vector index surfaces a neighbour's chunk | Fail closed on the post-retrieval tenant invariant; block the response | Usually a tenant filter missing or wrong at query time (as in the leak incident), or chunks ingested without a tenant tag |
| Misrouted regional traffic | Reject at the scheduler; alert; audit the route | Sending protected data to an unauthorised region is a residency breach |

### The drill shape: detect, refuse and log, contain, recover, prevent

- The first five scenarios each have a rehearsed drill in the source tutorial; all share this shape. Worked for **a repository method called without a tenant predicate**:

1. **Detect** through code review, automated tests and runtime alerts on any query reaching a repository without tenant scope. Detection **never depends on a customer ticket**.
2. **Refuse and log** with a security error, **never a silently substituted default tenant**. Log the identity, trace, operation and the fact that scope was missing.
3. **Contain.**
   - Before production: **block the release**.
   - In production: disable the feature path, rotate credentials, freeze logs and traces as evidence.
   - In-flight retries **keep failing closed** rather than retrying into a different scope.
4. **Recover.** Re-run affected requests through the corrected path; verify no cross-tenant result was returned; confirm idempotency keys and replay logs **can't bypass** the fixed check.
5. **Prevent.** A **negative test** that fails if any unscoped repository method is reachable, plus **static linting of query shape**. The unscoped path becomes hard to call, not merely discouraged.

### The cache drill candidates underrate

- Looks harmless because the database stays protected, but a shared cache **replays the wrong tenant's object** if the key misses tenant scope.

| Drill step | Action |
|---|---|
| **Detect** | Instrument key components in metrics and traces |
| **Contain** | Disable the cache path or namespace, invalidate suspect entries, fall back to the source of truth |
| **Recover** | Rebuild from correctly scoped reads; re-check responses served in the affected window |
| **Prevent** | Tenant ID required in every cache-key helper; centralised key construction; a negative test asserting a cross-tenant lookup is a miss |

- If the cache holds authorisation-sensitive material, it's a **security incident, not a performance bug**.

### Production failure behaviour separates a toy from a system

- **Timeouts** tight enough to avoid pile-ups of stale work.
- **Retries only for transient failures**, never for authorisation failures or malformed requests.
- **Idempotency** on writes, billing events and workflow triggers, so a repeated request can't apply twice.
- **Circuit breakers** on dependencies that keep failing.
- **Dead-letter queues** hold poison messages for inspection rather than reprocessing them forever.
- **Human escalation** for policy corruption, suspected isolation failure or ambiguous tenant ownership.
- An honest design says **which failures recover automatically** and which need a human with authority.
- **What breaks first at 10 times:** noisy-neighbour risk and cache churn. Pooled-plus-quotas becomes **pooled-plus-partitioning**, with more dedicated pools and more explicit regional controls.

---

## 11. Gate the release on an adversarial isolation suite

### The suite proves the central promise

- Goal: show the system **fails safely and visibly under attack**, not prove perfection.
- **A single unexplained boundary failure halts promotion.**
- Target for confirmed cross-tenant incidents: **zero**.
- **It tries:** cross-tenant object reads with wrong-tenant IDs, stale-cache hits, replayed tokens, malformed filters, namespace collisions, missing predicates, cross-tenant vector retrieval.

> **SRE (site reliability engineering)** = the team and practice that keeps production running.

| Metric | Good threshold | Bad threshold | Test dataset | Owner |
|---|---|---|---|---|
| **Cross-tenant incident count** | Zero confirmed | Any incident halts promotion | Incident reports and audit-log review | Security / incident commander |
| **Isolation-test pass rate** | Full pass | Any new boundary failure blocks release | Adversarial negative-test suite: cross-tenant object access, stale cache reads, replayed tokens, malformed filters, namespace collisions, missing predicates | Security engineering |
| **Per-tenant p95 latency** | Within SLO per tenant, not in aggregate | Sustained breach | Request telemetry segmented by tenant | SRE |
| **Quota rejection rate** | Low and explainable per tenant class | Mis-sized quotas or poor onboarding | Admission and quota logs | Platform ops + product |
| **Cost per tenant** | Within the band for the tenant class | Above band | Billing mapped to tenant usage | Finance + platform |
| **Regional failover time** | Within the agreed RTO | Recovery exceeds target | Game-day and failover drills | SRE |

### Keep metric layers apart

- **Technical health, model quality, adoption, business outcome** stay separate. Once they blur, you can't tell an engineering problem from a product-fit problem or customer behaviour.
- **Trace a complaint to telemetry in one chain:** "document processing feels slow" → request arrival → quota admission → queue depth → inference duration → retrieval latency → cache hit ratio → regional routing.

### Evidence to hold before launch

- The isolation test deep dive shows the interview-sized test proving one invariant at the API level. Also hold:
- [ ] access logs showing tenant context derived from identity
- [ ] the negative isolation tests
- [ ] role and permission reviews
- [ ] queue and cache namespace checks
- [ ] key-rotation procedures
- [ ] incident runbooks for suspected boundary failures

> **Soundbite:** "The question isn't 'do we have security?' It's 'can we prove the system fails in the right direction, and recover without widening the blast radius?'"

- Every external dependency and irreversible action needs an **explicit failure and recovery policy**.
- **The absence of a policy is itself a policy**, and it usually **fails open**.

---

## 12. Roll out internal tenants first and the dedicated tier last

### Done means adopted and supportable

- Done only when **users adopt it, the workflow improves and the operating team can support it**.
- A staged rollout with measurable gates, named owners and rollback paths answers "when can this be trusted in production?"

| Phase | Owner | Exit criteria | Go / no-go |
|---|---|---|---|
| **1. Onboard internal test tenants** | Platform engineering; security and product review | Authentication, tenant resolution, row-level filtering, storage partitioning and logging work; every access path carries tenant context end to end; every admin action attributable | Stop if identity propagation is inconsistent, tenant data is queryable from the wrong context, or support can't trace a request |
| **2. Run the adversarial isolation suite** | Security engineering; platform engineering fixes | Repeatable negative tests: cross-tenant object access, stale cache reads, replayed tokens, malformed filters, namespace collisions, missing predicates | Passes consistently before any external tenant; one unexplained boundary failure halts promotion |
| **3. Introduce small shared tenants** | Product operations; support and reliability on call | Low-risk customers in the shared tier under conservative quotas and strict monitoring | Continue only if boundaries hold, latency stays in target, and operators explain every incident without guessing |
| **4. Offer a dedicated tier by policy and economics** | Product management + platform operations; finance and security input | A dedicated option for customers whose regulatory, residency, workload or risk profile makes shared a poor fit, as a deliberate policy choice | The team can explain shared versus dedicated, and the cost and support implications of each |

- **Gates between phases:** identity and isolation clean → the suite passes consistently → latency and boundaries hold under real load → dedicated tier.

### The source plan in weeks

| Weeks | Work |
|---|---|
| 0 to 1 | Name stakeholders, the dangerous failure and explicit exclusions |
| 1 to 2 | Internal tenants |
| 2 to 3 | The isolation suite |
| 3 to 4 | Hold promotion until it passes |
| 5 | Low-risk shared tenants under conservative quotas |
| 6 to 8 | Validate boundaries, latency and operator understanding |

- After the pilot, open the dedicated tier **on measurable thresholds**, not for whoever asks loudest.

### Rollout is more than code promotion

- **Canary:** a tiny slice of low-risk traffic first.
- **Rollback:** to the prior configuration **by tenant and region**, with no data loss and no cross-tenant contamination of caches or data.
- **Migration:** moves tenant metadata, quotas and routing with validation at each step.
- **Training:** support and customer-facing teams fluent in the **guarantees and the non-guarantees**.
- **Documentation:** setup, limits, escalation paths, and what a quota error means.
- **Audited admin actions and operator runbooks** are part of delivery, not follow-up work.

### Named ownership

| Owner | Owns |
|---|---|
| Platform engineering | Runtime and the predicates |
| Security | Isolation gates and boundary validation |
| SRE | Service health, failover and its rehearsals |
| Product | Tiering policy |
| Support | First-response triage |

### Keep four kinds of thing apart

- Anything re-implemented per customer is a sign the platform is turning into a **bundle of one-off projects**.

| Kind | What it is | Examples |
|---|---|---|
| **Configuration** | Varies per customer without code | Quotas, region preferences, feature flags, retention, routing policy |
| **Adapters** | Absorb external variance | Identity providers, storage systems, logging sinks, approval workflows |
| **Shared services** | Expensive to rebuild, central to reuse | Tenant registry, policy enforcement, metering, audit, failover orchestration |
| **Core product** | Defines the platform | Isolation, admission, data access boundaries, observability primitives, internal APIs |

### Risk register

| Risk | Owner | Mitigation | Trigger |
|---|---|---|---|
| **Missing tenant predicate** | Platform engineering | Negative tests, code review checklists | Any request reaching a non-tenant-scoped path |
| **Cache bleed** | SRE + platform engineering | Tenant-keyed cache design, namespace validation | Any cache hit crossing tenant boundaries |
| **Misrouted regional traffic** | Infra + security | Region-aware routing rules, deployment checks | A route sending protected data to an unauthorised region |

### Name the failure conditions

- Cost went down but users don't adopt → **not succeeded**.
- Users adopt but support can't operate it → **not succeeded**.
- Fast but unable to prove tenant boundaries → **not succeeded**.

---

## Quick Recall: Lines to Say in the Interview

- "The business result is a cost-efficient shared platform with defensible isolation, plus a dedicated path for the exceptions."
- "200 QPS across 500 tenants looks like 0.4 each, but 20x skew means a few tenants drive the peak."
- "The control plane decides; the data plane enforces."
- "Tenant context comes from verified identity, never the request body, and it is immutable."
- "The store refuses an unscoped read; a forgotten WHERE clause returns nothing."
- "A budget checked after the call is a bill, not a control."
- "Rate limits cap a tenant's own allotment; weighted fair queuing decides order under contention."
- "Security defects fail closed, capacity pressure degrades, metadata leaks quarantine."
- "One unexplained boundary failure halts promotion; the target is zero confirmed cross-tenant incidents."
