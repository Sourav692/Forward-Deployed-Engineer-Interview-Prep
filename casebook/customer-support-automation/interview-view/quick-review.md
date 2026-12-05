# Customer Support Automation — Quick Review (Interview Format)

> **One sentence:** a support assistant is a **routed decision pipeline**. The model **suggests**, the policy gateway **decides**, and uncertain or risky work reaches a **human with context**.

## Recall the Control Flow and First Release Gate

**channel → verify identity → classify intent and risk → fetch policy and live facts → draft or propose → policy gate → answer, approval or handoff → audit and learn**

### Who does what

- **Rules or a small model:** route.
- **LLM:** drafts.
- **Bounded planner:** only for multi-system cases.
- **Deterministic gateway:** checks
  - Identity assurance
  - Action allowlist
  - Scope
  - Value (threshold)
  - Freshness
  - Need for human review

---

## Five Rules

1. **Verify identity** before any account data or account tool.
2. **Confidence is not permission.** The gateway checks allowlist, threshold, freshness and approval.
3. **Systems of record stay the truth:** billing, orders, CRM and identity.
4. **Every write is idempotent.** Reconcile an uncertain side effect before any retry.
5. **Optimise safe resolution**, not raw deflection.

---

## Default Action per Case Type

| Case | Default |
|---|---|
| **FAQ** | Approved, versioned evidence or safe cache. Queue if evidence is weak. |
| **Order status** | Verify identity if needed, then a live order lookup |
| **Refund, address or payment change** | Live facts + assurance + gateway. **Human approval over threshold.** |
| **Legal, safety or conflicting evidence** | Human handoff |
| **Identity failure** | **No account tools** |
| **Timeout after a possible side effect** | Pending reconciliation. **Never blind retry.** |

---

## State: The Three Records

- **Case:** versioned, so stale writes fail instead of overwriting humans.
- **ProposedAction:** keeps the **immutable** outcome.
- **Handoff** carries:
  - Original message
  - Identity status
  - Intent and risk
  - Evidence
  - Policy checks
  - Tool outputs and errors
  - Attempted actions
  - **Why automation stopped**

---

## Numbers to Remember

| Item | Value |
|---|---|
| Tickets | **2M / month** ≈ **67,000 / day** |
| Peak load | **100 QPS** |
| Languages | **20** |
| Model calls | **≈ 4.2M / month** |
| Retrieval calls | **2.2M–2.4M / month** |
| p95 latency by risk | **3 s** routine · **8 s** ambiguous · **15 s** high-risk handoff |
| High-risk decisions | Made by **humans** |

**NetValue formula:**

`NetValue = time saved − model and retrieval cost − wrong-resolution cost − recontact cost`

---

## Failures to Rehearse

| Failure | Response |
|---|---|
| **Wrong policy answer** | Stop delivery → keep evidence and versions → hand off → add a regression case |
| **Billing lookup times out** | Block the action → hand off with the missing-fact reason |
| **Refund call times out** | Check the action record or ledger **before** doing anything again |
| **Model or language-route outage** | Narrow safe path, or the human queue |

---

## Release

### Go / no-go gate

- [ ] Stable retrieval
- [ ] Representative QA sample approved
- [ ] Correct fallback behaviour
- [ ] Complete logging
- [ ] Rollback exercised

### Metrics to track

- Safe automation rate
- Incorrect resolutions
- First-contact resolution
- Repeat contact
- CSAT
- p95 latency
- Cost per resolved case

### Rollout sequence

**agent-assist → narrow reversible intents → one tool class at a time → canary and sampling → kill switch per intent and tool**

---

## Variants (each changes one thing)

| Variant | What it adds |
|---|---|
| **Multi-tenant** | A **tenant predicate** on every retrieval and tool call. Gated on **zero** ACL red-team violations. |
| **ServiceNow / ITSM** | Priority and assignment using approved KB and CMDB context. Config changes go through the **existing ITIL process**. |
| **Complex agent** | A planner, used **only** for multi-system requests |

---

## Cost Control

**measure by intent → route by risk → bound calls, steps, tokens and retrieval → cache safe FAQ traffic**

- **Keep account facts live.** Never cache them.

---

## Interviewer Triggers: Short Answers

| Asked | Say |
|---|---|
| Why not a general chatbot? | It must decide whether to **answer, approve, act or hand off**. |
| The model is confident. | Confidence helps **routing**. It never overrides policy or missing facts, and the gateway still enforces permission. |
| Duplicate refund? | **Idempotency**, immutable action record, **ledger reconciliation** after a timeout. |
| Why a human? How does takeover work? | A **structured handoff** carries evidence, attempted actions and the stop reason. |
| What to automate first? | **High-volume, low-harm, stable, reversible** intents. |
| What proves success? | **Safe automation and customer outcomes**, not deflection alone. |
| They want 80% autonomy. | Define **resolved-without-recontact** first. Expand only where intent-level safety holds. |
| Costs spiked. | **Measure by intent**, route by risk, bound the work, cache safe FAQ answers. |

### Flashcard drill

<!-- DIAGRAM:quick-review START -->
The HTML version has an interactive flashcard deck built from this page. Every card's answer also appears in the sections above.
<!-- DIAGRAM:quick-review END -->


---

## Final Mental Model

**verify → classify risk → fetch authoritative facts → draft → policy gate → answer, approve or hand off → audit and learn**

> **Closing line:** "Reduce handling time without increasing harmful mistakes, and prove it with a gated rollout and customer outcomes."
