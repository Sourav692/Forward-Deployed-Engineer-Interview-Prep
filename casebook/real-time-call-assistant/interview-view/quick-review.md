# Real-Time Call Assistant — Quick Review (Interview Format)

> **One sentence:** precompute before, use a small streamed model during, and do careful reviewed enrichment after. Consent and redaction guard the data; human approval guards CRM writes.

## 30-Second Cheat Sheet

- **Ask first:** what must fit in 3 s, can context be precomputed, is streaming OK, which facts must be current, what happens on timeout.
- **Three clocks:** hours **before**, three seconds **during**, minutes **after**.
- **The lanes share** the snapshot and the transcript store **and nothing else**.
- **Fail closed:** no consent, failed redaction, no rep approval.
- **The budget:** about **2.0 s** to the first bullet, about **1 s** of headroom under a **3 s** p95 target.
- **Evaluate by purpose:** action precision and recall, factual consistency, field coverage, CRM accuracy, edit distance.
- **Roll out post-call first**, live suggestions for a small cohort next, auto-apply only for proven fields later.

---

## 1. Ask first

1. What must fit in **3 seconds**?
2. Can context be **precomputed**?
3. Is **streaming** acceptable?
4. Which facts must be **current**?
5. What happens on **timeout**?
6. Which **languages and call types**, which **consent rules**, and **who approves CRM changes**?

---

## 2. Three clocks

| Clock | What runs |
|---|---|
| **Before** | A **permission-scoped account snapshot**, built **as the rep**, cached by **account and permission signature** |
| **During** | consent → VAD and streaming ASR with diarization → redact → trigger → small prompt with snapshot slice → fast LLM → **two or three short streamed bullets**. **Timeout means silence.** |
| **After** | queued larger LLM → cited summary and actions → **confidence-scored CRM proposal** → rep approval → **idempotent write** |

- **The three lanes share the snapshot and the transcript store and nothing else.**

---

## 3. Boundaries

| Boundary | Rule |
|---|---|
| **Consent** | No consent: **no recording, transcription or suggestion** |
| **Redaction** | Failed redaction: **no transcript storage and no model call** |
| **CRM write** | The model **proposes** CRM changes; the rep **authorises** the write through an **idempotent gateway** |
| **Permissions and live facts** | Snapshot permissions **mirror the rep**; live facts come from a **timed allowlist** and are marked **"check"** on a miss |
| **Payment data** | Card details are **paused or masked** in the recording; the **security code is never stored** |

- **Everything else degrades:**
  - a **stale snapshot** gives labelled generic guidance;
  - a **slow post-call job** stays queued;
  - a **CRM outage** leaves proposals pending.

---

## 4. Numbers and evaluation

### The source planning budget: about 2.0 s to the first bullet

| Stage | ms |
|---|---|
| VAD | 300 |
| ASR tail | 300 |
| Trigger | 100 |
| Snapshot | 100 |
| Playbook | 150 |
| First token | 400 |
| First bullet | 500 |
| Network and UI | 150 |

- Leaves **about 1 s** under a **3 s p95 target**.
- **Measure the real stage tails.**

### Evaluate

- **Summaries:** action precision and recall, factual consistency, required-field coverage, CRM accuracy and edit distance, **sliced by call type and language**.
- **Live lane:** first-bullet p95, timeouts, accept rate and cost per call.

### Roll out

1. **Post-call first.**
2. **Live suggestions** for a small cohort next.
3. **Auto-apply** only for proven fields, later.

> **Sixty-second close:** "Precompute before, use a small streamed model during, and do careful reviewed enrichment after. Consent and redaction guard the data; human approval guards CRM writes."

---

## 5. Key takeaways

- **Three systems on three clocks:** hours before, three seconds during, minutes after.
- **Requirements are stated so a test can fail them**, with the 3-second budget decomposed by stage and about a second of headroom.
- **Every input is personal data**, so each carries a sensitivity and a permission, and the snapshot is built as the rep.
- **One diagram, three lanes** that share the snapshot and transcript store and nothing else, with the **privacy and action boundaries** marked.
- **Precomputing the account snapshot** removes the CRM from the three-second lane.
- **The live lane** streams transcription, triggers only on answerable questions, and sends a small prompt to a small model.
- **Diarization** keeps speakers straight, **redaction** runs on the stream before storage, and a **scheduler** enforces retention.
- **The post-call lane** uses a larger model and a fixed schema in which **every item cites its transcript span**.
- **The assistant proposes** CRM changes with confidence scores, and **a person approves every write**.
- **Consent, redaction and the CRM write fail closed**; everything else degrades, and the live lane degrades to silence.
- **Summaries are evaluated by purpose**, with action-item precision and recall the sharpest measure, sliced by call type and language.
- **Rollout starts post-call**, where there's no latency risk, and adds live suggestions once the evaluation set exists.
- **The hour goes to** the three clocks, the budget, redaction and the evaluation question.
- **The sub-3-second pivot** is answered by the split: precompute before, small and streamed during, async after.

---

## Flashcard Drill

<!-- DIAGRAM:quick-review START -->
The HTML version has an interactive flashcard deck built from this page. Every card's answer also appears in the sections above, or in the full casebook's Practice follow-ups for cards marked "added".
<!-- DIAGRAM:quick-review END -->

---

## Quick Recall: Lines to Say in the Interview

- "Three systems on three clocks: hours before, three seconds during, minutes after."
- "The lanes share the snapshot and the transcript store and nothing else."
- "No consent, no recording. Failed redaction, no storage and no model call."
- "The model proposes; the rep authorises the write through an idempotent gateway."
- "About two seconds on paper, about one second of headroom under three."
- "A missed live lookup says 'check'; it never guesses a price."
- "Score summaries by purpose; action-item precision and recall is the sharpest."
- "Post-call first, a small live cohort next, auto-apply only for proven fields."
