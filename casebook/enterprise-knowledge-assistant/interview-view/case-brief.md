# Enterprise Knowledge Assistant — Case Brief (Interview Format)

> **The case in one line:** a read-only assistant that answers employees from approved company sources, cites the passages it used and never shows anything the asker may not read.

## 30-Second Cheat Sheet

- **The product:** employees ask questions; the assistant answers from **policies, runbooks, product documents and tickets**, with a link to every supporting passage.
- **The pattern:** **RAG**, retrieve evidence first, then have a language model answer from it.
- **The dangerous constraint:** a **restricted document** must stay out of both the **answer** and the **model's input**.
- **Access moves:** if a user leaves a group, **old search results and cached answers** must stop giving access.
- **Weak or conflicting evidence:** explain the **uncertainty** or **send the question for review**.
- **The sources:** **Drive, SharePoint, Slack, wikis and tickets**, read-only.
- **Two owners to satisfy:** the **support operator** (can investigate a wrong answer) and the **Security owner** (has a defined **release gate** for disclosure failures).
- **First-release cuts:** no policy creation, no ticket write-back, no personal files, no unapproved websites, no cross-organisation sharing, no unrestricted persistent memory.

---

## 1. An internal answer with the right access

### The product

- An enterprise knowledge assistant answers **employees' questions** from the company's **policies, runbooks, product documents and tickets**.
- It **searches the approved sources**, writes an answer **from the evidence it finds** and **links to the supporting passages**.
- The employee should be able to **open every source used** in the answer.

### The worked example: Priya's question

1. **The ask.** Priya, a **Tier 1 support agent**, asks what **SLA** applies to **Enterprise Plus**.
2. **Identity.** The assistant checks **her identity and groups**.
3. **Scoped search.** It searches **only the material she may read**.
4. **Answer.** It answers from the **applicable published policy and runbook**.
5. **Exclusion.** A **restricted VP handbook** stays out of **both the answer and the model's input**.
6. **Fallback.** If permitted sources **disagree** or **don't support** an answer, the assistant **explains the uncertainty** or **sends the question for review**.

### The terms that carry the whole case

| Term | Meaning |
|---|---|
| **SLA** (service-level agreement) | The service commitment to the customer. Priya's question is about one. |
| **RAG** (retrieval-augmented generation) | Retrieve evidence first, then ask a language model to answer from it |
| **Read-only** | The assistant answers questions without changing records |
| **Access change** | Access can change **between requests**. If Priya leaves a group, old search results and cached answers must stop giving her that group's material. |

### The core idea (source figure, as a flow)

**Employee question → identity and groups → permission decision → search only permitted evidence → language model answers from that evidence → cited answer (or uncertainty / review)**

- The **permission decision constrains the evidence** available for an answer. It sits **before** generation, not after.

---

## 2. The design task and first release

### The task

- Design a **read-only assistant** across **Drive, SharePoint, Slack, wikis and tickets**.
- Trace three paths:
  1. How **documents and permissions enter** the system.
  2. How a **request selects permitted evidence**.
  3. How the **response is checked**.
- Include **updates, deletions, lost access, failure diagnosis, evaluation and rollout**.

### Who needs what

| Owner | Needs |
|---|---|
| **Support operator** | Enough evidence to **investigate a wrong answer** |
| **Security owner** | A **defined release gate** for disclosure failures |

### Out of the first release

- [ ] Policy creation
- [ ] Ticket write-back
- [ ] Personal files
- [ ] Unapproved websites
- [ ] Cross-organisation sharing
- [ ] Unrestricted persistent conversation memory

### A later write action is a separate flow

- A later **draft ticket note** for **Zendesk, Salesforce or Jira** needs its own action flow:
  - an **allowed operation**,
  - a **preview**,
  - **human approval**,
  - a **key that prevents duplicate execution**.
- **Permission to read a document does not grant permission to perform those actions.**

> **Soundbite:** "Reading a document never authorises writing to a ticket. Write-back is a separate flow with preview, approval and an idempotency key."

### Who it's for and what it assumes

- Engineers preparing for **forward-deployed, solutions or applied-AI** interviews.
- Helps to know **APIs, queues, search indexes and model prompts**.
- **How to use it:** work through the design, open the deep dives for the mechanisms, then use **Practice in the full casebook** to test whether you can defend the **permission checks, retrieval choices and rollout** without the guide.
- Reading progress and practice notes are separate and **stay in this browser**. The source's external worksheet **isn't connected** here.

### How related cases change the design

| Related case | What it adds or shifts |
|---|---|
| **Enterprise Support** | Customer-specific ticket visibility, workflow integrations and escalation |
| **Legal RAG** | More weight on citation precision, authoritative versions, auditability and cost |
| **Sub-100ms Search** | Permission-aware precomputation; may remove live generation from the request path |
| **Enterprise/LLM Search** | Wider source coverage, freshness, relevance and search experience at scale |
| **Meridian Assist** | The same foundation adapted to its own users and systems |
| **Security and incident cases** | Blast radius, detection, containment, revocation, recovery and evidence of disclosure |

- The source combines these variations with an **access-control whiteboard script** and **two interview follow-ups**.
- Their mechanisms and exercises appear in the **walkthrough, deep dives and Practice** (Practice is in the full casebook).

---

## Quick Recall: Lines to Say in the Interview

- "Every source in the answer is one the employee can open."
- "The restricted document stays out of the answer and out of the model's input."
- "Retrieve permitted evidence first, then generate. The permission decision constrains the evidence."
- "If Priya leaves a group, old results and cached answers stop working for her."
- "Weak or conflicting evidence gets an uncertainty note or a review, never a guess."
- "Read-only in release one; reading a document never grants a write."
- "The operator can investigate a wrong answer, and Security owns the disclosure gate."
