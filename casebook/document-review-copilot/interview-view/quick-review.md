# Document Review Copilot — Quick Review (Interview Format)

> **One sentence:** build a versioned evidence-to-draft pipeline whose parser, citations and approval transitions can be tested independently, and keep the final professional decision with the named reviewer.

## 30-Second Cheat Sheet

- **Scope first:** the user and the case, then **permitted evidence** and the **effective rule version**.
- **Validate coverage** before extraction counts; unread critical content **blocks ingestion**.
- **Missing facts stay missing.** Gaps stay visible.
- **Citations point to supporting spans**, verified before review.
- **Material actions wait for approval** by the required professional.
- **Gate groundedness and citation apart:** **0.91** can sit beside **0.38**.
- **9 of 17 tables = 52.9%.** Higher top-k can't recover an omitted table.
- **Small models for routine extraction, strong drafting for flagged cases;** offline → shadow → one reviewer category.

---

## 1. Recall the processing and approval path

### The path

**Scope user and case → retrieve permitted evidence + effective rule version → validate document coverage → extract fields with supporting spans → compare requirements, keep gaps visible → draft only from that evidence → verify material citations → required professional approval → record versions, edits and final state**

- **Record:** source and configuration versions, reviewer edits and the final state.

### Six rules govern the path

1. **The copilot drafts.** It doesn't decide.
2. **Rules match case attributes and effective dates.**
3. **Unread critical content blocks ingestion.**
4. **Missing facts stay missing.**
5. **Citations must point to supporting spans.**
6. **Material actions wait for approval.**

- Plus: **sensitive data stays scoped at every boundary.**

---

## 2. Recall the incident tests

### The numbers

| Test | Value | Lesson |
|---|---|---|
| **Wrong-clause incident** | Groundedness **0.91**, citation accuracy **0.38** | They can coexist. **Gate them separately** |
| **Parser incident** | **Nine of seventeen** tables = **52.9%** coverage | **Higher top-k** can't recover its omitted table |
| **Wrong-patient record** | Fails access checks | Fails **even if the answer would otherwise be correct** |

### Cost and rollout

- **Smaller models** for routine extraction; **stronger drafting** for flagged cases.
- **Monitor:**
  - The **flagged fraction**
  - **Cost per document**
  - **Cost per true issue**
  - **High-risk recall**
- **Rollout:** start **offline**, then **shadow**, then **one reviewer category**.
- **A disclaimer cannot authorise a submission or repair missing evidence.**

---

## 3. Close with the owned decision

> **Closing line:** "Build a versioned evidence-to-draft pipeline whose parser, citations and approval transitions can be tested independently, and keep the final professional decision with the named reviewer."

- **Versioned:** rules, parsers, prompts and thresholds are releases.
- **Tested independently:** parser coverage, citation spans and approval transitions each have their own gate.
- **Owned:** the named reviewer makes the professional decision; the copilot prepares it.

---

## Flashcard Drill

<!-- DIAGRAM:quick-review START -->
The HTML version has an interactive flashcard deck built from this page. Cards marked "added" come from the full casebook's Practice checks; every other card's answer appears in the sections above.
<!-- DIAGRAM:quick-review END -->

---

## Quick Recall: Lines to Say in the Interview

- "The copilot drafts; the named reviewer decides."
- "Rules match case attributes and effective dates."
- "Unread critical content blocks ingestion."
- "Missing facts stay missing."
- "Groundedness 0.91 beside citation accuracy 0.38: gate them separately."
- "Nine of seventeen tables is 52.9%, and higher top-k can't recover the omitted one."
- "A wrong-patient record fails access checks even if the answer is right."
- "A disclaimer can't authorise a submission or repair missing evidence."
