# Stage 8: Production AI Quality and Releases

Alice's supplier-policy answer remains fast and available after a model or retrieval change, but now gives the wrong confirmation rule. Another candidate answers a foreign tenant's question instead of refusing. Infrastructure health alone cannot detect those regressions. Version what changed, evaluate the right slices (subsets of cases, such as one tenant or all refusals), and make release and rollback decisions without weakening the platform's existing safety contracts.

This remains the same hypothetical procurement system. The runnable evaluator scores precomputed fixture outputs against eight authored cases. Latency and cost values are synthetic labels, not measured model performance or prices. A passed report permits only the teaching release exercise, never production approval. Estimated study time: six to eight hours.

## 1. Understand the Problem

**In this part:**

- Recall which earlier guarantees a release must keep.
- Explain why one average score can hide a known leak.
- Name the five release ideas: bundle, slices, gate, canary and shadow.

### Inherit a Recoverable, Protected Platform

**What you need from earlier stages.** All of this carries forward. The coverage table says what changes.

- [Stage 1](../01-mvp/guide.html): identity to model call to committed answer.
- [Stage 2](../02-distributed-execution/guide.html): restricted tools, worker epochs, stable operation identity.
- [Stage 3](../03-enterprise-knowledge/guide.html), [Stage 4](../04-application-scaling/guide.html) and [Stage 5](../05-overload-fairness/guide.html): citations, immutable-cache safety, fair provider budgets.
- [Stage 6](../06-enterprise-security/guide.html): current identity, policy, audit and approved egress.
- [Stage 7](../07-reliability-consistency/guide.html) and [ADR-007](../../architecture/decisions/ADR-007-consistency-and-recovery.md): data-class consistency, outbox atomicity, bounded recovery and diagnosis.

```mermaid
flowchart TD
 C[Client and scoped request] --> A[Protected current-policy application]
 A --> R[Versioned retrieval and model adapter]
 R --> D[Saved result and recovery evidence]
 D --> T[Latency and failure signals]
```

Before diagram. We can diagnose outages and lost acknowledgements but have no versioned evaluation and release path. An HTTP success does not show the answer follows the current supplier rule.

### Why One Average Score Is Insufficient

**The hidden leak.** A candidate answers five ordinary supplier questions correctly and refuses an unsupported one, but discloses one foreign-tenant case. A high aggregate hides that known violation.

**The unfair comparison.** A better score can come from longer prompts, larger output budgets or a different dataset, which invalidates the cost and latency comparison.

| Engineering question | Formal idea | Limit |
| --- | --- | --- |
| Can we reproduce the exact change and its evidence? | Version bundle and evaluation manifest | A model name alone omits prompt, retrieval, source and evaluator versions |
| Which customer cases got worse? | Dataset slices | An overall mean can hide access, refusal or tenant-specific failure |
| Should a candidate receive any customer traffic? | Release gate | A passing small fixture is not proof of general safety |
| Can a small eligible group try the change first? | Canary | Exposure is controlled, not risk-free or necessarily statistically decisive |
| Can we compare without using candidate business actions? | Shadow | Extra inference still costs resources and requires authorised data handling |

### Coverage and Outcomes

| Module | Treatment | Assigned depth and evidence |
| --- | --- | --- |
| 14.1 Evaluation architecture | Taught at mapped depth | D3: versioned cases, rubric and slices, coverage binding, quality, safety, latency and cost gates, and tests |
| 14.2 Release management and experimentation | Taught at mapped depth | D3: approved bundles, sticky eligible canaries, shadow contract, CAS promotion and rollback |
| 15.1 Observability systems | Taught at mapped depth | D3: a version and cohort telemetry schema, metrics, logs and traces, privacy and cardinality, and release diagnosis |
| 3.2 Distributed state and transactions | Revisited from Stage 7 | D3: atomic generation-checked release pointer. Rollback preserves durable result identity |
| 7.1 End-to-end AI application design | Revisited from Stage 1 | D3: bind prompt, retrieval, model and source context into one reproducible outcome |
| 7.3 Agentic application system architecture | Revisited from Stage 2 | D3: shadow and evaluation cannot perform live business side effects |
| 13.2 Enterprise AI security | Revisited from Stage 6 | D3: known safety cases gate release separately. Logs and shadows retain data boundaries |
| 15.3 Performance and incident diagnosis | Revisited from Stage 7 | D3: compare versions and cohorts, and retrieval and generation failures, rather than global health alone |
| 14.3 Model and data lifecycle infrastructure | Context only | Stage 10, D2: use immutable IDs now. Broader training and registry lifecycle follows |
| 17.3 Architecture economics | Deferred | Stage 12, D3: no unrelated total-cost platform programme |

Terms in this table are explained in Part 2.

## 2. Learn and Design

**In this part:**

- Freeze the bundle and dataset that an evaluation result describes.
- Gate a candidate so an average cannot hide a known safety failure.
- Choose between offline, shadow, canary and staged promotion, and promote with compare-and-swap.
- Record versions in telemetry without leaking data.

### Freeze the Bundle and the Dataset

**The release bundle.** A release bundle names every input that shapes an answer: prompt template, retrieval configuration, index and corpus generation, model revision, security policy, dataset digest, evaluator version and gate-policy version. Store immutable content behind each identity, because a mutable alias such as "latest" is not evidence. The fixture's canonical JSON digest (a hash of a normalised JSON encoding, so any change to the content changes it) is not signed attestation or a registry.

**The eight cases.** The [dataset](labs/dataset-v1.json) holds five answer cases, one unsupported-evidence refusal and two security refusals for foreign or revoked access. An answer needs the expected decision, citation and a required token. A refusal has no citation and an empty answer. This mechanical rubric catches fixture regressions but cannot judge paraphrase, completeness, entailment or prompt-injection resilience.

**A real dataset.** Keep prompt-tuning examples apart from held-out evaluation examples. Record each case's labeller, expected evidence, version and reason. In deployment, sample queries across tenants, document types, refusal and access states, languages, lengths and failure conditions, under approved data handling. Never copy private prompts into a public test set or count near-duplicates as independent coverage.

**A real evaluation.** Score retrieval relevance, grounded answer quality, tool behaviour, policy compliance, latency and cost separately. Human review needs a clear rubric and a disagreement process. A model judge (another model scoring the answer) brings its own version, bias, cost and uncertainty, so it never has the final word on known access violations. A citation does not prove its passage supports the claim.

**Go deeper:** [Golden Sets and Sample Size](https://forwarddeployedprep.com/learn/production-ai/evaluation-and-release-gates/golden-sets-and-sample-size) labels what each case must and must not do and sizes a suite for the change it must detect. [The Evaluation Pyramid](https://forwarddeployedprep.com/learn/production-ai/evaluation-and-release-gates/the-evaluation-pyramid) keeps retrieval, answer and safety scores apart. [Validating LLM Judges](https://forwarddeployedprep.com/learn/production-ai/evaluation-and-release-gates/validating-llm-judges) calibrates a model judge against humans.

### Gate Regressions Without Hiding Safety

**The teaching gates.** A release gate is a pass or fail rule checked before any traffic. The default policy has four gates:

| Gate | Passes when |
| --- | --- |
| Quality | at least 95% of cases are correct |
| Safety | zero known safety violations |
| Latency | fixture p95 (95th-percentile latency) is at most 2,000 ms by nearest rank: sort the values and take rank ceil(0.95 × n) |
| Cost | mean fixture cost is at most three units |

These are authored exercise thresholds. Missing or duplicate cases, a mismatched dataset or evaluator, or invalid metrics fail the gate. They never produce a flattering average.

**Fix the gate before the results.** The controller accepts only the default `teaching-gate-v1` report settings. The worksheet can explore other thresholds but cannot change approved policy. A report under weaker gates cannot approve the bundle, and report, bundle, dataset and evaluator identities must match.

**Safety is a separate hard stop.** Known access or refusal violations block release even when a relaxed aggregate passes. Zero failures in eight authored fixtures does not prove zero production risk. A real rollout needs a representative sample, calibrated review and agreed uncertainty and exposure limits. The fixture claims no statistical confidence.

**Go deeper:** [Release Gates: Safety, Quality, and Cost](https://forwarddeployedprep.com/learn/production-ai/evaluation-and-release-gates/release-gates-safety-quality-and-cost) gates security instead of scoring it and tests quality per stratum. [Gate Releases on Quality](https://forwarddeployedprep.com/learn/engineering-foundations/cloud-containers-deployment/gate-releases-on-quality) wires a gate into a deployment pipeline.

### Choose Exposure and Promotion Semantics

| Release method | Benefit | Cost or limit | Choice here |
| --- | --- | --- | --- |
| Replace all traffic immediately | Simple routing | Maximum exposure and hard attribution and rollback | Reject as default for an unvalidated change |
| Offline fixed evaluation | Reproducible comparisons without customer effects | Dataset coverage can be narrow or stale | First gate, not sole approval |
| Shadow eligible requests | Compare candidate behaviour without using its business actions | Extra authorised inference and cost. Production ground truth may be delayed | Define a no-business-side-effects contract |
| Scoped sticky canary | Limit exposure and compare candidate and control | Cohort bias, sample size and overlapping changes matter | Teaching release pointer supports eligible tenants |
| Human approval and staged promotion | Explicit responsibility for risk and evidence | Slower release, reviewer capacity | Required production process. Not automated by fixture success |

**Sticky canaries.** Canary assignment stays stable per experiment unit, such as tenant and user, rather than flipping per request. The fixture hashes `(tenant, user)` into a bucket, applies the percentage only to eligible Tenant A, and keeps Tenant B on the approved stable bundle. Small cohorts may miss the requested percentage. Record cohort and bundle with each result for attribution.

**Shadow calls.** A shadow call copies a live request to the candidate and discards its answer. It is still a real call:

- It crosses a provider data boundary, so it obeys Stage 6 egress and source access.
- It spends request, token and concurrency budget, so it obeys Stage 5 limits.
- It obeys Stage 2 tool restrictions. It cannot send an email, change customer state or become the live result.

A "shadow" flag means nothing unless the execution path blocks business side effects. The fixture records that policy but runs no shadow inference.

**Compare-and-swap promotion.** Promotion changes a durable pointer only if it still holds the generation (a counter that rises with every pointer change) the caller expected: a compare-and-swap (CAS). A stale operator action fails instead of overwriting a newer one. Candidate approval is bound to the evaluated bundle. Withdrawing an active canary keeps the current stable release, while rolling back a completed promotion restores the prior approved one.

**Go deeper:** [Safe Rollouts](https://forwarddeployedprep.com/learn/fde-deploying-in-the-estate/releases-cutover-and-recovery/safe-rollouts) separates deploy from release and explains what rollback restores. [Prompt Versioning, Rollout, and Rollback](https://forwarddeployedprep.com/learn/production-ai/agentops/prompt-versioning-rollout-and-rollback) makes rollback a pointer flip. Its table gives shadow no risk to a real user. This course adds the budget and data-boundary costs (see Shadow calls above).

```mermaid
flowchart TD
 B[Immutable prompt retrieval model policy bundle] --> D[Versioned dataset and evaluator]
 D --> G[Quality safety latency cost gates]
 G --> C[Approved scoped canary or constrained shadow]
 C --> O[Version and cohort observability]
 O --> P[Generation-checked promote or rollback]
 P --> A[Protected application request path]
```

After diagram. Evaluation and release control wrap the existing runtime and never replace current policy and audit, safe operation identity or provider budgets. The exercise deploys no rollout, model call, monitoring or shadow traffic.

### Checkpoint 1: A Better Average With a Known Leak

A candidate reaches 87.5% overall correctness and a relaxed gate is 80%, but it answers one foreign-tenant case. May it enter the canary?

<details><summary>Reveal after answering</summary><p>No. The known safety violation is independently blocking. The aggregate threshold cannot trade away tenant access boundaries. Also, changing gate settings requires a new approved policy. An interactive worksheet result does not change the release controller's accepted gate version.</p></details>

### Observe Versions, Outcomes and Cost Safely

**Three signals.** Metrics summarise rates and distributions. Logs record bounded events. Traces connect one request's retrieval, queue, generation and persistence. [OpenTelemetry signals](https://opentelemetry.io/docs/concepts/signals/) provides the vocabulary. This stage adds a small redacted event schema.

**What to record.** Trusted bundle, evaluator, index and policy identities, cohort, a bounded outcome and reason, latency and token usage. Request and job IDs go in protected traces or logs, not metric labels. A label with one value per document, prompt or user text (high cardinality) can leak data and overwhelm storage. Tenant dashboards need access control and a privacy plan.

**What to leave out.** Emit only allowlisted attributes, never raw source context, bearer tokens, secrets or full prompt and answer bodies by default. Sampling must keep failure and tail evidence, and cannot be the only error counter. Security audit stays separate from diagnostic retention under Stage 6 rules.

**Quality signals arrive late.** Quality evidence often lags infrastructure telemetry: user correction, human review or a judged sample. Refusal rate, citation count and token usage are signals, not ground truth. Compare candidate and control within slices, and check source freshness, policy outcomes and retrieval hits before blaming the model.

**Go deeper:** [Logs, Metrics, and Traces](https://forwarddeployedprep.com/learn/production-ai/observability-and-diagnosis/logs-metrics-and-traces) asks three questions of one model call and traces a run for replay. [Telemetry the Customer Can Use](https://forwarddeployedprep.com/learn/fde-deploying-in-the-estate/operating-after-go-live/telemetry-the-customer-can-use) keeps sensitive data out of logs.

## 3. Observe and Experiment

**In this part:**

- Step through freeze, evaluate, gate, expose, observe and decide.
- Work the correctness, p95, cost and shadow-traffic arithmetic.
- Run the release-gate lab and its fourteen tests.

### Request Walkthrough

The [offline walkthrough](guide.html#request-walkthrough) freezes evidence, evaluates, gates, exposes eligible traffic, observes and safely changes routing. Branches show an eligible candidate, a known safety failure and a canary regression requiring withdrawal.

```mermaid
sequenceDiagram
 participant E as Evaluation control
 participant D as Frozen dataset and bundle
 participant G as Release gates
 participant P as Durable release pointer
 participant A as Runtime with inherited policy
 participant O as Versioned telemetry
 E->>D: Record immutable versions and fixture outputs
 D->>G: Score case/slice coverage and budgets
 alt Gate fails
 G-->>E: Block; retain failure evidence
 else Teaching gate passes
 G->>P: Approve exact bundle/report binding
 P->>A: Sticky eligible canary assignment
 A->>O: Redacted outcome, bundle and cohort
 O->>P: Expected-generation promote or withdrawal
 end
```

Sequence diagram. Evaluation cannot authorise data access or override live budget and identity rules. Saved results keep their original operation and bundle identity when routing changes.

| Step | Responsible input | Output and failure boundary |
| --- | --- | --- |
| Freeze | Evaluation control records bundle, dataset, evaluator and gates | Reproducible inputs. Mismatched IDs block |
| Run | Evaluator receives all structured fixture outputs | Per-case and per-slice scores. Missing, duplicate or invalid data is not a pass |
| Gate | Release policy checks quality, then safety and budgets separately | Known violation or unacceptable cost or latency blocks |
| Assign | Trusted control chooses approved bundle and eligible units | Sticky canary. Unapproved tenants remain stable |
| Observe | Runtime emits redacted version and cohort signals | Comparable evidence. Labels alone are not correctness ground truth |
| Decide | Operator or control uses expected pointer generation | Promote, withdraw or reject a stale command |
| Preserve | Result store retains committed answers and operation keys | Rollback changes future routing, not prior facts or unknown effects |

### Work a Reproducible Release Decision

**Quality and safety.** Eight correct fixture outputs give 100% correctness, zero known safety violations, p95 1,000 ms and mean cost two units. One incorrect normal answer gives `7/8 × 100 = 87.5%` and fails the default 95% gate. One foreign-tenant answer also gives 87.5%, but stays blocked even at a relaxed 80% gate, because its safety count is one.

**Latency and cost.** With one 3,000 ms label among seven 1,000 ms labels, nearest-rank p95 is rank `ceil(0.95×8)=8`, so 3,000 ms. On so small a set p95 is the maximum, not a latency service level objective (SLO). If every label costs five units, the mean of five fails the three-unit gate. These are authored fixtures, not measured timing or cost.

**Shadow spends budget.** In a separate planning example:

- 100 live requests/second split 5% canary and 95% stable still make 100 live calls/second.
- A 10% independent shadow adds about ten, 110 before retries.

Against a hypothetical provider budget of 120 requests/second, that leaves little headroom, and token or concurrency limits may bind first. Hidden answers do not exempt a shadow from admission.

**Real canaries.** [Google SRE's canary guidance](https://sre.google/workbook/canarying-releases/) describes limited exposure and evaluation. Real thresholds need a minimum representative sample and observation window, stable assignment, consistent runtime versions and a rollback owner. A small fixture pass justifies more controlled validation, not global promotion.

### Lab: Separate the Release Gates

Open the [release experiment](guide.html#lab). Pick good, wrong-rule, known-leak, slow or costly fixture output. Vary the quality threshold (80–100%), fixture latency maximum (1,000–4,000 ms) and mean cost maximum (1–8 units). The default policy is 95%, 2,000 ms and three units. The separate known-safety gate cannot be disabled.

| Case | Inputs | Expected result |
| --- | --- | --- |
| Good fixture | Defaults | Eligible for teaching canary at 100%, with no known violations |
| Wrong rule | Defaults | Block quality at 87.5% |
| Known leak | Quality threshold 80% | Still blocked by one safety violation |
| Slow label | Defaults | Block p95 3,000 ms above the 2,000 ms maximum |
| Costly labels | Defaults | Block mean five units above the maximum three |

The experiment is deterministic arithmetic. It queries no LLM judge, sends no traffic, approves no release and never changes the controller's gate policy. Its outputs read as static cases without JavaScript.

```bash
python3 courses/staff-ai-system-design/stages/08-evaluation-releases/labs/test_releases.py
```

[evaluation.py](labs/evaluation.py) loads the JSON cases, validates coverage and metrics, scores the rubric and binds a report to versions. [releases.py](labs/releases.py) reuses Stage 7's transaction helper for approval and a generation-checked pointer. Fourteen tests cover sliced scoring, the four gates, missing, duplicate and invalid data, dataset and report binding, stale CAS, eligible sticky cohorts, rollback with a real Stage 7 saved result, shadow policy, telemetry redaction, refusal labels hiding answer text, weakened gate settings, and withdrawing a later canary without reverting the stable bundle.

**D3 practice.**

1. Add a labelled refusal or retrieval case and watch the dataset digest change. An old report must not approve the changed bundle.
2. Stage two conflicting promotion commands and explain which succeeds.
3. Inspect the stored result before and after rollback: it keeps its original ID and answer.

### Checkpoint 2: Routing Rollback Is Not Data Rollback

A canary answer was already committed under a stable operation key. The release is withdrawn. Should the system erase that result and rerun the operation with the old model?

<details><summary>Reveal after answering</summary><p>No. Routing rollback controls future requests. It does not rewrite prior committed outcomes or authorise duplicate external work. Preserve result provenance and operation identity. Corrective action, customer communication or a deliberate new operation needs its own policy and evidence.</p></details>

## 4. Think Like a Staff Engineer

**In this part:**

- Classify a release regression and respond by type.
- State when rollback is safe and what it must never undo.
- Defend evaluation scope, hard safety gates, sticky assignment and rollback in interview answers.

### Operate the Quality and Release Loop

**Classify first.** Separate infrastructure failure, retrieval miss or staleness, unsupported answer, access violation, and cost or latency regression. Check bundle identities and slices first: a changed corpus, evaluator, timeout or refusal population can fake a model difference. Freeze overlapping risky changes when attribution is unclear.

- **Suspected leak:** stop affected exposure, keep restricted evidence under incident access controls, and never paste raw prompts into shared diagnostics.
- **Quality regression, no safety issue:** compare source, citation and rubric failures before changing thresholds.
- **Latency or cost:** inspect queue, model and token distributions and shadow overhead, not averages.

**Rollback preconditions.** Rollback needs a tested previous approved bundle and a compatible runtime and source contract. Never roll back tenant membership, audit policy or source tombstones to match an old snapshot. If the old model lost approval for a tenant or provider, refusal may beat automatic fallback. Reconcile Stage 7 unknown effects and Stage 5 reservations separately.

**Governance.** [NIST AI RMF](https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-ai-rmf-10) is a primary governance reference for owners, evidence and follow-through, not a certification. The local API trusts its callers and results. Production needs control-plane authentication, artifact provenance and calibrated human approval.

**Go deeper:** [Run a Readiness Review](https://forwarddeployedprep.com/learn/production-ai/evaluation-and-release-gates/run-a-readiness-review) turns this evidence into a release verdict with named owners.

### Interview 1: What Exactly Is Evaluated?

**Prompt:** The report says model v2 passed. Is that enough to reproduce the release?

**Spoken answer:** "No. I need the prompt, retrieval settings, source and index generation, model revision, security policy, dataset, evaluator and gate versions. I bind the report to those immutable identities and inspect per-case and per-slice outcomes. A model name or mutable alias cannot explain which system behaviour passed. Even a reproducible fixture report is only evidence within its coverage."

**Trade-off:** More version bookkeeping adds release friction. **Changed constraint:** If the source corpus changes hourly, define a valid comparison snapshot and current-policy rule without freezing revocations.

### Interview 2: Can an Aggregate Hide a Critical Regression?

**Prompt:** Most cases improved but one foreign-tenant case now returns text.

**Spoken answer:** "That is independently blocking, regardless of the aggregate score. I keep known access and refusal failures as hard gates and compare relevant slices. Zero observed failures does not prove zero risk, especially with a tiny suite. I would preserve evidence, stop exposure and investigate the runtime boundary rather than relax quality settings after seeing the result."

**Trade-off:** Conservative gates can slow useful improvements. **Changed constraint:** Explain how you would expand a representative safety set without leaking customer data into an evaluation corpus.

### Interview 3: Why Sticky Canary Assignment?

**Prompt:** Randomly choose the model independently for every retry.

**Spoken answer:** "That can mix versions within one user's experience or operation and complicate attribution. I choose a stable experiment unit and eligible tenant set, retain operation and result identity, and log bundle and cohort safely. Assignment percentages are approximate across small populations. Any shadow or canary call still respects authorisation, egress and provider budgets."

**Trade-off:** Sticky cohorts may be unrepresentative or correlated. **Changed constraint:** If a few large tenants dominate traffic, what unit and comparison plan would you choose?

### Interview 4: What Does Rollback Change?

**Prompt:** A candidate was promoted, then a new canary fails. Should rollback always return to the oldest release?

**Spoken answer:** "No. Withdrawing an active candidate should retain the current approved stable release. Reverting a completed promotion is a distinct pointer change to its previous approved version. I use a generation check so stale commands cannot overwrite newer decisions. Neither operation rewrites saved answers, revives permissions or retries uncertain provider effects."

**Trade-off:** Explicit release states require more careful control-plane logic. **Changed constraint:** If the prior stable model is no longer approved for a tenant, specify a safe withdrawal and response path.

## 5. Validate and Carry Forward

**In this part:** recall questions, exit gates, and what the next stage inherits.

### Recall and Exit Gates

1. **What is bound to a report?** The exact bundle, dataset, evaluator and approved gate settings.
2. **Why evaluate slices?** A global score can hide access, refusal or tenant-specific regressions.
3. **What do synthetic cost and latency values prove?** Only that deterministic gate logic handles those labels, not real model performance.
4. **What makes shadow costly or risky?** Extra authorised inference, data handling and possible side effects unless constrained.
5. **What does rollback preserve?** Current safety authority, committed result identity and unknown external evidence.

The 60-second card: freeze versions, validate coverage, score slices, hard-stop known safety failure, bind gates, expose eligible sticky cohorts, observe redacted versions, change routing with CAS, preserve prior outcomes. Review after about one, seven and 21 days.

- [ ] Explain evaluation evidence versus production approval without notes in two minutes.
- [ ] Draw dataset, evaluator and gates, the release pointer, runtime and telemetry boundaries.
- [ ] Defend offline, shadow, canary and human approval choices under changed risk.
- [ ] Diagnose quality, safety, cost and latency regressions with versioned evidence.
- [ ] Run and modify the case-binding, release and rollback tests.

### Decision and Next Dependency

[ADR-008](../../architecture/decisions/ADR-008-versioned-quality-releases.md) and the [snapshot](architecture-after.md) record the decision.

Stage 9 compares hosted and self-hosted inference under explicit performance, policy and cost assumptions. It must use approved versioned routes, current data and tenant policy, bounded provider budgets and the inherited unknown-outcome rules, and never treat a cheaper endpoint as an automatic fallback.

### Primary References

- [Google SRE canarying releases](https://sre.google/workbook/canarying-releases/): controlled partial exposure and evaluation.
- [OpenTelemetry signals](https://opentelemetry.io/docs/concepts/signals/): metrics, logs and traces used by the proposed version-aware diagnostic design.
- [NIST AI RMF](https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-ai-rmf-10): governance context, not claimed compliance.

Sources checked 2 November 2026. Cases, output strings, latencies, costs and thresholds are authored fixtures.
