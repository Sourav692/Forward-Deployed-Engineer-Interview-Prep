# Scale a Prototype to Production — Quick Review (Interview Format)

> **One sentence:** a hundred volunteers proved the idea, not the system; walk the jump in tenfold steps, put one gateway in front of every call, and treat adoption as a deliverable.

## 30-Second Cheat Sheet

- **"Works" meant usefulness**, not cost, tail latency, permissions or adoption.
- **Constraints as tests:** 20/s, p95 first token < 2 s, zero forbidden citations, fairness, budget.
- **Size it:** 100,000 licensed → **240,000 requests a day** → **≈ 20/s** peak → **≈ 7.8M tokens a minute** → about **300×** the pilot's bill, not 1,000×.
- **Tenfold steps:** identity first, capacity second, fairness and organisation last.
- **Admit, assemble, answer, learn**, with boundaries at the gateway, retrieval plus cache key, and control plane.
- **Retry inside a breaker, warm fallback, degradation.** Never promise more uptime than the provider gives.
- **Eval from production**, gated on slices; **cohort rollout** with a pointer-flip rollback.
- **Adoption:** week-4 retention and override rate; investigate data → sessions → users.

---

## 1. The Jump, the Boundaries and the Deliverable

1. **Ask what "works" meant.** A hundred volunteers prove usefulness, not cost, tail latency, permissions or adoption.
2. **Name what demos hide:** traffic shape, tail latency, usage expansion and governance cost, plus drifting prompts, pilot-sized quotas and one-person support.
3. **State constraints as tests:** requests a second, p95 first token, zero forbidden citations, fairness between departments and a budget.
4. **Size from licensed users** to requests, tokens per minute and dollars. **Adoption is a cost variable.**
5. **Scale in tenfold steps**, expecting identity to break first, capacity second, fairness and organisation last. **Fix each before the next step.**
6. **Draw admit, assemble, answer, learn**, with three boundaries:

| Boundary | Where |
|---|---|
| **Admission** | The gateway |
| **Isolation** | Retrieval and the cache key |
| **Change** | The control plane |

7. **One gateway in front of every call** for identity, per-user limits, a fair queue, **metering before the call**, routing and safe caching.
8. **Chain retry inside a breaker**, a **warm fallback with its own eval**, and degradation. **Never promise more uptime than the provider gives.**
9. **Rebuild the eval set from production traffic**, gate on slices against the serving version, and **hold security at zero**.
10. **Roll out by user cohort** through shadow and canary, with a **tested rollback that is a pointer flip**.
11. **Name owners, runbooks and a support ladder** before the first cohort.
12. **Measure adoption** with **week-4 retention** and **override rate**; investigate a stall from **data, to sessions, to users**.

---

## 2. Numbers to Recall

*Traffic, tokens, cost and thresholds are whiteboard assumptions, not measurements.*

| Item | Value |
|---|---|
| **Traffic** | 100,000 licensed, **30%** daily active, **8** requests each = **240,000** a day; **80%** in **8** hours ≈ **6.7/s**; **3×** peak ≈ **20/s** |
| **Tokens per request** | **6,000** in (1,500 system and tools, 3,500 retrieved, 1,000 history) + **500** out |
| **Tokens per day and minute** | **1.44B** in and **120M** out a day; ≈ **7.8M** tokens a minute at peak |
| **Metered per model at peak** | About **5.0M** small-model and **1.6M** mid-tier uncached input, plus **0.6M** output |
| **Headroom** | Plan for **2×** peak, which needs **custom limits** on the small model |
| **Little's Law** | **20/s × 5 s ≈ 100** in flight; halve latency, halve the slots |
| **Cost (September 2026 prices)** | Pilot ≈ **$400** a month; naive ≈ **$122,000**; + routing 70% ≈ **$80,000**; + prefix cache ≈ **$74,000**; + **350**-token output cap ≈ **$67,000**. About **300×**, not **1,000×** |
| **Requirements** | **20/s** sustained, **40/s** burst for **10** minutes; first token **< 2 s** p95, full answer **< 10 s** p95; **99.9%** own service; **zero** forbidden citations; **≤ 20%** p95 impact across departments; budget **±10%**; rollback **< 5 minutes** |
| **Rollout** | Shadow, canary for **48 hours**, waves of **1% → 10% → 50% → 100%**, promote on the sponsor's sign-off |
| **Agents and batch** | **5–20** sub-requests per agent request; batch API at **50%** of standard cost |

---

## 3. The Closing Answer

- **Check the answer against the bank's seventeen items** and volunteer the failure modes with their signals.
- **Spend the forty-five minutes on the gap between prototype and production**, not on the model choice.
- **Answer the cost pivot** with routing, prefix caching, output caps, batching and budgets before the call, **proved by cost per successful task**.

> **The closing line (source's version):** "A hundred volunteers proved the idea, not the system. Each tenfold step breaks something different, the bill scales with request shape rather than users, and adoption is a deliverable."

---

## Flashcard Drill

<!-- DIAGRAM:quick-review START -->
The HTML version has an interactive flashcard deck built from this page. Cards marked "added" come from the Practice follow-ups in the full casebook; every other card's answer appears in the sections above.
<!-- DIAGRAM:quick-review END -->

---

## Quick Recall: Lines to Say in the Interview

- "A hundred volunteers proved the idea, not the system."
- "Identity breaks first, capacity second, fairness and organisation last."
- "240,000 requests a day is about 20 a second at peak and 7.8 million tokens a minute."
- "The bill goes up about 300 times, not 1,000. Adoption is a cost variable."
- "Routing, prefix cache and an output cap take $122,000 to $67,000 a month."
- "Retry inside a breaker, a warm fallback with its own eval, then a labelled degraded answer."
- "Shadow, canary for 48 hours, then 1%, 10%, 50%, 100%, and rollback is a pointer flip."
- "I'd prove the cost pivot with cost per successful task."
- "Adoption is a deliverable: week-4 retention and override rate, per cohort."
