# Real-Time Call Assistant — Case Brief (Interview Format)

> **The case in one line:** a short hint on the rep's screen during a live call, then a reviewed summary and CRM proposal after it, with consent, redaction and the rep's approval never bent to save time.

## 30-Second Cheat Sheet

- **The product:** during a live sales or service call, the rep gets a **short hint on screen**; after the call, a **summary, action items** and a **proposed CRM update**.
- **The clock:** a useful bullet must appear within **about three seconds** of the customer finishing a question.
- **Privacy rule 1:** **no recording consent, nothing transcribed.**
- **Privacy rule 2:** if **redaction fails**, no transcript is persisted or sent to a downstream language model.
- **The action rule:** the model **never writes to the CRM**. It proposes; the rep approves.
- **The core idea:** **prepare before** the call, **keep the live suggestion tiny**, **do the careful work after** with a human on every write.
- **Every timing is a planning allocation**, not a measured vendor guarantee or a production result.

---

## 1. A suggestion during the call, a reviewed record after it

### The product

- A **sales or service rep** is on a live call.
- While the customer talks, the rep wants a **short hint on screen**:
  - the answer to a pricing question;
  - a reply to an objection;
  - the status of an open support case.
- After the call, the rep wants a **summary**, a **list of action items** and the **CRM record updated**.

> **CRM** (customer relationship management) = the sales and customer system of record. Salesforce is the usual example.

### The constraints that shape everything

- **Time.** A useful bullet must appear within **about three seconds** of the customer finishing a question.
  - So slower work can **never sit on that path**.
- **Consent.** Without recording consent, **nothing is transcribed**.
- **Redaction.** If transcript redaction fails, **no transcript is persisted or sent to a downstream language model**.
  - Speech recognition necessarily processes the audio earlier, under a **separately approved audio-processing contract**.
- **Writes.** The model **never writes to the CRM**. It proposes changes, and the rep approves them.

### The terms that carry the rest of the case

| Term | Meaning |
|---|---|
| **ASR** (automatic speech recognition) | Speech-to-text. In a live call its delay and its errors flow into every later step. |
| **Diarization** | Labels who said each part of the transcript: rep or customer |
| **PII** (personally identifiable information) | Anything that identifies a person: name, phone number, card number, account number |
| **VAD** (voice activity detection) | Works out when someone has started or stopped talking |
| **p95 target** | The time that 95% of requests must beat |

- **Start the clock at the actual end of speech**, including the silence the detector waits through.
- Starting it only at the detector event would **hide that delay**.

### The design in one idea

**account snapshot (before the call) → consent and redaction gate → small, fast model → live bullet (during) → summary + CRM proposal (after) → rep approval**

- The gate's fail branch: **consent or redaction fails → no transcript or suggestion.**

- **Read the source's overview figure left to right:**
  - The **account snapshot exists before** the customer says anything.
  - The **consent and redaction check is a gate**. When it fails, the branch ends in "no transcript or suggestion".
  - **Only after it passes** does the small, fast model produce a live bullet.
  - **Only after the call** does the slower work produce a summary and a CRM proposal, which **stops at the rep's approval**.

---

## 2. Follow Sara's call with Acme

**The setup:** Sara is a rep with a call booked with Acme **this afternoon**.

1. **This morning.**
   - The system builds Sara's **account snapshot** for Acme: account summary, open opportunities, recent interactions, open cases and approved playbook answers.
   - It builds the snapshot **as Sara**, so it holds only what Sara may see in the CRM.
2. **Call start.**
   - Recording consent must **already be in place** for this call's region.
   - Without it, the assistant **does not record, transcribe or suggest**.
3. **The customer asks a question.**
   - The system waits for **end-of-utterance**.
   - Streaming ASR has **most of the text ready**.
   - PII is **redacted before** the text is stored or sent to any model.
4. **The live bullet.**
   - A **small prompt** goes to a **fast model**: the recent turns, a slice of the snapshot and perhaps **one live fact** such as current price.
   - **One short bullet** appears on Sara's panel in **about three seconds**.
   - If the model misses the deadline, **the panel stays silent** rather than stalling or arriving late.
5. **After hang-up.**
   - A **slower, larger model** drafts a summary, action items and proposed CRM field changes.
   - Each one is **tied to the part of the transcript** it came from.
6. **Sara's decision.**
   - Sara **edits and approves** any CRM write.
   - **Nothing reaches the CRM** without that approval.

- **Short version:** prepare before, suggest tiny during, enrich after, with a human on writes.
- **What Sara receives:** a **silent panel or two or three short bullets** during the call, and a **reviewable draft** after it.

---

## 3. What you need to design

### The task

- Design the assistant **end to end at interview depth**, starting from its **dangerous constraint**.

### The dangerous constraint

- The live suggestion must fit in **about three seconds**...
- ...**without breaking consent, redaction or the rep's approval on CRM writes**.

### Follow-ups to be ready for

- The latency budget
- Precomputation
- Streaming
- Privacy and permissions
- Summary evaluation
- Failure handling
- Rollout

### Scope

| In scope | Out of scope (a different product) |
|---|---|
| A **short live bullet** for the rep | **Speaking answers aloud** to the customer (voice output) |
| A **careful summary and CRM proposal** later | **Sending follow-up messages automatically** |

- **Shared with the Sales Copilot case:** the **account snapshot** and the **preview-then-approve** pattern.
- **A separate sub-3-second sales drill** asks about the live lane on its own. The full casebook's Practice section works through that drill.

### Who it's for

- Engineers preparing for **forward-deployed, solutions or applied-AI engineering** interviews.
- Especially a round on a **real-time or latency-bound LLM** (large language model) system with **streaming input**.

### What it assumes you know

- Streaming speech recognition
- Model latency and model choice
- Handling personal data under consent rules

### The caveat on every number

- **Every timing in this case is a planning allocation from the source.**
- It's **not a measured vendor guarantee or a production result**.
- Treat the numbers as a **budget you'd validate with the customer's own calls**.

---

## Quick Recall: Lines to Say in the Interview

- "A useful bullet within about three seconds of the customer finishing, so slow work never sits on that path."
- "No consent, nothing transcribed. Failed redaction, nothing persisted or sent to a model."
- "The model proposes CRM changes; the rep approves them."
- "Prepare before, suggest tiny during, enrich after, with a human on writes."
- "The snapshot is built as the rep, so it holds only what the rep may see."
- "If the model misses the deadline, the panel stays silent."
- "Start the clock at the end of speech, not at the detector event."
- "These timings are a planning budget, not vendor guarantees."
