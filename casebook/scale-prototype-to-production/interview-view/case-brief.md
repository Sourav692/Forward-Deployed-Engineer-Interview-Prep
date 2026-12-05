# Scale a Prototype to Production — Case Brief (Interview Format)

> **The case in one line:** walk the thousandfold jump in tenfold steps, and fix what breaks at each before taking the next.

## 30-Second Cheat Sheet

- **The prompt:** an internal AI assistant works for **100 volunteers**; the business wants it for **100,000 employees** who didn't ask for it.
- **The trap:** treating it as the same system with more servers. A thousandfold jump gives **a different system that happens to share a prompt**.
- **The hard constraint:** the prototype proved **usefulness and nothing else**: not cost, tail latency, permissions, fairness between departments or adoption.
- **The provider's uptime caps** what the system can promise.
- **Three tenfold steps:** identity breaks at **1,000**, capacity at **10,000**, fairness and ownership at **100,000**.
- **One gateway** in front of every model call: identity, per-user limits, a fair queue, metering, routing and safe caching.
- **Rebuild the eval set from production traffic**, not the demo questions.
- **Roll out by cohort**, with a rollback that is a **pointer flip**.

---

## 1. A Pilot That Worked for a Hundred Volunteers

### The situation

- An internal AI assistant **answers employees' questions from company documents**, **cites its sources** and calls **two read-only tools**.
- **A hundred volunteers** tried it and liked it.
- The business now wants it rolled out to **a hundred thousand employees** who did not ask for it.

### Why it isn't "more servers"

- **Scaling a prototype a thousandfold produces a different system** that happens to share a prompt.
- **The hard constraint:** the prototype proved usefulness and nothing else.
- **It says nothing about:**
  - Cost
  - Tail latency
  - Permissions
  - Fairness between departments
  - Adoption
- **The model provider's uptime caps** what the system can promise.

### The terms that carry the whole case

| Term | Meaning |
|---|---|
| **Tail latency** | Response time of the slowest requests. **p95** is the time 95% of requests beat; **p99** the time 99% beat. |
| **Token** | The unit a model provider meters and bills, roughly a short word or part of one. **Input tokens** are what we send (system prompt, retrieved documents, conversation history); **output tokens** are what the model writes. |
| **Tenant** | A group whose data and capacity must be kept apart. Here **each department is one**. |
| **Gateway** | A single service that **every model call passes through** |
| **429** | The HTTP status a provider returns when a caller **exceeds its rate limit** |
| **Cohort** | A group of users who **receive a version at the same time** |

### The core idea in one sentence

> **Walk the thousandfold jump in tenfold steps, and fix what breaks at each before taking the next.**

**100 users → 1,000 users (identity breaks) → 10,000 users (capacity breaks) → 100,000 users (fairness and ownership break)**

### How the answer follows that picture

1. **Size the jump** from licensed users down to tokens and dollars.
2. **Walk it in tenfold steps** and name what breaks at each.
3. **Put one gateway in front of every model call** for identity, per-user limits, a fair queue, metering, routing and safe caching.
4. **Rebuild the evaluation set from production traffic** instead of the demo questions.
5. **Roll out by cohort**, with a rollback that is a **pointer flip**.
   - The "live" label moves back to the previous version, which is **still deployed**.
   - So **nothing has to be rebuilt**.

---

## 2. What You Need to Design

### The prompt (verbatim, from the question bank)

> "A prototype works for 100 users. The customer now wants to deploy it to 100,000 users."

### The task

- Explain the jump **end to end at interview depth**: from what the prototype hid to a cohort rollout.
- **Expect follow-ups on:**
  - Turning users into tokens and dollars
  - The gateway
  - Provider failover
  - Rebuilding the eval set
  - Rollback
  - Ownership
  - Measuring adoption
  - A **cost pivot from Finance**

### Who it's for

- Engineers preparing for **Forward Deployed, solutions or applied-AI engineering** interviews.
- Especially a round that asks **what changes between a demo and production**, or **how to roll an AI tool out across a large company**.

### What it assumes

- Comfort with **LLM APIs and token pricing**.
- **Retrieval with permissions.**
- **Basic reliability and rollout practice.**

> **LLM** = large language model: the model that reads and writes text (GPT, Claude, Llama). Powerful, but it will confidently make things up if you let it.

### Where the answer comes from

- **There is no published worked design for this prompt.**
- The source has **talking points**: the prompt, a list of **seventeen items** to cover and **one adoption follow-up**.
- The design is assembled from those and from neighbouring material.
- **Every number is a stated assumption for the whiteboard, not a measurement.**

| Source | What it contributes here |
|---|---|
| **A problem-decomposition interview prompt** | The prompt, the seventeen items, the adoption follow-up and its nine answers, verbatim in walkthrough step 1, the seventeen-item check (deep dives) and step 10 |
| **A neighbouring prompt, "AI Migration from Prototype to Production"** | The notebook variant of the same question, in step 2 |
| **Cost & Latency cram sheets and additions** | Why demos die in production, Little's Law, prices, rate limits and the batch discount (steps 2 and 4, the gateway deep dive and the cost pivot in the full casebook) |
| **Production and operations tutorial** | Retries, breakers, fallback, degradation, budgets and the 99.9% answer (the gateway and failover deep dives) |
| **Notes on prompt versioning and rollback, and on delivery gates and metrics** | Shadow, canary, pointer-flip rollback, override rate and week-4 retention (step 8 and step 10) |
| **Notes on identity, secrets and tenant fairness** | Identity and fair queuing in the gateway deep dive |
| **Related cases:** Secure Multi-Tenant AI Platform, Evaluation and Release Gating, Observability and Production Diagnosis, Consumer-Scale Chat Service, LLM Inference Serving, Production LLM Gateway | Cross-linked by section instead of re-explained |

### How to use the casebook

- **Work through the walkthrough in order.**
- **Before step 5:** write down what you expect to break at each tenfold step, then compare.
- **Rehearse** the **45-minute plan** aloud with a timer (Practice, in the full casebook).
- **The night before:** the **level calibration** (full casebook) and the **Quick review**.

---

## Quick Recall: Lines to Say in the Interview

- "A thousandfold jump is a different system that happens to share a prompt."
- "The prototype proved usefulness and nothing else."
- "It says nothing about cost, tail latency, permissions, fairness or adoption."
- "The provider's uptime caps what we can promise."
- "I'll walk it in tenfold steps: identity breaks at 1,000, capacity at 10,000, fairness and ownership at 100,000."
- "Every model call goes through one gateway."
- "The eval set comes from production traffic, not the demo."
- "Rollback is a pointer flip: the previous version is still deployed."
