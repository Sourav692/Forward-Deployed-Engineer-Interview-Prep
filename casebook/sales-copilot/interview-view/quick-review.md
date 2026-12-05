# Sales Copilot — Quick Review (Interview Format)

> **One sentence:** build the brief before the meeting as the rep, recheck access when serving it, cite every fact, block unapproved external claims, and preview every CRM write.

## 30-Second Cheat Sheet

- **Five outputs by risk:** read-only, draft-only, approved write-back.
- **Three lanes:** precompute, ask, write.
- **Two final gates:** the **claim verifier** (blocks) and the **rep's approval** (before any CRM write).
- **A snapshot never authorises access.** Recheck after a territory change.
- **Counts and IDs** use reviewed CRM operations; counts obey the **zero-leak** rule.
- **Targets (source examples):** asks in **3 to 8 seconds**, **90%** grounded, **95%** citations, **80%** task completion, **95%** escalation, **zero** violations.
- **Regression:** **96.7%** over **120** hid **83.3%** over six; online **8.6%** vs **1.2%**.

---

## 1. Recall the three lanes and two final gates

### Five outputs by risk

| Output | Tier |
|---|---|
| **Account summary, opportunity risks** | Read-only |
| **Discovery questions, email drafts** | Draft-only |
| **CRM update suggestions** | Preview and approval before write-back |

### Ask first

1. The **workflow** and its decision.
2. Who **uses** and who **reviews**.
3. Which tasks **read, draft or write**.
4. Which **sources and permissions**.
5. Which **claims and prices** are approved.
6. What must be **refused**.
7. The **30-day pilot** metric.
8. The **audit proof**.

### Three lanes

| Lane | Path |
|---|---|
| **Precompute** | Sources → ACL and territory mirror → structured store + hybrid index → snapshot built **as the rep** → permission-keyed cache |
| **Ask** | SSO → role and territory → route → authorised evidence → **fresh post-check** → cited answer or draft → **claim verifier** |
| **Write** | Proposed exact fields → preview → **human approval** → allowlisted idempotent gateway → CRM receipt |

- The **copilot LLM** summarises and drafts.
- A **bounded agent** handles ambiguous steps.
- Common CRM lookups are **deterministic**.
- The model **can't approve claims or writes**.

### Rules

- A snapshot is a **materialised view** and never authorises access; **recheck after a territory change**.
- CRM **org-wide defaults, owner, role hierarchy, territory, sharing rules and field masks** all matter.
- **Counts and ID lookups** use reviewed CRM operations, not vector similarity; counts obey the **same zero-leak rule** as excerpts.
- **Opportunity risk** comes from fetched fields and interactions, not model memory.
- **External claims** require approved playbook or policy evidence, and the verifier **blocks**.
- **Permission uncertainty and approval failures close the path.**

### Targets (source examples, not measured results)

| Item | Target |
|---|---|
| Interactive asks | **3 to 8 seconds** |
| Grounded claims | **At least 90%** |
| Correct citations | **95%** |
| Task completion | **80%** |
| Correct high-risk escalation | **95%** |
| Permission violations | **Zero** |
| Critical unsupported external claims | **Zero** |

---

## 2. Failure, rollout, latency and regression cards

### Failure card

| Event | Response |
|---|---|
| **CRM down** | Labelled, authorised stale snapshot; **no writes** |
| **Territory changed** | Invalidate and reauthorise |
| **Missing fact** | Say so |
| **Unapproved price or certification** | **Block the draft** |
| **Injected email or transcript** | Untrusted data; write tools gated **outside the model** |

### Rollout

**one connector + territory matrix → offline golden set → shadow mode → read-only pilot → approved drafts and writes**

- Gate **critical claim slices independently**.
- Measure **rep adoption** and **prep-time reduction** as well.

### Latency answer

- **30 to 45 second** prep likely comes from **agent steps and serial tools** (confirm in traces).
- **Fix:** precompute, route deterministically, cache with permission scope, parallelise safe reads, **bound the graph**.
- **Measure:** step count, tool time, cache hit rate, p95, cost per workflow.

### Regression card

- An aggregate **96.7%** over **120** cases hid regulated claims at **83.3%** over six.
- Online unsupported claims hit **8.6%** against **1.2%** after a **model upgrade** and a **warn-only verifier**.
- **Fix:** roll back the route, restore blocking, add claim-level critical gates.

> **Interview close:** "The system is useful only when the rep trusts both the account facts and the boundary around them: authorised evidence, approved claims, and approved writes."

---

## Flashcard Drill

<!-- DIAGRAM:quick-review START -->
The HTML version has an interactive flashcard deck built from this page. Every card's answer also appears in the sections above, except the four marked "added", which come from the full casebook's Practice follow-ups.
<!-- DIAGRAM:quick-review END -->

---

## Quick Recall: Lines to Say in the Interview

- "Build it as the rep, recheck when serving, cite every fact."
- "Read-only, draft-only, approved write-back."
- "A snapshot is a materialised view; it never authorises access."
- "Counts obey the same zero-leak rule as excerpts."
- "Risk comes from fetched fields, not model memory."
- "The verifier blocks unapproved external claims."
- "Prep at 30 to 45 seconds: confirm in traces, then bound the graph."
- "96.7% over 120 hid 83.3% over six."
