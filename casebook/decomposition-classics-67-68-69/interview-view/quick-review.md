# Decomposition Classics: 911, Bank Fraud, Medication Errors — Quick Review (Interview Format)

> **One sentence:** mission and inputs before any model, the riskiest unknown (always the data) sets the order, and a human boundary plus the existing process keep every design safe.

## 30-Second Cheat Sheet

- **The round scores** clarifying questions and narrated reasoning. It **fails** architecture-first answers and hand-waved evaluation.
- **Six steps, sixty minutes:** mission → owners → input map → ordered workstreams → walking skeleton → live re-plan.
- **The input map** (owner and quality-risk columns) stops anyone choosing a model before understanding its data.
- **Order by the unknown that could kill the project.** In all three cases, **the data**.
- **Probes are answered with** human boundaries, guardrail metrics, staged evaluation and the existing process as fallback.
- **911:** decompose time to scene; protect the **worst district's 90th percentile**; dispatcher in charge.
- **Fraud:** single queue plus one reconciled label in **90 days**; shadow model changes nothing until model risk signs.
- **Medication:** only flag; measure first; **alert fatigue is a safety risk**. **Cost:** cheap in compute, expensive in people.

---

## 1. The Method and What the Round Scores

- **What scores:** clarifying questions and **narrated reasoning**.
- **What fails:** **architecture-first** answers and **hand-waved evaluation**.
- **Six steps on a sixty-minute clock** turn a vague prompt into:
  1. A mission
  2. Owners
  3. An input map
  4. Ordered workstreams
  5. A walking skeleton
  6. A live re-plan
- **The input map**, with its **owner** and **quality-risk** columns, stops anyone choosing a model before they understand its data.
- **Workstreams go in order of which unknown could kill the project.** In all three cases that's **the data**.
- **The follow-up probes are answered with:**
  - Human boundaries
  - Guardrail metrics
  - **Staged evaluation:** backtest → shadow → matched pilot
  - The **existing process as fallback**

---

## 2. Three Cases in One Line Each

| Case | First move | Protects | Model | Human boundary | Curveball answer |
|---|---|---|---|---|---|
| **911 response** | **Decompose time to scene** first | The **worst district's 90th percentile** | Travel-time regression plus coverage optimisation | **Dispatcher stays in charge** | Lost GPS → sensor estimates, **wider equity error bars**, a **sensor-rich pilot district** |
| **Bank fraud** | **Single investigator queue** and **one reconciled label** in **90 days** | Customers from false positives; **unlabelled means uninvestigated** | Shadow model on **one fraud type** | Changes nothing **until model risk signs** | Withheld system C → report **two of three systems**, not unification |
| **Medication errors** | **Measure the error rate** before trying to reduce it | Nurses from **alert fatigue**, treated as a **safety risk** | System **only flags** | **Pharmacists confirm before nurses are alerted**; schedules aggregated by ward and shift, **never used to rank nurses** | No bedside scanning → the best recommendation **may be scanning itself** |

- **Side by side:** the **mission**, the **riskiest input** and the **human boundary** change. **The language model is never the core.**

---

## 3. Openers and the Cost Line

- **Each two-minute opener names the hidden conflict and the first slice** before anything is drawn.
- **The cost pivot lands on people, not tokens:**
  - These systems are **cheap in compute and expensive in people**.
  - **Sample** human review.
  - **Reuse the reviewed set** for evaluation.
  - Keep language models **on notes, in batch, off the event streams**.

> **One-line cost answer (source's version):** "These systems are cheap in compute and expensive in people, so sample human review, reuse the reviewed set for evaluation, and keep language models on notes, in batch, off the event streams."

---

## Flashcard Drill

<!-- DIAGRAM:quick-review START -->
The HTML version has an interactive flashcard deck built from this page. Cards marked "added" come from the Practice follow-up probes in the full casebook. Every page card's answer also appears in the sections above.
<!-- DIAGRAM:quick-review END -->

---

## Quick Recall: Lines to Say in the Interview

- "Before I draw anything, I want to pin down the mission and the conflict it hides."
- "The riskiest unknown goes first, and here it's the data, not the model."
- "Backtest, then shadow, then a pilot against a matched comparison."
- "The existing process stays the primary path; the system adds a check."
- "For 911 I protect the worst district's 90th percentile, and the dispatcher stays in charge."
- "In 90 days the bank gets one queue and one reconciled label, and nothing changes a decision until model risk signs."
- "For medication the system only flags, and alert fatigue is a safety risk."
- "No bedside scanning? The best recommendation may be the scanning itself."
- "Cheap in compute, expensive in people."
