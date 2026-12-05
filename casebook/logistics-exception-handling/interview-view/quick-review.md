# Logistics Exception Handling — Quick Review (Interview Format)

> **One sentence:** two ingestion paths converge after ingestion, the model only drafts on detected exceptions, and an independent customs-first gate plus a safe executor keep automated actions narrow, auditable and regional.

## 30-Second Cheat Sheet

- **Ask first:** feed freshness and rate, who approves, what may auto-resolve, the value and confidence rule, where data must reside.
- **The agent proposes and the gate decides.** The exception **type comes from detection**, never the agent's self-label.
- **Auto only when:** non-customs, **under $500**, confidence meets the threshold. **Any missing field → human.**
- **Numbers:** ~**200 events/s** peak, ~**17.3M/day** upper bound, files every **2–6 h**, ~**150** agents, ~**40** concurrent, **4,500–7,500** human cases/day.
- **EU data stays in the EU** as **the customer's rule**, not because GDPR requires it.
- **Safe execution:** idempotency key per shipment and resolution version, circuit breaker to a human, **no action while the audit store is down**.
- **Proof:** offline replay → shadow → one carrier, one region; **zero customs auto-resolves** is a release invariant.

---

## 1. Recall the path, the numbers and the proof

### Ask first

1. **Feed freshness and rate?**
2. **Who approves?**
3. **Which cases may auto-resolve?**
4. **What is the shipment value and confidence rule?**
5. **Where must data reside?**

### Whiteboard path

**Webhooks + batch diff → regional normalised queue → cheap detection → agent draft → customs-first policy gate → auto executor or human queue → carrier action → regional audit**

- **The agent proposes and the gate decides.**
- **The exception type comes from detection**, never from the agent's self-label.

### Numbers and rules

| Item | Value |
|---|---|
| Webhook events at peak | About **200 events/s** |
| Upper bound per day | About **17.3M** events |
| Batch files | Every **2–6 hours** |
| Ops agents | About **150** |
| Concurrent at peak | About **40** |
| Cases per agent | **30–50** a day |
| Human cases per day | **4,500–7,500** |
| Auto-resolve rule | **Non-customs**, value **under $500**, confidence **meets the threshold** |
| Missing field | **Goes to a human** |
| EU residency | **The customer's rule**, not because GDPR requires it |
| Batch lateness | **Visible on the draft** and in **split p50/p95** time-to-detect |

### Failure and proof

- **An idempotency key per carrier action**, tied to **shipment and resolution version**.
- **A circuit breaker** that falls back to a human.
- **No unaudited action**, and **no action while the audit store is down**.
- **A legacy non-idempotent carrier may be human-only.**
- **Rollout:** offline replay → shadow → **one carrier and one region** on **known-route missed scans**.
- **Zero customs auto-resolves is a release invariant.**
- **Measure** detection recall and outcomes, and use a **matched holdout for reroutes**.

> **Sixty-second close:** "Two ingestion paths converge after ingestion. The model only drafts on detected exceptions. An independent customs-first gate and safe executor keep automated actions narrow, auditable and regional."

---

## 2. Key takeaways

- **Discovery:** the four clarifying answers are the design, and **each one moved a box**.
- **Requirements:** stated so a test can fail them. **The customs rule is an invariant, not a threshold.**
- **Sizing:** by **event throughput**, so the model sits **behind detection** and scales with disruptions, not scans.
- **Diagram:** **two ingestion paths, one pipeline, and a gate before anything acts.**
- **Ingestion:** batch and streaming **converge after ingestion**; batch lateness is **surfaced, not averaged away**.
- **Gate:** its **own component**, checking **customs first**, before value and confidence.
- **Residency:** a **shared control plane with regional data planes** keeps EU data in the EU behind one experience.
- **Reliability:** idempotency keys, circuit breakers, **split time-to-detect** and **queue SLAs** make actions safe and failures visible.
- **Audit:** a **first-class store**, and every draft **explains itself at the point of approval**.
- **Evaluation:** raised **unprompted**: replay offline, shadow, then staged auto-resolve, with the **customs invariant as a release gate**.
- **Rerouting:** the same system. **SAP, weather and 500 managers** map onto ingestion, detection and the approval surface.
- **Trade-offs:** every decision carries a named cost, and **the Policy Gate is the one non-negotiable**.
- **Pacing:** **the hour goes to the questions, the gate and the evaluation plan.**
- **Cost pivot:** keep **the model off the stream** and bound each exception's **steps, calls and retries**.

---

## Flashcard Drill

<!-- DIAGRAM:quick-review START -->
The HTML version has an interactive flashcard deck built from this page. Cards marked "added" come from the full casebook's Practice follow-ups. Every page card's answer also appears in the sections above.
<!-- DIAGRAM:quick-review END -->

---

## Quick Recall: Lines to Say in the Interview

- "The agent proposes and the gate decides."
- "The exception type comes from detection, never from the agent's self-label."
- "Non-customs, under $500, confidence meets the threshold; anything else, or anything missing, goes to a human."
- "Two hundred events a second at peak; about seventeen point three million a day as an upper bound."
- "EU data stays in the EU because the customer requires it, not because GDPR does."
- "No unaudited action, and no action while the audit store is down."
- "Zero customs auto-resolves is a release invariant."
- "Replay offline, then shadow, then one carrier and one region on known-route missed scans."
