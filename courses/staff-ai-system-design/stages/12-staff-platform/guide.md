# Stage 12: Staff-Level Platform Architecture

Four internal teams now copy Alice's supplier workflow, each with its own route configuration and rollout scripts. One copy omits the EU placement pre-check. Stage 11's destination admission still rejects its requests at runtime, so no data leaves the EU, but the team debugs at runtime a failure that a shared deploy-time check would have caught. Another copy changes the model alias without binding evaluation evidence. The platform team needs shared contracts and a migration path that keeps tenant guarantees, while application teams keep control of supplier behaviour.

The team counts, hours, costs, thresholds and schedules are illustrative design inputs. This capstone builds on the authored Stages 1 to 11 and their local test boundaries. It does not turn those fixtures into a deployed platform. Estimated study time: eight to ten hours.

## 1. Understand the Problem

**In this part:**

- Recall what Stage 11 hands over and which guarantees must survive.
- Turn the copied-integration incident into testable acceptance criteria.
- See which seven modules this stage teaches and which ten it only revisits.

### Start From the Actual Stage 11 System

**What you need from earlier stages.** Read [Stage 11](../11-multi-region/guide.html) first. Alice and Tenant B use approved EU cells, self-contained regional copies of the runtime. Tenant C uses its US-home cell. The regional worksheet is not a network deployment.

Carry these guarantees forward unchanged:

- **Request path:** authenticated API roles, bounded fair admission, approved egress, and gateway and model envelopes.
- **Data:** durable results and history, authorised ingestion and search, current version and tombstone checks, immutable caches, and consistency chosen per data class.
- **Execution and release:** durable jobs with worker epochs, recovery of uncertain operations, evaluation and release bundles, approved model artifacts and dataset-to-model lineage.
- **Regional:** home-cell ownership, fenced promotion, each region's authority store with current policy and audit, finite capacity, and cost per successful workflow.

Centralising the platform cannot make prompt text enforce access or repair an unknown provider result. Keep short drafting distinct from grounded policy answering.

```mermaid
flowchart TD
 T[Four app teams: copied route and release scripts] --> C[Approved regional cells: A and B in EU, C in US-home]
 C --> R[Existing runtime roles: request, retrieval, job and serving contracts]
 R --> D[Durable evidence: metadata, sources, audit, evaluation and registry]
```

Before diagram. The capabilities work, but their ownership and integration contracts are duplicated. No evidence justifies replacing every component with a new service.

### Turn the Incident Into Requirements

Assume each of four teams spends 30 engineering hours a month on duplicated infrastructure logic. An adoption candidate is a tenant-scoped app with a named owner, approved cell, evaluated bundle, request budget, retention policy and observable outcome. Success means a new supplier app follows a supported workflow without editing shared runtime code, and an emergency rollback cannot restore a forbidden model or the wrong region.

Acceptance criteria (design and test criteria, not production measurements):

- every onboarded app has an accountable owner and a versioned manifest, the file that declares the app
- every seeded cross-tenant, residency or approval violation rejects
- a lost acknowledgement of a cutover, the recorded switch of an app to its new route, leaves inspectable state
- an injected pre-commit failure changes neither route nor generation, the counter that rises on each route change
- a pilot reconciles per-success cost and shadow outcomes, from a no-effect trial run, before rollout

A one-day onboarding objective would need a later measured pilot.

| Module | Treatment | Depth, evidence, and boundary |
| --- | --- | --- |
| 1.1 Requirements and architecture methodology | Revisited from [Stage 1](../01-mvp/guide.html) | D3: translate supplier and tenant constraints into platform acceptance criteria |
| 1.3 Design documentation and communication | Taught at mapped depth | D3: one-page decision record with evidence ledger and change record, plus a memo section for a named reader |
| 3.3 Distributed architecture patterns | Taught at mapped depth | D2: modular service, cell, event, and control-plane versus data-plane patterns with failure boundaries |
| 11.1 Fine-tuning fundamentals | Revisited from [Stage 10](../10-fine-tuning/guide.html) | D2: an adapter stays conditional on behaviour evidence |
| 11.2 Fine-tuning platform architecture | Revisited from [Stage 10](../10-fine-tuning/guide.html) | D1: model creation is a separate governed workflow behind the platform contract |
| 11.3 Distributed training infrastructure | Revisited from [Stage 10](../10-fine-tuning/guide.html) | D0: reminder only. Training specialisation remains deferred |
| 14.1 Evaluation architecture | Revisited from [Stage 8](../08-evaluation-releases/guide.html) | D3: contract and outcome gates accompany migration comparisons |
| 14.3 Model and data lifecycle infrastructure | Revisited from [Stage 10](../10-fine-tuning/guide.html) | D2: the manifest pins model and data lineage. Retirement follows descendants |
| 15.2 Site reliability engineering (SRE) and production operations | Revisited from [Stage 7](../07-reliability-consistency/guide.html) | D3: regional service level objective (SLO) and runbook ownership continue after centralisation |
| 16.2 Cloud networking and deployment | Revisited from [Stage 11](../11-multi-region/guide.html) | D2: deployment targets respect Stage 11 cell and network boundaries |
| 16.3 Internal AI developer platforms | Taught at mapped depth | D3: versioned app contract, paved workflow, per-cell route authority and a durable migration-controller slice |
| 17.1 AI unit economics | Revisited from [Stage 11](../11-multi-region/guide.html) | D3: per-success cost persists in showback and platform adoption |
| 17.2 Infrastructure capacity planning | Revisited from [Stage 11](../11-multi-region/guide.html) | D2: cell capacity is planned independently of developer onboarding |
| 17.3 Architecture economics | Taught at mapped depth | D3: three-year total cost of ownership (TCO) with dual-run overlap, break-even and sensitivity. Opportunity value stays qualitative |
| 18.1 Architecture decision-making | Taught at mapped depth | D3: weighted options, hard-constraint veto, architecture decision record (ADR) and reversal triggers |
| 18.2 Platform evolution and migration | Taught at mapped depth | D3: inventory, bound shadow evidence, single-writer cutover, rollback with history, and retirement, with fault tests |
| 18.3 Technical leadership through system design | Taught at mapped depth | D3: ownership, review, incident authority, disagreement resolution and a scored capstone defence |

Terms in this table are explained in Part 2. Revisits get a short reminder in [Apply Earlier Decisions to the Platform](#apply-earlier-decisions-to-the-platform).

## 2. Learn and Design

**In this part:**

- Choose a platform abstraction and the four distributed patterns it needs.
- Rank options by weighted score, after vetoing any that break a hard constraint.
- Walk the developer workflow and the change API a team calls.
- Place route authority in each cell, so a control-plane outage stops changes but not service.

**New terms in this stage.**

- **Cutover:** the switch of an app to its new route in one cell, recorded so it can be inspected and reversed.
- **Cohort:** the set of apps or tenants moved together in one migration step.
- **Reversal window:** the agreed period after a cutover in which rollback stays possible.
- **Break-even:** the month when cumulative savings repay the up-front cost of migrating, including any months when old and new paths both run.
- **Replayable projection:** a read view rebuilt from the event log. It may lag behind the authority, so it suits only eventual views, where a short delay changes no decision.

### Choose Abstractions That Preserve Guarantees

**Contract and platform.** A shared application contract says what a team supplies and what the platform promises. An internal developer platform delivers it through templates, APIs, documentation, validation, deployment and support. The first useful version can be a command and a manifest. A portal does not make deployment safe.

**Control plane and data plane.** The control plane checks contracts and publishes desired configuration. Each region's data plane serves customer requests. Do not send prompts through a global controller just to centralise ownership. [Place Route Authority in Each Cell](#place-route-authority-in-each-cell) covers control-plane failure.

| Architecture option | Benefit | Cost and failure | Decision |
| --- | --- | --- | --- |
| Shared library plus templates | Fast adoption. Low service overhead | Version drift, uneven rollout, policy copied into apps | Use for the software development kit (SDK) and schema, not as sole policy enforcement |
| Regional platform services plus versioned contracts | Central enforcement per cell. Independent app workflows | Platform dependency, compatibility and on-call burden | Choose as logical target. Reuse current services |
| One global request service | Fewer centrally managed endpoints | Global blast radius, residency coupling, control-plane dependency | Reject for A and B placement and cell isolation |
| Rewrite every role as a microservice | Independent scaling and team releases where needed | New network and transaction boundaries, more operations and migration risk | Extract only when measured ownership or scale requires it |

**Four patterns, four failures.** Each pattern earns its place on one interaction and must handle one failure. Three terms first:

- **Compare-and-swap (CAS):** Stage 8's conditional write. It succeeds only if the current value still equals the one the writer expected.
- **Outbox:** the [Stage 7](../07-reliability-consistency/guide.html) pattern that commits a change and its event row together, then publishes the event.
- **Showback:** reporting each team's usage cost back to it without billing it.

| Pattern | Stage 12 interaction | When it wins | Failure to handle |
| --- | --- | --- | --- |
| Modular monolith, extract later | Manifest validation inside the existing regional API | One owner and no new network contract | An early split adds a network failure between validating and recording. Extract only for measured ownership or scale |
| Cell | Each region's runtime and route authority | A bad release or outage stays inside one cell | A cell cannot borrow another cell's capacity or authority |
| Event with an idempotent consumer, fed by an outbox | Usage events for showback | Consumers may lag without harm, and a duplicate is dropped by its event ID | The outbox delivers a committed change at least once. It never makes a model call exactly once |
| Command against the authority | Route apply by CAS, after a current policy check | The decision needs the current value | An eventual consumer would act on stale policy or a stale generation |

Try it before revealing: classify each interaction as a command or an event, and give the reason. (1) Apply generation N+1 in a cell. (2) Add a token count to a team's showback. (3) Check that a model approval is current before cutover. (4) Tell dashboards that a cohort moved. (5) Withdraw a dataset so its descendant routes stop.

<details>
<summary>Reveal after answering</summary>

Commands: 1, 3 and 5. Each reads or changes the current authority value, and each can be refused. Events: 2 and 4. They report something that already happened, so a consumer may lag or see a duplicate without changing any decision. Item 5 may emit an event afterwards to notify app owners, but the withdrawal itself is a command.

</details>

**Go deeper:** [Platform investment from field evidence](https://forwarddeployedprep.com/learn/fde-in-the-field/staff-fde-leadership/platform-investment-from-field-evidence) costs repeated rebuilds before proposing a platform. [One platform, many customers](https://forwarddeployedprep.com/learn/fde-case-drills/end-to-end-engagements/one-platform-many-customers) works a case where per-customer forks give way to one core with tenant configuration. [Monoliths, microservices, and the evolution model](https://forwarddeployedprep.com/learn/ai-systems-design/architecture-patterns/monoliths-microservices-and-the-evolution-model) explains when a named pressure justifies extracting a service.

**Veto first, then score.** Residency and current access are hard constraints. An option that breaks one is removed before ranking, whatever its score. Three options are scored. Rewriting every role as a microservice is not scored, because it is an extraction policy that fits under any of them. The scores are assumptions.

| Option | Delivery speed (0.2) | Isolation (0.3) | Operability (0.3) | Evolvability (0.2) | Weighted total |
| --- | --- | --- | --- | --- | --- |
| Shared library plus templates | 5 | 2 | 2 | 2 | 2.6 |
| Regional platform services plus versioned contracts | 3 | 5 | 4 | 4 | 4.1 |
| One global request service (vetoed on residency) | 1 | 1 | 2 | 3 | 1.7 |

The vetoed global service also ranks last, so here the veto changes nothing. The [decision exercise](#decision-exercise-veto-the-top-score-and-write-the-adr) changes a constraint so the veto removes the winner.

**Go deeper:** [Decision records and design reviews](https://forwarddeployedprep.com/learn/forward-deployed/requirements-and-solution-design/decision-records-and-design-reviews) covers what a decision record holds and how to run the review. [Decision framework: picking the simplest architecture that works](https://forwarddeployedprep.com/learn/architecture-synthesis-and-capstone/agentic-rag-architectures-choosing-a-design/decision-framework-picking-the-simplest-architecture-that-works) practises choosing the least complex option that meets the requirement.

### Make the Developer Workflow Concrete

**What a manifest holds.** Schema version, trusted application ID, tenant mapping, owner and on-call, allowed cell, evaluated release bundle, source connector references, purpose and retention, quota and deadline envelopes, secret references and outcome instrumentation.

**Who sees what.** The full manifest stays in the tenant's region. The global control plane sees only its contract part: schema and contract version, and opaque tenant, app and profile IDs, which carry no names or content.

**Requesting is not deciding.** A manifest may request a region or model, but the region's tenant policy decides eligibility. Never accept provider credentials, raw datasets or an arbitrary destination URL.

Developer steps:

1. Create an app from the minimal supplier template and declare its manifest.
2. Run contract checks and the frozen task evaluation.
3. Request sandbox deployment in the approved cell, then inspect validation and reconciliation status.
4. Shadow eligible read-only work. A shadow comparison sends copies of authorised requests to the new route, compares its answers with the current route's, and discards them unseen.
5. Request pilot promotion and observe outcomes.
6. Widen the cohort with a reversible change checked against the route generation.

Tenant-specific behaviour lives in prompts, tools, retrieval configuration and approved adapters, not in forks of the policy service.

```mermaid
flowchart TD
 A[App team contract: versioned manifest, tests and accountable owner] --> M[Regional migration controller: manifests, change records and bound shadow evidence]
 M --> P[Global control plane: contract checks and signed generations on opaque IDs]
 P --> C[Cell route authority: current eligibility and route records in the regional authority store]
 C --> R[Approved regional data plane: identity, jobs, retrieval, serving and budgets]
 R --> E[Durable evidence: history, audit, usage and model lineage]
```

After diagram. The new abstractions wrap existing regional contracts. They do not replace resource authority, result persistence, model release approval or regional promotion fencing.

**The change API.** The regional migration controller serves `POST /v1/apps/{app}/changes` at the tenant's residency hostname.

- **Limits:** a manifest of at most 16 KiB and an operation key of at most 128 characters.
- **Caller:** the verified app owner or a delegated operator, bound to a trusted tenant and app scope.
- **Checks against current server policy:** schema, ownership, approved region and bundle, secret references and bounded budget.
- **Keys:** unique per tenant, app, subject, endpoint and key. A same-key retry returns the persisted change, not a new migration, even if approval was revoked after recording.

| Status | Meaning |
| --- | --- |
| `202 {change_id, state, generation}` | Proposed change committed. Success means recorded intent, not deployed service |
| `400` | Invalid manifest or key |
| `403` | Forbidden region, bundle or owner |
| `404` | App not visible to this caller |
| `409` | Same key with a different canonical payload |
| `429` | Controller admission is full |
| `503` | Policy authority unavailable |

Status reads return the current generation and named blockers. The runnable SQLite slice keeps only tenant, app, owner, region, bundle and budget, scopes keys by tenant, app and key, and trusts its caller. It has no HTTP, real identity, rollout, region or budget enforcement, or remote fencing.

### Place Route Authority in Each Cell

[Stage 11](../11-multi-region/guide.html) gave each tenant region a consensus-replicated authority store for policy, membership and writer ownership: an EU store for Tenants A and B, and Tenant C's equivalent in its US-home cell. Stage 12 adds each app's current and previous route generation to it. Route records never sit in one global table.

The table below shows where each record lives. The global control plane holds no customer content, policy or membership, and it is never authority. A cell applies a new generation in four steps:

1. Pull it and verify the signature. Reject it if unsigned or older than the current one.
2. Check current eligibility (approval, residency and policy) in the cell's own authority store. A signature proves origin, not present permission.
3. Apply it with a CAS on the current generation number, so a request is served under generation N or N+1, never a mix.
4. Keep the last verified generation as last-known-good, and alert after an illustrative staleness bound of 15 minutes.

| Record | Where it lives | Authority? |
| --- | --- | --- |
| Full manifest: owners, tenant mapping, connectors, purpose, retention, secret references | Tenant region, in the migration controller | No. Current policy decides eligibility |
| Change records and shadow evidence | Tenant region, in the migration controller | No. Evidence for review |
| Policy, approvals, and each app's current and previous route generation | Tenant region's authority store | Yes |
| Opaque placement, contract versions and signed generations on opaque IDs | Global control plane | No |
| Generation signing keys | Global control plane | No. A stolen key can propose a route but never authorise one |

**Platform changes are releases too.** Validators, templates and contract versions roll out one cell at a time, starting with a canary cell (the first, closely watched target), behind the same evaluation and rollback gates as an app change.

| Condition | Cell behaviour | Observable signal |
| --- | --- | --- |
| Control plane unreachable | Keep serving last-known-good. Freeze new cutovers | Config age past the staleness bound, and failed pulls |
| Unsigned or older generation arrives | Reject it. Keep the current generation | Signature and ordering rejections |
| Signed generation fails current eligibility (approval revoked after signing, or a stolen key) | Reject it. Keep the current generation | Eligibility rejections of signed generations |
| Cell lags the published generation | Serve its current generation. The control plane waits before the next cohort | Applied versus published generation per cell |
| Emergency rollback during an outage | CAS a new local generation, N+2, carrying N's route, with actor, reason and audit. N must be currently eligible | Rollback audit row and post-incident review |
| Control plane returns after that rollback | Report N+2. Refuse N+1, which is now older. Apply only a generation above N+2 | N+1 marked rolled back for that cell, not lagging. The next publication exceeds every reported generation |
| Platform release breaks the canary cell | Stop the rollout. Other cells keep the old release | Canary contract tests and error budget |

**Go deeper:** [Safe rollouts](https://forwarddeployedprep.com/learn/fde-deploying-in-the-estate/releases-cutover-and-recovery/safe-rollouts) separates deploying from releasing and covers what a rollback can and cannot restore.

### Checkpoint 1: A Portal That Bypasses Runtime Policy

A team can self-serve a deployment but its manifest supplies the final provider URL. Has onboarding become safe?

<details>
<summary>Reveal after answering</summary>

No. Resolve an allowlisted profile from current tenant policy, and reject arbitrary destinations. A convenient control plane cannot replace the regional runtime's current source, audit, release, route and budget checks. Record a denied onboarding attempt without exposing secrets or content.

</details>

## 3. Observe and Experiment

**In this part:**

- Trace one migration from proposal to cutover and rollback.
- Run the six migration phases with a gate and a way back at each.
- Compute TCO with a dual-run overlap and test how sensitive it is.
- Use the lab and its tests to check both the controller and the cost case.

### Request Walkthrough

The [offline walkthrough](guide.html#request-walkthrough) traces migration intent through a controlled route change, including mismatch, revoked-previous-route and control-plane-outage branches.

```mermaid
sequenceDiagram
 participant A as App owner
 participant M as Regional migration controller
 participant S as Shadow comparison
 participant P as Global control plane
 participant D as Cell route authority in the regional authority store
 participant R as Regional runtime
 A->>M: Scoped manifest and stable change key
 M->>M: Validate against current regional policy; record the change
 M->>S: Authorised read-only comparison, no business effects
 S-->>M: Evidence bound to baseline route and generation
 alt Current eligibility and pilot evidence pass
 M->>P: Contract part only: opaque tenant, app and profile IDs
 P->>P: Sign and publish route generation N+1
 D->>P: Pull, verify signature, reject older generations
 D->>D: Check current eligibility; CAS N to N+1; append history
 D-->>A: Inspectable committed generation
 R->>D: Serve under one generation; enforce access and operation identity
 opt Canary fails and the previous route is still eligible
 D->>D: CAS new local generation N+2 carrying N's route, with actor and reason
 D->>P: On reconnect, report N+2; N+1 is marked rolled back
 end
 else Failed evidence or revoked target
 M-->>A: Block; retain current route
 end
```

Migration sequence. CAS prevents stale metadata updates. It does not stop an unfenced old region from writing.

| Step | Responsible component and input | Output and possible failure |
| --- | --- | --- |
| Propose | Regional migration controller receives manifest and key | Durable proposed record in the tenant region. An invalid scope, region or bundle is rejected |
| Compare | Shadow runner receives eligible read-only examples | Evidence appended with its baseline route and generation. Side-effectful work is forbidden |
| Review | App and platform owners inspect evidence and current eligibility | Pilot decision. A low sample, any mismatch or stale evidence blocks |
| Cut over | Cell route authority receives the signed generation, checks current eligibility in its authority store, and holds the expected generation | CAS to the new generation with a history row. An unsigned, older or ineligible generation, or a stale CAS, is rejected |
| Observe | Regional runtime serves existing stable operations | Customer outcome evidence. Old uncertain calls are not replayed |
| Roll back | Operator verifies the previous route is still eligible | New local generation N+2 carrying the previous route, with actor and reason, or an explicit block |

### Migrate in Phases With Reversal Evidence

| Phase and illustrative timebox | Owner | Gate | Reversal or stop |
| --- | --- | --- | --- |
| Week 1: inventory contracts and copied behaviour | Staff engineer plus app leads | Every operation, data class, owner and caller identified | Stop if current guarantees are unknown |
| Week 2: validate manifests and generate plans | Platform team | Invalid scope, region, model and quota requests reject | Keep existing runtime authoritative |
| Week 3: shadow eligible read-only supplier flows | App owner plus security | Bounded test population, no business effects, critical slices match | Stop shadow and keep the evidence |
| Week 4: one app pilot in one approved cell | Release owner and SRE | Current eligibility, capacity and rollback rehearsal | Roll back by a new generation if the old route is eligible |
| Months 2 to 6: expand cohorts while old paths stay live | App leads and platform owner | Outcome and cost agreement, no unresolved unknown effects | Pause adoption. Keep original IDs and data |
| After the last cohort: retire duplicated paths | Platform owner | No traffic on old scripts for one reversal window | Retirement clears the rollback pointer. Going back needs a fresh, gated change |

**Strangler migration.** Route selected new work through the new contract while the old path serves the rest. Keep one authoritative writer and stable operation IDs. Avoid dual writes to two independent result stores, where one can commit while the other fails. An outbox plus a replayable projection is safer where eventual views suffice.

**Schema changes.** Add compatible fields first, migrate readers and writers, verify backfill, then remove old fields after the reversal window. A route rollback cannot undo a destructive schema migration, erase a tombstone or revoke a remote side effect.

**Shadow evidence.** It binds manifest, release bundle, population, evaluator, source policy, time window, and the baseline route and generation. It must not send protected content to an unapproved route, consume unbounded quota or invoke business tools twice. It is append-only, so a later clean report cannot erase a recorded mismatch. If the route changes after the comparison, the evidence is stale and needs a fresh comparison under a new change key.

**How much evidence.** The local gate needs 100 matched examples. Zero mismatches in 100 independent, representative samples bounds the true mismatch rate below about 3% at 95% confidence (the rule of three, 3/100). It is a demonstration gate, not proof of safety.

**Go deeper:** [Migrating live data](https://forwarddeployedprep.com/learn/fde-deploying-in-the-estate/releases-cutover-and-recovery/migrating-live-data) covers shadow traffic and parallel runs where only one system may act. [Cutover and rollback decisions](https://forwarddeployedprep.com/learn/fde-deploying-in-the-estate/releases-cutover-and-recovery/cutover-and-rollback-decisions) covers rollback triggers set in advance and one decision owner. [Golden sets and sample size](https://forwarddeployedprep.com/learn/production-ai/evaluation-and-release-gates/golden-sets-and-sample-size) sizes a set to detect a quality change, a different question from this zero-mismatch bound.

### Calculate Total Cost of Ownership

TCO adds operating cost, migration, support, the overlap while both paths run, and expected change effort over an explicit horizon. Unlike Stage 11's per-success cost, it compares organisational choices. It counts labour and keeps opportunity cost qualitative. Count shared costs the same way in both options, and claim no savings from costs that remain.

Inputs, over three years without discounting:

- **Common serving:** $20,000 a month in both options.
- **Duplicated work:** four teams at 30 hours a month each, at a loaded planning rate of $100 an hour: 120 × $100 = $12,000 a month.
- **Shared platform:** 50 hours a month of operations plus 20 of adoption support, 70 × $100 = $7,000, plus $1,000 of control-plane infrastructure: $8,000 a month.
- **Saving once the old paths retire:** $12,000 − $8,000 = $4,000 a month.
- **Migration:** 600 one-time hours, $60,000.

If the old paths stopped on day one, break-even would be $60,000 ÷ $4,000 = 15 months and the three-year saving $84,000. But in a strangler migration, old duplicated work and the new platform both run while cohorts move. Those months are the dual-run overlap. Assume six.

### Checkpoint 2: Predict the Overlap's Effect

With a six-month overlap and the inputs above, predict the break-even month and the three-year saving before you open the lab.

<details>
<summary>Reveal after answering</summary>

Each overlap month pays the platform's $8,000 without removing the $12,000 of duplicated work. Up-front cost is $60,000 + 6 × $8,000 = $108,000. After month 6, the platform saves $4,000 a month, so it repays $108,000 in 27 more months: break-even at month 33. Three-year totals: independent 36 × $32,000 = $1,152,000. Shared $60,000 + 6 × $40,000 + 30 × $28,000 = $1,140,000. The saving falls from $84,000 to $12,000.

</details>

### Test the Cost Case's Sensitivity

At these inputs, break-even month = 15 + 3 × overlap months, and each overlap month cuts the three-year saving by $12,000.

- A seven-month overlap erases the saving.
- If migration doubles to 1,200 hours, break-even moves to month 48 and the platform costs $48,000 more over three years.
- If support rises from 20 to 60 hours a month, the monthly saving falls to zero and break-even never arrives.

Per-cohort retirement dates, which shorten the overlap, are the strongest lever. Faster customer delivery has opportunity value, but claim it only from measured adoption, incident load and delivery evidence, never an invented revenue figure. The model excludes tax, discounts, financing and revenue. Ask finance which costs are avoidable and which only move between teams.

[ADR-012](../../architecture/decisions/ADR-012-versioned-regional-platform-contracts.md) records the no-overlap figures of 15 months and $84,000. Because accepted ADRs are immutable, [ADR-013](../../architecture/decisions/ADR-013-regional-authority-and-route-generations.md) records the dual-run figures and ADR-012 carries an amendment note.

**Go deeper:** [Baselines, value and ROI](https://forwarddeployedprep.com/learn/forward-deployed/scoping-an-fde-project/baselines-value-and-roi) practises return on investment (ROI) and payback period with stated assumptions, and finds the break-even volume, where this stage's break-even is a month.

### Lab: Is Migration Economically Reversible?

Open the [offline lab](guide.html#lab). Change migration effort (0–1,200 hours), shared operations and support (30–150 hours a month), dual-run overlap (0–12 months) and planning horizon (12–60 months). The other TCO inputs above stay fixed. The lab reports monthly saving after the overlap, up-front cost, break-even month, both horizon TCOs and their difference. Zero or negative savings report no break-even rather than dividing by zero.

The Inputs column lists those four inputs in that order. All values are USD except break-even.

| Preset | Inputs | Net monthly saving | Up-front cost | Break-even month | Independent TCO | Shared TCO | Horizon savings |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Baseline | 600, 70, 6, 36 | 4,000 | 108,000 | 33 | 1,152,000 | 1,140,000 | 12,000 |
| No overlap | 600, 70, 0, 36 | 4,000 | 60,000 | 15 | 1,152,000 | 1,068,000 | 84,000 |
| Costly migration | 1,200, 70, 6, 36 | 4,000 | 168,000 | 48 | 1,152,000 | 1,200,000 | −48,000 |
| Support burden | 600, 110, 6, 36 | 0 | 132,000 | none | 1,152,000 | 1,284,000 | −132,000 |
| Negative savings | 600, 150, 6, 12 | −4,000 | 156,000 | none | 384,000 | 564,000 | −180,000 |

Run from repository root with Python 3.10+ and Node:

```sh
python3 courses/staff-ai-system-design/stages/12-staff-platform/labs/test_platform.py
node courses/staff-ai-system-design/tools/test_simulator.cjs courses/staff-ai-system-design/stages/12-staff-platform
```

**The SQLite controller** stands in for the migration controller's change records and one cell's route record, without signatures, a pull loop or a staleness timer.

- It persists proposal identity and appends shadow reports bound to their route and generation.
- It rejects side-effectful comparison, applies a fixed sample and mismatch floor, and changes route plus generation atomically with a history row.
- `apply()` stands in for a pulled, signed generation. It needs current eligibility and refuses any generation not above the current one.
- Rollback needs actor and reason and writes generation N+2 carrying the previous route, so N+1 is later refused. It clears the previous pointer, so a rollback cannot itself be rolled back. Going forward again needs a fresh, gated change.
- `inspect()` reports change state and the cell's route separately. After a rollback the change still reads `cutover`, while route and generation show what the cell serves.

Fourteen tests cover durable restart, lost acknowledgement, stale generation, stale evidence, mismatch retention, history, inspection after revocation, policy blockers, cross-tenant lookup, rollback eligibility, refusal of a rolled-back generation and injected pre-commit failure. Eligibility booleans stand in for trusted evaluation. The controller never migrates a result row or executes a customer request.

Inject `fail_before_commit=True` at cutover. Expect `injected pre-commit failure`, with route, generation and history unchanged after reopening the database, and a later valid cutover to succeed. After a committed cutover whose acknowledgement is lost, `inspect()` or a same-key proposal returns the persisted state, even after the bundle is revoked. Do not run another cutover with the old generation. Observe stale-update and stale-evidence counts, blocked proposals, shadow mismatch by bounded slice, time in each phase, pilot outcomes, incident burden and cost reconciliation.

### Checkpoint 3: The Previous Route Is Now Forbidden

A canary fails, but the old model's data approval has been revoked. Should rollback ignore current eligibility to restore availability?

<details>
<summary>Reveal after answering</summary>

No. A historical approved pointer is not present permission. Block that rollback, keep unsafe work unavailable, and choose another currently approved route or repair the release. Neither the migration controller nor an incident commander may silently restore a revoked data purpose or wrong-region handling.

</details>

## 4. Think Like a Staff Engineer

**In this part:**

- Apply ten earlier decisions to the platform, each a short reminder that links back ([Apply Earlier Decisions](#apply-earlier-decisions-to-the-platform)).
- Assign one owner per boundary and spot an ownership failure ([Define Ownership](#define-ownership-and-review-authority)).
- Veto the top score and write an ADR and a memo for a named reader ([Decision Exercise](#decision-exercise-veto-the-top-score-and-write-the-adr)).
- Answer five interview questions, from the platform boundary to the whole design in a minute.
- Run the 45-minute capstone defence against its rubric ([Capstone Defence](#capstone-defence-and-verified-coverage)).

### Apply Earlier Decisions to the Platform

**Requirements** ([Stage 1](../01-mvp/guide.html)). Stage 1 turned Alice's need into measurable acceptance criteria before choosing components. Now the customers are four app teams and three tenants, so the criteria cover onboarding, rejected violations and rollback evidence, not only latency.

**Fine-tuning fundamentals** ([Stage 10](../10-fine-tuning/guide.html)). Stage 10 tried an adapter only after prompt, retrieval and schema fixes failed on measured behaviour. A manifest may reference an approved adapter, but the template never offers tuning as a default step.

**Fine-tuning platform architecture** ([Stage 10](../10-fine-tuning/guide.html#design-the-artifact-chain)). Stage 10 created adapters only through Fine-Tuning Jobs, a versioned dataset and a registry approval gate, and Stage 11 kept approvals in the regional authority store. The platform only consumes that workflow: a manifest references a registry-approved adapter digest, the cell rechecks approval before applying a route, and the template never creates or retrains an adapter.

**Distributed training infrastructure** ([Stage 10](../10-fine-tuning/guide.html#distributed-training-at-d0)). Stage 10 kept distributed training at orientation depth, and Stage 11 copied finished adapters by digest. It stays deferred, because no measured training workload justifies multi-accelerator jobs.

**Evaluation architecture** ([Stage 8](../08-evaluation-releases/guide.html)). Stage 8 froze the bundle and dataset that a release gate judged. Shadow evidence applies the same rule to routes: it binds to a baseline generation, and a changed bundle needs fresh evidence.

**Model and data lifecycle** ([Stage 10](../10-fine-tuning/guide.html)). Stage 10 traced each model to its dataset version and recipe. Because manifests pin the bundle, withdrawing a dataset now names every app route that must move before its descendant model retires.

**SRE and production operations** ([Stage 7](../07-reliability-consistency/guide.html)). Stage 7 set latency and reliability budgets and a bounded incident procedure. Centralising contracts does not move regional on-call: the platform owns contract and control-plane availability, and each cell's SRE owner still owns recovery.

**Cloud networking and deployment** ([Stage 11](../11-multi-region/guide.html)). Stage 11 kept private endpoints and controlled egress inside each cell. Templates deploy only inside those boundaries, and a manifest cannot add an endpoint outside them.

**AI unit economics** ([Stage 11](../11-multi-region/guide.html)). Stage 11 priced cost per successful workflow, not per request. Platform showback keeps that denominator, so retries and failed calls stay visible in each team's cost.

**Capacity planning** ([Stage 11](../11-multi-region/guide.html)). Stage 11 sized each cell's request, token and slot capacity. Onboarding an app adds demand, not capacity, so the pilot review checks the target cell's headroom before cutover.

### Define Ownership and Review Authority

| Boundary | Accountable owner | What the owner proves |
| --- | --- | --- |
| Customer task, prompt and tool behaviour, and outcome | App team | Supplier acceptance cases, safe business effects, support escalation |
| Identity, data purpose, policy and exception rules | Security and data owner | Current resource access, retention, approved provider and region constraints |
| Shared API, gateway, fair budgets and manifest compatibility | Platform team | Contract versions, rollout compatibility, operational limits |
| Model datasets, candidate lineage and evaluations | Model operations with app reviewer | Approved examples, reproducible evidence, retirement descendants |
| Regional data durability, promotion and restoration | Database and SRE owner | Writer fencing, watermarks, restore exercises and capacity |
| Architecture decision and migration gates | Named decision owner | Alternatives, dissent, hard constraints, evidence and reversal trigger |

Who decides what:

- The app owner accepts customer behaviour.
- The platform owner accepts contract and capacity changes.
- The security and data owner accepts purpose and isolation.
- The incident commander coordinates an outage.

Keep one named accountable owner per decision, not a committee. In this hypothetical model, hold a weekly pilot review and a monthly cost and capacity review. Emergency changes still record identity, current eligibility, generation, reason and post-incident follow-up.

**SLOs by owner.** An SLO needs a specified population, window and valid outcome. App completion and quality, platform request availability, policy and audit freshness, and recovery exercises each have their own owner and indicator. An exhausted error budget pauses risky rollout under an agreed policy, but never disables authorisation. Agree escalation and support handoffs before an app leaves the pilot.

**An ownership failure.** In the week-4 pilot the canary cell's error rate rises. The app team waits for the platform team to roll back, and the platform team waits for the app owner's call. Nobody acts for 40 minutes. Signal: an open incident with no named commander, and a rollback request with no approver in the audit log. Fix: a runbook line. During a pilot the release owner alone decides rollback, and the incident commander takes over once an incident is declared.

**Go deeper:** [Cross-team ownership and cadence](https://forwarddeployedprep.com/learn/forward-deployed/delivery-stages-and-gates/cross-team-ownership-and-cadence) covers one accountable owner per workstream and matching review frequency to the decision. [Workshops and reviews that decide](https://forwarddeployedprep.com/learn/fde-in-the-field/stakeholder-communication/workshops-and-reviews-that-decide) covers running a review that ends in a written decision.

### Decision Exercise: Veto the Top Score and Write the ADR

Changed constraint: Tenant B's regulator now requires that no record controlling B's processing, even an opaque route generation or the key that signs it, is stored or operated outside the EU. The global control plane runs in the US and holds both. Use the same weights as before: delivery 0.2, isolation 0.3, operability 0.3, evolvability 0.2.

| Option | Delivery | Isolation | Operability | Evolvability |
| --- | --- | --- | --- | --- |
| Shared library plus templates | 5 | 2 | 2 | 2 |
| Regional contracts, one global control plane | 3 | 5 | 4 | 4 |
| Regional contracts, separate EU control plane for EU tenants | 2 | 5 | 3 | 3 |

1. Check each option against the hard constraints (residency including the new rule, and current access in trusted runtime) before computing any score.
2. Compute weighted totals for the options that survive.
3. Write a one-page ADR: context, options, decision, consequences and reversal criteria. Add an evidence ledger that marks each number measured, assumed or proposed, and a change record naming what it supersedes.
4. Write a memo section of at most 150 words for Tenant B's data protection officer.

Rubric. Pass only when every line is observably true:

- Every option gets a pass or veto verdict before any total, and the new residency rule removes the global-control-plane option.
- The weighted arithmetic is shown and the scores are labelled as assumptions.
- The decision names one accountable owner.
- Consequences include one new cost and one new failure mode.
- Each reversal criterion is an observable event or threshold.
- The evidence ledger separates measured, assumed and proposed items and claims no measurement that does not exist.
- The change record supersedes ADR-012 in part without editing it.
- The memo answers the reader's question first, uses no unexplained acronym and stays under 150 words.

<details>
<summary>Reveal after answering</summary>

**Model exercise ADR (unnumbered, not an accepted decision): EU control plane for EU tenants.** Status: proposed. Change record: supersedes ADR-012 in part, for control-plane placement of Tenants A and B only.

**Context.** Tenant B's regulator forbids storing or operating B's control records outside the EU, even opaque ones. Under ADR-012 and ADR-013 the US control plane stores and signs B's route generations (opaque IDs only) and holds the signing keys.

**Options.** Hard constraints first. Templates only: pass, since they add no record outside the EU and Stage 11's runtime still checks current access. One global control plane: veto, since B's route generations and signing keys sit in the US. Separate EU control plane: pass, since B's control records and keys stay in the EU and runtime checks are unchanged. Totals for the survivors: templates 0.2×5 + 0.3×2 + 0.3×2 + 0.2×2 = 2.6, and EU control plane 0.2×2 + 0.3×5 + 0.3×3 + 0.2×3 = 3.4. The vetoed option would have won at 4.1.

**Decision.** Run a second control-plane instance in the EU, with EU-held signing keys, for Tenants A and B. Tenant C stays on the US instance. Cells, runtime checks and migration gates do not change. Owner: the platform owner, with approval from the security and data owner.

**Consequences.** Two control planes to operate and keep on one contract version, and platform releases now pass two canary cells. A new failure mode: the two instances drift to different validator versions. An EU control-plane outage freezes EU changes only.

**Reversal criteria.** Revisit if the regulator accepts EU-held keys on a shared control plane, or if version drift between the instances blocks a release twice in one quarter.

**Evidence ledger.** Measured: none yet. Assumed: scores, weights and the current control plane's US location. Proposed: the EU instance, EU keys and two-canary rollout. Needed before approval: the regulator's written confirmation and a pilot of contract-version sync.

**Memo section for Tenant B's data protection officer.** Your processing records will stay in the EU. Your app settings, approvals and policy are already held only in the EU. Today a US system signs the route records that tell EU servers which approved setup to use. Those records name your apps by reference numbers only, and the US system holds the signing keys. From the pilot onward, an EU-only system will sign them, with keys kept in the EU. Customer content was never in either system, and that does not change. We need your written confirmation that this meets the regulator's rule before the pilot starts.

</details>

**From one page to a full memo.** A full design memo uses the same structure at length: incident and requirements, scope and assumptions, before and after diagrams, options, budgets and TCO, failure and security boundaries, owners, migration gates, reversal criteria and evidence gaps. Keep one factual core and change only the emphasis, never the diagrams: customer effect and staged cost for a product leader, failure and recovery for an SRE, every data copy and authority boundary for a security reviewer.

**Go deeper:** [One design, three audiences](https://forwarddeployedprep.com/learn/fde-in-the-field/stakeholder-communication/one-design-three-audiences) shows how one fact sheet becomes several briefings. [Updates, decision notes and bad news](https://forwarddeployedprep.com/learn/fde-in-the-field/stakeholder-communication/updates-decision-notes-and-bad-news) covers decision notes with a revisit trigger.

| Decision portfolio | Still accepted constraint | Trigger for a new decision |
| --- | --- | --- |
| [ADR-001](../../architecture/decisions/ADR-001-synchronous-mvp.md), [ADR-002](../../architecture/decisions/ADR-002-durable-execution.md) | Commit saved success, durable jobs and unknown-effect recovery | Changed persistence or execution guarantees |
| [ADR-003](../../architecture/decisions/ADR-003-versioned-retrieval.md), [ADR-004](../../architecture/decisions/ADR-004-stateless-scale-and-cache.md) | Current authorised source versions, immutable caches and shared authority | Measured retrieval or persistence bottleneck |
| [ADR-005](../../architecture/decisions/ADR-005-bounded-fair-dispatch.md), [ADR-006](../../architecture/decisions/ADR-006-trusted-enterprise-boundaries.md) | Finite fair budgets and trusted audited disclosure | New isolation or workload policy |
| [ADR-007](../../architecture/decisions/ADR-007-consistency-and-recovery.md), [ADR-008](../../architecture/decisions/ADR-008-versioned-quality-releases.md) | Data-class consistency and version-bound quality releases | Stronger recovery or changed gate evidence |
| [ADR-009](../../architecture/decisions/ADR-009-approved-inference-boundaries.md), [ADR-010](../../architecture/decisions/ADR-010-governed-model-customisation.md) | Approved inference route and governed model lineage | Measured serving or training requirement change |
| [ADR-011](../../architecture/decisions/ADR-011-residency-aware-regional-cells.md), [ADR-012](../../architecture/decisions/ADR-012-versioned-regional-platform-contracts.md), [ADR-013](../../architecture/decisions/ADR-013-regional-authority-and-route-generations.md) | Eligible regional cells and controlled platform adoption | Zero-loss or global-write requirement, control-record residency rule, or failed adoption economics |

Accepted ADRs stay immutable apart from supersession metadata. A new decision records changed assumptions and references the old one.

### Interview 1: Defend the Platform Boundary

**Prompt:** Why centralise configuration but keep request handling regional?

**Spoken answer:** "The recurring incident is inconsistent enforcement across copied app integrations. I would centralise validation and supported contracts while customer data and execution stay inside approved regional cells. Route records live in each cell's authority store. The control plane only signs and publishes generations on opaque IDs. Current policy, audit, budgets and saved operation identity remain runtime checks. A control-plane outage freezes new cutovers. It does not stop authorised regional work, because cells keep their last-known-good generation."

**Trade-off:** contract compatibility and platform on-call replace some duplicated app work.

**Changed constraint:** the control plane is down for two hours during an incident. Can you still roll back? Yes, if the previous route is currently eligible. The cell writes a new local generation, N+2, carrying N's route, with actor and reason in its audit. On reconnect it reports N+2, and because a cell never applies an older generation, the failed N+1 cannot return. New cutovers wait for the control plane.

### Interview 2: Defend the Migration Against Dual Writes

**Prompt:** A reviewer proposes writing every answer to old and new databases for safety.

**Spoken answer:** "I would ask which store is authoritative and what happens when only one write commits. Independent dual writes can fork saved answers and operation keys. I would prefer one writer, additive schema changes, and replayable projections where eventual views suffice. The pilot changes routing with an expected generation and records the old route and a history row atomically. A rollback changes future eligible work. It does not erase uncertain external calls or undo incompatible data migrations."

**Trade-off:** phased compatibility takes longer than a one-time rewrite.

**Changed constraint:** the new schema drops a column the old path still reads. Can you roll back? Not by routing. Stop before cutover and make the change additive, or design an explicit forward-repair path, because a route rollback cannot restore deleted data.

### Interview 3: Defend the Cost Case

**Prompt:** Finance asks when the platform pays back.

**Spoken answer:** "I would show the inputs separately: 120 duplicated hours a month, 70 shared hours, $100 an hour, $1,000 of infrastructure and 600 migration hours. Common serving spend cancels in the comparison but stays in total cost. After migration the platform saves $4,000 a month. The overlap matters most: while cohorts move, duplicated work and platform cost both run. With six overlap months, up-front cost is $108,000, break-even is month 33 and the three-year saving is $12,000. I would validate pilot effort and claim no revenue gain from hypothetical faster delivery."

**Trade-off:** centralisation may improve policy consistency even when labour savings are weak.

**Changed constraint:** finance expects a ten-month overlap. Does the case survive? Not on labour alone. Break-even moves to month 45 and the platform costs $36,000 more over three years. I would shorten the overlap with per-cohort retirement dates, or argue from measured reductions in policy incidents, not from an invented return on investment (ROI).

### Interview 4: Lead a Disagreement

**Prompt:** One senior engineer wants microservices everywhere. Another wants only a shared library.

**Spoken answer:** "I would agree hard constraints first: EU data handling, current access, durable operations and bounded model capacity. Then I would compare each option on delivery, ownership, failure isolation, compatibility and cost. The library helps adoption but cannot be our sole runtime authority. Separate services help only where independent operation has value. I would choose a reversible pilot, record dissent and rejection reasons, name the decision owner and set a measurable revisit trigger."

**Trade-off:** time-boxed alignment still leaves one responsible owner making the decision.

**Changed constraint:** the pilot misses its gate by one mismatch, and the microservice advocate asks to relax the gate. What do you do? Pause the rollout and investigate the mismatch. Gates are agreed before the result. Changing one afterwards needs a new recorded decision with its owner.

### Interview 5: Walk Me Through the Whole Platform

**Prompt:** Defend the complete design, Stages 1 to 12, in about a minute.

**Spoken answer:** "Alice in Tenant A submits a supplier request. An authenticated API commits the answer before reporting success, and long work runs as durable jobs with idempotent operation keys. Retrieval returns only current, authorised source versions. Stateless replicas and immutable caches scale reads, and fair admission protects each tenant. Identity, audit and approved egress live in trusted services, never in the prompt. Unknown outcomes are reconciled, not blindly retried. Releases pass frozen evaluation, and model routes, GPU capacity and any adapter are approved with lineage. Stage 11 placed A and B in EU cells and C in a US cell, each with one fenced writer. Stage 12 adds versioned manifests and a control plane that signs route generations on opaque IDs, while each cell keeps route authority. Migration is a strangler with bound shadow evidence, one owner per decision, and a 33-month break-even under illustrative inputs."

**Trade-off:** every layer keeps its own guarantee, so the design has more owners and contracts than a single service, and each one must be staffed.

**Changed constraint:** a new Tenant D must keep its data in a country the platform does not serve yet. What changes? Add a cell there with its own residency hostname, authority store and three-location quorum, and give D opaque placement in the control plane. Manifests, contracts and migration gates stay the same. The cost is a new cell's capacity reserve, on-call and witness site, and D is not onboarded until its fencing and recovery tests pass.

### Capstone Defence and Verified Coverage

Run a 45-minute review: five minutes for requirements, ten for architecture and request flow, ten for outage, deletion and unknown-outcome challenges, ten for migration and economics, and ten for critique. The reviewer changes one constraint: zero data loss, lost policy authority, revoked old adapter, or double support demand. Record the changed decision, evidence needed, accountable owner and next verification step.

Solo path, without a reviewer: record a two-minute answer per changed constraint, wait a day, score each against the rubric, then compare with the model answers.

Capstone rubric. Pass with at least four of five, and the fifth is mandatory:

1. States which guarantee the changed constraint affects within the first 30 seconds.
2. Names one accountable owner for the new decision, not a group.
3. Names the evidence needed and how it would be observed.
4. Names what stops or reverses the change, and what that reversal cannot undo.
5. Never trades residency or current access for availability.

<details>
<summary>Reveal after answering</summary>

**Zero data loss.** Stage 11's asynchronous copies allow loss within the recovery point objective (RPO). Zero loss for acknowledged answers needs a synchronous commit to a second EU location before success, which adds cross-site latency to every write and lowers availability during a partition. Owner: the database and SRE owner. Evidence: measured commit latency and a failover test with no lost acknowledged write. The route platform does not change, because it cannot create durability.

**Lost policy authority.** If the region's authority store loses its quorum, no current access decision is possible. The cell fails closed for work that needs one, and cutovers and rollbacks freeze because eligibility cannot be checked. Owner: the security and data owner, with the incident commander. Signal: quorum loss and policy freshness age. Restore quorum, and never fall back to a stale replica for revocation.

**Revoked old adapter.** Rollback to any route that uses it is blocked, as in Checkpoint 3. Stage 10 lineage lists every manifest pinned to that adapter. Choose another currently approved route or repair forward. Owner: model operations with each app owner. Evidence: the revocation record and the list of affected routes.

**Double support demand.** Support rises from 20 to 40 hours a month, so the platform costs $10,000 a month and saves $2,000. With a six-month overlap, break-even moves to month 66 and the platform costs $60,000 more over three years. ADR-012's revisit trigger fires. Owner: the platform owner with finance. Options: cut support load with self-service documentation, slow adoption, or justify the platform on measured policy-incident reduction.

</details>

A green local fixture cannot prove a production deployment or distributed-systems implementation. The remaining gaps are concrete:

- real identity and private routing
- a deployed authority store and distributed fencing
- signed route distribution
- crash, power-loss and backup tests
- real brokers and reconciliation
- representative model evaluations
- real training and checkpoint restore
- provider and GPU capacity and invoices
- end-to-end regional recovery
- load and SLO evidence
- external security review, screen-reader assessment and learner assessment

GPU kernels, distributed optimiser implementation, pretraining and machine-unlearning research remain deferred specialisations. Prioritise the first pilot's real integration risks before that optional research track.

## 5. Validate and Carry Forward

**In this part:** Answer six recall questions, rehearse the 60-second card, pass the five exit gates, including the build task, and follow the day 1, 7 and 21 review schedule.

### Recall and Exit Gates

1. **Why can an eventual event consumer not decide whether a cutover is allowed?** It may act on stale policy or a stale generation. A cutover needs the authoritative current value through a CAS and a current eligibility check. Events suit ingestion and usage aggregation.
2. **The top-scoring option breaks a residency rule. What happens to its score?** Nothing. The option is removed before ranking. A score cannot buy back a hard constraint.
3. **What must a one-page ADR contain, and what changes for a non-technical reader?** Context, options, decision, consequences, reversal criteria, and evidence marked measured, assumed or proposed. For a data protection officer, lead with what stays where and what they must approve. Keep the same facts.
4. **A pilot canary degrades and nobody rolls back for 40 minutes. What shows the ownership gap, and what fixes it?** An incident with no commander and a rollback request with no approver. Name the release owner as the pilot's single rollback decider in the runbook.
5. **At the baseline inputs, what does each overlap month do to break-even?** It adds three months: one month of delay, plus $8,000 of extra cost that takes two months of $4,000 savings to repay.
6. **An approval is revoked after the control plane signs generation N+1 but before a cell pulls it. What happens?** The cell's current eligibility check in its own authority store rejects N+1 and keeps N. A signature proves origin, not present permission.

60-second card:

- Start from the incident. Preserve runtime guarantees.
- Versioned contracts and cells.
- Route authority and eligibility checks in each cell. Opaque generations signed centrally.
- Control-plane loss freezes changes, not service.
- Roll back with a newer generation, after rechecking eligibility.
- Veto on hard constraints before scoring.
- Shadow evidence bound to its baseline. Pilot with one writer.
- Count migration, overlap and support.
- Name owners and revisit triggers.

Exit gates for this stage:

- [ ] **Explain.** Give the Interview 5 whole-platform defence in about a minute without notes.
- [ ] **Draw.** From memory, draw the after architecture with the cell route authority, the signed-generation flow and the control-plane outage path.
- [ ] **Defend.** Write the decision-exercise ADR and memo section and pass its rubric. Then compute by hand the break-even for 900 migration hours, 80 shared hours a month and a four-month overlap, and check it in the lab (month 46, and $30,000 more than staying independent over 36 months).
- [ ] **Diagnose.** For "cutover rejected: stale evidence" and for "a cell's applied generation trails the published one past the staleness bound", name the cause, the safe action and the owner.
- [ ] **Build.** Add `retire(tenant, app, generation, window_ended, actor, reason)` to `labs/migration.py`. It succeeds only when `generation` is current, the latest history row is the cutover that created it, and `window_ended` is true (the caller's evidence that one reversal window passed with no old-path traffic). In one transaction it raises the generation by one, keeps the route, clears `previous` so no route rollback remains, and appends a `retire` history row. Expected results:
    - After a cutover to generation 1 and an ended window, the route is unchanged at generation 2 with no previous route.
    - With the window still open, it raises and changes nothing.
    - After a rollback, it raises, because the latest row is a rollback.

    Write those three tests. Then run the fault-injection and lost-acknowledgement tests and explain the persisted state in each.

Review schedule: on day 1, redo Checkpoints 2 and 3 and the recall list without notes. On day 7, rewrite the ADR for another changed constraint, such as double support demand, and rescore it. On day 21, run the full capstone, solo if needed, and give Interview 5 aloud.

### Evidence and Carry Forward

Read the [architecture snapshot](architecture-after.md) and decisions [ADR-012](../../architecture/decisions/ADR-012-versioned-regional-platform-contracts.md) and [ADR-013](../../architecture/decisions/ADR-013-regional-authority-and-route-generations.md). This is the final stage. The next action is the capstone defence and an evidence-led pilot, not a Stage 13. Production integrations and deployment controls here remain proposals.
