# Real-Time Call Assistant — Technical Deep Dives (Interview Format)

> **What this part covers:** the mechanisms behind each lane. The snapshot, the live lane, privacy controls, the post-call schema, CRM approval, summary evaluation and the latency levers beyond the model.

## 30-Second Cheat Sheet

- **Snapshot:** built **as the rep**, cached by **account plus permission signature**, rechecked on **every read**. Price, stock and case status stay **out of it**.
- **Inbound calls:** caller ID is a **candidate match, not proof**. Build a minimal snapshot during the greeting.
- **Live lane:** stream transcription, trigger only on **answerable questions**, small prompt, **two or three bullets**. **On timeout, show nothing.**
- **Diarization is a correctness control:** a speaker swap changes **who made a promise**.
- **Redaction runs on the stream** before storage and before either model; card details are **paused or masked** in the audio.
- **Post-call:** one larger-model pass, a **fixed schema**, every item **cites its transcript span**.
- **CRM writes:** confidence-scored proposals, rep approval, **idempotency key** at the gateway. Approval is the **real control against prompt injection**.
- **Evaluate summaries by purpose:** action-item **precision and recall** is the sharpest measure; ROUGE **correlates weakly** with human judgement.

---

## 1. The before-call lane: the account snapshot

### Why precompute

- A **live CRM lookup can't be counted on** to fit inside three seconds.
  - The CRM's latency is **outside the design's control**.
  - Its **tail is worse than its median**.
- So build the account context **before the call**, when there's time.
- **The drill names this lever first:** "precompute account context".

**calendar or dialer (hours before) → snapshot builder, running as the rep, over CRM + tickets + past calls → account snapshot cache keyed by account and permission signature**

### What the snapshot holds

- The **account summary**
- **Open opportunities** with stage and next step
- The **last interactions**
- **Open support cases**
- The **approved answers** for the account's segment

### Rules carried over from the Sales Copilot case

- It **runs under the rep's identity**, so it mirrors the rep's CRM field visibility.
- It's **cached by account plus the rep's permission signature**.

> **Permission signature** = a value that changes whenever the rep's role, territory or field mask changes.

- A **role or territory change invalidates it**.
- **Recheck effective record and field access on every snapshot read**, including during a long call.
- A **missed invalidation event must not preserve access after revocation**.
- **Refuse account-specific suggestions** when current authority is uncertain.

### What triggers the build

| Call type | Trigger | How the snapshot gets built |
|---|---|---|
| **Scheduled** | The calendar | Hours before the call |
| **Outbound campaign** | The dialer | Before dialling |
| **Inbound** (the hard case) | The caller's number is matched | **Minimal snapshot during the greeting**, once matched and authorised |

### Inbound calls, step by step

1. The account is **unknown** until the caller's number is matched.
2. Use **caller ID as a candidate account match**, not proof of identity or permission.
3. **Confirm ambiguous or shared numbers** through the approved workflow before loading account-specific facts.
4. **Meanwhile, use generic playbook guidance.**
5. Once matched and authorised, **build a minimal snapshot during the greeting**.

- **The window:** the source assumes the first real question **rarely lands in the first ten seconds**.

### A snapshot is a copy, and copies go stale

- **Mark each field with its age.**
- **Keep the few must-be-current facts out of the snapshot:** price, stock and open-case status.
- Fetch those **live from an allowlist**:
  - read-only;
  - **in parallel with the model call**;
  - under a **hard timeout**.
- If the lookup misses, **omit the fact**.
- **Avoid sequential CRM calls in the live lane.**

> **Soundbite:** "The CRM tail is outside my control, so the CRM is off the three-second clock. The snapshot is built as the rep, and access is rechecked on every read."

---

## 2. The live lane: streaming, triggers and a small prompt

### Streaming is about perception

- **Streaming changes when the rep sees the first word**, not how long generation takes.
- **The cram sheet:** "Streaming improves perceived latency. It does not reduce total latency or cost."
- So the live lane does **two separate things**:
  1. **Streams transcription**, so the text is ready when the customer stops.
  2. **Keeps the prompt small**, so the model's first token arrives quickly.

**telephony + media gateway → consent check (stop on no consent) → VAD + streaming ASR + diarisation → PII redaction → trigger detector → small prompt (scoped snapshot cache + segment-filtered playbook + timed parallel live lookup) → small fast streamed model → rep's suggestion panel**

### Follow one utterance

1. **VAD marks the end** of the customer's question and **starts the clock**.
2. Streaming ASR has emitted **partial text** while the customer spoke; it now emits a **final segment** at the pause.
3. **Only the final segment triggers a suggestion**, because partials can still change.
4. The **redacted segment is stored and passed to the trigger detector** in the same step.

### The trigger detector

- **One question:** did the customer just ask something the playbook or the snapshot can answer?

| Qualifies | Doesn't qualify |
|---|---|
| Pricing questions | Small talk |
| Objections | |
| Product comparisons | |
| Case-status questions | |

- **Keep it cheap:** a small classifier or rules, so it **never spends the budget it protects**.
- **When it fails, it produces fewer suggestions, never more.**

### The prompt is small by construction

- **It holds:**
  - the **last few turns** of redacted transcript;
  - the **relevant slice** of the snapshot;
  - **one or two playbook entries**;
  - any **live fact that arrived in time**.
- **It doesn't hold** the whole call or the whole account.
- **The model is small or mid-sized**, as the drill says.
- It streams **two or three short bullets**, not a paragraph, because **the rep is reading while listening**.
- **Cap the bullet length in the template.**

### On timeout, show nothing

- A suggestion that **arrives after the rep has already answered** is noise at best.
- At worst, it **contradicts the rep in front of the customer**.
- **A late suggestion can be worse than silence.**

### The nearest built system: the Realtime Voice AI Agent

**user voice → VAD (Silero) → STT (Deepgram) → LLM (Groq) with a function call to a vector-search RAG service over MongoDB Atlas, top 5 chunks → LLM response with context → TTS (ElevenLabs) → audio output**

> **RAG** (retrieval-augmented generation) = fetch the relevant documents first, then have the model answer from them.

| | Reference voice project | Call assistant |
|---|---|---|
| **Front half** | VAD, streaming speech-to-text, model with retrieval | **Kept** |
| **Output** | Speech (TTS) | **A text panel for the rep** |
| **Before and after lanes** | Not needed | **Added** |

- The project uses **Silero** for VAD and **Deepgram Nova-3**, Pipecat's default speech-to-text model, for real-time transcription.
- **Those are the reference project's choices.** The ASR vendor is **a sentence in an interview, not a design decision**.

> **Soundbite:** "Only the final segment triggers, the prompt is small by construction, and on timeout the panel stays silent, because a late suggestion can be worse than none."

---

## 3. Diarization, redaction, consent and retention

### Diarization is a correctness control

- **A summary that swaps speakers is wrong in a way no rubric forgives.**
  - "The customer agreed to renew" and "the rep offered a renewal" are **different facts**.
  - A speaker swap **changes who made a promise**.
- That's why diarization is on the **anchor prompt's component list**.

### Channels first, model second

- **Take per-speaker channels** from the telephony platform when it offers them.
- A **dual-channel recording** simplifies speaker separation **when the channel-to-participant mapping is reliable**.
- **Verify that mapping** across transfers, conferences, cross-talk and echo.
  - **Two tracks don't by themselves establish which person made a commitment.**
- **Fall back to model-based diarization** only for single-channel audio.

### Redaction on the stream

- PII redaction runs on the transcript stream, **before transcript storage** and **before either downstream language-model call**.
- **The recogniser has already received raw audio.**
  - If the customer prohibits that audio leaving its environment, **recognition must run in the permitted environment too**.
- **A healthy redactor can still miss PII**, so:
  - test **false negatives** with labelled calls;
  - **pause card capture upstream**;
  - **restrict** any separately retained raw audio.
- Spoken card numbers, account numbers, dates of birth and addresses are replaced with **typed placeholders**.

> **Typed placeholder** = keeps the kind of value without the value, so the summary can still say "customer gave a card number" without holding it.

### Keep card details out of the audio

- **Pause or mask the recording while the card is read out.**
  - **PCI DSS bans storing the security code after authorisation, even encrypted.**
- Other raw audio, if retained with consent, goes in a **separate short-retention store** with **tighter access**.
  - Because **redacting audio is harder than redacting text**.

### Retention is a policy the platform enforces, not a promise

| Data type | Retention period (per region) |
|---|---|
| **Audio** | Shortest |
| **Redacted transcript** | Longer |
| **Summary and CRM fields** | As long as the CRM keeps them |

- A **scheduler deletes on time** and **writes an audit record**.
- A **failed deletion raises an alert** and enters **bounded retry and reconciliation**.
- **The deletion inventory includes:** platform recordings, transcript replicas, exports and **provider-held copies**.
- **Retain evidence of completion** without copying the deleted content.

### Consent, checked before recording starts, per region

- **The source's contrast:**
  - the **federal party-or-prior-consent exception** in **18 U.S.C. 2511(2)(d)**, which **excludes criminal or tortious interception purposes**;
  - **California Penal Code 632's all-party rule** for confidential communications.
- **These summaries don't decide a cross-border call's recording policy.**
- **Use the organisation's approved jurisdiction, consent and withdrawal rules.**
- **An unknown policy state stops capture.**
- With no recorded consent, the assistant **doesn't record, transcribe or suggest**, and the call is **logged as unassisted**.

### Permissions finish the picture

- The snapshot **must mirror the rep's CRM field visibility**.
  - A useful suggestion containing **another territory's deal value is still a leak**.
- **The transcript is untrusted content**, and the model **only proposes**; policy and the rep authorise.
- **Log corrections for review** without exposing raw PII in telemetry.

> **Soundbite:** "Diarization decides who made a promise, redaction runs before storage and before either model, and an unknown consent state stops capture."

---

## 4. The after-call lane: one large model pass in a fixed schema

- After the call, the latency constraint relaxes **from seconds to minutes**, so the **model choice changes too**.
- The post-call worker reads the **full redacted transcript once** with a **larger model**.
  - Too slow for the live lane.
  - **Worth its cost once per call.**
- **The drill's line:** "After call → async summary + CRM update."

**call ended → queue → post-call worker → larger model (summary + action items) → CRM proposal with confidence → rep review → tool gateway with idempotency key → CRM + audit**
- **Side flows:** corrections → evaluation store; retention scheduler → deletes audio and transcript.

### The output is a fixed schema, not free text

- **Why:** a CRM consumes it.

| Field | Contents |
|---|---|
| **Summary** | What was discussed |
| **Action items** | Each with an **owner**, a **due date** and the **transcript span** it came from |
| **Commitments** | Made by either side |
| **Objections** | Raised during the call |
| **Proposed CRM field changes** | Such as stage, next step and close date |

### Rules for the extraction

- **Every extracted item cites its span**, so the reviewer can check it in one click and the evaluation can score it.
- **Leave an unstated owner or due date unknown** rather than inventing one.
- **Test negation and speaker attribution explicitly:**
  - "we cannot commit to Friday" must **not** become a customer promise to deliver Friday.
- **Queue the work and retry on failure**, with retries that **preserve idempotency**, so a repeated job doesn't create a second proposal.
- **An independent queue isolates this lane from the live one.**
  - A slow summary must **never delay the rep's next call**, which gets a **fresh live lane with its own snapshot**.

---

## 5. Proposing CRM updates without writing them silently

### Why a person approves

- **A CRM record outlives the call.**
- A **wrong stage or an invented commitment misleads forecasting for weeks**.
- So the **assistant proposes and a person approves**: the same **preview-then-approve** rule the Sales Copilot case uses.
- The anchor prompt lists **confidence scoring and human correction** as components for this reason.

### Score each proposed field on its evidence

| Evidence | Score | How it's shown |
|---|---|---|
| **Explicit statement in a customer turn** | High | **Pre-filled** in the review form |
| **Inference from tone** | Low | A suggestion the rep **must confirm, never pre-filled** |

- **Nothing is auto-applied on day one.**
- Auto-apply may later earn a **narrow scope**, such as **logging the call date**, once measured accuracy on that field holds.

### The write path

1. Approval routes the write through the **tool gateway with an idempotency key**.
   - The gateway treats a **repeat with the same key as the same operation**.
2. A **double-clicked approval or outage retry** must refer to the **same persisted operation and approved argument hash**.
3. **Before dispatch, recheck:** current permissions, the CRM record version and the approved payload.
4. **If the response is lost, reconcile with the CRM.**
   - **A client key alone doesn't make an arbitrary CRM API replay-safe.**

### Corrections are the best evaluation data

- **Every correction the rep makes is logged against its proposal.**
- That log is **the best evaluation data this system will have**; the evaluation deep dive depends on it.
- **This approval step is also the real control against prompt injection.**
  - **OWASP's guidance on excessive agency** places **human approval before writes**, because spoken or written input can still steer a model.

<!-- DIAGRAM:deep-dives START -->
```mermaid
sequenceDiagram
  participant Rep
  participant Review as Review queue
  participant GW as Tool gateway
  participant CRM
  Rep->>Review: Approve proposal
  Review->>GW: Write with idempotency key + approved argument hash
  GW->>GW: Recheck permissions, record version, payload
  GW->>CRM: Dispatch once
  CRM--xGW: Response lost
  GW->>CRM: Reconcile before any retry
  Note over GW,CRM: A repeat with the same key is the same operation
```
<!-- DIAGRAM:deep-dives END -->

> **Soundbite:** "The model proposes with a confidence score, the rep approves, and the gateway writes once under an idempotency key. That approval, not the prompt, is the control against injection."

---

## 6. Evaluating summaries without one correct answer

### The hardest question in the group

- **The anchor prompt's follow-up:** "How do you evaluate summaries when there is no single correct summary?"
- Two good summaries of one call **can share few words**.
- **Word-overlap scores** against one reference answer, such as **ROUGE**, **punish good summaries that paraphrase**.
- **Published work finds ROUGE correlates weakly with human judgement.**
- **The fix:** stop scoring the summary as text and **score what it's for**.

> **ROUGE** = a score that counts word overlap between a generated summary and a reference summary.

### Seven methods, each answering a different worry

| Worry | Best first measure |
|---|---|
| Is the summary useful to the person who reads it? | **Rubric-based human assessment** |
| Did it catch every commitment, and invent none? | **Action-item precision and recall** |
| Does it say anything the call didn't? | **Factual consistency** against the transcript |
| Is every field the CRM needs filled? | **Coverage of required fields** |
| Did the CRM end up right? | **CRM update accuracy** |
| How much did the rep have to fix? | **User-edit distance** |
| Did the follow-up happen? | **Downstream task completion** |

### Action-item precision and recall is the sharpest

- It turns an open-ended summary into **a checklist with a right answer**.
- **Label a golden set** of calls with their true action items.

> **Recall** = the share of true action items the system found. **Precision** = the share of its action items that were real.

- **An invented action item (a precision failure) is the worse error.**
  - It becomes **a promise nobody made, recorded in the CRM**.
- **Every action item should point to its supporting transcript span**, so a labeller can check it.

### Slice everything

- **Slice every metric by call type and by language**, as the anchor prompt lists.
- A system that scores well on **English sales calls** can fail on **accented support calls**, and **the average hides it**.
- The rep's corrections from the approval step **grow the golden set every week**, after review and redaction. That's why they're logged.

### The live lane is measured differently

- First-token and **first-bullet latency at p95**
- **Total latency**
- **Timeout rate**
- **Precompute hit rate**
- **Rep accept rate**
- **Abandonment**
- **Cost per call**

- **Accept rate is the product metric.**
- **A suggestion the rep ignored cost money and taught nothing.**

> **Spoken answer:** "There's no single right summary, so I score what it's for: action-item precision and recall on a golden set, factual consistency, field coverage, CRM accuracy, edit distance and downstream completion, sliced by call type and language."

---

## 7. Latency levers beyond the model

- **The cram sheet names this case as the home of two latency drivers with no cost analogue.**
- Both are the actual causes behind the **"executive demo is too slow"** scenario and the **sub-3-second sales assistant**.

| Lever | The problem | The fix | The price or limit |
|---|---|---|---|
| **Cold starts** | The first request after an idle period is slow: a model server, container or connection has to start | **Minimum replicas, warmers and keep-alive connections** | **Idle capacity** you pay for while nobody is calling |
| **Sequential workflow design** | Each step waits for the previous one when it doesn't need to | **Parallelise** independent calls, **prefetch**, push non-critical work to an **async path** | "Do not parallelize unsafe side effects" |
| **Cancel on abandonment** (from beyond the source playbook) | "Streaming works but users abandon mid-answer" | Measure abandonment against first-token time; **cancel the stream** when the user abandons | **Cancelling stops billing only on some providers**; check before counting the saving |

- **In this design:** the **live lookup runs beside the model call**, and the **CRM write never runs in the live lane at all**.
- **In a call, the rep "abandons" by starting to answer.**
  - So **cancel the suggestion stream when the rep starts speaking**.
  - With providers that stop generating on cancel, that **stops paying for tokens nobody will read**.

### Four verbs, in order, for every strong cost or latency answer

1. **Measure.** Trace latency **by stage** first.
2. **Route.** Send the live lane to a **small model** and the post-call lane to a **larger one**.
3. **Bound.** **Timeouts** on every live lookup, a **cap on bullet length**, and **triggers that suppress small talk**.
4. **Cache safely.** Key the snapshot on **account and permission signature**, and **invalidate it on a role change**.

> **Soundbite:** "Measure, route, bound, cache safely. And cancel the suggestion stream the moment the rep starts speaking."

---

## 8. Sources and where the material comes from

### Boundaries on the claims

- **Recording-law examples are qualified**, not used as automatic legal decisions.
  - PCI SSC FAQ 1210, 18 U.S.C. 2511 and the California judicial instructions support the **retained payment and consent distinctions**.
- **The latency figures aren't from a real call or a vendor benchmark.**
- **This case has one question-bank prompt and one latency drill and no source worked design.**
  - Most of the original page was **built by the source author** from the group's prompts.
- **Vendor figures are vendor-reported**; this rewrite **doesn't assert current provider behaviour**.
- The source's fact-check sources were **checked on 27 September 2026**.

### The cases in this group and what each contributes

- Section numbers refer to the chapters of the original page's Full Design, which this rewrite distributes across the walkthrough, deep dives and Practice.

| Case in the group | What it contributes here |
|---|---|
| **OpenAI practice prompt: AI Assistant for Sales or Customer-Service Calls** (anchor) | The **eleven-part decomposition** and the evaluation follow-up, used in sections 1 to 3, 7 to 9 and 11 |
| **Real-time sales assistant, sub-3-second response** (cost drill, Case 6) | The before, during and after split in sections 1, 4 and 5; the whole of section 14 |
| **Realtime Voice AI Agent with RAG** (reference implementation) | The streaming voice pipeline and its **under-2-second figure**, in sections 4 and 6 |
| **Sales Copilot pack** | The account snapshot, the CRM permission mirror and the preview-then-approve write, in sections 5 and 9 |

- **The prompt gives** a component list and an evaluation list. **The drill gives** the shape and the metrics.

### Reference list

| Reference | What it supports |
|---|---|
| OpenAI API: *Voice activity detection* | Server VAD silence threshold and the cost of short values |
| OpenAI API reference: *Realtime client events* | `silence_duration_ms` defaults to **500 ms** |
| AssemblyAI: *Introducing Universal-Streaming* | About **300 ms** streaming transcripts (**vendor-reported**) |
| Artificial Analysis LLM leaderboard | About **0.4 s** time to first token is at the fast end of hosted APIs |
| Realtime Voice AI Agent project report (reference implementation) | "&lt;2 second response latency" is a **stated aim, not a measurement** |
| 18 U.S.C. 2511(2)(d) | US federal one-party consent to record |
| California Penal Code 632 | All-party consent in some states |
| Deepgram docs: *Models overview* | Nova-3, Nova-2 and Flux (recommended for voice agents) |
| pipecat-ai 0.0.100 on PyPI | `DeepgramSTTService` defaults to `nova-3-general` |
| Twilio docs: *Recordings resource* | Dual-channel recording puts each party on its own channel |
| PCI SSC FAQ 1210: *Are audio/voice recordings permitted to contain SAD?* | Card security codes can't stay in recordings after authorisation, even encrypted |
| PCI SSC: *Protecting Telephone-based Payment Card Data* | Pausing or masking recording while card details are read out |
| OWASP GenAI LLM01:2025 *Prompt Injection* | Spoken or written input can still steer the model |
| OWASP GenAI LLM06:2025 *Excessive Agency* | Human approval before writes is the real control |
| Ng and Abrecht 2015, *Better Summarization Evaluation with Word Embeddings for ROUGE* (arXiv 1508.06034) | Word-overlap scores penalise paraphrase |
| Kryscinski et al. 2019, *Neural Text Summarization: A Critical Evaluation* (arXiv 1908.08960) | ROUGE correlates weakly with human judgement |
| OpenRouter help: *Which providers stop billing when a stream is cancelled* | Cancelling a stream stops billing only on some providers |

---

## Quick Recall: Lines to Say in the Interview

- "The CRM's tail is outside my control, so the CRM is off the three-second clock."
- "Caller ID is a candidate match, not proof of identity or permission."
- "Streaming improves perceived latency. It doesn't reduce total latency or cost."
- "Only the final ASR segment triggers a suggestion, because partials can still change."
- "A late suggestion can be worse than silence."
- "A speaker swap changes who made a promise, so diarization is a correctness control."
- "Every extracted item cites its transcript span; an unstated owner stays unknown."
- "A client idempotency key alone doesn't make an arbitrary CRM API replay-safe; reconcile."
- "Score summaries by purpose; an invented action item is the worse error."
