# Scoping Doc to Deployed Agent in Two Weeks — Quick Review (Interview Format)

> **One sentence:** start the clock only when outcome, SME and sources are real, pass seven stages on signed evidence, ship a drafting agent behind a human, and say plainly which numbers are scripted.

## 30-Second Cheat Sheet

- **Ask first:** metric and baseline, sponsor and SME, sources and credentials, reuse vs bespoke, failed-gate policy, approval and rollback.
- **Seven gated stages** over **14 days**; pending access **escalates on day 3**.
- **Six gates, three signers:** security reviewer, customer SME (×2), FDA (×2), sponsor.
- **Deny rules:** `wrong_role`, `no_evidence`, `prior_gate_incomplete`. Deny overrides; every attempt logged.
- **Agent:** redact → classify → read-only retrieve → grounded draft → checks → human approval → telemetry.
- **The model can't approve itself:** the delivery gates are deterministic.
- **Northwind:** **5 of 6** reused (**83%**), **4m12s**, **63%**, **0.83 vs 0.75**, **0.27** override, **17** gate tests.
- **All scripted;** week-four retention unobserved. Name the gaps.

---

## 1. Recall the Stages, Gates and Agent

### Ask first

1. Success metric and baseline?
2. Sponsor and SME?
3. Data sources and credentials?
4. Reuse versus bespoke?
5. Failed-gate policy?
6. Human approval and rollback?

### Seven gated stages

**Intake → security (days 1–2) → data access (3–4) → golden set (5–7) → baseline evaluation (8–9) → shadow + rollback (10–11) → limited production (12–13) → sponsor go/no-go and handover (14)**

- Each needs **the right signer, evidence and the prior gate**.
- **Pending access escalates on day 3.**

| Gate | Signer |
|---|---|
| `security_review_passed` | Security reviewer |
| `data_access_granted` | Customer SME |
| `golden_set_signed_off` | Customer SME |
| `eval_baseline_met` | FDA |
| `rollback_tested` | FDA |
| `success_metrics_met` | Sponsor |

### Deny rules

- `wrong_role`, `no_evidence`, `prior_gate_incomplete`.
- **Deny overrides**; **every attempt logged**.

### Agent runtime

**Zendesk → PII redaction → LLM classification → knowledge base + read-only CRM → grounded LLM draft → escalation and grounding checks → human approval and send → telemetry**

- **The delivery gates are deterministic; the model cannot approve itself.**

### Demo facts and caveat

| Northwind demo fact | Value |
|---|---|
| Components reused | **Five of six (83%)** |
| First response | **4m12s** |
| Zero-edit sends | **63%** |
| Evaluation | **0.83** against a **0.75** baseline |
| Rollback | Note says "**&lt;2 min**" (**not timed**) |
| Override rate | **0.27** |
| Gate tests | **17** |

- **These are scripted demo results**, and **week-four retention is unobserved**.
- **Remaining gaps:**
  - Real provisioning
  - Evaluation wiring
  - Versioned rollback
  - Scope-change control

---

## 2. Key Takeaways

1. **The round is an operating-model question**; speed is a side effect of reuse and hard gates.
2. **Five clarifying questions each change a box:** SLA or target, go/no-go owner, reusability, hard failure, scope of adoption.
3. **The requirements are the scoping document:** two measurable metrics, a named SME, named sources, constraints and stated non-goals.
4. **Two systems share the board:** the gated delivery pipeline and the triage agent it produces.
5. **Fourteen days run in a fixed order**, and each stage exits only when a checkable thing is true.
6. **Every gate is a decision** by an allowed role, with evidence, in order; **seniority is not an override**.
7. **Intake refuses** rather than start a clock against something unmeasurable.
8. **The accelerator reuse rate, 83% on Northwind**, turns "productised" into a number.
9. **Risk mitigations are checks in code**, with change control named as the open gap.
10. **A real gate still needs an evidence bar** with a required shape, and the delivery process meets the **same security bar as the product**.
11. **A stalled engagement names its gate**, and scale means **FDA capacity, not data volume**.
12. **The Northwind numbers are one engagement run once**; the proof is that the gates enforce themselves.
13. **The Northwind triage case is the anchor's running case** in prose, code and verified output.
14. **The hour goes to gates and reuse**, and the close makes **two gates unskippable first**.
15. **Pilot cost is a success metric agreed at intake**, capped, sampled and reported beside quality.

> **Close (source's line):** "I start the clock only when outcome, SME and sources are real. Each phase has evidence and an owner. I shadow, prove rollback, then limit production and let the sponsor make an informed go/no-go decision."

---

## Flashcard Drill

<!-- DIAGRAM:quick-review START -->
The HTML version has an interactive flashcard deck built from this page. Every page card's answer also appears in the sections above; cards marked "added" come from the full casebook's Practice follow-ups.
<!-- DIAGRAM:quick-review END -->

---

## Quick Recall: Lines to Say in the Interview

- "I start the clock only when outcome, SME and sources are real."
- "Seven stages over fourteen days; pending access escalates on day 3."
- "Security reviewer, SME twice, FDA twice, then the sponsor."
- "Wrong role, no evidence, prior gate incomplete: deny overrides, and every attempt is logged."
- "The delivery gates are deterministic; the model cannot approve itself."
- "Five of six components reused, 83%."
- "4m12s, 63% and 0.83 against 0.75 are scripted demo values; week-four retention is unobserved."
- "Pilot cost is a success metric agreed at intake, capped, sampled and reported beside quality."
