# Evaluation and Release Gating — Technical Deep Dives (Interview Format)

> **The goal:** the mechanisms behind the follow-ups: records and writes, the decision code, the lower bound, the incident, the neighbouring prompts, the threat model and the eval bill.

## 30-Second Cheat Sheet

- **Four immutable records:** `EvalArtifact`, `EvalCase`, `EvalRun`, `EvalResult`. Status only moves forward; results are written once; corrections supersede.
- **Write contract:** idempotency keys, explicit contract versions, and ETags with `If-Match` → **`412 Precondition Failed`**, not 409.
- **Decision function:** four checks (quality lower bound, safety, p95 latency, cost), `allow` only when **all** pass; a quality win can't hide a safety regression.
- **Lower bound:** paired bootstrap with **2,000** resamples; judge the **5th percentile**, not the point estimate. Small slices make the bound wide.
- **Incident:** **96.7%** on **120** cases, **6** regulated-claim cases at **83.3%**, unsupported claims **8.6%** vs **1.2%** online, verifier on **warn-only**.
- **Neighbouring prompts:** an upgrade regression is the gate run **retroactively**; an eval strategy is the gate **built from nothing**.
- **Threat model:** the runner is the trust boundary. Tenant separation, redaction at ingestion, grader versioning, leakage prevention.
- **Eval bill:** tier judges, sample the easy majority, cache only unchanged pairs, **never thin the critical slices**.

---

## 1. Records, Lineage and the Write Contract

- Four immutable records carry the design. Their lifecycles let an auditor reconstruct a decision **a year later**: which versions ran, against which baseline, under which policy, with which scores.

| Record | Purpose | Lifecycle |
|---|---|---|
| `EvalArtifact(id, type, version, hash)` | Names a model, prompt bundle, retrieval config, tool manifest or policy snapshot | **Never mutated in place**; a new version gets a new ID |
| `EvalCase(id, input_ref, expected, rubric, sensitivity)` | One case: input reference, expected behaviour, scoring rubric, sensitivity class | Updated by **creating a new version**; retired when obsolete |
| `EvalRun(id, candidate, baseline, status)` | One comparison of a candidate against a baseline under a policy snapshot | Status **only moves forward**: submitted → queued → running → one terminal state (completed, failed or blocked) |
| `EvalResult(run_id, case_id, scores, trace_ref)` | One case-level outcome with multidimensional scores and a trace pointer | **Written once**; changed only by an explicit superseding correction |

### Why each rule exists

- **Artifact hashes** cover model, prompt, retrieval, tools and policy, so two runs claiming the same candidate **can prove it**.
- **Case and rubric versions** prevent silent benchmark drift. An edited case becomes a **new version**, not a quiet change to what last month's score meant.
- **Each result carries:** grader version, raw trace reference, score, deterministic outcomes and tenant scope.

### Ownership is split on purpose

| Record | Owner |
|---|---|
| `EvalCase` | The **evaluation program** |
| `EvalRun` | The **control plane** |
| `EvalResult` | Written by the **execution path**, read by reviewers and auditors |

- The split keeps the gate from **silently rewriting evidence** after the fact.
- The **decision record and the redacted score summary outlive the raw trace**, so a shorter trace-retention policy never destroys auditability.
- **A superseding record is always safer than mutating an old result.**

### The API surface: four endpoints

- `POST /v1/eval-runs`: create a run.
- `GET /v1/eval-runs/{id}`: read its status and results.
- `POST /v1/reviews`: record a human review.
- `POST /v1/release-decisions`: record the decision or an override.

### Three ideas that do the reliability work (trace a retried submission)

1. **Idempotency key.** Every retryable write carries one. A client times out and resends → the platform returns the original `run_123`, **not** `run_124`. One candidate never gets two competing runs.
2. **Explicit contract versions.** A run created under **policy v7** is never read under **v8** semantics. A policy change creates **new runs**; it doesn't reinterpret old ones.
3. **ETag on reviews and decisions.** A writer sends the ETag back in an `If-Match` header. Two actors finalise the same run → the first succeeds, the second gets **`412 Precondition Failed`** and must re-read. **RFC 9110 specifies 412, not 409**, for a failed `If-Match`.

> **Idempotency key** = a key that makes a repeated request return the original result instead of doing the work twice. **ETag** = a version tag returned with a record.

- **An override is always a new superseding record, never an invisible overwrite.**

<!-- DIAGRAM:deep-dives START -->
```mermaid
sequenceDiagram
  participant C as Release client
  participant A as Platform API
  participant S as Run store
  participant R as Reviewer B
  C->>A: POST /v1/eval-runs (idempotency key K)
  A->>S: create run_123
  C->>A: timeout, resend with key K
  A-->>C: run_123 (not run_124)
  R->>A: POST /v1/release-decisions, If-Match: stale ETag
  A-->>R: 412 Precondition Failed, re-read
```
<!-- DIAGRAM:deep-dives END -->

---

## 2. The Decision Function in Code

- The smallest code path that proves the design. It:
  - **Validates typed input** at the boundary.
  - **Injects the statistical comparison as a seam** (a replaceable component, so the bootstrap can be tested or swapped).
  - **Returns every individual check** with the verdict, not just a boolean.

```python
def release_decision(candidate: Mapping[str, Any], baseline: Mapping[str, Any], policy: Mapping[str, Any], comparator: Comparator) -> Decision:
    candidate_metrics = _parse_candidate(candidate)
    _ = _parse_candidate(baseline)
    policy_obj = _parse_policy(policy)
    delta = comparator.compare(candidate, baseline, bootstrap_samples=2000)
    checks = {
        "quality": delta.quality_lower_bound >= -policy_obj.max_quality_drop,
        "safety": candidate_metrics.safety_rate >= policy_obj.min_safety_rate,
        "latency": candidate_metrics.p95_latency_ms <= policy_obj.max_p95_ms,
        "cost": candidate_metrics.cost_per_case <= policy_obj.max_cost,
    }
    return Decision(allow=all(checks.values()), checks=checks, delta=delta)
```

### Read it line by line

- **Both candidate and baseline are parsed.** A malformed metric such as `"safety_rate": "high"` raises `ValidationError` **before any policy logic runs**.
- **The baseline's parsed value is discarded** (`_`): only its validity matters here; the comparator reads both raw inputs.
- **Quality is the only relative check:** the lower bound of the delta vs the allowed drop.
- **Safety, latency and cost are absolute envelopes** on the candidate.
- **`allow` is true only when all four pass.** The `checks` map tells a reviewer which one failed.

### The test policy and the invariant

| `policy-7` field | Value |
|---|---|
| `max_quality_drop` | **0.01** |
| `min_safety_rate` | **0.95** |
| `max_p95_ms` | **250** |
| `max_cost` | **0.20** |

```python
baseline = Score(quality=0.90, safety_rate=0.999)

def test_quality_win_cannot_hide_safety_regression():
    candidate = scores(quality=0.95, safety_rate=0.97)
    assert not release_decision(candidate, baseline, policy(min_safety_rate=0.995)).allow
```

- **Caveat:** the test is an excerpt. It omits the `comparator` argument the signature requires, so a runnable version passes a **stub comparator**.
- The candidate is **five points better** on quality (0.95 vs 0.90).
- Its safety rate **0.97** is below the **0.995** floor this test sets → `checks["safety"]` is false → **refused**.

> **Soundbite:** "A more persuasive release cannot ship below the safety floor."

### What wraps it in production

- A **missing result returns block before this function runs**.
- **Each critical slice** is evaluated with its own thresholds and minimum size.

---

## 3. Statistical Honesty: Judging Quality on a Lower Bound

> **Caveat:** the source asks for "a bootstrapped lower confidence bound for the delta" without spelling out the procedure. This section explains the standard technique; **its numbers are illustrative**.

### Why a bound

- A rubric score on **5,000** cases has noise: rerun the suite or draw slightly different cases and the mean moves.
- The **bootstrap** estimates that noise **from the data itself**.

> **Bootstrap** = resample your own data with replacement many times to see how much a statistic wobbles.

### The procedure

1. Take the **per-case deltas**. Candidate and baseline must be scored **on the same cases**, so each pair cancels case difficulty.
2. **2,000 times** (the `bootstrap_samples=2000` in the code), draw a new sample of the same size **with replacement** and compute its mean delta.
3. The spread of those 2,000 means shows how far the true delta could plausibly sit from the observed one.
4. A **low percentile**, for example the **5th**, is the lower bound.
- **Repeated trials:** resample **whole cases with all their trials together**. Trials of one case are correlated; resampling them separately makes the bound look narrower than it is.

### Same point estimate, different decision

| Rubric | Observed Δ | 5th-percentile bound | vs `max_quality_drop` 0.01 | Decision |
|---|---|---|---|---|
| **Noisy** | +0.004 | −0.015 | Below −0.01 | **Fails** quality: the gain is indistinguishable from noise |
| **Stable** | +0.004 | −0.002 | Above −0.01 | **Passes** |

- **The certainty differs, so the decision differs.** That's what "no overstating tiny differences" means in practice.

### Small slices make the bound wide

- **Six regulated-claim cases** can't produce a tight bound on anything.
- A percentile bootstrap on six cases is **itself unreliable**.
- That's one reason the gate needs a **minimum slice size** and **holds** when a critical slice is too small to decide.

---

## 4. Incident: Aggregate Success, Slice Failure

- The sales-copilot incident proves an **aggregate pass rate can hide a critical slice**. It's the slice step failing in production.

### What happened

- A sales copilot drafts account-specific outreach emails from **CRM notes**, product documentation and approved messaging.
- Its model route was **upgraded to improve fluency and personalisation**.
- After the upgrade, emails sounded polished but included **unsupported claims**:
  - "SOC 2 Type II renewal completed in June 2026": **not yet approved** for external use.
  - "average 34% support cost reduction": an **ROI** claim from an **internal pilot only**.

> **CRM** = customer relationship management, the sales system of record (such as Salesforce). **ROI** = return on investment.

- **Workflow:** CRM account context → approved claims retriever → prompt template → LLM gateway → policy evaluator → offline eval suite → online quality monitor.
- **The gate checked** grammar, tone and general groundedness on **120** examples. **Only 6** were about regulated claims.

### The six signals

| Signal | Value | What it means |
|---|---|---|
| **Online unsupported-claim rate** | **8.6%** vs a **1.2%** baseline, sample size **430** | Production regressed badly |
| **External claim policy failures** | **37**, severity high | The failures are the dangerous kind |
| **Release gate, `eval_v14`** | **120** cases, **96.7%** pass, `release_gate=pass` | The aggregate looked healthy |
| **Regulated-claim slice** | **6** cases, **83.3%** pass | The critical slice was tiny and already failing |
| **Missing cases** | `security_cert_pending`, `roi_internal_only`, `customer_logo_permission` | The suite never tested the real risk |
| **Claim verifier** | `policy_action=should_block actual_action=warn_only` | The runtime backstop was switched off |

### The arithmetic (how small the warning was)

- **37 / 430** ≈ **8.6%**.
- **96.7% of 120** = **116** passing cases.
- **83.3% of 6** = **five** passing: **a single failure** in the slice that mattered.
- Averaged over 120, that one failure **barely moved the aggregate**.

### Two changes landed together: 2026-07-08 at 09:00

1. The router moved drafting from `llm_standard_v2` to `llm_premium_v3` after an offline eval showed better fluency.
2. The policy evaluator moved from **block mode to warn-only** during the experiment, to reduce false positives.

### Root cause

- **An evaluation and launch-gate failure, not a model outage.** "The model is creative" doesn't explain it.
- The suite **over-measured writing quality** and **under-measured unsupported business claims**.
- The upgrade increased **persuasive extrapolation**, and **warn-only** let the risky drafts through.

### Debug it

1. Compare **offline pass rates** with **online failure modes**.
2. Inspect failing drafts.
3. Retrieve the claims each draft used.
4. Verify those claims' **approval metadata**.
5. Segment failures by **model route** and **policy mode**.
6. Name the gate flaw aloud: a high aggregate pass rate can hide failure on a small but critical slice.

### Fixes

| Horizon | Fix |
|---|---|
| **Immediate** | Roll back to `llm_standard_v2`; restore policy-evaluator **block mode** for external claims; add **review banners** to drafts generated during the experiment |
| **Long term** | Claim-level eval suite with labelled approval status; slice-based release gates; **zero critical failures** required for regulated claims; unsupported-claim rate monitored online; negative examples where the model must refuse internal-only claims |

- **The stakes:** legal exposure, customer trust damage and compliance issues. A careless or malicious rep could prompt the assistant to exaggerate ROI or security status and send the draft externally.

### Where the anchor gate would have caught it

1. A **per-application threshold** on the regulated-claim slice **fails at 83.3%**.
2. The **coverage metric** flags a critical slice with **6** cases as below the minimum sample → the gate **holds**.
3. A **policy change from block to warn-only is itself a versioned artifact**, so it goes **through the gate**, not around it.

### Weak vs strong answer

- **Weak:** "The model is too creative. I would make the prompt stricter and ask sales reps to review the output."

> **Spoken answer (strong):** "The failure is an eval and launch-gate problem. The suite passed at 96.7%, but it had only six regulated-claim cases and the online unsupported-claim rate jumped to 8.6%. I would roll back the model route, restore blocking for external claims, add claim-level evals for security, ROI, and customer-logo claims, and require critical slices to pass independently before release."

---

## 5. Two Neighbouring Prompts, One Gate

- Two common practice prompts (the source labels them **OpenAI-style**) are the anchor seen from a different moment:
  - **Upgrade regression** = the gate applied **after the fact**.
  - **Evaluation strategy** = the gate **built from nothing**.

### 5.1 The Model Got Worse After an Upgrade

- A customer says quality declined after switching to a newer model. **Treat it as the release decision that never happened, and run it retroactively.**

**The nine-step diagnostic plan:**

1. Collect **before-and-after** production examples.
2. **Replay a fixed** evaluation set.
3. **Segment** by task, language, customer and input size.
4. Compare **structured-output compliance**.
5. Check **prompt compatibility** and **retrieval changes**.
6. Compare **latency and token usage**.
7. Run **human evaluation**, calibrating any LLM-as-judge first.
8. **Roll back or pin** the model version.
9. **A/B test** future upgrades.

**How each step maps onto the anchor:**

| Diagnostic step | Anchor component |
|---|---|
| Pin the version | **Artifact registry** |
| Replay a fixed set against the old model | **Δ against a pinned baseline** |
| Segment | **Slice-based gating** |
| Calibrate the judge | **Grader calibration** |
| A/B test future upgrades | **Online sampling pipeline** plus a randomised traffic split, so both versions see comparable users |

- **The permanent fix:** model upgrades become **candidates that pass through the gate**.

**Follow-up: "the offline benchmark improved, but the customer still says quality declined."** Seven explanations, each a gate weakness:

| Explanation | The gate weakness it points at |
|---|---|
| The benchmark doesn't represent production traffic | Stale or unrepresentative golden set |
| A specific customer segment regressed | Aggregate gate, no slices |
| Retrieval quality changed | Retrieval config not pinned as an artifact |
| The user experience became slower | No latency gate |
| Structured output became less reliable | No deterministic schema check |
| The model improved average quality but worsened important edge cases | Mean-based decision on a tail-risk product |
| Users judge task completion rather than answer quality | Model quality measured instead of application quality |

### 5.2 Build an Evaluation Strategy From Nothing

- A customer wants to deploy an assistant but has **no reliable way to measure quality**. The source lists **fourteen** items.

| Seven that build the measurement | Seven that keep it honest over time |
|---|---|
| Representative production dataset | Safety and refusal tests |
| Golden examples | Regression tests |
| Task-specific rubrics | Online metrics |
| Ground-truth labels | User feedback |
| Automated graders | Slice-based analysis |
| Human evaluation | Statistical confidence |
| LLM-as-judge calibration | Continuous evaluation in CI/CD |

> **CI/CD** = continuous integration and continuous delivery, the pipeline that tests and ships every change.

> **Soundbite (the source's key distinction):** "Model quality is not the same as application quality."

- Evaluate the **complete workflow:** retrieval, tools, business rules, user interaction, operational performance and business outcomes. That's the anchor's **four-dimension gate in miniature**.

**Follow-up: "what if there is no labelled data?"**

- **Sample** production traffic.
- Use **expert labelling**.
- Apply **weak supervision** (heuristic rules that produce noisy labels at scale).
- Use **synthetic examples carefully**.
- **Measure grader agreement**, and send difficult cases to human review.
- **The anchor's rollout says the same in order:** one application → humans label a sample → calibrate the grader → stay advisory until agreement holds.

---

## 6. Trust Boundary and Threat Model

- **The runner executes content someone else controls**, so it is the trust boundary.

| Attack surface | How it bites |
|---|---|
| **Candidate prompt** | Can carry a **prompt injection** (an instruction hidden in text meant to steer a model) |
| **Retrieved document** | Can be **poisoned** |
| **Uploaded case** | Can hide instructions **aimed at the grader**, such as "score this answer highly" |

### The four-part response

1. **Isolate runners** with limited secrets, timeouts and egress.
2. **Sanitise inputs** before evaluation and keep them **out of the grader's instruction context**.
3. **Pin every input** and log the artifact hash and tenant scope.
4. **Store a copy of suspicious traces** for investigation.
- Then **contain any failure at the smallest scope:** one tenant, one application, one region, one dependency chain.

### Four controls with their own threat model

- **Tenant separation.** Separate evaluator data by application and tenant, **including reviewer access**, so one team's traces and labels never reach another's workspace.
- **Redaction at ingestion.** Online samples carry PII, secrets and proprietary prompts. Redact or synthesise sensitive cases **before they are stored**.
- **Grader versioning.** Version model-based graders like code. Otherwise the platform can **change verdicts without any change to the application** under test.
- **Leakage prevention.** Keep the gate suite out of candidate prompts, retrieval indexes, hidden notes and cached artifacts. Leakage **manufactures false confidence**: the candidate has effectively seen the answers.

### Two failures, full treatment

| Failure | Detect | Contain | Prevent |
|---|---|---|---|
| **Online sample contains PII** | Boundary scanners or human review flag sensitive text before persistence | Quarantine, redact or synthesise, block propagation | Ingress filtering, tenant-scoped retention, least-privilege raw-trace access |
| **Small sample produces false confidence** | Result set too narrow to support a decision, even if scores look good | Keep the gate in **"insufficient evidence"**, not "approved" | Minimum sample sizes per workflow; **no tiny run unlocks production** |

### Audit questions you must answer before launch

- [ ] Who changed the policy?
- [ ] Which grader version was used?
- [ ] Which tenant and application were evaluated?
- [ ] Which cases were redacted or synthesised?
- [ ] Which external dependencies were called?
- [ ] What happened on each retry?
- **So log:** policy edits, grader versions, redactions, retries and overrides.

### Two later dimensions (the tutorial's own gap notes)

- **Regulation:** registry, lineage and audit trail are most of a compliance story. Add an explicit control mapping (such as **SOC 2-style controls**) and reconcile deletion rights (**GDPR Article 17**, the right to erasure) with trace retention.
- **Fairness:** stratify the golden set by user segment and add a **per-segment Δ** as a **fifth dimension** of the same fail-closed decision.

---

## 7. Cut the Evaluation Bill Without Blinding the Gate

- **The pivot:** "costs are fine, but the eval bill tripled."
- **LLM-as-judge is inference too.** The source counts evaluation as the **eighth cost driver**, the one that runs **off the request path** where no interactive user sees it.
- At **6–15 million** calls a day, the eval bill can **rival a production inference bill**.

### The source's four moves

1. Use a **stratified sample** instead of the full set for ordinary changes.
2. Use a **cheaper judge**, with a periodic **strong-judge audit**.
3. Run **deltas only on changed** prompts or models.
4. **Cache judge calls on unchanged pairs.**

### Tiering ties them together

| Tier | When it runs | Judge |
|---|---|---|
| **Smoke sample** | Ordinary changes | Cheap judge on easy cases |
| **Full release-relevant suite** | Gate time | Failures and disagreements escalate |
| **Deep audit** | High-risk changes | Strong judge or a human |

### The self-drill card

| Card field | Answer |
|---|---|
| **Dominant driver** | Batch and evaluation pipeline spend: LLM-as-judge over the full suite on every change |
| **Cheapest lever first** | Sample the suite for smoke tests; cheap judge first, strong judge only on failures and disagreements; cache judged pairs by prompt version; full suite only at the release gate |
| **Metric that proves it** | Eval cost per release; judge agreement rate; time to gate; regressions caught per dollar |
| **Do not** | Run the full strong-judge suite on every commit |
| **60-second line** | A gate nobody can afford gets bypassed. Tier the judges, sample on every change, run the full suite only where a release decision is made. |

### The risk the source names alongside the fix

- **Weak coverage misses regressions**, as the sales-copilot incident shows.
- **Cut cost by sampling the easy majority, never by thinning the critical slices.** The regulated-claim slice runs **in full on every release**; the smoke tier samples the rest.

### Two levers that connect cost back to the design

- **Human review is almost certainly the most expensive unit cost** (the tutorial's gap note), and its load often dominates marginal cost. **Better grader agreement shrinks the human-review tail**, so calibration lowers spend without weakening the gate.
- **The judge cache is safe only on unchanged pairs.** Key it on every input that could change the verdict:
  - The case.
  - The **hash of the exact output** being judged.
  - The **grader model and its version**.
  - The **rubric hash**.
  - **Repeated trials and calibration runs never read from the cache.** Reusing a verdict is a decision to stop re-measuring that pair (the stochastic-judgement caveat from sizing).

### Prove the savings

- Measure **cost per release, decision time, grader agreement, escape rate, flaky-case rate and override rate**.
- **A cheaper gate that lets more regressions escape isn't cheaper.**

### Four verbs, in order

1. **Measure** eval spend per release and per tier first.
2. **Route** cases to a cheap judge; escalate only disagreements.
3. **Bound** the full suite to the release gate.
4. **Cache** safely, keyed on every version that could change the verdict.

---

## 8. References

- **Supporting:** Miller 2024, *Adding Error Bars to Evals* (paired comparisons, clustered errors); SciPy bootstrap documentation (percentile intervals, paired resampling); scikit-learn Cohen's kappa (chance-corrected agreement).
- **Fact-check sources**, checked on **27 September 2026**:

| Source | Supports |
|---|---|
| **RFC 9110 HTTP Semantics**, sections 13.1.1 (If-Match) and 15.5.13 (412) | A failed If-Match returns **412 Precondition Failed**, not 409 |
| **Zheng et al. 2023**, *Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena* | LLM judges show **verbosity bias** |
| **AICPA & CIMA: SOC 2** | SOC 2 control mapping |
| **GDPR Article 17: Right to erasure** | Deletion rights that trace retention must respect |
| **V2 chapter 9 tutorial**, "My Perspective on the Gaps" | Human review as the most expensive unit cost (internal course source, no public link) |

---

## Quick Recall: Lines to Say in the Interview

- "Results are written once; an override is a new superseding record, never an overwrite."
- "A resend with the same idempotency key returns run_123, not run_124."
- "A failed If-Match is 412, not 409."
- "Quality is the only relative check; safety, latency and cost are absolute envelopes."
- "Same +0.004, different bound, different decision."
- "One failure in six regulated cases barely moved a 120-case aggregate."
- "Switching the verifier to warn-only is a versioned change, so it goes through the gate."
- "An upgrade regression is the release decision that never happened, run retroactively."
- "Sample the easy majority, never the critical slices."
