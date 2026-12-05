# Production LLM Gateway — Quick Review (Interview Format)

> **One sentence:** screen, meter, route and recover every model call on both faces of the agent, price the day at about $245 against $500, and name what still breaks.

## 30-Second Cheat Sheet

- **Two faces:** the **edge face** guards customer input and output; the **model face** sees every one of **5 to 20** potential sub-requests.
- **The day:** 30,000 turns, about **$245** against **$500**, **96%** on complex work.
- **Cache safely:** masked text plus tenant, permission, document and prompt versions. **Validate before writing.**
- **Pace:** **80%, 95%, 100%**, then reconcile usage.
- **Recover:** retry → breaker → fallback → degradation. **Machines get typed errors.**
- **Latency:** **2.4 s / 2.9 s / 3.4 s.** Parallel input checks; first-token measurement for five-call turns.
- **Residency:** restricted pools need **restricted fallback**; in-network models turn spend into **GPU-hours**.
- **Close** with five residual failures and the cost pivot.

---

## 1. Recall the Admission and Recovery Boundaries

### Faces and the rule

- **Edge face:** protects customer-facing **input and output**.
- **Model face:** sees **every one** of an agent's **5 to 20** potential sub-requests.
- **Screen, meter, route and recover**, with a **trace across every step**.

### The numbers under the captured assumptions

| Item | Value |
|---|---|
| **Turns a day** | **30,000** |
| **Cache hits** | **9,000** |
| **Small calls** | **14,700** |
| **Five-call large turns** | **6,300** |
| **Daily spend** | About **$245** against **$500** |
| **Complex share of spend** | About **96%** |
| **Complex miss share at 40%** | Spend rises to about **$323** |
| **Where the unchanged mix binds** | Near **61,000** daily turns |

### Guards, cache and admission

1. **Rules precede paid intent checks.**
2. **Exact cache lookup** starts with **masked text** plus **tenant, permission, document and prompt versions**.
3. **Semantic lookup** requires **embeddings and a threshold**.
4. **Validate outputs before cache writes.**
5. **Admit calls before spending**, pace at **80%, 95% and 100%**, then **reconcile usage**.

### The recovery chain

| Link | Job |
|---|---|
| **Retry** | Handles a **blip** |
| **Breaker** | **Remembers** bad dependency health |
| **Fallback** | Selects **another permitted provider** |
| **Degradation** | Supplies the **human-facing floor** |

- **Machines receive typed errors.**
- **The illustrative breaker** trips at **three failures**, probes after **five seconds** and needs **half-open recovery**.
- **Keep fallback prompts, tools and quota usable.**

### Latency

| Path | Sum |
|---|---|
| **Common path** | About **2.4 s** |
| **Risky output** | About **2.9 s** |
| **Serial input plus output checks** | About **3.4 s** |

- **Run independent input checks in parallel.**
- **Five-call turns need first-token measurement.**
- **Deadline-bound retries** and **buffered risky output** prevent misleading latency claims.

### Trace and residency

- **Trace:** cost, usage, actual model and provider, prompt version, guard reason, cache, tools, retries, timeouts and outcome.
- **Redact before writing**, and retain within the **same allowed region**.
- **Restricted pools need restricted fallback.**
- **In-network models** turn token spend into **GPU-hours** and may need **earlier handoff**.

### Close the design

- **Name the residual failures:** residual injection, correlated providers, pacing quality drift, stale caches and log leaks.
- **Over-budget pivot:** measure, route, bound and cache safely.
- **Validate the result** with **cost per resolved conversation**.

> **Sixty-second cost line (from the full casebook's cost pivot):** "Almost all the money is the complex agent path, so route fewer turns there, cap its steps, and send common intents down a one-call path. Cache only answers the key proves are safe. Prove it with cost per resolved conversation, not cost per request."

---

## Flashcard Drill

<!-- DIAGRAM:quick-review START -->
The HTML version has an interactive flashcard deck built from this page. Every card's answer also appears in the sections above, except cards marked "added", which come from the full casebook's Practice self-checks.
<!-- DIAGRAM:quick-review END -->

---

## Quick Recall: Lines to Say in the Interview

- "The model face sees every one of the agent's 5 to 20 sub-requests."
- "Screen, meter, route, recover, with one trace across every step."
- "About $245 against $500, and 96% of it is complex work."
- "Rules before paid intent checks; validate before the cache write."
- "Pace at 80, 95 and 100 percent, then reconcile against provider usage."
- "Retry handles a blip, the breaker remembers, fallback picks a permitted provider, degradation is the floor."
- "2.4, 2.9, 3.4 seconds: so the input checks run in parallel."
- "Restricted pools need restricted fallback."
- "Prove the pivot with cost per resolved conversation."
