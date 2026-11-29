# Deep Research Agent — Case Brief (Interview Format)

> **The case in one line:** a read-only research assistant that cites every claim, shows its gaps and keeps each user's documents private.

## 30-Second Cheat Sheet

- **The product:** a user asks a question; the assistant searches the **public web** and the **user's own documents**, then returns a short brief with **every claim cited**.
- **The scale:** about **100,000 daily users**, **40,000 research runs a day**.
- **Hard part 1, honesty under failure:** a failed search must look **incomplete**, never confidently fake.
- **Hard part 2, privacy:** private documents never leak through the **web side** or the **rendered answer**.
- **The shape:** a **bounded, read-only multi-agent workflow**.
- **The targets:** p95 **under 90 s**, first signal **under 3 s**, **3 to 12** steps a run, **$0.20** a run.
- **The dangerous constraint:** a failed or thin branch produces a **visible gap**, and private documents stay **isolated** from the web branch.

---

## 1. What This Research Agent Does

### The product

- A consumer product wants a research assistant.
- A user types a question.
- The assistant searches **the public web** and **the user's own documents**.
- It returns a **short brief** in which **every factual claim carries a citation**.
- **Assumed scale:** about **100,000 daily users** and **40,000 research runs a day**.

### The two hard parts

1. **Honesty under failure.**
   - A source can time out.
   - A search can come back empty.
   - The evidence can simply be thin.
   - The brief must **say so**: a failed search has to look **incomplete, never confidently fake**.
2. **Privacy.**
   - The user's private documents must never leak through the **web-search side** of the system.
   - Or through the **rendered answer**.

### The terms that carry the whole case

| Term | Meaning |
|---|---|
| **Agent** | An LLM (large language model) that can call tools in a loop |
| **Sub-agent** | A narrower agent a parent hands one task to, with its own context window and tools |
| **Run** | One question answered end to end |
| **Evidence ledger** | The run's list of typed findings, each with its source. The final answer may cite these and **nothing else**. |
| **Gap** | A named part of the question the run couldn't cover |

### The design in one line

- **Bounded, read-only multi-agent workflow.**
  - **Bounded:** hard caps on **hops** (one delegation from the supervisor to a worker and back), **elapsed time** and **spend**.
  - **Read-only:** it can't send email, buy anything or change any system.

**plan the research → search web and docs apart → append to the evidence ledger → enough coverage?**
- **No** → back to planning (capped by hops, spend and a no-progress check).
- **Yes** → a cited answer with its gaps shown.

- **Every run** plans, searches in isolation, then **either cites the evidence or shows the hole**, and stops within its caps.
- **The loop back isn't free:** later sections cap it.

---

## 2. Follow One Question Through a Run

**The question:** "Who is Acme's CEO, with sources?"

1. **Entry.**
   - The user authenticates.
   - The run's **budget** and the user's **rate limit** are fixed **before any model call**.
   - A first progress signal reaches the screen **within seconds**.
2. **Plan.** A planner model splits the work:
   - **Public web:** news pages, Acme's own site, Wikipedia.
   - **Private:** the user's Drive, where a board memo might name the CEO.
3. **Search apart.**
   - **Web sub-agents** search public pages and **never inherit the user's Drive token**.
   - A separate **document sub-agent** searches only what this user may read.
4. **Typed results.**
   - Suppose the Wikipedia fetch **times out**.
   - It's recorded as **"couldn't check"**, never as **"not found"**. The two mean different things to the reader.
5. **Ledger.** Each branch returns **typed findings** with a URL or document ID and the supporting passage, appended to the user's evidence ledger.
6. **Coverage.** A grader asks whether the ledger covers the question. **Thin and budget remains** → one more hop.
7. **Write and check.**
   - A **synthesiser** writes only from the ledger; every fact needs a citation.
   - A **verifier** checks each claim against its cited passage.
   - A **sanitizer** strips images, bad links and raw HTML before the answer renders.
8. **Answer.**
   - The user sees "Acme's CEO is Jane Doe [two citations]".
   - Plus a note that **Wikipedia couldn't be checked**. The gap stays visible.

- **Nothing in that trace touches an external action.** The research slice ends at a cited brief.

---

## 3. What You Need to Design

### The task in one sentence

Build a **read-only research agent** over the public web and a user's private documents.

| Constraint | Target |
|---|---|
| Daily users | ~**100,000** |
| Research runs | **40,000** a day |
| p95 latency | **Under 90 s** |
| First signal | **Under 3 s** |
| Steps per run | **3 to 12** |
| Claims | **Cited** |
| Cost ceiling | **$0.20** a run |
| Failed branch | An answer **marked incomplete**, never fabricated certainty |

> **p95** = 95% of runs finish faster than that figure.

### The dangerous constraint

- A failed or thin branch must produce a **visible gap**.
- Private documents must stay **isolated from the web branch**.

### By the end you should be able to

- Explain the system **end to end at interview depth**, starting from that constraint.
- Answer follow-ups on:
  - Agent state and reducers
  - Permission isolation
  - Termination caps
  - Latency and cost budgets
  - Evaluation and rollout

### Who it's for

- Engineers preparing for **forward-deployed, solutions or applied-AI** interviews.
- Especially a round asking for a **multi-agent research system**, or an **agent over untrusted web content**.

### What it assumes you know

- LLM agents and tool calling
- Retrieval with citations
- **Prompt injection** from untrusted content: instructions hidden in a page or document the model reads

### The three source designs (all kept)

| Design | What it supplies |
|---|---|
| **Consumer-scale Deep Research Agent** | The anchor |
| **Deployed multi-agent research platform on AWS** | The same product as **nine** running layers |
| **Mock interview: "a research system with a supervisor and workers"** | The state reducer, the termination defences and the supervisor-and-workers build |

### How the sections divide the work

- **Design walkthrough:** the interview answer, in order.
- **Technical deep dives:** the mechanisms behind follow-up questions.
- **Practice** (full casebook): self-checks, follow-up bank, cost pivot and timing plan.
- **Quick review:** the card for the night before.

---

## Quick Recall: Lines to Say in the Interview

- "Every claim is cited, and a failed search looks incomplete, never confidently fake."
- "Web agents never inherit the user's Drive token."
- "A timeout is 'couldn't check', not 'not found'."
- "The final answer may cite the ledger and nothing else."
- "Bounded by hops, time and spend; read-only, so no external actions."
- "Under 90 seconds at p95, a first signal under 3 seconds, 20 cents a run."
