# Travel Agent Worked Example — Quick Review (Interview Format)

> **One sentence:** check the cache first, start only the agents a query needs, let each agent use the shared backend in its own loop, and let a synthesiser settle what they return before the reply goes out and back into the cache.

## 30-Second Cheat Sheet

- **The draft:** a rigid pipeline with **five structural faults**.
- **Rate limiting** lives **inside the gateway**, not in a box that leads nowhere.
- **Cache first:** on a hit, **no agent is spawned**.
- **On a miss:** spawn **only the specialists this query needs**, not all five.
- **Retrieval** happens **inside each agent's loop**, only when needed.
- **Shared backend** (LLM, MCP registry, external APIs, vector DBs) called **on demand**.
- **Synthesiser** settles clashes (**Policy over Booking**), then the reply is **written back to the cache**.
- **Open until the customer answers:** cacheable queries, hit-rate target, p95 target, residency rules, traffic mix.

---

## 1. The Corrected Order

**Authenticate → balance load → API gateway (rate limiting) → supervisor checks semantic cache**
- **Hit** → reply, **no agent spawned**.
- **Miss** → spawn **only the specialists the query needs** → each runs **its own loop**, calling the shared LLM, regional vector DBs, MCP registry and external APIs **only when its task needs them** → **synthesiser** merges what ran, settles conflicts, replies → reply **written back to the cache**.
- **Monitoring traces every stage.**

---

## 2. Five Faults, Five Fixes, Five Questions

| Fault in the draft | Fix | Question for any diagram |
|---|---|---|
| **Rate limiter box** off the load balancer, **leading nowhere** | Rate limiting **inside the API gateway** | Is each box a component, or a **policy that belongs inside another**? |
| **Cache after all five agents** | Supervisor **checks the cache before spawning**; a hit spawns nothing | Does the cache come **ahead of the work it avoids**? |
| **One compulsory retrieval stage** | Each agent retrieves **in its own loop, only when needed** | Are agents **made to retrieve without need**? |
| **One shared LLM, tool and MCP stage** | **Shared backend** each agent calls on demand | Does every agent **loop and call tools by itself**? |
| **No merge step** | **Named synthesiser** that settles conflicts | **Where do results meet**, and who settles disagreements? |

---

## 3. Trade-Offs and Open Numbers

| Trade-off | Side A | Side B | The point to make |
|---|---|---|---|
| **Shared or per-agent retrieval** | Shared: **residency and guardrails in one place**, but every agent depends on it | Per-agent: matches **LangGraph and CrewAI**, but risks **duplicate embedding stacks** | The mistake is **drawing RAG as a peer of the agents** |
| **Single or multi-agent** | One agent: no coordination or synthesis cost | Extra agents: cost **coordination and synthesis** | They pay off when **tools, guardrails or scaling differ**, as for Booking and Policy |
| **Semantic or traditional cache** | Traditional: exact repeats only | Semantic: catches **near-duplicates**, so a hit **skips the whole fan-out** | **Deciding what may be reused** is the hard part |
| **Regional or global stores** | Regional: eases **residency**, cuts **latency** | Global: **simpler and consistent** | Regional stores help with GDPR residency but **aren't compliance by themselves** |

### Open until the customer answers

- [ ] Which queries are **cacheable**.
- [ ] The **cache hit-rate target**.
- [ ] The **p95 latency target**.
- [ ] **Each region's residency rules.**
- [ ] The **traffic mix**.

---

## 4. Key Takeaways

- **The draft** was a rigid pipeline: five agents squeezed through one shared cache, one retrieval stage, one LLM step and one tool-calling stage. It needed **five structural fixes**.
- **Rate limiting** is a rule the gateway applies to every request, **not a box that leads nowhere**.
- **The cache's placement** decides whether it **saves money or nothing**; on a hit, **no agent is spawned**.
- **On a miss**, the supervisor spawns **only the specialists this query calls for**, not all five by default.
- **Each agent retrieves inside its own loop**, because **Search and Recommendation** need regional content while **Booking and Policy rarely do**.
- **The LLM, MCP registry, external APIs and vector DBs** are a shared backend each agent calls on demand, so **Booking reaches the Flight and Payment servers during its own work**.
- **A named synthesiser** gathers every agent that ran and settles clashes, such as **Policy overriding Booking**, before the user sees anything; its reply is **written back to the cache**.
- **Monitoring spans every stage** with latency, token usage, **cache hit rate** and a **trace per agent**.

> **Closing answer, in one breath:** "Check the cache first, start only the agents a query needs, let each agent use the shared backend in its own loop, and let a synthesiser settle what they return before the reply goes out and back into the cache."

---

## Flashcard Drill

<!-- DIAGRAM:quick-review START -->
The HTML version has an interactive flashcard deck built from this page. Cards marked "added" come from the full casebook's Practice follow-ups. Every page card's answer also appears in the sections above.
<!-- DIAGRAM:quick-review END -->

---

## Quick Recall: Lines to Say in the Interview

- "Five faults, five fixes, five questions for any diagram."
- "Is this box a component, or a policy that belongs inside another one?"
- "The cache comes before the supervisor spawns anything; a hit spawns nothing."
- "Retrieval is a tool an agent chooses, not a stage every request passes."
- "Shared backend, own loops: Booking reaches Flight and Payment during its own work."
- "The synthesiser settles clashes, and Policy beats Booking."
- "Regional stores help with residency; they aren't compliance by themselves."
- "I won't set a hit-rate or p95 target until the customer gives me traffic and residency rules."
