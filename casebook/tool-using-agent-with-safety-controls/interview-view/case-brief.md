# Tool-Using Agent with Safety Controls — Case Brief (Interview Format)

> **The case in one line:** the model proposes one bounded action; deterministic services decide, scope, execute once and record a receipt.

## 30-Second Cheat Sheet

- **The product:** an agent that reads **customer email**, queries **internal systems**, updates **CRM records** and sometimes issues **refunds**.
- **The real problem is a disagreement:** operations wants **speed**, security wants **hard approval gates**, the support manager wants **low friction**, finance fears **money that can't come back**.
- **Useful part vs dangerous part:** interpreting a messy request is useful. Letting that interpretation **become authority** is dangerous.
- **Email and tool output are untrusted:** one injected sentence must **never turn into a refund**.
- **The loop:** planner proposes **one bounded next action** → validator → policy (**allow, block or needs a human**) → credential broker → idempotent gateway → receipt.
- **Writes fail closed:** when a control can't answer, the write doesn't happen.
- **Stoppable:** operators halt in-flight work by **revoking tokens and cancelling queues**.
- **Anchor case** for agents that act: related prompts keep the same **proposal-to-execution boundary**.

---

## 1. Let an Agent Prepare Work Without Granting It Authority

### The situation

- An operations team wants an agent to:
  - Read customer email.
  - Query internal systems.
  - Update customer relationship management (**CRM**) records.
  - Sometimes issue refunds.
- Everyone agrees on that feature list, then **disagrees about everything else**.

| Group | What they want or fear |
|---|---|
| **Operations** | Speed |
| **Security** | Hard approval gates |
| **Support manager** | Routine cases handled without friction |
| **Finance** | Fears money that moves and can't come back |

- **That disagreement is the design problem.**

### Why the agent is dangerous

- **Useful part:** interpreting a messy request.
- **Dangerous part:** letting that interpretation **become authority**.
- A customer email is input to interpret. It may also carry **instructions written to manipulate the agent**.
- **Tool output is the same:** a CRM row or a fetched page can contain hostile text.
- **One injected sentence must never turn into a refund.**

### The terms that carry the whole case

| Term | Meaning |
|---|---|
| **Bounded next action** | A single small step with stated limits, never "do everything" |
| **Deterministic service** | Gives the same answer for the same input; doesn't depend on the model's judgement |
| **Validator** | Checks the tool and its arguments |
| **Policy service** | Answers **allow**, **block** or **needs a human** |
| **Credential broker** | Issues a **short-lived token** that covers only that action |
| **Idempotent gateway** | A write path that turns repeated calls for the same action into **one effect**, runs it once and writes a **receipt** |
| **Fail closed** | When a control can't answer, the write doesn't happen |

- **Neither an email nor the model's confidence can authorise a refund.**

### The core loop (source figure 1)

**planner proposes one step → validate tool and arguments → policy decision**
- **Allow** → idempotent gateway executes once.
- **Needs a human** → human approver.
- **Block** → stop and record.

- **The figure is the whole case in miniature.** Every later section adds detail to one of its boxes.
- **None of them lets the planner skip a box.**
- Writes **fail closed**. Operators can stop work already in flight by **revoking tokens and cancelling queues**.

---

## 2. Who Meets in This System

Five groups of people. Step 1 of the walkthrough maps what each notices first when the agent fails.

| Group | Role |
|---|---|
| **Business user** | Delegates inbox and case work |
| **Approver** | Reviews the **exact risky payload** |
| **Security** | Defines identity, authorisation and audit rules |
| **Tool and data owner** | Defines supported operations, limits and the **revert procedure** |
| **Operator** | Monitors, reconciles uncertain actions and stops workflows |

### What the first release excludes

- Free-form code or shell execution
- Open-ended tool discovery
- Unbounded loops
- Cross-tenant access
- Self-modifying policy
- Unrestricted refunds

### What it assumes you know

- Large language model (**LLM**) agents and tool calling
- Authentication and scoped tokens
- Idempotent APIs
- Basic cloud architecture

---

## 3. Related Cases That Reuse This Boundary

- This is the **anchor case for agents that act**.
- Related prompts keep the **same proposal-to-execution boundary** and change which control dominates.

| Related case | What changes from this case | Where it is covered |
|---|---|---|
| Enterprise AI assistant over **100+** internal applications | Tool discovery and registry loading at scale; enterprise identity must reach every application | Deep dives: integrating hundreds of applications |
| Enterprise workflow automation (OpenAI-style practice prompt) and the reported Salesforce prompt on loop, tool interfaces, memory, orchestration and safety | More orchestration and memory detail, same proposal-to-execution boundary | Deep dives: integrations; the fifty-minute rehearsal in the full casebook |
| Slow, looping or timed-out agent, and the "slow and expensive" self-drill | Step budgets, cached safe reads, async work, per-tool timeouts and explicit stop conditions dominate | Deep dives: diagnose a slow or looping agent |
| Incident: refund tool called above the approval threshold | Separate planner failure from gateway enforcement success; contain risky bulk plans | Deep dives: investigate the refund near miss |

### The caveat to keep

- This is an **interview design and operating model**, not an implemented agent backend.
- **All workload numbers, thresholds and incident records come from the source case and are planning assumptions.**
- Work through the **proposal-to-receipt sequence first**. The larger tool catalog and wider autonomy only make sense once that boundary holds.

---

## Quick Recall: Lines to Say in the Interview

- "The useful part is interpreting the request; the dangerous part is letting that interpretation become authority."
- "The model proposes one bounded next action, never 'do everything'."
- "Validator, policy, broker, idempotent gateway, receipt: the planner can't skip a box."
- "Neither an email nor the model's confidence can authorise a refund."
- "One injected sentence must never turn into a refund."
- "Writes fail closed, and operators can revoke tokens and cancel queues mid-flight."
- "The disagreement between operations, security and finance is the design problem."
