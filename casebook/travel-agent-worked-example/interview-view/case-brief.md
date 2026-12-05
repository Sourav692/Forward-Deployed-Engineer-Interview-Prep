# Travel Agent Worked Example — Case Brief (Interview Format)

> **The case in one line:** critique a multi-agent travel assistant whose diagram runs every agent through one shared pipeline, name its five faults and redraw it so the drawing matches how agents actually run.

## 30-Second Cheat Sheet

- **The product:** an AI assistant for travel customers in **three regions**: AMER, EMEA and APJ.
- **The team of agents:** **five specialists** (Search, Booking, Pricing, Recommendation, Policy), a **supervisor** that starts them and a **synthesiser** that merges their results.
- **The draft's flaw:** every request passed through **one shared cache, one retrieval stage, one LLM step and one tool-calling stage**, in that order.
- **The hard constraint:** the **diagram has to match how agents run**. Each agent loops on its own, calls its own tools and finishes at its own pace.
- **The evidence:** **two independent reviews** found **five places** where the draft broke that rule.
- **The core idea:** **check the cache first**, **start only the agents a query needs**, and let a **synthesiser settle** what they return.
- **Your task:** name the five faults, give each fix, redraw the design, then defend **three trade-offs**.
- **No human approval step:** the user gets the synthesised reply directly, so the **synthesiser is where conflicts get settled**.

---

## 1. A Travel Assistant Whose Diagram Does Not Match How Agents Run

### The product

- A travel company wants an AI assistant for customers in three regions:
  - **AMER:** the Americas.
  - **EMEA:** Europe, the Middle East and Africa.
  - **APJ:** Asia Pacific and Japan.
- Five specialist agents share the work:

| Agent | Job |
|---|---|
| **Search** | Finds flights and hotels |
| **Booking** | Reserves and pays |
| **Pricing** | Quotes fares |
| **Recommendation** | Suggests trips |
| **Policy** | Applies the company's travel rules |

### The terms that carry the whole case

| Term | Meaning |
|---|---|
| **Agent** | A program built around an LLM (large language model) that works in a loop: read the task, decide a step, call a tool, read the result, decide again until done |
| **Supervisor** | The agent that decides which specialists to start |
| **Synthesiser** | The agent that merges what the specialists return into one reply |
| **Semantic cache** | Stores earlier answers and returns one for a question that **means the same thing**, even when the wording differs |

### What went wrong in the first draft

- The draft ran every request through, in order:
  1. One shared cache.
  2. One retrieval stage.
  3. One LLM step.
  4. One tool-calling stage.
- **The hard constraint:** the diagram has to match how agents actually run.
  - Each agent loops on its own, calls its own tools and finishes at its own pace.
  - So a single shared pipeline either **wastes work** or **holds it up**.
- **Two independent reviews** found **five places** where the draft broke that rule.
- This case takes the draft apart and redraws it.

### The core idea (the source's figure, as a flow)

**Request → Gateway (rate limiting) → Semantic cache**
- **Hit** → straight to the **Reply**.
- **Miss** → **Supervisor** (starts only the agents needed) → **Synthesiser** (merges results, settles conflicts) → **Reply**.

- **The cache sits before the supervisor**, so a repeated question never reaches an agent.
- **The supervisor starts a subset** of specialists, not all five.
- **Nothing reaches the user** until the synthesiser has merged the outputs.

> **Soundbite:** "Check the cache first, start only the agents a query needs, and let a synthesiser settle what they return."

---

## 2. Follow One Request Through Both Drawings

> **Caveat:** the source gives no sample query. This one is the casebook's illustration.

**The request:** a traveller in **Frankfurt** asks, "Book me a flight to **Singapore** next Tuesday that fits my company's travel policy."

### In the first draft

1. The gateway passes the request on and **all five agents start**, including **Recommendation**, which this request doesn't need.
2. Only after they've all run does the request reach the **shared cache**.
   - Even if the same question was answered an hour ago, **the work is already spent**.
3. **Every agent queries the vector database** (a store that finds text by meaning), whether it needs travel content or not.
4. **Booking can't call** the flight or payment service until the **single tool-calling stage**, which comes after every agent finishes.
5. **Nothing in the drawing** says what happens when Booking picks a fare and Policy says that fare breaks the company's rules.

### In the corrected design

1. The **gateway** checks the request against its **rate limit**.
2. The **supervisor looks in the semantic cache** before anything else. Suppose it **misses**.
3. The supervisor starts **Search, Pricing, Booking and Policy**. **Recommendation stays idle.**
4. **Search** queries the **EMEA vector store** for route content inside its own loop.
5. **Booking** checks availability and **holds a fare** through the **Flight server** when its own work reaches that point. It **doesn't pay yet**.
6. The **synthesiser** collects the **four results**.
   - If Policy rules against Booking's choice, **Policy wins**, the **hold is released** and the user sees **one consistent answer**.
7. **Only a fare Policy has cleared** goes on to payment, as **one idempotent step**.
8. **Cache write-back:**
   - The reusable part (route and policy guidance) **may be saved**.
   - The traveller's **booking and payment details never are**.

### No human approval step

- The source design has **no human approval step**.
- The user receives the synthesised reply directly.
- So the **synthesiser is where conflicting results must be settled**.

---

## 3. What You Need to Work Through

### The task

1. **Critique** the first draft.
2. **Name** its five structural faults.
3. **Explain** the fix for each.
4. **Redraw** the corrected architecture.
5. **Defend three trade-offs:**
   - **Shared or per-agent retrieval.**
   - **Regional or global data stores.**
   - **When another agent is worth its coordination cost.**

### Who it's for

- Engineers preparing for **Forward Deployed, solutions or applied-AI engineering** interviews.
- Especially a round that **hands you a multi-agent diagram to critique**, or asks you to **draw one under time pressure**.
- After it, you should be able to put **the same five questions to any multi-agent diagram**, your own included.

### What it assumes you know

- AI agents, retrieval and tool calling.
- The source asks you to read **The Twelve-Part Design Framework** and **Design Principles as Tie-Breakers** (in its Learn section) first.
  - This case **applies their principles to one diagram** and doesn't reproduce them.

### How to use it

- **Spot each fault yourself** before you read its fix.
- At the corrected architecture, **redraw it from memory** and compare it with the figure.
- Come back to the **level calibration** in the full casebook the night before an interview.

### How the source was merged

| Original part | What it held | Where it went |
|---|---|---|
| **Worked Example** (mandatory) | The draft, the five fixes, the corrected design, trade-offs, the interview lens, a checkpoint and level calibration | The walkthrough follows it |
| **12-Part Framework write-up** (optional) | The corrected design restated as one reference | Its extra detail sits in the walkthrough steps and deep dives |

---

## Quick Recall: Lines to Say in the Interview

- "The diagram has to match how agents actually run: each loops on its own and finishes at its own pace."
- "A single shared pipeline either wastes work or holds it up."
- "Check the cache first, start only the agents a query needs, let a synthesiser settle what they return."
- "A repeated question never reaches an agent, because the cache sits before the supervisor."
- "Booking holds the fare; it pays only after Policy clears it, as one idempotent step."
- "If Policy rules against Booking, Policy wins and the hold is released."
- "Booking and payment details never go into the cache."
- "There's no human approval step, so the synthesiser is where conflicts get settled."
