# Self-Adapting Agent — Quick Review (Interview Format)

> **One sentence:** the agent can learn how to do something, but policy decides what it is allowed to do. Self-adapting should mean controlled learning, not uncontrolled self-modification.

## 30-Second Cheat Sheet

- **Five rungs:** context, memory, procedure (skills), prompt optimisation, weights. Each about **10×** costlier and harder to undo.
- **Two loops, one gate:** runtime and learning loops meet at the **evaluation gate**; every artefact is a **versioned registry entry** with an owner and a status.
- **Novelty first:** low retrieval score, unknown system or tool, near tie, or no skill above threshold → **tighter fallback**.
- **Reflexion** needs an **external oracle**, a **specific lesson** and a **cap**.
- **Memory:** four gates (**durable, reusable, attributable, permitted**), typed facts, supersession.
- **Gate:** +**5** points, **≥ 200** shadow attempts, demote at **4** below, no stratum down more than **3**.
- **Weights** only for format at volume, missing vocabulary, or a cost or latency ceiling.

---

## 1. The ladder, the loops and the gate

### The ladder

- **"Adapt" means five rungs:** context → memory → procedure (skills) → prompt optimisation → weights.
- Each is **about ten times costlier** and harder to undo than the last.
- **Design from the cheap end**; climb only when a **measured gap** forces it.

### The loops and the gate

- A **runtime loop** and a **learning loop** meet at **one evaluation gate**.
- Every artefact is a **versioned registry entry** with an **owner** and a **status**.

### Novelty and the fallback

- **Detect novelty before handling it:**
  1. Low retrieval score.
  2. An unknown system or tool.
  3. A near tie between the top two skills.
  4. No skill above the confidence threshold.
- **Run unknown tasks in a fallback mode:** tighter bounds, **read-only tools first**, approval on writes, earlier escalation.

### Runtime adaptation and memory

- **Runtime adaptation:** outcome-ranked, diverse examples, plus **Reflexion**.
  - Reflexion needs an **external oracle**, a **specific lesson** and a **cap**.
- **Memory is a write problem:**
  - [ ] Durable
  - [ ] Reusable
  - [ ] Attributable
  - [ ] Permitted
  - Typed facts and **supersession** keep it from polluting future runs.

### Every candidate's sequence

<!-- DIAGRAM:quick-review START -->
```mermaid
flowchart LR
  A[Candidate proposed] --> B[Offline evaluation]
  B --> C[Shadow]
  C --> D[Promotion]
  D --> E[Monitoring]
  E --> F[Auto-demotion]
```
<!-- DIAGRAM:quick-review END -->

---

## 2. Numbers and rules to recall

### The gate

| Rule | Value |
|---|---|
| Offline promotion bar | Beat baseline by **5 points** |
| Live shadow | **At least 200** attempts |
| Auto-demotion | **4 points below** baseline |
| Per-stratum floor | No stratum drops **more than 3 points** |

### Sample size

- `n ≈ 15.7 × p(1−p) / δ²` per arm.
- At **p = 0.8**, **200 cases** detect only about **11 points**.
- **5 points** needs about **1,000 per arm**.
- **The shadow proves "not much worse".**

### Sizing (assumptions)

| Item | Value |
|---|---|
| Requests | **20,000** a day over **40** types |
| New types | **3** a week |
| Traffic for a new type | **30** requests a day (about **7 days** of shadow) |
| Cost per run | **$0.03** |
| Candidates | **50** a week at **$38.40** each |
| Learning share | About **46%** of the **$4,200** weekly serving bill, against a **10%** cap |

### Requirements (assumptions)

- **14-day** time to competence.
- **At most 150 ms** p95 runtime adaptation overhead.

### Worked failures

| Failure | Numbers |
|---|---|
| Aggregate hid a stratum | **79% → 81%** aggregate; a stratum fell **82% → 67%** |
| Leaky routing fine-tune | **94%** offline, about **78%** live; honest number near **83%** |
| Untyped memory | Old vendor resurfaced about **one time in four** |

### When to touch weights

- **Only for:** format at volume, missing vocabulary, or a cost or latency ceiling.
- **Never for:** missing knowledge.

---

## 3. Bounds, failures and the closing answer

### The bounds

| The agent may | Only a human may |
|---|---|
| Choose skills and examples | Grant a tool |
| Write memories that pass the policy | Approve an irreversible procedure |
| Propose candidates | Change permissions or budgets |
| Retry within the cap | Raise caps |
| Demote a regressing skill | Re-promote a demoted skill |

- **Enforcement:** the **gateway checks every call**, irreversible actions go to a **person**, **budgets cap** every run, and a **kill switch** freezes learning.

### Name the failures with their guards

- Forced fit
- Skill that worked once
- Stale skill
- Memory pollution
- Self-graded lessons
- Optimiser overfit
- Leaky training data
- Metric gaming
- Permission creep
- Runaway learning cost

- **Evaluate the full trajectory**, not only the final answer.

### The hour and the cost pivot

- **Spend the hour** on the ladder and the gate.
- **Ship a walking skeleton** of rungs 1 and 2 plus traces.
- **For the cost pivot:**
  1. Dedupe and smoke-test candidates.
  2. Scope suites to the strata a change touches.
  3. Keep the prefix cache warm.
  4. Track learning spend per promotion.

### The thirty-second summary as one chain

**user request → known-or-novel detection → approved skill or safe fallback → agent with policy-controlled tools → external outcome and trace store → offline learning → memory, skill or prompt candidate → evaluation → shadow → promotion → monitoring with auto-demotion**

> **Closing line (source's version):** "The agent can learn how to do something, but policy decides what it is allowed to do. Self-adapting should mean controlled learning, not uncontrolled self-modification."

---

## Quick Recall: Lines to Say in the Interview

- "Five rungs; design from the cheap end and climb only when a measured gap forces it."
- "A runtime loop and a learning loop meet at one evaluation gate."
- "Novel tasks run read-only first, with approval on writes and earlier escalation."
- "Reflexion needs an external oracle, a specific lesson and a cap."
- "Plus 5 offline, 200 in shadow, demote at 4 below, no stratum down more than 3."
- "At p equals 0.8, 200 cases see only about 11 points."
- "Weights for format, vocabulary or a cost ceiling, never for missing knowledge."
- "The agent learns how; policy decides what it may do."
