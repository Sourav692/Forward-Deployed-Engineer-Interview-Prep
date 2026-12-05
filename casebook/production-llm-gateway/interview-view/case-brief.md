# Production LLM Gateway — Case Brief (Interview Format)

> **The case in one line:** one shared path for every model call of a support agent, which screens, meters, routes and recovers each call under four hard constraints.

## 30-Second Cheat Sheet

- **The product:** a **gateway** for a customer-support agent. All model traffic passes through it.
- **Constraint 1, availability:** survive a **provider outage** with no customer-visible downtime.
- **Constraint 2, safety:** resist **prompt injection** and **PII leaks**.
- **Constraint 3, cost:** spend **less than $500 per day**.
- **Constraint 4, latency:** keep **p95 below three seconds**.
- **The first discovery question:** what counts as finishing, the **first streamed token** or the **complete answer**?
- **The trap:** one customer message can trigger an agent turn with **several model and tool steps**. Screening only the message leaves later paid calls outside budget and recovery.
- **The numbers are historical whiteboard inputs** from the captured case, not current vendor offers.

---

## 1. Four Constraints on Every Support Turn

### The task

Design a gateway for a customer-support agent that:

| Constraint | Target |
|---|---|
| **Availability** | Survives a provider outage **without customer-visible downtime** |
| **Safety** | Resists **prompt injection** and **PII leaks** |
| **Daily spend** | **Less than $500** per day |
| **Latency** | **p95 below three seconds** |

> **p95** = 95% of the measured requests finish within that time.

> **PII** (personally identifiable information) = anything that identifies a person: name, email, phone, account number.

- **Ask first:** what counts as finishing? The **first streamed token** or the **complete answer**?

### The terms that carry the whole case

| Term | Meaning |
|---|---|
| **Gateway** | The shared path through which model traffic passes. It **screens, meters, routes and recovers** each call. |
| **Agent turn** | What one customer message may trigger: **several model and tool steps** |
| **Screening only the message** | Leaves the **later paid calls** outside the budget and recovery controls |

### Who it's for

- Engineers preparing for **Forward Deployed, solutions and applied AI** interviews.

### What it assumes you know

- Model APIs
- Token pricing
- API gateways
- Retries and circuit breakers

### How to use it

1. **Work the dollar arithmetic** before reading the solution.
2. Then **rehearse the design and the cost pivot** (both in the full casebook's Practice section).

- **The target** is an explainable design, not a deployed gateway.

### Where the case comes from

- **The source** is a mock design built from a **production and operations tutorial**.
- Its **prompt**, **seven-point rubric** and **strong-answer outline** supply the constraints.
- **Pricing, latency and residency** get further worked treatment in this casebook.

### The caveat on every number

- All **model names, prices, durations and traffic assumptions** belong to the captured case.
- They are **historical whiteboard inputs**, not current vendor offers or measured service guarantees.
- The captured reference reports its price check as **27 September 2026**.
- **No current price verification is claimed.**

### The core idea (overview figure)

**request → safe cache hit?**
- **Yes** → bypasses metering and generation.
- **No** → budget admission → complexity routing → recovery.

---

## 2. Trace a Support Request

**The request (illustrative):** a customer asks a support question that includes an **account number**.

1. **Authenticate.** Authentication identifies the session. Policy assigns its **data class**.
2. **Mask.** The input guard **masks PII** before cache lookup or any provider call.
3. **Cache.**
   - A **safe FAQ cache hit** can answer immediately, after **output validation**.
   - **Live account answers bypass reusable caching.**
4. **On a miss,** the gateway:
   - Counts **tokens**.
   - Checks **budget admission**.
   - Classifies **complexity**.
   - Checks **intent**.
5. **Route.**
   - A **simple turn** takes a **small-model route**.
   - An **agent turn** may make **five calls**, each admitted and metered through the **model face**.
6. **Recover.** A failed provider moves the request to an **allowed fallback**, only while **time and budget remain**.
7. **Result for the customer**, one of three:
   - A **validated answer** with its model source.
   - A **labelled degraded response**.
   - A **human handoff**.
8. **Result for an agent:** a **typed failure** when no trustworthy model response is available.

- **Every paid call in that trace is admitted and metered**, not only the first one.

---

## Quick Recall: Lines to Say in the Interview

- "First question: does three seconds mean first token or full answer?"
- "One customer message can become several paid model calls, so the gateway sits under every one of them."
- "Screen, meter, route, recover."
- "PII is masked before the cache and before any provider sees it."
- "Live account answers never go in a reusable cache."
- "The customer gets an answer, a labelled degraded reply or a person. The agent gets a typed failure."
- "These prices are historical whiteboard inputs, not a current offer."
