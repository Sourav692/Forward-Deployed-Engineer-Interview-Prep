# Build When Customer Data Is Poor — Quick Review (Interview Format)

> **One sentence:** measure what is wrong with the data first, build what it can already support, and turn every review minute into a trusted label.

## 30-Second Cheat Sheet

- **Model last:** first test whether the data can support a measurable improvement.
- **Eight failure types**, each with a week-one measurement. **Inconsistent labels** are the most dangerous.
- **One-week readiness:** day 3's two-SME relabel, scored with **κ** (floor **0.60**, green from **0.75**).
- **Outcomes κ = 0.81** (usable label); **failure codes κ = 0.52** (field to repair).
- **Repair pipeline + small decision layer.** Gates **quarantine, never default**.
- **Review queue = label factory.** Eval set small, trusted, **sized honestly**, reported per stratum.
- **Phase gates:** precision **≥ 95%**, κ **≥ 0.70**, agreement **≥ 85%** in shadow.
- **Cost = expert time, not tokens.**

---

## 1. Decisions to Recall

1. **Start by testing whether the data can support a measurable improvement**, not by picking a model.
2. **Clarifying questions** find which data defects touch the decision being improved, and **whether a rules or form fix is enough**.
3. **"Poor" splits into eight failure types**, each with its own week-one measurement and remedy.
   - **Inconsistent labels are the most dangerous**, because they look like ground truth.
4. **A one-week readiness assessment** produces a scorecard and a **build, narrow or not-yet** decision.
   - **Day 3's two-SME relabel, scored with kappa**, is the key measurement.
5. **Some designs tolerate poor data.** Say "not yet" only when **a red field blocks every route** and **no human process can supply the truth**.
6. **The worked warranty example** turns measured defects into **testable requirements**.
7. **The architecture is a data-repair pipeline** with a small decision layer on top.
8. **Quality gates at ingestion quarantine bad records** instead of defaulting them, and **data contracts fix defects at source**.
9. **The review queue is a label factory**, with corrections in the tool, deduplication, time splits and adjudication.
10. **The eval set starts small and trusted**, is sized honestly and is reported per stratum.
11. **Tell the customer with measurements**, and frame phase 0 as value.
12. **Phases exit on measured conditions**, with shadow mode before any live decision.
13. **Most failure modes come from trusting data or labels** more than the numbers justify.
14. **The forty-five minutes front-load diagnosis**, and the spoken answer ends on **shadow mode**.
15. **The dominant cost is expert time**, so spend it only where confidence is low and keep every correction.

---

## 2. Numbers to Recall

*All warranty figures are source assumptions for the worked example.*

| Item | Value |
|---|---|
| **Scenario** | **12,000** claims a month, peaks of **1,500** a day, **11** adjuster minutes per claim |
| **Week-1 defects** | **14%** of claims in both ERPs, **38%** coded "OTHER", **27%** missing serial number, **55%** of invoices and photos scanned |
| **Agreement** | κ = **0.81** on outcomes (usable label), κ = **0.52** on failure codes (not ground truth); floor **0.60**, green from **0.75** |
| **Targets** | **11 to 6** minutes per claim, "OTHER" **under 10%** on new claims, defect clusters to engineering **within two weeks** instead of about a quarter |
| **Gates** | Field precision **≥ 95%** (phase 1), system-versus-adjudicated κ **≥ 0.70** (phase 2), adjuster agreement **≥ 85%** in shadow (phase 3) |
| **Sample size at p = 0.8** | About **1,000** cases per arm for a **5**-point gain; **200** cases detect only about **11** points |
| **Routing warning** | **94%** offline against an **81%** baseline, about **78%** in production; about **83%** after dedup, time split and adjudicated relabel |

---

## Flashcard Drill

<!-- DIAGRAM:quick-review START -->
The HTML version has an interactive flashcard deck built from this page. Every card's answer also appears in the sections above, except the four marked "added", which come from the full casebook's Practice follow-ups.
<!-- DIAGRAM:quick-review END -->

---

## Quick Recall: Lines to Say in the Interview

- "I would not begin with model selection. I would first determine whether the available data can support a measurable workflow improvement."
- "Poor splits into eight failure types, and inconsistent labels are the worst because they look like ground truth."
- "Outcomes agree at 0.81, failure codes at 0.52, against a 0.60 floor."
- "Not yet only when a red field blocks every route and no human process can supply the truth."
- "Quarantine, never default, and fix it at source with a data contract."
- "The review queue is a label factory."
- "1,000 cases per arm for a 5-point gain; 200 cases see only about 11 points."
- "Shadow mode before any live draft, and 85% agreement isn't enough without kappa."
- "The expensive resource is expert time, not tokens."
