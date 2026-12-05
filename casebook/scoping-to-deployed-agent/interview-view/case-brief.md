# Scoping Doc to Deployed Agent in Two Weeks — Case Brief (Interview Format)

> **The case in one line:** take a customer's "agent in two weeks" request from scoping document to deployed agent, with every stage closed by evidence signed by the right person.

## 30-Second Cheat Sheet

- **The prompt:** a customer wants an **AI agent** and expects something real in **two weeks**.
- **Running example:** **Northwind Logistics**, a tier-1 support triage agent. Success = **first response under five minutes** on a tier-1 ticket.
- **The hard part is governance on a fixed calendar:** who may approve each step, and what proof they need.
- **A failed gate stops or escalates** the engagement. It never continues as a quiet, unrecorded exception.
- **Two systems:** a **deterministic delivery state machine** (seven gated stages) and the **agent it delivers**.
- **Speed comes from reuse:** Northwind builds **one** of **six** components from scratch (its custom escalation policy).
- **The flow to hold:** name the outcome, prove each gate, ship small, own rollback.
- **Caveat:** every Northwind number comes from a **scripted demo**, not live production. Say so before you're asked.

---

## 1. A Customer Wants an Agent in Two Weeks

### The situation

- A customer asks for an AI agent and expects **something real in two weeks**.
- **The interview question:** how do you get from a scoping document to a deployed agent **without cutting the corners** that make the deployment safe?
- **Northwind Logistics** wants a **tier-1 support triage agent**.
- Its success measure is concrete: the **first response to a tier-1 ticket arrives in under five minutes**.

### The hard part

- **Governance on a fixed calendar.** Governance here means deciding **who may approve each step** and **what proof they need**.
- Every stage ends with **evidence signed by the right person**.
- When a gate fails, the engagement **stops or escalates**. It does not continue as a quiet exception that nobody records.

### The terms that carry the whole case

| Term | Meaning |
|---|---|
| **Engagement** | One customer delivery, from accepted intake to handover |
| **Gate** | A named condition that must pass before the next stage, such as `security_review_passed`. It records **who signed** and **what evidence** they attached. |
| **SME (subject-matter expert)** | The person at the customer who knows the domain well enough to say whether an answer is right |
| **Sponsor** | The customer executive who owns the business outcome and makes the **final go/no-go** |
| **FDA (Forward Deployed Architect)** | The delivery lead who signs the **evaluation and rollback** gates |
| **Golden set** | A fixed collection of real example tickets with agreed correct handling: **the exam the agent must pass** |
| **Shadow mode** | The agent sees real traffic and drafts replies but **takes no action**. Humans compare its drafts with what they actually sent. |
| **Accelerator library** | Reusable connectors, prompt templates, evaluation harnesses, guardrail policies and dashboards that each engagement **assembles from** instead of writing new code |

### The core idea in one sentence

> **The clock starts only when the outcome, the expert and the data sources are real, and each gate advances only on signed evidence.**

**Intake → outcome and sources named?**
- **No** → do not start the clock.
- **Yes** → gated stages with signed evidence → **sponsor says go?**
  - **Go** → limited production and handover.
  - **No** → stop or escalate.

### How to read the flow

- If intake **can't name the outcome and the sources**, the clock **never starts**.
- Once it starts, the engagement moves through **gated stages** until the sponsor decides.

---

## 2. Follow One Northwind Engagement and One Ticket

- The design contains **two systems**. Keeping them apart is the **first useful move**.

### System 1: the deterministic delivery state machine

> **Deterministic** = the same inputs always produce the same decision, with **no model judgement** involved.

- **Seven gated stages:** security review → data access → configuration → evaluation → shadow mode → limited production → sponsor's go/no-go and handover.
- **Northwind's intake records:**
  - **Target:** "first response under five minutes"
  - The **baseline**
  - The **sponsor** and the **SME**
  - **Three data sources:** **Zendesk** (tickets), **Confluence** (knowledge base), **Salesforce** (customer records)
- Each stage then **waits for its signer**.

### System 2: the agent the process delivers (one ticket)

1. A ticket arrives in **Zendesk**.
2. The agent **redacts PII** (personally identifiable information: names, emails, phone numbers, account numbers).
3. A model **classifies** the ticket. Not one of the **top three categories** → straight to the **human queue**.
4. Otherwise the agent reads context from **Confluence and Salesforce**, with **read-only** access.
5. An **LLM** (large language model) **drafts a reply grounded** in that context.
6. The draft is checked for **groundedness** (is every claim supported by the retrieved text?) and against **Northwind's escalation rules**.
7. A **human approves or edits** it before it's sent.

### Where the speed comes from

- **Reuse.** Northwind builds **only one thing from scratch:** its **custom escalation policy**.
- The other **five of its six components** come from the **accelerator library**.

---

## 3. What You Need to Design

### The task

- Design the **repeatable delivery process** and the **small agent it produces**, as **one answer**.
- Explain the delivery pipeline end to end, starting from its **dangerous constraint:**
  - **No stage advances without evidence signed by the right owner.**
  - **A failed gate stops the engagement.**
- **Be ready for follow-ups on:**
  - Intake
  - Gate enforcement
  - Accelerator reuse
  - The agent runtime
  - Evaluation
  - Rollback
  - Cost
  - Handover

### The flow to hold in your head

**name the outcome → prove each gate → ship small → own rollback**

- **Production is planned now**, not deferred to "we'll figure production out later".
- **Open-ended custom planners wait** for a later engagement.

### Who it's for

- Engineers preparing for **forward-deployed, solutions or applied-AI** interviews, especially a **delivery round**.

### What it assumes

- Comfort with:
  - LLM agents
  - Grounded drafting from retrieved context
  - Golden-set evaluation
  - Staged rollouts such as shadow mode

### The caveat that applies to every number

- The Northwind figures come from a **scripted demo**.
- Its **day-14 results are demonstration values**, not live production evidence.
- **The case teaches you to say so before the interviewer asks.**
- Practice drills and follow-ups are in **the full casebook**.

---

## Quick Recall: Lines to Say in the Interview

- "The clock starts only when the outcome, the SME and the data sources are real."
- "Northwind's target is a first response under five minutes on tier-1 tickets."
- "There are two systems here: the gated delivery state machine and the agent it delivers."
- "A failed gate stops or escalates. It never becomes a quiet exception."
- "Five of six components come from the library; only the escalation policy is custom."
- "The agent drafts, a human approves. It doesn't send on its own."
- "These Northwind numbers are scripted demo values, not production evidence."
