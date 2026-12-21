# Stage 0: Enterprise Use Case and Target Architecture

Alice, a procurement analyst in Tenant A, needs to answer a supplier question using current internal policy, draft a reply, and reopen the saved result. A tenant is one customer organisation with its own users, policy, data and resource budget. Other employees and tenants need the same workflow with their own permissions, documents, budgets and approved processing regions. The twelve stages build the platform that supports this journey.

Read this orientation before Stage 1. Estimated study time: 25 to 35 minutes, including the walkthrough and recall questions. You do not need to understand every component yet. Stage 0 previews the destination. Stage 1 still starts with no system and builds the smallest useful drafting path. The enterprise case is hypothetical: requirements and numbers are teaching assumptions, and production integrations remain unverified.

## 1. Understand the Problem

**In this part:**

- Name the people the platform serves and what each needs.
- Tell apart the three paths in Alice's supplier workflow.
- State the target's functional and non-functional requirements.
- Plan your route through the twelve stages.

### The Customer and the People Using the Platform

Employees need approved AI tools that keep confidential documents out of unmanaged services. The course follows one supplier workflow on a shared, multi-tenant Enterprise AI Platform. Terms used in the tables below:

- **Lineage**: which data and recipe produced a model.
- **Immutable bundle**: a fixed, versioned set of prompt, retrieval and model settings.
- **Canary**: a new version that gets a small share of real traffic first.
- **Regional cell**: a self-contained copy of the request and data services in one geography.

| Person or team | Job in the supplier workflow | Required outcome |
| --- | --- | --- |
| Alice, enterprise user in Tenant A | Ask what confirmation is needed before promising a delivery date. Prepare a supplier reply | A permitted, cited policy answer and a saved draft |
| Another employee in Tenant A | Use the same application with a different document permission set | Shared infrastructure does not expose Alice's private history or restricted evidence |
| Tenant B and Tenant C | Run their own supplier-assistance workflows | Separate customer data and fair access to finite shared capacity |
| Tenant administrator and data owner | Connect approved sources and manage access, retention, and data purpose | Updated and deleted documents do not remain usable through stale indexes |
| Application team | Configure the supplier task, prompts, approved tools, and acceptance cases | Change behaviour through reviewed contracts rather than copied policy code |
| Release approver and model operations | Compare candidate prompts, retrieval settings, models, or adapters | Promote only a version with matching quality, safety, and lineage evidence |
| Platform and operations teams | Run shared services, budgets, regional recovery, and support | Diagnose failures, control cost, and preserve customer guarantees |

**Go deeper:** [Tenant Isolation Levels](https://forwarddeployedprep.com/learn/production-ai/security-tenancy-prompt-injection/tenant-isolation-levels) compares ways a shared platform keeps tenants apart, and when a regulated customer needs a stronger level.

### One Complete Customer Story

Alice asks, "What confirmation do we need before promising a supplier delivery date?" The source policy says written confirmation is required. She should get that rule with its exact source version and passage, then prepare a reply. She reviews it herself. Emailing the supplier is out of scope.

Three paths, each with its own completion contract:

1. **Drafting from approved supplied text** needs no document search.
2. **Answering from enterprise policy** needs current, authorised evidence.
3. **Preparing or indexing a long document** needs durable background execution, so a browser disconnect does not lose accepted work.

```mermaid
flowchart LR
 A[Alice: supplier question] --> M[Manually find and copy policy text]
 M --> T[Unmanaged drafting tool]
 T --> S[Manually save and review reply]
```

Starting diagram. Text alternative: today Alice copies policy by hand into a drafting tool that cannot see permission changes, source versions or the approved model route, then saves the draft herself. No platform exists yet.

### Functional Requirements for the Destination

| Requirement | What the target system does | Where the design grows |
| --- | --- | --- |
| Authenticated drafting and saved history | Accept approved text, generate a draft, commit it, and let its owner reopen it | Stages 1 and 6 |
| Long-running work | Persist accepted jobs, bound retries, and inspect failures or uncertain effects | Stage 2 |
| Enterprise knowledge | Ingest changing sources, publish versioned passages, and retrieve current permitted evidence | Stages 3 and 6 |
| Shared service at higher demand | Scale the application while bounding requests, tokens, queues, and tenant shares | Stages 4 and 5 |
| Recoverable operations | Preserve operation identity and distinguish committed, stale, failed, and unknown outcomes | Stage 7 |
| Controlled AI changes | Evaluate task and safety slices. Approve immutable bundles. Canary and roll back eligible routes | Stage 8 |
| Model choice | Select an approved hosted route or assess a justified self-hosted alternative | Stage 9 |
| Governed custom behaviour | Compare prompting and retrieval with a bounded tuning trial. Track data-to-model lineage | Stage 10 |
| Approved regional service | Keep data and processing inside tenant policy. Recover only to an eligible regional cell | Stage 11 |
| Reusable internal platform | Onboard applications through versioned contracts with named owners and controlled migration | Stage 12 |

### Non-Functional Requirements and Planning Targets

The numbers are workload scenarios from different stages, not measurements of one deployment. Four terms first:

- **p95** (95th percentile): the latency threshold met by 95% of the defined measured population.
- **Recovery point objective (RPO)**: the acceptable data-loss window.
- **Recovery time objective (RTO)**: the acceptable restoration interval.
- **Egress**: data leaving the platform, such as a prompt sent to a hosted provider.

| Requirement or assumption | Illustrative target or rule | Source and limit |
| --- | --- | --- |
| Pilot demand and latency | One active pilot user, 200 requests per eight-hour day, brief 0.5 requests/second peak. Healthy p95 below five seconds | [Stage 1](../01-mvp/guide.html). A proposed target, not a measured service |
| Result durability | A completed saved-success response follows committed answer and history state | [Stage 1](../01-mvp/guide.html). The provider is outside the database transaction |
| Isolation and current access | Trusted services enforce tenant, user, resource access, approved egress, and audit | [Stage 6](../06-enterprise-security/guide.html). Model text cannot grant permission |
| Overload | Bound queues and independent request, token and concurrency budgets. Apply explicit tenant shares | [Stage 5](../05-overload-fairness/guide.html). Scheduling cannot create provider capacity |
| Custom behaviour gate | At least 196 of 200 frozen schema cases pass, with zero known safety violations | [Stage 10](../10-fine-tuning/guide.html). Supplied fixture counts do not prove real model safety |
| Regional recovery | A and B content stays in approved EU cells. C has a US home. Assumed RPO ≤60 seconds and RTO ≤600 seconds | [Stage 11](../11-multi-region/guide.html). Unavailable authority or unsafe promotion can miss the target |
| Recovery capacity scenario | Combined A and B peak of 60 requests/second, 1,000 tokens/request, and two-second active slots | [Stage 11](../11-multi-region/guide.html). Plan app replicas, token budget, and slots separately |
| Economics | Count failed attempts, idle reserve, storage, networking, and operating labour per successful workflow | [Stages 11](../11-multi-region/guide.html) and [12](../12-staff-platform/guide.html). Prices and savings are assumptions |

A regional switch is complete only when permitted customer work succeeds, not when a route changes.

**Go deeper:** [Define Working With SLIs and SLOs](https://forwarddeployedprep.com/learn/production-ai/observability-and-diagnosis/define-working-with-slis-and-slos) shows how a latency target like this p95 is defined and measured.

### How to Read This Course

Each stage adds one change that a new customer pressure forces. Read the stages in order, because each starts from the system the previous stage built:

| Stage | The question it answers |
| --- | --- |
| [Stage 1: Build the MVP](../01-mvp/guide.html) | How does Alice get a saved draft from supplied text that only she can reopen? |
| [Stage 2: Distributed Execution](../02-distributed-execution/guide.html) | How does long work survive a closed browser or a crashed worker? |
| [Stage 3: Enterprise Knowledge](../03-enterprise-knowledge/guide.html) | How does Alice get an answer from current policy she is allowed to read? |
| [Stage 4: Scale the Application](../04-application-scaling/guide.html) | What changes when one application instance or data path is no longer enough? |
| [Stage 5: Handle Overload and Fair Scheduling](../05-overload-fairness/guide.html) | How do Tenants A, B and C share finite model capacity fairly? |
| [Stage 6: Enterprise Security](../06-enterprise-security/guide.html) | How are enterprise identity, isolation and data handling enforced on every request? |
| [Stage 7: Reliability and Consistency](../07-reliability-consistency/guide.html) | What does the platform report when a crash, stale copy or lost response hits mid-request? |
| [Stage 8: Production AI Quality and Releases](../08-evaluation-releases/guide.html) | How do you change a prompt or model without hurting supplier outcomes? |
| [Stage 9: Inference and GPU Infrastructure](../09-inference-gpu/guide.html) | When is an approved hosted model enough, and when is self-hosting worth comparing? |
| [Stage 10: Fine-Tuning and Model Customization](../10-fine-tuning/guide.html) | When is a governed tuning trial justified, and how is it controlled? |
| [Stage 11: Global Multi-Region Platform](../11-multi-region/guide.html) | How does data stay in approved regions while service still recovers from an outage? |
| [Stage 12: Staff-Level Platform Architecture](../12-staff-platform/guide.html) | How do several application teams reuse the platform safely? |

Every stage has the same five parts: understand the problem, learn and design, observe and experiment, think like a Staff engineer, then validate and carry forward. Each part opens with an "In this part" list.

**Depth tags.** Each topic has a target depth:

- **D3**: explain it, choose between designs, build a representative slice, observe its failure and mitigate it.
- **D2**: explain it, place it in the architecture and complete a small design exercise.
- **D1**: explain its purpose, its boundary, one example and one limitation.
- **D0**: a short orientation, with a link for specialists.

Each stage records its main design choice in an **architecture decision record (ADR)**: a one-page note of a design choice and its reasons.

**"Go deeper" links are optional.** They point to lessons elsewhere on this site, or to official documentation, that cover a topic in more depth. The stage page alone is enough to pass its exit gates.

**What can wait for a second pass:**

- the "Go deeper" links
- each lab's extension exercise, such as changing a setting and predicting which test fails
- the "changed constraint" follow-up under each interview question
- the reminders to review a stage again after a day, a week and three weeks

## 2. Learn and Design

**In this part:**

- Name the four paths of the target architecture.
- Say what each boundary is responsible for, and what it must not claim.
- Explain how regional cells keep tenant data in approved places.
- Decide who controls access: trusted code, never the model.

### The End-to-End Target Architecture

The destination has four connected paths:

1. **Customer requests**, from Alice's question to a saved answer.
2. **Document ingestion**, from source documents to versioned, searchable passages.
3. **Quality and model changes**, which evaluate candidates before release.
4. **Platform and regional control**, the control plane. It holds configuration, never customer prompts.

A box is a logical responsibility, not a separate service, vendor, broker or GPU deployment. Three names recur on every page:

- **Identity/Policy Service**: turns a verified login into a trusted tenant and user scope.
- **Admission**: decides whether to accept new work now, given finite capacity.
- **Model Gateway**: the one internal path to every approved model, enforcing route, budget and configuration.

```mermaid
flowchart TB
 U[Enterprise User: Client] --> IN[Regional API Gateway]
 subgraph CELL[One tenant-approved regional data boundary]
 IN --> ID[Identity/Policy Service]
 ID --> AD[Admission and fair budgets]
 AD --> APP[AI App Service]
 APP --> RET[Authorised retrieval]
 RET --> IDX[Search Index]
 RET --> META[Metadata DB: current versions and permissions]
 RET --> OBJ[Immutable source passages and bounded cache]
 APP --> MG[Model Gateway: approved bundle and route]
 MG --> GPU[Optional self-hosted serving and GPU Pool]
 APP --> HIST[Durable operation and result/history state]
 ING[Document Ingestion: Queue and Workers]
 ING --> OBJ
 ING --> META
 ING --> IDX
 DATA[Approved dataset versions] --> FT[Fine-Tuning Jobs and checkpoints]
 FT --> REG[Model Registry: immutable candidate]
 REG --> EV[Evaluation Service and trusted approval]
 EV --> REL[Versioned release bundle]
 REL --> MG
 APP --> OBS[Audit, Telemetry and usage evidence]
 MG --> OBS
 end
 SRC[Approved enterprise sources] -->|Approved source events| ING
 MG --> HOST[Approved hosted provider: external processing boundary]
 CTRL[Platform control: manifest and placement policy] -. eligible configuration .-> IN
 CTRL -. reviewed desired state .-> REL
```

Target diagram. Text alternative: a request passes identity, policy and admission, gathers authorised evidence, calls an approved model through Model Gateway, and commits its result. Ingestion keeps versioned sources and index current. Evaluation and optional training supply approved releases. Platform control configures eligible regions. A hosted provider is an external boundary needing its own geography and handling checks.

**Unknown outcomes are held.** This course retries automatically only failures known to have happened before the call ran. A call with an unknown outcome is held for reconciliation, and only a confirmed failure may run again, under the same operation key.

The [offline architecture map](guide.html#target-map) highlights each stage's roles and works without JavaScript.

**Go deeper:** [Enterprise AI Assistant: Integration Layers at Scale](https://forwarddeployedprep.com/learn/ai-systems-design/classic-ai-designs/enterprise-ai-assistant-integration-layers-at-scale) walks one request through a similar assistant, identity first. [What a Model Gateway Owns](https://forwarddeployedprep.com/learn/production-ai/scaling-and-reliability/what-a-model-gateway-owns) lists the gateway's duties. Its resilience controls retry timeouts and fall back to another model, which this course does not do after an unknown outcome.

### What Each Boundary Is Responsible For

| Boundary | Components | Why it exists and what it must not claim |
| --- | --- | --- |
| Identity and ingress | Client, API Gateway, Identity/Policy Service | Verify the caller and trusted tenant scope. A claimed tenant header or prompt is insufficient |
| Admission and execution | Bounded admission, fair scheduler, AI App Service | Protect finite request, token and slot capacity and execute the task. More app replicas do not remove downstream limits |
| Enterprise evidence | Document Ingestion, Queue, Workers, source objects, Metadata DB, Search Index, immutable cache | Turn source changes into retrievable passages while checking current versions, deletion, and access before disclosure |
| Model execution | Model Gateway, approved hosted adapter, optional self-hosted engine and GPU Pool | Resolve an approved compatible route and bounded request. Spare GPUs do not authorise retrying unknown remote work |
| Durable outcomes | Operation records, saved results and history, job state | Persist identity and known completion. Missing or processing state does not prove that an external call never happened |
| Quality and model lifecycle | Evaluation Service, release bundle, dataset versions, Fine-Tuning Jobs, Model Registry | Bind evidence to a specific candidate. Successful training is not deployment approval |
| Operations | Audit, Telemetry, usage evidence | Trace decisions, detect failures, and reconcile spend. Raw confidential prompts do not belong in unrestricted logs |
| Platform and regions | Versioned app manifests, placement policy, regional cells, migration controller | Reuse contracts and constrain placement and cutover. Historical configuration is not current authorisation |

**One database, several boxes.** The Metadata DB is the logical relational authority. History and policy are drawn apart to show different guarantees, not separate databases. Durable jobs can start as a database-backed queue.

### Regions and Trust Boundaries

Each region has one **writer**, the copy allowed to accept changes. Before the EU secondary takes over, the old writer must be **fenced**: provably stopped from writing again. The diagram shows where that check sits.

```mermaid
flowchart LR
 P[Trusted placement directory: no customer content] --> E[EU-primary: Tenant A and B]
 P --> U[US-home: Tenant C]
 E -->|EU-only asynchronous copies| S[EU-secondary: recovery target]
 S --> G[Promotion gate: fence, current policy, audit, artifacts, lag and capacity]
```

Regional diagram. Text alternative: A and B use EU cells, C its US cell. A trusted placement directory holds only opaque placement data and copies no A or B prompts or documents into the US cell. The EU secondary becomes a writer only after exclusive ownership and current eligibility are verified. Copies are asynchronous, so recent acknowledged work can be missing after a switch, within the assumed recovery window. A missing row does not prove the work never ran, so the platform must not send it again blindly.

### Checkpoint: Does the Model Decide Access?

A restricted supplier pricing note is the best search hit. May the platform send it to the model and ask the model to hide it from Alice?

<details>
<summary>Reveal after answering</summary>

No. Trusted retrieval and current policy must stop the restricted content before model disclosure. Search relevance does not establish permission, and a model instruction cannot repair an unauthorised data transfer.

</details>

**Go deeper:** [Why Access Control Shapes Enterprise RAG](https://forwarddeployedprep.com/learn/production-ai/enterprise-rag-in-production/why-access-control-shapes-enterprise-rag) shows why filtering after retrieval fails.

## 3. Observe and Experiment

**In this part:**

- Trace Alice's request through seven steps, including its blocked and uncertain branches.
- Connect the supporting flows (documents, releases, customisation, outages, new apps) to that request.
- Size tokens, active slots and app replicas separately.
- Handle a lost saved acknowledgement without a blind retry.

### Follow Alice's Request From Start to Finish

The [interactive walkthrough](guide.html#request-walkthrough) adds step controls and the blocked and uncertain branches. It explains a request, and runs no model or simulator.

```mermaid
sequenceDiagram
 participant C as Alice and Client
 participant G as Regional API Gateway
 participant P as Current identity and policy
 participant A as AI App Service and operation store
 participant R as Authorised retrieval
 participant M as Model Gateway
 participant H as Saved history
 C->>G: Supplier question and stable operation key
 G->>P: Verify caller, tenant and allowed region
 G->>A: Admit bounded work under trusted scope
 A->>R: Resolve current permitted source versions
 alt No permitted current evidence
 R-->>A: No permitted current evidence
 A-->>C: Refuse grounded answer; no restricted context sent
 else Permitted evidence and approved route
 A->>M: Approved bundle, bounded context and fresh budget grant
 alt Known result and successful final commit
 M-->>A: Answer and original bundle identity
 A->>H: Commit answer with original source references
 A-->>C: Saved-success result and citation
 else Provider outcome unknown or final commit fails
 A-->>C: Inspectable incomplete or unknown state; no blind retry
 end
 end
```

Sequence diagram. The full target also rechecks resource access and audits protected disclosure. A duplicate of a completed request keeps the original answer and bundle, and revalidates its original evidence before replaying it. Releases affect future operations, never saved facts.

| Step | Responsible component | Input and resulting state | Failure or boundary to remember |
| --- | --- | --- | --- |
| 1. Identify and place | API Gateway and Identity/Policy Service | Verified principal and trusted tenant resolve an allowed regional ingress | Reject spoofed scope or wrong-region processing before protected data crosses the boundary |
| 2. Inspect and admit | AI App Service, operation store, admission | Stable tenant, user and key identify new work or a duplicate. Queues and deadlines are bounded | A conflicting payload is rejected. A duplicate is inspection or replay, not a new model attempt |
| 3. Gather evidence | Retrieval with current policy and Metadata DB | Read current permitted versioned passages, such as `supplier-policy:v1:c0` | Deleted, stale, or forbidden content cannot enter model context. No evidence means no grounded policy answer |
| 4. Select and reserve | Model Gateway, approved release and shared budget guard | Bind model, route and configuration, and reserve finite request, token and slot capacity before dispatch | An unapproved or unavailable route does not become eligible because another endpoint is healthy |
| 5. Generate | Approved serving adapter | Send permitted context and bounded output request through the approved provider path | A lost response can mean the provider already executed and charged. Do not automatically call another model |
| 6. Commit | Operation and result store | Save known answer, original bundle, and source references before saved success | A failed final write cannot acknowledge a completed saved result |
| 7. Reopen and observe | Scoped history, current policy, audit and Telemetry | Alice reopens the permitted result. Operations correlate outcome and usage evidence | Another tenant cannot read it. Protected replay may be blocked after original-source access is revoked |

**A good answer** says Alice needs written supplier confirmation before promising a delivery date, cites the exact passage, and drafts a request for it. A valid schema never licenses an invented date. A citation identifies evidence, and only evaluation checks the answer follows it.

### The Supporting Flows That Make This Possible

Four terms for the table below:

- A **tombstone** records a deletion, so a late older update cannot bring the document back.
- A **manifest** is an app's declared configuration.
- A **shadow** run copies live requests to a candidate and discards its answers.
- A **cutover** switches traffic from the old path to the new one.

| Flow | End-to-end path | Connection to Alice's request |
| --- | --- | --- |
| Document change | Approved source event, then durable ingestion job, then bounded parser and extractor, then immutable versioned passages, then current metadata or tombstone, then published index | Supplies current permitted evidence. A deletion or newer version must invalidate old visibility even if cached text remains |
| Prompt or model release | Frozen task and safety cases, then immutable prompt, retriever and model configuration, then bound evaluation report, then trusted approval, then eligible canary, then controlled release pointer | Supplies the specific approved behaviour bundle used by new requests. Rollback keeps current access and saved-result identity |
| Optional customisation | Separately approved training data, then immutable dataset splits, then pinned base and recipe, then training and checkpoints, then candidate registry, then evaluation and approval, then existing serving gate | Attempts to improve stable behaviour after simpler options fail. It does not replace retrieval for changing facts or permissions |
| Regional outage | Detect failure, then fence old writer, then check allowed destination, current policy and audit, then verify copies, artifacts and capacity, then promote once, then reconcile uncertain operations | Restores only eligible service. If no allowed region is safe, return unavailable rather than route A and B content to C's US cell |
| New internal application | Named app owner, then versioned manifest, then contract checks, then eligible read-only shadow, then pilot, then generation-checked cutover, then observe, then eligible reversal | Reuses the supplier platform while the app team still owns task behaviour and outcomes |

**Go deeper:** [Permission-Aware Ingestion](https://forwarddeployedprep.com/learn/production-ai/enterprise-rag-in-production/permission-aware-ingestion) follows the document-change flow, including revocation.

### A Capacity Preview With Correct Units

Stage 11's recovery scenario, not a new benchmark, sizes each limit in its own unit:

1. **Tokens.** At 60 requests/second and 1,000 budgeted tokens/request, demand is 60 × 1,000 × 60 = 3.6 million tokens/minute.
2. **Active slots.** An active slot is one model call that may still be running, and the provider caps how many run at once. At two assumed active seconds per request, the steady-state estimate is 60 × 2 = 120.
3. **App replicas.** One replica supports an assumed 20 requests/second. Planning at 70% utilisation gives 14 requests/second each, so ceil(60/14) = 5 replicas.

More replicas cannot fix a provider quota below the token budget. Database and search capacity, request and token quotas, active slots and ready model capacity are separate limits for later stages.

**Go deeper:** [Capacity, Latency, and Cost at Scale](https://forwarddeployedprep.com/learn/production-ai/scaling-and-reliability/capacity-latency-and-cost-at-scale) sizes concurrency with Little's Law: work in progress equals arrival rate times time in the system.

### Checkpoint: The Saved Acknowledgement Was Lost

The model returned an answer, but Alice's browser did not receive saved success. Should she submit a new key and switch providers?

<details>
<summary>Reveal after answering</summary>

Inspect the original operation using its stable scoped identity. If the answer committed, return the existing permitted result. If the remote outcome or final commit is uncertain, preserve that state and reconcile it. A new key or provider can duplicate work and cost without resolving the original outcome.

</details>

**Go deeper:** [Idempotent Writes and Long-running Jobs](https://forwarddeployedprep.com/learn/engineering-foundations/apis-and-backend/idempotent-writes-and-long-running-jobs) explains why a timeout is an unknown outcome and how a stable key makes a retry safe. Unlike this course, it lets an expired in-progress key be retried.

## 4. Think Like a Staff Engineer

**In this part:**

- Separate what the course runs from what it only proposes.
- Keep configuration and customer data on separate paths.
- Carry five failure questions into every stage.
- Explain the whole design in one breath.

### What the Course Builds, Proposes, and Defers

| Evidence level | What exists in this learning workspace | What it does not establish |
| --- | --- | --- |
| Executable local slices | Python and SQLite exercises for persistence, jobs, source versions, policy and budgets, release and gateway controls, and migration metadata. Deterministic browser worksheets | A deployed end-to-end enterprise platform or production identity or network service |
| Target architecture and decisions | Regional service boundaries, approved serving alternatives, governed training lifecycle, recovery and platform operating model | Actual GPUs, model training, provider processing geography, distributed writer fencing, cloud recovery or measured service objectives |
| Deferred specialisations | Distributed training is D0 context. GPU internals, pretraining and machine-unlearning research are optional specialist work | Missing first-priority production integration evidence cannot be replaced by studying more advanced theory |

**Optional paths.** Self-hosted inference and fine-tuning are conditional, and no model is claimed trained. Start with a hosted adapter, prompts and retrieval. Add infrastructure only when a requirement forces it.

**Configuration and execution stay separate.** Global control validates the desired app, placement and release state. Regional services handle protected requests and data. A control-plane outage can freeze changes while an eligible regional runtime keeps running. An unavailable policy or mandatory audit service still blocks protected disclosure.

### Failure Questions to Carry Into Every Stage

| Changed condition | Customer-visible consequence | Required response |
| --- | --- | --- |
| Tenant A floods the provider | B and C wait or time out despite healthy app replicas | Bound admission and queues. Reserve shared budgets and preserve tenant shares |
| A policy document changes or is deleted | An old passage might answer Alice incorrectly or expose revoked material | Preserve version and tombstone authority and recheck current policy before disclosure |
| A new model is worse on escalation cases | Fast technically valid responses give bad supplier advice | Block or withdraw the candidate using version-bound quality and safety evidence |
| A region fails after accepting work | Copied history may be behind and the original provider effect may be unknown | Fence ownership, validate eligible recovery, and hold ambiguous operations |
| A previous route loses data approval | A convenient rollback would restore forbidden processing | Re-evaluate current eligibility. Use a permitted alternative or remain unavailable |

**Explaining the whole design.** Start with Alice's outcome, then trace the boundaries: "I verify her tenant and region, obtain only current permitted policy, call an approved bounded model route, and commit the answer before saved success. Ingestion keeps evidence current. Evaluation governs changes. Platform and regional controls preserve those guarantees as usage grows."

## 5. Validate and Carry Forward

**In this part:** locate each stage's change in the target, answer five recall questions and find the sources behind this overview.

### How the Twelve Stages Reach This Destination

| Stage | Pressure that earns the next change | What to locate in the target architecture |
| --- | --- | --- |
| [Stage 1](../01-mvp/guide.html): Build the MVP | Alice needs a saved draft from supplied text | API, hosted-model adapter, trusted scope, Metadata DB and history |
| [Stage 2](../02-distributed-execution/guide.html): Distributed Execution | Long work outlives an interactive request or worker | Durable jobs, Queue, Workers, epochs (ownership counters that stop a stale worker) and uncertain-effect inspection |
| [Stage 3](../03-enterprise-knowledge/guide.html): Enterprise Knowledge | Supplied text cannot answer from changing internal policy | Document Ingestion, source versions, Search Index and authorised context |
| [Stage 4](../04-application-scaling/guide.html): Scale the Application | One application instance or data path becomes a bottleneck | Stateless replicas, shared authority and bounded immutable caches |
| [Stage 5](../05-overload-fairness/guide.html): Handle Overload and Fair Scheduling | One tenant consumes finite shared provider capacity | Bounded admission and queues, fair scheduling and request, token and slot budgets |
| [Stage 6](../06-enterprise-security/guide.html): Enterprise Security | Enterprise identity, isolation and data handling become explicit | Identity/Policy Service, current resource checks, audit and approved egress |
| [Stage 7](../07-reliability-consistency/guide.html): Reliability and Consistency | Crashes, stale replicas and lost responses break naive retries | Consistency by data class, durable operation evidence and recovery |
| [Stage 8](../08-evaluation-releases/guide.html): Production AI Quality and Releases | A behaviour change regresses supplier outcomes | Evaluation Service, immutable bundles, approval, canary and rollback |
| [Stage 9](../09-inference-gpu/guide.html): Inference and GPU Infrastructure | Serving cost, latency or data-path constraints need comparison | Model Gateway, approved providers, optional self-hosted engine and GPU Pool |
| [Stage 10](../10-fine-tuning/guide.html): Fine-Tuning and Model Customization | Stable behaviour misses justify a governed challenger | Dataset versions, Fine-Tuning Jobs, checkpoints and Model Registry |
| [Stage 11](../11-multi-region/guide.html): Global Multi-Region Platform | Residency and regional recovery change placement and economics | Eligible regional cells, replication, fencing, capacity and usage evidence |
| [Stage 12](../12-staff-platform/guide.html): Staff-Level Platform Architecture | Several app teams duplicate risky integration work | Versioned manifests, shared contracts, ownership, migration and total cost |

### Recall Before Starting Stage 1

1. What is the customer's complete outcome? Alice gets a permitted current policy answer, prepares a supplier reply, and reopens its committed saved result.
2. Why are drafting, grounded answering, and document preparation different paths? They need supplied text, current authorised evidence, and durable background progress respectively.
3. Which four paths form the target? Customer requests, document ingestion, quality and model lifecycle, and platform and regional control.
4. What must stay true as the system grows? Trusted current access, tenant boundaries, bounded capacity, approved releases and routes, and honest durable outcome reporting.
5. Must you build every target component in Stage 1? No. Build the smallest saved-draft path and use each later requirement to justify the next change.

Without notes, use the HTML map to locate a component, trace Alice's request aloud, and explain one blocked or uncertain outcome. Each stage's exit gates assess production ownership.

Continue to [Stage 1: Build the MVP](../01-mvp/guide.html). When a later stage adds a component, return here and find its place in the request flow.

### Source and Verification Record

This orientation synthesises the actual [Stage 1](../01-mvp/guide.html), [Stage 3](../03-enterprise-knowledge/guide.html), [Stage 5](../05-overload-fairness/guide.html), [Stage 6](../06-enterprise-security/guide.html), [Stage 7](../07-reliability-consistency/guide.html), [Stage 8](../08-evaluation-releases/guide.html), [Stage 9](../09-inference-gpu/guide.html), [Stage 10](../10-fine-tuning/guide.html), [Stage 11](../11-multi-region/guide.html), and [Stage 12](../12-staff-platform/guide.html) artifacts. See the [latest accepted architecture](../../architecture/current-system.md), [ADR portfolio](../12-staff-platform/guide.html#decision-exercise-veto-the-top-score-and-write-the-adr), [curriculum map](../../progress/curriculum-map.json), and [actual coverage](../../progress/coverage-status.csv).

The [orientation plan](stage-plan.md), [state](stage-state.json), and [validation report](validation.md) record scope and checks. Stage 0 does not change the accepted architecture or imply that the target system is deployed.
