# Evaluation and Release Gating — Quick Review (Interview Format)

> **One sentence:** build a decision record around pinned evidence. Sandbox the run, score it with calibrated graders and deterministic checks, gate four independent dimensions plus critical slices, and hold or block when evidence is untrustworthy.

## 30-Second Cheat Sheet

- **Ask first:** critical apps and slices, release window, label and rubric owners, sensitive traces, block vs hold, who may override.
- **Size:** 30 × 20 × 5,000 = **3M executions/day**, **6–15M calls/day**, **278–694 calls/s** in six hours.
- **Pin everything** and compare with the **current production baseline** on quality, safety, p95 latency and cost.
- **Safety floor and critical slices pass independently** of the aggregate.
- **Missing evidence blocks; thin or disputed evidence holds.**
- **Grader:** versioned, calibrated against humans before it becomes a hard gate.
- **Incident:** 96.7% on 120 cases hid six regulated cases at 83.3%.
- **Cost:** tier the judges and sample the easy majority. **Never thin the highest-risk slice.**

---

## 1. Ask, Draw and Size

### Ask first

1. Which apps and slices are **critical**?
2. What is the **release window**?
3. Who owns **labels and rubrics**?
4. Which traces are **sensitive**?
5. What **blocks** versus **holds**?
6. Who may **override**?

### Whiteboard path

**Release request → pinned artifact + baseline → versioned suites → sandbox runners → deterministic checks + calibrated LLM grader → validated results → policy delta → pass / block / hold → online feedback**

- **LLM graders score; deterministic policy and authorised humans decide.**

### Numbers

| Item | Value |
|---|---|
| Executions | 30 apps × 20 candidates/day × 5,000 cases = **3M/day** |
| Calls | **2–5** per case → **6–15M/day** |
| Six-hour window | ≈ **278–694 calls/s** |
| Workers | **112–278** at **2.5 calls/s**, before headroom |
| Controls | Tier suites; quota the shared worker pool |
| At **10x** | Storage, retention and human-review routing dominate |

---

## 2. Gate Rules, Incident and Cost

### Gate rules

- [ ] **Pin** model, prompt, retrieval, tool, policy, dataset and rubric versions.
- [ ] **Compare** the candidate with the current production baseline on **quality, safety, p95 latency and cost**.
- [ ] **Safety floor and every critical slice** pass independently of the aggregate.
- [ ] **Missing evidence blocks**; **thin or disputed evidence holds**.
- [ ] **Calibrate** the versioned LLM grader against humans before making it a hard gate.

### Failure policy

| Condition | Response |
|---|---|
| Grader timeout or evidence-store outage | **Block** |
| Delayed dashboard | **Degrade**, if the decision record is durable |
| Write conflict | **Retry idempotent writes** |
| Persistent failure | **Dead-letter** to human review |
| Bad canary, unchecked severe incident, untrustworthy scoring | **Roll back** |

### Incident to cite: the sales copilot

- **96.7%** pass on **120** cases.
- Only **six** regulated-claim cases, passing at **83.3%**.
- Unsupported claims **8.6%** online versus **1.2%** baseline.
- Claim policy switched to **warn-only**.
- **Fix:** roll back the route, restore blocking, add claim-level **critical-slice coverage**, and **version the policy mode**.

### Cost close

- **Sample** easy cases for smoke.
- **Cheap judge first**, then strong-judge or human escalation.
- Run **full critical suites at release**.
- **Cache only unchanged pairs.**
- **Don't thin the highest-risk slice.**

> **Sixty-second close:** "I build a decision record around pinned evidence. The runner executes the application in a sandbox, calibrated graders and deterministic checks score it, and policy compares four independent dimensions with critical-slice gates. The platform holds or blocks when evidence is untrustworthy, then learns from production escapes."

---

## 3. Key Takeaways

| Topic | Takeaway |
|---|---|
| **The ask** | A controlled release decision for **four stakeholders** with four different questions, not a dashboard of scores |
| **Requirements** | Stated so a test can fail them, each owned by a component, and **six things fenced out** of the first version |
| **Sizing** | Thirty apps, twenty releases and five thousand cases make **three million executions a day**; the **peak release window**, not the daily average, sizes the pool |
| **Planes** | The control plane decides and the data plane executes, so a noisy runner can never make the policy nondeterministic |
| **Baseline** | Every input pinned, every result a **delta against a pinned baseline**, records immutable, monotonic and write-once |
| **Decision** | Quality, safety, latency and cost checked **separately**; quality judged on a **lower bound**; quality never hides a safety drop |
| **Grader** | Release logic: versioned, calibrated against humans, **advisory until agreement holds** |
| **Slices** | Critical slices pass **on their own**, because an aggregate pass rate can hide the failure the business fears |
| **Incident** | Passed at **96.7%** with **six** regulated-claim cases while production ran **8.6%** unsupported claims |
| **Neighbours** | A post-upgrade regression is the gate **run retroactively**; an evaluation strategy is the gate **built from nothing** |
| **Failure policy** | Missing evidence blocks, thin evidence holds, dashboards degrade while the gate keeps its record |
| **Rollout** | Trust earned on **one application** first, then graders, then latency and cost gates, then a shared schema |
| **Delivery** | The fifty minutes go mostly to **evaluation design**, closed by the two-minute answer |
| **Cost** | The eval bill falls by tiering judges and sampling the easy majority, **never by thinning the critical slices** |

---

## Flashcard Drill

<!-- DIAGRAM:quick-review START -->
The HTML version has an interactive flashcard deck built from this page. Every card's answer also appears in the sections above, except the four marked "added", which come from the full casebook's Practice follow-ups.
<!-- DIAGRAM:quick-review END -->

---

## Quick Recall: Lines to Say in the Interview

- "Who may override, and how is that recorded?"
- "LLM graders score; deterministic policy and authorised humans decide."
- "Three million executions a day, 278 to 694 calls a second in a six-hour window."
- "The safety floor and every critical slice pass on their own."
- "Missing evidence blocks; thin or disputed evidence holds."
- "96.7% on 120 cases, six regulated cases at 83.3%, 8.6% unsupported claims in production."
- "Version the policy mode, so warn-only can't bypass the gate."
- "Sample the easy majority; never thin the highest-risk slice."
