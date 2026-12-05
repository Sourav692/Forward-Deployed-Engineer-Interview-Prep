# Reliable Workflow Orchestration — Quick Review (Interview Format)

> **One sentence:** a durable orchestrator owns progress in append-only history, every side effect runs under its own idempotency key with a stored receipt, waits are timers and signals, failures follow a named policy with explicit compensation, and one workflow ships only after replay and crash recovery prove nobody is ever charged twice.

## 30-Second Cheat Sheet

- **The goal:** each business effect **exactly once**, state **visible**, failed steps **compensated**.
- **Payment is the riskiest step:** it can't be reversed, so whatever degrades, **block a second payment**.
- **Control plane decides, data plane acts.** Only the **durable history store** owns progress.
- **One key per side effect:** `pay:`, `crm:`, `mail:`, `refund:`.
- **Retry ≠ compensation.** Backoff spaces attempts; only a refund reverses a charge that landed.
- **The numbers:** ~**1,157** activities/s average, ~**400 GB** raw history, ~**11.6k**/s at 10x.
- **Gate order:** one workflow → replay and crash recovery → operator visibility → migrate by version behind a canary.

---

## 1. Recall the Guarantees and Who Owns What

### The goal and the riskiest step

- **Goal:** apply each business effect of a long-running process **exactly once**, keep its **state visible**, and **compensate** when a step fails.
- **Payment is the riskiest step** because it can't be reversed. Whatever else degrades, the design must **still block a second payment**.

### Who owns what

| Part | Role |
|---|---|
| **Control plane** (registry, scheduler, timers, signal gateway, compensation engine, operations UI) | **Decides** |
| **Data plane** (queues and workers) | **Acts**, so decisions scale apart from side effects |
| **Durable history store** | **The only owner of progress** |
| **Queues** | Deliver |
| **Workers** | Suggest effects |
| **Scheduler** | Rebuilds its view **from history each time** |

> **Soundbite:** "When the worker dies after payment succeeds, history and the completion receipt decide whether to redeliver or compensate; worker memory never does."

### Keys, retries and waits

- **Each side-effecting action has its own key:** `pay:`, `crm:`, `mail:`, `refund:`.
- **Retry and compensation stay separate:**
  - **Capped exponential backoff with jitter** spaces out attempts.
  - **Only an explicit step** such as a refund reverses a charge that landed.
- **The seven-day approval is a durable timer state:** reminded, escalated or expired **by policy**, never a sleep loop.

### Failure policy and isolation

| Policy | Applies to |
|---|---|
| **Fail closed** | Approval completion, payment authorisation, repairs |
| **Degrade** | Email |
| **Queue** | CRM sync |

- **Partition retry and dead-letter lanes by tenant and dependency**, so a stuck CRM connector can't block other tenants.
- **Pin each running instance to its starting definition version**; ship changes as **new versions**.
- **Prefer an orchestrated saga over choreography:** with choreography, **nobody can point to where a run stands**.

---

## 2. Recall the Numbers and the Gates

| Item | Value |
|---|---|
| **Scenario** | **10 million** active workflows, **100 million** activities a day |
| **Average rate** | About **1,157** activities a second |
| **Peaks** | Plan at **3x to 10x** |
| **Headroom** | At least **double the observed peak** |
| **History (base)** | **40** events of **1 KB** × 10 million ≈ **400 GB** raw |
| **History (bigger events)** | **2 KB** events ≈ **800 GB** |
| **Payloads** | Documents in **object storage** behind `payload_ref` |
| **At 10x** | **1 billion** activities a day, about **11.6k** a second |

- **At 10x, expect to break first:** replay latency, queue hot spots, storage fan-out or cost, **before application-server CPU**.

### Two caveats to say

- The **409/422** idempotency split comes from an **expired IETF draft**: a convention, not a standard.
- **Stripe can prune keys after 24 hours**, so a much later retry needs the stored receipt.

### The gate order

**model one workflow → prove replay determinism and crash recovery → add operator visibility → migrate by version behind a canary**

### Watch six numbers

| # | Number |
|---|---|
| 1 | Completion time |
| 2 | Retries |
| 3 | Stuck age |
| 4 | Duplicated effects |
| 5 | Compensations |
| 6 | Manual repairs |

---

## 3. Close in One Sentence

> **Spoken answer (source's close):** "A durable orchestrator owns progress in append-only history, every side effect runs under its own idempotency key with a stored receipt, waits are timers and signals, failures follow a named policy with explicit compensation, and I ship one workflow only after replay and crash recovery prove nobody is ever charged twice."

---

## Flashcard Drill

<!-- DIAGRAM:quick-review START -->
The HTML version has an interactive flashcard deck built from this page. Every card marked "page" has its answer in the sections above; cards marked "added" come from the Practice follow-ups in the full casebook.
<!-- DIAGRAM:quick-review END -->

---

## Quick Recall: Lines to Say in the Interview

- "Exactly once, visible state, explicit compensation."
- "Payment can't be reversed, so whatever degrades, a second payment stays blocked."
- "Only the history store owns progress; queues deliver and workers suggest."
- "One key per side effect: pay, crm, mail, refund."
- "Backoff spaces attempts; only a refund reverses a charge."
- "About 1,157 a second on average, 400 GB of raw history, 11.6k a second at 10x."
- "Fail closed on approval, payment and repairs; email degrades, CRM queues."
- "One workflow, then replay and crash recovery, then visibility, then versioned migration behind a canary."
