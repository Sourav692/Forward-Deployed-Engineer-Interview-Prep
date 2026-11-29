# Evaluation and Release Gating — Case Brief (Interview Format)

> **The case in one line:** one shared gate that decides whether a prompt or model change may ship, returning pass, block or hold with evidence.

## 30-Second Cheat Sheet

- **The product:** a shared platform for about **30 AI applications** whose teams change prompts and models **every week**.
- **The decision:** every change gets **pass**, **block** or **hold**, with an owner, a threshold and a record.
- **A dashboard is not a gate:** a dashboard reports numbers nobody must act on. A gate decides.
- **The tension:** a gate strict enough to stop a bad release can get **slow or expensive enough that teams route around it**.
- **The comparison:** a frozen **candidate** against a pinned production **baseline**, on **quality, safety, latency and cost**.
- **The hard part is trust:** a sales copilot passed **96.7%** of **120** cases, but its **6** regulated-claim cases passed at **83.3%**, and unsupported claims rose from **1.2%** to **8.6%** in production.
- **The rules:** missing evidence **blocks**, thin evidence **holds**, only an authorised owner **overrides**.

---

## 1. Decide Whether One Change May Ship

### The product

- A company runs about **30 AI applications**: support assistants, internal copilots, narrow workflow tools.
- Teams change their **prompts and models every week**.
- Each change raises one question somebody must answer: may it go to production, should it be stopped, or does a person need to look first?
- This case designs the shared platform that makes that decision. The three outcomes are **pass**, **block** and **hold**.

### Why a dashboard is not enough

- A dashboard of scores reports numbers that **nobody is obliged to act on**.
- A release gate **makes a decision**, and that decision has an **owner**, a **threshold** and a **record**.
- **The tension the whole design manages:** a gate strict enough to stop a bad release can become slow or expensive enough that teams route around it.

### The terms that carry the whole case

| Term | Meaning |
|---|---|
| **Candidate** | The proposed change, frozen as a bundle of versioned artifacts: prompt, model, retrieval configuration, tool manifest and policy settings |
| **Baseline** | The version currently in production, pinned so it can't move while we compare against it |
| **Suite** | A versioned set of test cases |
| **Golden set** | The curated core of the suite, with expected behaviour and labels a team trusts |
| **Rubric** | The written scoring guide for a dimension that needs judgement, such as "is every claim supported?" |
| **LLM grader** (LLM-as-judge) | A large language model used to score outputs against a rubric. Powerful and fallible: it can confidently reward the wrong answer |
| **Slice** | A subset of cases that share a property, such as every case about regulated claims |
| **Critical slice** | A slice whose failure the business can't accept, however good the average looks |

### The hard part: trusting the decision

- In the source's incident, a **sales copilot** passed **96.7% of 120** release cases. It looked healthy.
- Only **six** of those cases tested **regulated claims**, and that slice passed at **83.3%**.
- In production, drafts with unsupported claims rose from **1.2%** to **8.6%**.
- **The aggregate score hid the failure the business feared most.** The incident deep dive covers it in full.

---

## 2. Follow One Change Through the Gate

**The change:** a refund bot's team wants to change its prompt. The source traces it end to end:

1. **Release request.** Someone files it with **frozen artifacts**: the new prompt, the model, the retrieval and policy settings. Nothing in the bundle may change during the evaluation.
2. **Sandboxed run.** A versioned suite and rubric run against the candidate in a **sandbox** (an isolated execution environment). The test never touches live customers.
3. **Scoring.** **Deterministic checks** (fixed rules such as "does the output match the schema?") and a **calibrated LLM grader** score **four dimensions**: quality, safety, latency and cost.
4. **Policy compares with the pinned production version.**
   - Suppose **groundedness** (the share of answers supported by retrieved evidence) drops by **2%**.
   - Whether that automatically blocks or waits for a person is a **threshold the owners set before the run**, not a judgement made after seeing the result.
5. **Hold.** A hold goes to the **risk owner**, the person accountable for that application's release risk. A random engineer can't override it.
6. **Learn.** If production later finds a failure the suite missed, that case becomes a **golden-set case before the next release**.

- **The loop:** pin the candidate → evaluate against the baseline → decide pass, block or hold → learn from production.
- **Nothing ships on a feeling** that the new version seems better.

### The core gate (the source's figure, as a flow)

**Score the pinned candidate → evidence complete?**
- **No** → **block**.
- **Yes** → **every slice within limits?**
  - **Yes** → **pass**.
  - **No** → **block**.
  - **Unsure** (too few cases or disputed scores) → **hold for the risk owner**.

### Why the order of the two checks matters

- **Missing evidence is checked first.** A run that never finished can't reach the slice comparison and accidentally pass.
- **Only complete evidence gets judged.**
- **The slice question has three answers, not two:** within limits passes, outside limits blocks, unsure holds.

---

## 3. What You Need to Design

### The task in one paragraph

- Design **one shared gate** for about **30 applications**.
- It compares each candidate with a **pinned production baseline**.
- It returns **pass, block or hold** with evidence for **quality, safety, latency and cost**.
- **The grader scores; policy code and authorised people decide.**

| Rule | What it means |
|---|---|
| Strong aggregate, failed critical slice | **Never releases** |
| Strong aggregate, failed safety floor | **Never releases** |
| Missing evidence | **Blocks** |
| Evidence too thin to support a conclusion | **Holds** |
| Override | **Only an authorised owner** |

### Out of scope

- **Automatic prompt or model tuning.**
- **Broad sharing of datasets between tenants.** A **tenant** is one application team's isolated workspace.

### The same gate answers more prompts

- **"The model got worse after an upgrade."**
- **"We have no evaluation strategy."**
- The source treats the **sales-copilot incident** and a **cost pivot** ("the eval bill tripled") as variations on the same design, and so does this casebook.

### Who it's for

- Engineers preparing for **forward deployed, solutions or applied-AI engineering** interviews.
- Especially a round on **evaluation platforms** or **release processes for prompt and model changes**.

### What it assumes you know

- Golden sets, rubrics and LLM-as-judge.
- Basic statistics such as **confidence bounds**.
- **CI release pipelines** (continuous integration: the automated pipeline that tests every change).

### By the end you should be able to

- Explain the gate **end to end**.
- Answer follow-ups on:
  - Load sizing
  - Grader calibration
  - Slice coverage
  - Failure policy
  - Rollout
  - Evaluation cost

### How the sections divide the work

- **Design walkthrough:** the complete interview answer, in reasoning order.
- **Technical deep dives:** the data model, the decision code, the statistics, the full incident, the two neighbouring prompts, the threat model and the cost answer.
- **Practice** (in the full casebook): the source's self-checks and follow-ups behind reveals.
- **Quick review:** the card for the night before.

> **Caveat:** every traffic figure, threshold, calendar and dollar amount in this case is a **source planning assumption or an illustrative example**, not a measured result of this prototype.

---

## Quick Recall: Lines to Say in the Interview

- "A dashboard reports scores. A gate makes a decision, with an owner, a threshold and a record."
- "Every change gets pass, block or hold."
- "The candidate is frozen; the baseline is pinned."
- "The grader scores; policy code and authorised people decide."
- "Missing evidence blocks. Thin evidence holds."
- "96.7% on 120 cases hid a six-case regulated slice passing at 83.3%."
- "The threshold is set before the run, not after seeing the result."
