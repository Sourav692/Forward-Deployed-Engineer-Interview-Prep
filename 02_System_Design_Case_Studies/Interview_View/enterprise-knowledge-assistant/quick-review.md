# Enterprise Knowledge Assistant — Quick Review (Interview Format)

> **One sentence:** build a permission-aware evidence pipeline whose answers trace to authorised, current passages, then expand only when leakage, quality, freshness and operational gates hold.

## 30-Second Cheat Sheet

- **A versioned copy** of authoritative content and permissions, kept current by **change events and reconciliation**.
- **The trust path:** verify identity → tenant + permitted-record search → fuse ranks → **recheck policy** → rerank → select evidence → generate → **verify citations**.
- **Stop disclosure** whenever the permission decision is uncertain.
- **Five rules** carry the design; **prompt instructions can't substitute** for them.
- **Example scale:** **100,000 employees**, **50 million chunks**, **20 average QPS**, **100 peak QPS** → about **300** in-flight generations.
- **100 ms full answer** → precomputation or a **verified cache**, with current permissions checked.
- **Separate gates:** zero leaks, grounded claims, correct citations, freshness, recall, high-risk escalation, task completion.
- **Start small:** **one corpus, three personas**.

---

## 1. Recall the trust path

### The path

**Versioned copy (change events + reconciliation) → verify identity → search restricted to tenant and permitted records → combine retrieval ranks → recheck policy → rerank → select evidence → generate → verify citations → answer**

- **Stop disclosure whenever the permission decision is uncertain.**

### Five rules carry the design

1. **Missing permissions exclude a document.**
2. **Authorisation happens before model exposure.**
3. **Freshness and access are different checks.**
4. **Citations must support claims.**
5. **Insufficient evidence** → qualification, abstention or escalation.

- **Prompt instructions can't substitute for those controls.**

---

## 2. Recall the tests and numbers

### Numbers

| Item | Value |
|---|---|
| Employees | **100,000** |
| Chunks | **50 million** |
| Average load | **20 QPS** |
| Peak load | **100 QPS** |
| In flight at peak | About **300** generations (100 QPS × **three-second mean**), **before** burst and retry headroom |
| Budgets | Per-stage **p95** and per-workflow **cost** |
| 100 ms full answer | Generally needs **precomputation or a verified cache**, with **current permissions** checked |

### Gates and rules

- Release gates **stay separate:**
  - [ ] **Zero** permission leaks
  - [ ] Grounded claims
  - [ ] Correct citations
  - [ ] Freshness
  - [ ] Retrieval recall
  - [ ] High-risk escalation
  - [ ] Task completion
- **Start with one corpus and three personas.**
- **A failed provider** can trigger a **tested fallback**. **A failed policy decision must stop disclosure.**
- **Cache keys and invalidation** must carry **permission and version context**.

---

## 3. Close in one sentence

> **Sixty-second close:** "Build a permission-aware evidence pipeline whose answers can be traced to authorised, current passages, then expand only when leakage, quality, freshness and operational gates hold."

---

## Flashcard Drill

<!-- DIAGRAM:quick-review START -->
The HTML version has an interactive flashcard deck built from this page. Cards marked "added" come from the Practice checks in the full casebook. Every page card's answer also appears in the sections above.
<!-- DIAGRAM:quick-review END -->

---

## Quick Recall: Lines to Say in the Interview

- "The request uses a versioned copy of content and permissions, kept current by events and reconciliation."
- "Authorisation happens before model exposure."
- "Missing permissions exclude the document."
- "Freshness and access are different checks."
- "A hundred peak QPS at a three-second mean is about three hundred generations in flight."
- "A failed provider gets a tested fallback; a failed policy decision stops disclosure."
- "Zero leaks is its own gate, separate from quality."
- "One corpus, three personas, then expand."
