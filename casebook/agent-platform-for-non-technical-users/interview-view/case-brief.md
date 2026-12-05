# Agent Platform for Non-Technical Users — Case Brief (Interview Format)

> **The case in one line:** a workflow acts only after deterministic code allows it, and each real action runs once.

## 30-Second Cheat Sheet

- **The product:** support leads and other **non-technical staff** build automations without code. Workflows listen to channels and can **reply, tag, escalate or refund**.
- **The hard part:** the person who switches it on **cannot read the code** that decides whether a refund runs.
- **The rule:** the platform makes every **dangerous decision itself, in deterministic code**, never in the model's judgement of the moment.
- **A real action** must be **authorised**, **executed once** and **recoverable after a crash** without paying twice.
- **The running example:** **Cascade Robotics** wants Tier-1 triage; a **$500** refund request meets a **$50** spend cap and is **refused, not clamped**.
- **Two human roles:** an approver or admin **promotes** a workflow; the **author never approves** their own work.
- **Out of scope:** the visual builder and the natural-language-to-spec compiler. Name the **reviewable spec** they must produce and move on.
- **The demo has no LLM on purpose:** its **21 tests** prove the safety engine, nothing about a future model planner.

---

## 1. Let a support lead switch on actions they can trust

### The product

- A business wants **non-technical staff** to build automations without writing code.
- A workflow listens to **email, Slack, a chat widget, a web form or a ticket webhook**.
- It can **reply, tag a ticket, escalate it or issue a refund**.
- The person who switches it on **cannot read the code** that decides whether a refund should run.

### Why it's hard

- Wiring a model to a tool call is **routine**.
- Letting someone who has **never seen a stack trace** configure an automation that **moves real money** is not.
- A real action such as a refund must be:
  1. **Authorised.**
  2. **Executed once.**
  3. **Recoverable after a crash** without paying twice.
- So the platform makes the dangerous decisions **itself, in deterministic code**, and never hands them to the model's judgement in the moment.

### The terms that carry the whole case

| Term | Meaning |
|---|---|
| **Tenant** | One customer business on the shared platform. Every record carries its `tenant_id`. |
| **Canonical event** | The single internal shape every channel message is translated into |
| **Declarative workflow spec** | Data that lists triggers, fixed steps and limits. The runtime **walks** it rather than executing user code. |
| **Guardrail** | The deterministic check that **allows, denies or pauses** each step |
| **Idempotency** | Repeating the same action has the same effect as doing it once |

### The core idea (the source's figure as a flow)

**canonical event → match one live workflow → guardrail allows?**
- **Yes** → run the step **once** and **checkpoint**.
- **No** → **refuse** it, or **ask for approval**.

### The worked example: Cascade Robotics

- A tenant that wants **Tier-1 support triage**.
- The support lead says: *"If a customer messages us anywhere asking for a refund and it's under $50, just refund them. Don't bother me for small stuff."*

1. A **billing complaint** arrives asking for **$500**.
2. The workflow is **autonomous**, but the tenant's **spend cap is $50**.
3. The guardrail **refuses** the step with `spend_cap_exceeded`.
4. It does **not clamp** the refund down to $50.
5. `issue_refund` is also **not on Cascade's autonomous allow-list**. Even after an authorised cap change, the step would **pause for a human**.
6. If the refund is ever approved and then **retried**, the action's **idempotency key** makes the retry a **no-op**.

### Who keeps which responsibility

| Person | Responsibility |
|---|---|
| **Approver or admin** | Promotes a workflow through its rollout stages. The **author can never approve** their own work. |
| **A human approver** | Approves a destructive step whenever the tenant has **not allow-listed** that tool for autonomous use |

---

## 2. What you need to design

### The task in one sentence

Design a **multi-tenant platform** where non-technical users configure **declarative workflows, never code**, that can take **real, destructive actions** under a **guardrail service**.

### What the design must include

- Each channel message becomes **one canonical event** carrying a **tenant ID**.
- Routing matches it to **one live workflow**.
- An **entity lock** stops two workflows colliding on the same ticket.
- Workflows are **versioned specs**. A model may fill **only typed values**.
- **Every step checkpoints.**
- Idempotency is **keyed on the action** and checked **before authorisation**.
- The guardrail **denies in a fixed order**.
- A workflow **earns autonomy one stage at a time:** draft → testing → shadow → live.

### Out of scope

- The **visual builder** and the **natural-language-to-spec compiler**. Name the **reviewable spec** they must produce and move on.
- **Caveat on the demo:** the source's runnable demo is **deterministic and contains no LLM** (large language model), on purpose.
  - Its **21 tests** prove the safety engine's rules.
  - They prove **nothing about a future model planner**.
  - Its **in-process stores are not production storage**.

### Who it's for

- Engineers preparing for **Forward Deployed, solutions or applied-AI** interviews.
- Especially a round asking for an **agent or workflow-automation platform**.

### What it assumes you know

- LLM agents and tool calling
- Idempotency
- Workflow state machines
- Basic multi-tenant cloud architecture

### By the end you should be able to

- Explain the system **end to end from its dangerous constraint**.
- Answer follow-ups on:
  - Authoring specs
  - Routing and locks
  - The execution loop
  - Idempotency
  - Guardrail order
  - Promotion gates
  - Production gaps

### How the whiteboard anchor and Cascade Robotics fit together

- The source combines **two cases that share one engine**.
- The **whiteboard anchor** asks you to explain the platform design and its negative cases in **sixty minutes**.
- The **Cascade Robotics** handbook module and code project build the same engine and safety controls, then add the $500 refund against a $50 cap, conflicting workflows, a runnable demo and named implementation gaps.

| Case | Shared foundation | What it adds here |
|---|---|---|
| **Agent platform whiteboard anchor** (60-minute script) | Canonical events, declarative specs, deterministic guardrails, durable runs | The framing, the pipeline, determinism, durability, the guardrail, the two bugs and the close |
| **Cascade Robotics** (handbook module 05 and code project) | Same workflow engine and safety controls | The $500 refund on a $50 cap, conflicting workflows, the three-layer map, a runnable demo and its gaps |
| **Self-drill add-on** | The same design under a cost pivot | Stopping runaway automations before the invoice does |

- The timed sixty-minute plan and the self-check questions are in **the full casebook** (Practice).

---

## Quick Recall: Lines to Say in the Interview

- "A workflow acts only after deterministic code allows it, and each real action runs once."
- "Wiring a model to a tool call is routine. Letting a non-programmer move real money safely is not."
- "The platform makes the dangerous decisions itself, in code, never in the model's judgement of the moment."
- "A $500 refund on a $50 cap is refused with `spend_cap_exceeded`, never clamped to $50."
- "Autonomous or not, `issue_refund` isn't allow-listed for Cascade, so it would still pause for a human."
- "A retried refund is a no-op because the idempotency key is on the action."
- "The author never approves their own workflow."
