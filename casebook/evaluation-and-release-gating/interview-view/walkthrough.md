# Evaluation and Release Gating — Design Walkthrough (Interview Format)

> **The goal:** a shared gate that compares a pinned candidate with a pinned baseline and returns pass, block or hold, with evidence for quality, safety, latency and cost.

## 30-Second Cheat Sheet

- **Restate as a release decision:** "can this change ship?" has an owner, a threshold and a record. "What are the scores?" is a dashboard question.
- **Size it:** 30 apps × 20 candidates/day × 5,000 cases = **3M executions/day**, **6–15M calls/day**, **278–694 calls/s** in a six-hour window.
- **Control plane decides, data plane executes.** A noisy runner can't make policy nondeterministic.
- **Δ against a pinned baseline** for quality, judged on a **lower bound**; absolute floors for safety, p95 latency and cost.
- **Critical slices pass on their own**, with a minimum slice size.
- **The grader is release logic:** versioned, calibrated against humans, advisory until agreement holds.
- **Fail closed on evidence, degrade on dashboards:** missing evidence blocks, thin evidence holds.
- **Roll out on one application first**, and measure the gate itself (coverage, escape rate, agreement, run time, cost, flakiness).

> **Opening line (source's version):** "I'd frame this as a controlled decision process rather than a dashboard: compare a candidate against a pinned baseline, detect quality, safety, latency and cost regressions, and record the evidence behind the decision."

---

## 1. Restate the Ask as a Release Decision

### The customer's sentence

- "We need one platform that lets **30 AI applications** decide whether prompt, model, retrieval, or tool changes are safe to release."
- **Your first job:** restate it without smuggling in a design.
  - "What are the scores?" is a **dashboard question**.
  - "Can this change ship?" is a **release question**, with an owner, a threshold and a record.
- **The goal** is to make quality, safety, latency and cost regressions **visible before and after deployment**. The platform is the means.

### Weak vs strong restatement

| Restatement | Why it's weak or strong |
|---|---|
| **Weak:** "Build an evaluation dashboard with test runs, scorecards, and approvals." | Feature-first. Never pins a baseline, never says what blocks a release, never names who may override |
| **Strong:** "Build a release-gating system that helps teams compare a candidate AI change against the current baseline, detect quality, safety, latency, and cost regressions, and record the evidence behind a release decision." | Keeps the outcome in view. A dashboard becomes one possible interface to a controlled decision process |

- **In one sentence:** a shared platform for 30 AI applications that makes a controlled **pass, block or hold** decision against a **pinned production baseline**, with evidence for quality, safety, latency and cost.

### Four stakeholders, four questions

- Blur them together and you get a system that is technically impressive and **unusable in operation**.

| Stakeholder | The question they hire the platform to answer |
|---|---|
| **AI application engineer** | "Did my change worsen behaviour?" |
| **Domain evaluator** | "What should I score and why?" |
| **Safety lead** | "Is this release safe enough for the risk profile?" |
| **Release manager** | "Can I approve this with evidence?" |

### The decision contract

> **Decision contract** = the rules that define what each outcome means. **Artifact lineage** = a record of exactly which versions produced a result.

- The **shared platform** supplies artifact lineage, execution and evidence. **Each application** owns its rubric and thresholds.
- **Pass** needs a named policy, a pinned baseline and a complete, validated run.
- **Block** means a known limit failed, or required evidence is unavailable.
- **Hold** means the evidence is too thin or too disputed to decide either way.
- **Override** is allowed only for an authorised owner. Every override records **who and why**.

> **Soundbite:** "I'd frame this as a controlled decision process rather than a dashboard: compare a candidate against a pinned baseline, detect quality, safety, latency and cost regressions, and record the evidence behind the decision."

---

## 2. Ask the Questions That Change the Design

- A discovery question earns its time only when **the answer changes the design**.

### Interview-guide questions

| Question to ask | What it's really asking | What you then decide |
|---|---|---|
| Which applications are critical, and what counts as a release? | Is changing a prompt on the refund bot a "release" that must pass the suite? | **Suite tiers and per-app policies** |
| Who owns labels, rubrics, review and override authority? | Can an engineer override a safety fail, or only the risk owner? | **Trusted evidence and who may decide** |
| What is the release window and acceptable evaluation spend? | Do we have 20 minutes and $200 per candidate, or overnight and unlimited? | **Workers and suite schedule** |
| Which traces contain PII, secrets or proprietary prompts? | Can eval logs contain a customer SSN from a test ticket? | **Redaction, retention, tenant access** |
| Which regressions must block automatically versus hold for review? | If groundedness drops 2%, is that an automatic block or a meeting? | **Thresholds and confidence bands** |
| How are post-release failures fed back into tests? | When prod invents a policy, does that case join the golden set before the next ship? | **How the suite stays current** |

> **PII** = personally identifiable information (name, email, account number). **SSN** = a United States social security number, the classic example. If a test ticket can carry one, eval logs need **redaction, retention limits and tenant-scoped access**.

### The six-question discovery tree (ask in order; each answer narrows the next)

| # | Question | What the answer decides |
|---|---|---|
| 1 | Which application types are in scope, and which are safety- or revenue-critical? | Whether a failed check blocks or warns; whether human review is mandatory |
| 2 | Are we gating only pre-release changes, or also monitoring live releases? | Offline suites only, or shadow traffic, canaries and sampled production too |
| 3 | What labels exist today, who reviews hard cases, and how often do they disagree? | Deterministic scoring, model graders or human routing; disagreement kept as a signal |
| 4 | How frequently do teams release, and what confidence level is required to ship? | Fast smoke gates versus slow, rich review |
| 5 | What parts of a trace are sensitive, and what must be redacted or isolated? | Redaction, tenant isolation, retention, who may inspect failures |
| 6 | What regression threshold blocks a release versus only opening a review? | Whether the gate is credible at all |

### Two more from the answer key

- **What counts as a release?**
- **Who may override a failed gate, and how is that override recorded?**
- Both have structural consequences:
  - An **audited override** forces immutable records and role-based access controls.
  - **Shared evaluation data** forces tenancy boundaries between applications.

### When the interviewer stays vague

- **Protect the riskiest assumption:** block uncertain, high-impact changes and escalate them to a human.
- For a high-impact application, a **false pass** (shipping a harmful change) is more dangerous than a **false block**, which only delays a good one.

---

## 3. State Requirements as Testable Constraints

- A requirement that can't fail a test is a **preference**.
  - "A fast gate" is a preference.
  - "p95 run duration under 20 minutes in the release window" is a **constraint**.
  - Only constraints shape the architecture.

> **p95** = the duration that 95% of runs finish within.

### Functional requirements

- **Pin** candidate artifacts: prompt, model, retrieval, tool and policy.
- **Select** versioned suites and rubrics.
- **Run** deterministic and model-based checks.
- **Compare** against the pinned production baseline.
- **Gate** critical slices and the four outcome dimensions separately.
- **Route** uncertain or disputed cases to humans.
- **Record** decisions, owners and overrides.
- **Sample** production failures into a reviewed test pipeline.

### MoSCoW: six must-haves (the smallest trustworthy first release)

> **MoSCoW** = must, should, could, won't.

1. A release owner submits a candidate; the platform compares it to a pinned baseline and returns **pass, block or hold with evidence**.
2. Datasets, prompts, models, tools and graders are **versioned**. Versioning is the only way to reproduce a decision later.
3. **Both deterministic and probabilistic** evaluations run. Some checks must be stable; others depend on rubric judgement.
4. Every candidate is compared with a **pinned production baseline**, never reported only as an absolute score.
5. Release policies are **enforced per application**. That turns analysis into action.
6. **Human review** is supported, and **reviewer disagreement is recorded as a first-class signal**, not discarded as noise.

### Should-haves (once the gate is trusted)

- **Privacy-safe production failures** sampled back into future suites, so the test set evolves with the product.
- **Online sampling** of live or shadow traffic after rollout.
- **Latency and cost gates** beside quality and safety.

### Six things fenced out of the first version

- Automated fine-tuning or prompt optimisation.
- A full legal or compliance sign-off workflow.
- Open-ended notebook experimentation (it weakens reproducibility).
- Every metric for every application on day one.
- Cross-tenant sharing of datasets or graders.
- Custom visualisation of every trace field.
- **And don't assume one universal rubric.**

### Compact non-functional targets (interview guide)

| Requirement | Example target / constraint |
|---|---|
| **Latency** | p95 release evaluation within ~20 minutes |
| **Reproducibility** | Same artifacts, same suite, same decision |
| **Security** | Tenant isolation; sandboxed runners |
| **Trust** | Calibrated graders; fail closed when evidence is missing |
| **Cost** | Bounded eval spend |
| **Scale (illustrative)** | 30 apps × 20 candidates/day × 5,000 cases = 3M executions/day; 2–5 calls each ⇒ 6–15M calls/day. Six-hour window ≈ 278–694 calls/s (~112–278 workers at 2.5 calls/s). Tier suites; shared elastic pool with tenant quotas |

### Constraints stated so a test can fail them (full design)

| Constraint | Stated so it can be tested |
|---|---|
| **Latency** | Gate finishes inside the release window. p95 past about 20 minutes (the target I'd set) turns a gate into a blocker |
| **Availability** | Peak matters more than average. Thirty teams releasing in the same business hour can overwhelm a daily-average design |
| **Reproducibility** | Same dataset, prompt version, model version, tool config and grader version recreate the same evaluation context |
| **Lineage** | Every result traces back to its inputs and version history |
| **Statistical honesty** | No overstating tiny differences, no cherry-picked runs, no treating noisy scores as precise |
| **Security** | The sandboxed runner is hostile-adjacent: timeouts, egress limits, secrets scoping, per-run concurrency caps |
| **Isolation** | One application's traces, labels and evaluations never leak into another tenant's workspace |
| **Reliability** | Fail closed when evidence is missing. Never approve on an incomplete or unvalidated run |
| **Cost** | At roughly 3,000,000 executions a day, tier the suites. If every release costs a fortune, teams route around the gate |

### Give every requirement an owner

- A requirement with **no owning component** means the design is incomplete.

| Requirement | Component responsibility |
|---|---|
| Version datasets, prompts, models, tools, graders | Registry and immutable version store |
| Run deterministic and probabilistic evaluations | Evaluation runner and scoring service |
| Compare candidates with production baselines | Baseline comparator and diff engine |
| Support human review and disagreement | Review queue, adjudication workflow, audit log |
| Enforce release policies | Policy engine and release gate |
| Sample privacy-safe production failures into future tests | Trace ingestion, redaction, curation pipeline |
| Reproducible runs | Run manifests, locked versions, execution logs |
| Grader and dataset lineage | Provenance graph and metadata store |
| Statistically honest comparisons | Reporting layer with uncertainty-aware summaries |
| Tenant and data isolation | Authz boundaries, workspace partitioning, encryption controls |

> **Spoken answer:** "Functionally, pin the candidate, run the suite versus the live baseline, then pass, block or hold. Non-functionally, about 20 minutes, reproducible, fail closed, and humans own overrides."

---

## 4. Size the Gate Against the Release Window

- The whiteboard sketch (queue, workers, results database, dashboard) **works at average load and fails when the release train tightens**. Sizing turns the sketch into a design.

### The arithmetic, step by step

1. **30 applications × 20 candidate releases a day = 600 candidate evaluations a day.** "30 apps" isn't the unit.
2. **× 5,000 test cases each = 3,000,000 test-case executions a day.**
3. **Calls per case:** 2–3 at minimum, 3–5 more realistically. Across 2 to 5 → roughly **6,000,000–15,000,000** model or evaluator calls a day.

### Spread over a day it's modest; packed into a window it isn't

| Window | Calls/sec needed | Approx. workers at 2.5 calls/sec each | Practical implication |
|---|---|---|---|
| **24-hour batch** | 69–174 | 28–70 | Shared elastic pool is enough if backlog is allowed |
| **6-hour release gate** | 278–694 | 112–278 | Needs aggressive parallelism, admission control and prioritisation |

- **Worker math:** one call every **400 ms** ≈ **2.5 calls/s** per worker at full utilisation. Divide the call rate by 2.5: 278 calls/s → ~**112** workers; 694 → ~**278**.
- **Rough, pre-headroom ranges.** Real deployments add capacity for retries, tail latency and bursts.

### Average vs peak

- **Average load** answers "can we survive the day?"
- **Peak load** answers "can we survive the release window?"
- Many apps submitting in the same business hour overwhelm a modest daily average.
- So: a **shared, elastic pool** with **per-tenant quotas** and **admission control** (one app can't starve the rest), and **tiered suites** (not every change runs the full set).

### Growth

| Scenario | Candidate evaluations/day | Test-case executions/day | Design pressure |
|---|---|---|---|
| **Current** | 600 | 3,000,000 | Queue depth, worker pool, storage writes |
| **10x growth** | 6,000 | 30,000,000 | Throughput, cost, sharding, retention |

- **Today the limit is evaluator concurrency.** At 10× the source expects **storage, retention and human-review routing** to dominate.

### What to cache

- **Safe when versioned:** test definitions, baseline outputs, corpus snapshots, rubric and prompt templates, precomputed embeddings. They can't change the answer.
- **Not safe:** a **stochastic judgement**. If the grader's verdict varies run to run, caching one verdict hides exactly the variance the gate exists to measure.

> **Soundbite:** "I cache immutable inputs and expensive shared fixtures, not the stochastic judgement itself."

---

## 5. Draw the Architecture End to End

### The principle the interview guide puts first

- **The LLM grader produces a calibrated score.** Deterministic checks, policy code and human authority **control the release**.
- Candidate applications and evaluation inputs run in a **sandbox**.
- The decision side reads **only validated, completed results**.

### The main flow in six steps

1. A **release request pins** the full candidate bundle and the current production baseline: model, prompt, retrieval, tool and policy versions.
2. The **scheduler** picks versioned suites and app-specific rubrics, applies **tenant quotas**, and sends cases to **sandboxed runners** with timeouts and limited network egress and secrets.
3. **Runners execute the whole application workflow**, not just a model call. **Deterministic checks** score schemas, policy rules and measurable outcomes. A **versioned LLM grader** scores rubric dimensions that need judgement.
4. **Validated results are written immutably** with run, case, grader and rubric hashes. An incomplete run can't masquerade as complete evidence.
5. The **policy engine** computes candidate-minus-baseline deltas for quality, safety, p95 latency and cost, checks **each critical slice independently**, and issues pass, block or hold.
6. **Humans** review disputed or statistically thin cases and record overrides with reasons. Production signals are **redacted and labelled** before they join future suites.

<!-- DIAGRAM:walkthrough START -->
```mermaid
flowchart LR
  A[Release request: pin candidate + baseline] --> B[Artifact registry + dataset store]
  B --> C[Scheduler: tenant quotas]
  C --> D[Sandboxed runner]
  D --> E[Deterministic checks + versioned LLM grader]
  E --> F[Validated result store]
  F --> G{Evidence complete?}
  G -- no --> X[Block]
  G -- yes --> H[Policy engine: delta vs baseline, 4 dimensions]
  H --> I{Every critical slice within limits?}
  I -- yes --> P[Pass + decision record]
  I -- no --> X
  I -- unsure --> R[Hold: human review]
  P -.-> S[Redacted online sampling]
  S -.-> B
```
<!-- DIAGRAM:walkthrough END -->

### Control plane vs data plane

- **Control plane decides what to evaluate:** selection, enforcement, escalation.
- **Data plane executes it:** runner and grader.
- **Why:** a slow or failing runner **can't make policy nondeterministic**. Same validated evidence → same decision.
- **Caveat:** noisy execution can still change the **evidence itself**. That's why the gate judges **bounds, repeated trials and minimum slice sizes**, not single scores.

### The source's other figures, in words

- **Planes and lanes:** release request (candidate + baseline) → immutable artifact registry + dataset store (suites, labels, rubrics, sensitivity) → scheduler (tenant quotas, admission, backpressure) → sandboxed runner (app, model, retrieval and tool calls) → grader (task success, safety, latency, cost) → validated warehouse → fail-closed policy → pass, block or hold, with human review and adjudication.
- **Learning loop:** redacted live or shadow sampling → new failure cases → back into the dataset store.
- **Decision branches:** policy computes **Δ = candidate − baseline** → **pass** (Δ within threshold), **block** (Δ breaches threshold), **hold for review** (uncertain or insufficient evidence).
- **Two annotations:**
  - Artifacts include prompts, models, retrieval, tools, **seeds and hashes**.
  - Runner timeouts, egress, secrets and concurrency are **all bounded**. Human overrides are **inputs to policy**, and validated runs stay auditable.

### Components (in the order a release travels)

- **The last column matters most:** most components **fail closed**, stopping the release rather than letting it through.

| Component | Primary responsibility | State ownership | Fails how |
|---|---|---|---|
| **Artifact Registry** | Store immutable candidate definitions and baseline references | System of record for candidate config | **Closed:** unresolvable artifact → no run |
| **Dataset Store** | Store suites, labels, rubrics and scenario metadata | System of record for eval inputs | **Closed:** missing suite → no run |
| **Evaluation Scheduler** | Select suites, fan out work, enforce queueing and concurrency | Job / run orchestration state | **Degrades:** sheds noncritical work, lowers concurrency |
| **Sandboxed Runner** | Execute prompts, tool calls and model calls under isolation | Ephemeral run state | **Retries idempotently** with the same run ID |
| **Grader Service** | Score task success, safety, latency and cost | Derived scoring state | **Closed** for release decisions on timeout; retry for analysis runs |
| **Human Review UI** | Resolve ambiguous or disputed cases | Review decisions and annotations | **Holds** the release; nothing auto-approves |
| **Results Warehouse** | Persist run-level and aggregate outcomes | System of record for validated results | **Closed:** evidence store down → block and escalate |
| **Release Policy Engine** | Decide pass, block or hold for review | Policy decision state | **Closed:** reads only completed, validated records |
| **Online Sampling Pipeline** | Sample live or shadow traffic post-release | Monitoring / sampling state | **Degrades:** dashboards lag, the gate keeps running |

### Three boundaries to point at

- **Registry and dataset store are strongly consistent**, so a run always points at fixed inputs.
- **The warehouse may be eventually consistent** for analytics, but the final gate reads only completed, validated records.
- **The runner is the trust boundary.** Prompts, retrieved documents and uploaded cases are adversarial until proven otherwise (see the trust-boundary deep dive).

### Trace the refund-bot prompt change (the source's ten-step happy path)

1. A release engineer submits an **immutable candidate** to the registry.
2. The registry pins the exact **prompt, model, retrieval, tool, seed and baseline** identifiers.
3. The scheduler selects the app's suite, **partitions work by tenant** and enforces concurrency limits.
4. The runner executes cases **in isolation with controlled seeds**.
5. The grader scores **correctness, safety, latency and cost**.
6. The warehouse stores **run-level and aggregate** results.
7. The policy engine compares candidate metrics and **confidence intervals** with the pinned baseline.
8. **Ambiguous cases** route to human review.
9. The decision is issued: **pass, block or hold**.
10. **Reasons** are attached to the release record.

### Each stage answers a customer question

- **Registry:** "What exactly changed?"
- **Suite:** "What did we test?"
- **Runner:** "Under what conditions?"
- **Grader:** "How did it perform?"
- **Policy engine:** "Can we ship?"

### The MVP

> **MVP** = minimum viable product, the smallest version real teams would use.

- **In:** registry, dataset store, asynchronous scheduler, sandboxed runner, grader, warehouse, and a policy engine that can **pass or block**.
- **Later:** richer human workflow, adaptive suite selection, online sampling, multi-region execution, score calibration.

---

## 6. Pin Every Input and Compare Against a Baseline

- **A score means nothing without what it's compared against.** The platform says whether a candidate is **better than, worse than, or indistinguishable from** a pinned baseline.

**`Δ = Metric_candidate − Metric_baseline`**

- The metric can be quality, safety violation rate, task success, refusal accuracy, latency or cost.
- **Each threshold states its direction:**
  - A **negative Δ** hurts quality or task success.
  - A **positive Δ** hurts a violation rate, latency or cost.
- A delta is useful only when the baseline is **fixed, versioned and comparable**.
- A two-tenths-of-a-point gain on a noisy rubric may not justify a release. The gate weighs **variance, confidence bands and operational risk**, not only the sign.

### Say the derivation in one breath

1. Per test case, compare the candidate output with a **pinned baseline output or rubric score**.
2. Compute **Δ** for the metric that matters to that application.
3. **Aggregate** by application, by release and across the fleet.
4. If the **distribution of Δ** crosses the allowed regression threshold → **fail or route to human review**.

### The refund bot, in numbers (illustrative)

- Groundedness **0.91** on the baseline, **0.89** on the candidate.
- **Δ = −0.02:** two percentage points, or about a **2.2% relative** drop.
- The brief's "drops by 2%" means the **absolute** figure here. **Every threshold must say which of the two it uses.**
- Whether it blocks depends on the **pre-set threshold** and on **how certain the measurement is**. So the next step judges quality on a **lower bound**, not on −0.02 alone.

### Pinning makes it reproducible

- Same dataset, prompt version, model version, tool configuration and grader version → **same evaluation context**.
- **Four immutable records** carry the guarantee. Their write rules let you reconstruct a decision **a year later** (fields, lifecycles, ownership and API in the records deep dive).

---

## 7. Decide on Four Dimensions and Fail Closed

- **One opaque score hides the trade.** A candidate can raise quality while lowering safety, doubling latency or exceeding the budget.
- **Release only when all of these pass:**

| Dimension | How it's judged |
|---|---|
| **Quality** | Task-specific outcomes and a **confidence-aware lower bound** on the delta. Judging the lower bound of a bootstrapped delta, not its point estimate, is what "statistically honest" means in code |
| **Safety** | An **independent floor**. Better average quality can't compensate for a safety regression |
| **Latency (p95)** | An agreed envelope |
| **Cost per case** | An agreed envelope |
| **Each critical slice** | Must pass **on its own**, whatever the aggregate says |

### The invariant (and its test)

- **A more persuasive release can't ship if it falls below the safety floor.**
- The source's test: candidate quality **0.95** vs baseline **0.90**, but safety **0.97** against a floor of **0.995**. The gate must not allow it.
- The decision function and that test are in the decision-code deep dive.

### Missing vs thin evidence (one of the most-tested ideas in this round)

- **Missing evidence blocks.** Grader timeout or unavailable evidence store → the gate can't know → it **refuses**.
- **Thin evidence holds.** A sample too small to support a conclusion → **"insufficient evidence"**, routed to a person.
- **Neither ever becomes a pass by default.**

### Nondeterministic outputs

> **Nondeterministic** = the same input can produce different text on each run.

- Compare **repeated trials** and **outcome equivalence** (did it satisfy the task, respect policy, avoid harm?), not exact text match.

> **Soundbite:** "Missing evidence blocks. Thin evidence holds. Nothing passes by default."

---

## 8. Gate on Slices, Not on the Aggregate

- **A high average can hide a failing slice.** A change can lift mean quality while hurting the rare, high-risk cases.
- The gate reads **per-slice results**. A critical slice must pass **on its own**.
- A slice needs a **minimum number of cases**. Too small to conclude → **hold**, not pass.

### What goes in the golden set

- Small enough to **maintain carefully**, broad enough to reflect **real release risk**:
  - Representative happy paths.
  - Known hard cases.
  - Policy-sensitive cases.
  - Examples that previously caused **incidents or near misses**.
  - The **quiet failures** of the old system: malformed tool inputs, ambiguous queries, retrieval misses, and verbose answers that looked strong but were wrong.
- **A golden set of obvious examples creates false confidence**, because every candidate passes it.

### Nondeterminism as distributions

- Run **repeated trials** where needed, **seed** what can be seeded, compare **aggregated rubric scores or pass rates**.
- Unit of comparison: often **outcome equivalence**, not text match.
- **Stratify by scenario type** so a small-slice regression stays visible instead of averaging away.

### Online feedback is a discovery channel, not a scorecard

- Thumbs-down, abandonment, escalation, corrections and repeated retries are **leads for new cases**.
- They enter the golden set **only after redaction and trustworthy labelling**.

> **Soundbite (the tutorial's words):** "Online feedback is a discovery channel for new failure modes; offline evaluation is where I make those failure modes measurable and releasable."

### Stale suites and benchmark overfitting

- **Signs of a stale suite:** it no longer distinguishes candidates, or incidents cluster where the suite never looks.
  - **Fix:** mark it **non-authoritative for gating**, refresh with new workflows, **re-baseline thresholds**.
- **Overfitting the benchmark:** large offline gains, flat real-world behaviour.
  - **Defences:** hidden holdout cases, adversarial variants, and **never exposing the gate suite** to the candidate's prompt, retrieval index or logs.

### The incident is this step failing

- Sales copilot: **96.7%** of **120** cases passed; only **six** covered regulated claims, passing at **83.3%**.
- A **critical-slice threshold** plus a **minimum slice size** would have held or blocked it (full walk-through in the incident deep dive).

---

## 9. Calibrate the Grader Before Letting It Gate

- **A model grader is part of the release logic**, so it needs evaluation like any other component.
- An uncalibrated grader can make a risky release look safe **while still producing a clean audit trail**.

### The named failure: verbosity over correctness

- Long, confident, wrong answers get high marks. The runner completes normally, so **nothing looks broken**.
- Published work on LLM judges reports this **verbosity bias** (Zheng et al. 2023).

| Move | Action |
|---|---|
| **Detect** | Score distributions shift toward long responses with low factual alignment; compare against a baseline grader or a smaller rule-based check |
| **Contain** | Pause the grader version for that tenant or application; require human approval for release decisions |
| **Recover** | Re-run affected cases with a pinned prior grader version and a manually sampled audit set |
| **Prevent** | Version the grader, store rubric hashes, require a calibration suite with **concise-correct and verbose-wrong** examples |

### Validate against humans, honestly

- Use a **representative sample**, not the easy cases.
- **Raw match rate flatters** a grader when most cases pass (chance agreement is easy). Report a chance-corrected statistic like **Cohen's kappa** beside it, and read agreement **separately on failing cases**.
- Measure agreement on the **cases that drive release decisions**, then read the disagreements:
  - Some reveal **rubric gaps**.
  - Others expose **genuine task ambiguity**.
- **Re-score a held-out set with humans periodically.** A grader drifts after rubric changes or model upgrades even when the platform is stable.

> **Cohen's kappa** = agreement between two raters, corrected for the agreement you'd expect by chance.

### Trust is earned in levels

1. **Advisory first:** blocks only low-risk deploys, or requires human approval on uncertain cases.
2. **As agreement stabilises:** high-confidence checks move to **automatic gating**.
- The design **assumes the grader is imperfect** and builds a path to trust.

### One tool for breadth, another for the decision

| Trade-off | Use this for breadth | Use this for the decision |
|---|---|---|
| **Generic metrics vs task-specific rubrics** | Generic metrics for platform-level trend visibility | Task-specific rubrics for release decisions |
| **Model graders vs human review** | Model graders on every change | Humans for calibration, dispute resolution and periodic audits |
| **Large suites vs iteration speed** | Fast smoke suite on every candidate | Broader regression suite pre-release; deep audits for high-risk changes |
| **Fixed thresholds vs statistical tests** | Statistical comparison for noisy quality metrics | Fixed thresholds for critical safety invariants |

- **Reuse the shape** when a follow-up catches you: what gives broad visibility cheaply, and what do you trust for the decision that matters?

---

## 10. Fail Closed on Evidence, Degrade on Dashboards

- Every external dependency and irreversible action needs an **explicit failure policy**. Otherwise the default is "guess", and **a guessing gate approves things**.
- **Rule of thumb:** anything feeding the decision **fails closed**; anything that only displays results **may degrade**.

| Condition | Recommended behaviour | Why |
|---|---|---|
| **Grader service times out** | Fail closed for release decisions; queue a retry for analysis runs | Don't approve on missing evidence |
| **Metrics backend is delayed** | Degrade dashboards, not gate decisions, if the decision record is already durable | Preserve the control plane |
| **Evaluation case write conflicts** | Retry idempotently with the same run identifier | Prevent duplicate or partial runs |
| **Dependency outage persists** | Open a dead-letter path and require human review | Avoid silent backlog buildup |
| **Evidence store is unavailable** | Block release and escalate | Audit evidence is part of the gate |

### The mechanics

- **Time out** grader and retrieval calls.
- **Retry only safe-to-repeat operations**, such as an idempotent write keyed on the same run identifier.
- **Circuit breaker** on repeated failures, so the platform stops hammering a broken service.
- **Dead-letter path** for persistent failures.
- **Escalate** any unresolved release decision to a person rather than guessing.

> **Circuit breaker** = stops calling a dependency that keeps failing. **Dead-letter path** = a queue of failed work that needs human attention.

### The asymmetry is deliberate

- **Delayed metrics backend** → only the dashboard slows, because the decision record is already durable.
- **Unavailable evidence store** → the release **blocks**, because audit evidence is part of the gate.

---

## 11. Roll Out One Application and Earn Trust

- **A gate nobody trusts gets bypassed**, so adoption is part of the design.

| Phase | Owner | Exit criterion |
|---|---|---|
| **1. Prove it on one critical application** | App team plus one platform engineer | App submits runs, compares against a baseline, gets a recommendation humans understand. Every metric is a **learning signal, not yet a hard gate** |
| **2. Calibrate automated graders against humans** | Evaluation lead or applied scientist | Stable, explainable agreement on the decision-driving cases; the disagreement set is understood |
| **3. Add latency and cost gates** | Platform engineering with product and finance input | Candidate stays within agreed performance and cost envelopes, or the exception is approved with a rationale |
| **4. Expand with a shared schema and app-specific rubrics** | Platform team; app teams own rubric configuration | Coverage, escape rate and flaky-case rate hold as teams join |

### The answer key's calendar

1. **Weeks 0–1:** name the scope, the evidence, override authority and thresholds.
2. **Weeks 1–2:** prove the gate on one application.
3. **Weeks 2–3:** calibrate graders, including concise-correct and verbose-wrong examples.
4. **Weeks 3–4:** run the gate in **advisory mode**.
5. **Week 5:** add latency and cost gates.
6. **Weeks 6–8:** expand with a shared schema.

- After the pilot, **widen only while the metrics hold**, and **retire any suite** that stops discriminating between candidates.

### The shared schema is the core product

- **Holds:** run metadata; model, prompt, dataset and rubric versions; outcome labels; trace references; the release decision.
- **Rubrics stay configuration:** a support bot and a coding assistant don't need identical criteria.
- **Adapters** handle each app's formats; the **shared service** owns orchestration, scoring and audit.

### The gate measures itself

> **Caveat:** these are the source's **illustrative** alert levels, not universal standards.

| Metric | Calculation | Owner | Illustrative alert threshold |
|---|---|---|---|
| **Evaluation coverage** | executed cases / planned cases for a release | platform ops | below 95% for critical apps, or below the agreed minimum sample |
| **Release regression escape rate** | harmful changes that passed the gate / total harmful changes discovered | release manager with incident review board | rolling 30-day rate above 5%; same class escapes twice in a month; any severe escape in a critical app |
| **Human-grader agreement** | match rate between automated grader and sampled human labels | evaluation lead | below 85% for a stable rubric, or below the app-specific floor |
| **Run duration** | final scoring event minus candidate submission | platform engineering | p95 above 20 minutes, or median up more than 20% week over week |
| **Cost per run** | compute + storage + tool calls + human review per run | platform owner with finance visibility | above $25 for the critical app, or a trend that breaks the release budget |
| **Flaky case rate** | cases whose result changes across repeated runs without input change / repeated cases | QA or evaluation infra | above 2% overall, or above 5% in a release-affecting dimension |
| **Production failure capture rate** | regressions caught before or right after deploy / total known regressions | incident review board | below 80% over a quarter, or down more than 10 points |

> **QA** = quality assurance, checking behaviour before users see it. **Flaky case** = its result changes across repeated runs with no input change.

### A concrete launch review

| Reading | Value | Verdict against the table |
|---|---|---|
| Coverage | **97%** | Clears 95% |
| Severe escapes | **One** in the last **20** releases | **Trips** the "any severe escape in a critical app" alert, unless it happened outside a critical app |
| Human-grader agreement | **89%** | Clears 85%; acceptable **only if the disagreement set is explainable** |
| p95 run time | **14 minutes** vs the 20-minute window | Clears |
| Cost | **$18** per release evaluation | Clears $25 |
| Flaky rate | **1.5%**, concentrated in one ambiguous rubric dimension | Clears 2% overall, but **can exceed the 5% per-dimension threshold**: check that dimension alone |
| Regression classes | **Four of five** caught before release, one by the canary | Needs explanation; **postmortem required** on the missed class |

> **Canary** = a small first slice of production traffic.

- **Two need explanation before launch:** the 89% agreement and the class the canary caught.
- **Two more need checking:** the severe escape and the concentrated flaky dimension.

### Rollback triggers (as explicit as go/no-go gates)

- [ ] A bad canary signal.
- [ ] A spike in flaky cases.
- [ ] A post-release incident in an unchecked failure class.
- [ ] A failed dependency that prevents trustworthy scoring.
- A severe escape also becomes a **new incident case in the suite**.

---

## 12. Deliver It in Fifty Minutes

- **Spend time in proportion to risk, not diagram size.** The evaluation-design block is the **depth budget**, and interviewers probe it hardest.

| Minutes | Phase |
|---|---|
| **0–5** | Discovery and assumptions: users, what counts as a release, failure modes, approval owner (steps 1, 2) |
| **5–10** | Scope and success criteria; platform-wide vs app-level metrics (steps 1, 3) |
| **10–18** | Architecture: control and data planes, the ten-step path (steps 4, 5) |
| **18–28** | **Evaluation design, the depth budget:** rubrics, graders, suite size, nondeterminism (steps 6 to 9) |
| **28–35** | Security, reliability and failure modes (step 10) |
| **35–42** | Rollout and adoption (step 11) |
| **42–47** | Follow-ups: grader validation, golden set, nondeterminism, online-to-offline (Practice, in the full casebook) |
| **47–50** | Executive summary: the outcome, the riskiest trade-off, the first production gate |

### Open with the hidden constraint

- **The applications aren't homogeneous:** high-volume support assistants, low-volume workflows, narrow safety cases.
- So **don't force one universal metric**. Build a **shared evaluation spine** with **app-specific rubrics and gates** on top.

> **Spoken answer (interview guide's two-minute version):** "I would build a release decision system, with an evaluation dashboard as one view of it. I pin the candidate and production baseline, run versioned cases in an isolated worker pool, score deterministic checks and calibrated LLM rubrics, and store immutable evidence. A policy engine compares quality, safety, latency and cost separately, with critical slices passing independently. Missing results block, thin samples hold, and humans handle disputes and overrides. I would start advisory on one critical app, validate the grader against humans, then harden the gate and expand. Post-release incidents become labelled regression cases, and the gate's own cost and escape rate are measured."

### The answer key's longer two-minute answer, condensed

- **Frame:** the platform isn't the goal; making quality, safety, latency and cost regressions visible before and after deployment is. Restate as a release-gating system that compares a candidate with the current baseline and records the evidence.
- **Stakeholders:** engineer ("did my change worsen behaviour?"), evaluator ("what should I score?"), safety lead ("is this safe enough?"), release manager ("can I approve this with evidence?") are different jobs.
- **Architecture:** control plane decides, data plane executes inside a **hostile-adjacent** sandbox. Registry pins the candidate so it can't drift mid-run; dataset store owns suites and rubrics; scheduler fans out with per-tenant quotas; grader scores all four dimensions; policy engine reads only completed validated runs and computes the delta against thresholds.
- **Rules:** missing evidence fails closed; a sample too small to decide holds rather than approves.
- **Named failure:** a grader that rewards verbosity. Version graders, store rubric hashes, calibrate with concise-correct and verbose-wrong cases.
- **Rollout:** one critical app → calibrate against human labels → latency and cost gates → expand.
- **Close:** "The gate is only useful if teams trust it enough not to route around it."

### Eight lines that carry the round

1. "A dashboard reports scores. A gate makes a decision, with an owner, a threshold and a record."
2. "Thirty apps, twenty releases, five thousand cases: three million executions a day."
3. "Δ against a pinned baseline for quality, and absolute floors where a regression is never acceptable."
4. "Missing evidence blocks. Thin evidence holds. Nothing passes by default."
5. "Quality cannot buy its way past the safety floor."
6. "The grader is part of the release logic, so it is versioned and calibrated like code."
7. "An aggregate pass rate can hide a failing slice. Critical slices pass on their own."
8. "Model quality is not the same as application quality."

---

## Quick Recall: Lines to Say in the Interview

- "Can this change ship? That question has an owner, a threshold and a record."
- "600 candidate evaluations a day, 3 million executions, 278 to 694 calls a second in a six-hour window."
- "The control plane decides and the data plane executes, so a noisy runner can't make policy nondeterministic."
- "I cache immutable inputs, not the stochastic judgement."
- "Quality is judged on the lower bound of the delta; safety, latency and cost on absolute envelopes."
- "A critical slice too small to decide holds instead of passing."
- "The grader is advisory until it agrees with humans on the cases that drive decisions."
- "Anything feeding the decision fails closed; dashboards may degrade."
- "A gate nobody trusts gets bypassed, so I prove it on one app first."
