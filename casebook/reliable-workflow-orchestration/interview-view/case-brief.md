# Reliable Workflow Orchestration — Case Brief (Interview Format)

> **The case in one line:** a long-running process across six systems where each business effect lands exactly once, state stays visible and a failed step is compensated, so nobody is ever charged twice.

## 30-Second Cheat Sheet

- **The process:** one business process touches **six systems**: a document sign-off, a payment, an email and **three in-house systems**.
- **The waits:** any step can fail, and the sign-off can sit untouched **for days**.
- **The hard constraint:** the **payment cannot be taken back**, so the system must **never charge twice**, whatever else fails or retries.
- **The goal:** apply each business effect of a long-running process **exactly once**, keep its **state visible**, and **compensate** when a step fails.
- **"Exactly once" is about the business outcome**, not message delivery. Messages may arrive twice; the charge may not happen twice.
- **The core idea:** **durable history decides** what has happened; **workers only carry out steps**, each under its own **idempotency key**.
- **The scale:** **10 million** active workflows, **100 million** activities a day, **week-long** waits.
- **People stay in the loop at two points:** the approver, and an operator with audited permission to resume, replay or compensate.

---

## 1. One Process That Must Never Charge Twice

### The situation

- A customer runs a business process that touches **six systems**:
  - A **document** needs sign-off.
  - A **payment** is taken.
  - An **email** goes out.
  - **Three in-house systems** are updated.
- Any of those steps can fail. The sign-off can sit untouched **for days**.

### Four people, four demands

| Stakeholder | What they want |
|---|---|
| **Business sponsor** | Every case reaches the end |
| **Operations lead** | Retries, a clear view of each case and a way to roll back |
| **Application team** | No more fragile web of direct integrations |
| **Auditor** | Proof of each approval: who gave it, when, and under which control |

### The hard constraint

- **The payment cannot be taken back.**
- So whatever else fails or retries, the system must **never charge the customer twice**.
- The case asks for something more specific than "reliable":
  - Apply each business effect of a long-running process **exactly once**.
  - Keep its **state visible**.
  - **Compensate** when a step fails.

### The terms that carry the whole case

| Term | Meaning |
|---|---|
| **Workflow** | One run of the business process for one case, for example one order from approval to the final internal update |
| **Activity** | One step inside a workflow that does real work, such as charging a card |
| **Side effect** | A change outside the orchestrator: money moves, an email arrives, a CRM (customer relationship management) record changes |
| **Exactly once** | Describes the **business outcome**, not message delivery. Messages may be delivered twice and steps may be retried. The charge, the email or the record change the customer can see must not happen twice. |
| **Idempotency key** | A unique label sent with a request, so a repeated request with the same key **returns the first result** instead of acting again |
| **Compensation** | An explicit business action that reverses or limits a side effect that already happened, such as a **refund** |
| **Saga** | A multi-step process in which each step that can be undone has a **matching compensation** |
| **Durable history** | An **append-only** record, stored **outside any worker**, of every attempt, signal, transition and result in a workflow |

### The core idea in one sentence

> **Durable history decides what has happened, and workers only carry out steps, each under its own idempotency key.**

**The loop in the source's core-idea figure:**

**durable history → scheduler reads it → queues the next step → worker runs it with a key → result goes back into history**
- A step that **fails for good** → a **compensation**, such as a refund.

---

## 2. Follow One Order Through the Process

- The source's own code and tests use one order, **`o-123`**, for **5,000 cents**.
- The walkthrough returns to it whenever a mechanism needs a concrete case.

### The happy trace

1. **Start.**
   - The caller sends `POST /v1/workflows/order_approval` with the header `Idempotency-Key: start:o-123`.
   - The **Workflow API** validates the request, writes the **first event to durable history** and returns an **instance ID**.
   - If the caller times out and sends the same request again, it gets the **same instance ID back**, not a second workflow.
2. **Validate and wait.**
   - The workflow checks the **amount is positive**.
   - It waits for approval for up to **seven days**.
   - **Nothing sleeps in memory.** A **durable timer** holds the deadline, and the approval arrives later as a **signal**.
3. **Charge.**
   - Once approved, a worker charges the card with the key **`pay:o-123`**.
   - The payment provider returns a **receipt**, and the receipt is **written to history**.
4. **Update and notify.**
   - The CRM update runs under **`crm:o-123`**.
   - The receipt email runs under **`mail:o-123`**.
5. **Compensate on permanent failure.**
   - If the CRM update fails **permanently**, the workflow issues a refund under **`refund:o-123`**.
   - It records the failure and **ends visibly failed**, rather than quietly half-done.

### Now break it

- The charge **succeeds** and the worker **crashes before it writes the receipt**.
- **A naive retry charges the customer again.**
- This design prevents that: the decision to **charge again, skip ahead or compensate** is taken from **durable history and the provider's receipt**.
- **Never** from what a worker happened to remember.

### Where people stay in the loop

| Who | What they do |
|---|---|
| **Workflow participant** | Gives or refuses the approval, with the case context in front of them |
| **Operator** | With **elevated and audited** permission, resumes, replays or compensates **one named instance** when automation cannot settle it safely |

- **Everything else runs without a person.**

---

## 3. What You Need to Design

### The task in one sentence

Design a **reliable workflow orchestration system**, as a Forward Deployed Engineer (FDE), for a document approval, a payment, an email and three internal systems, any of which can **fail or wait for days**.

- **"Exactly once"** refers to the **business outcome**, not to individual messages.

| Planning figure | Value |
|---|---|
| Active workflows | **10 million** |
| Activities | **100 million** a day |
| Waits between some steps | **Week-long** |

### By the end you should be able to

- Explain the design **end to end at interview depth**, starting from that goal.
- Answer follow-ups on:
  - Sizing for **10 million** active workflows
  - Idempotency keys
  - Retry versus compensation
  - Durable timers
  - Tenant isolation
  - Changing the definition of workflows that are **already running**

### What it assumes you know

- Queues, retries and idempotency.
- Basic distributed-systems ideas, such as **at-least-once delivery**.

> **At-least-once delivery** = a message can arrive more than once but is never silently lost.

### Who it's for

- Interviews for **Forward Deployed, solutions or applied-AI** engineering roles.
- Especially a round on **payments, approvals, back-office automation** or any long-running process that touches **systems you do not control**.

### How the sections divide the work

- **Design walkthrough:** the complete answer, in reasoning order. Read it first.
- **Technical deep dives:** the records, code, tests and trade-offs behind it.
- **Practice** (in the full casebook): the blank worksheet with worked answers behind reveals. Its **level calibration table** is worth rereading last.
- **Quick review:** the card for the night before.

---

## Quick Recall: Lines to Say in the Interview

- "Apply each business effect exactly once, keep its state visible, and compensate when a step fails."
- "Exactly once is about the business outcome, not message delivery."
- "The payment can't be taken back, so whatever else retries, nobody is charged twice."
- "Durable history decides what has happened; workers only carry out steps."
- "Every side effect gets its own key: `pay:`, `crm:`, `mail:`, `refund:`."
- "A seven-day approval is a durable timer and a signal, never a sleep in memory."
- "A lost worker is not a lost charge: history and the provider's receipt decide what happens next."
