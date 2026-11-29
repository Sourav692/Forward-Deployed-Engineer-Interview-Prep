# Self-Adapting Agent — Case Brief (Interview Format)

> **The case in one line:** an operations agent that learns new tasks on its own, without ever quietly getting worse or granting itself more reach.

## 30-Second Cheat Sheet

- **The product:** an internal **operations agent** handling requests like "restart service X" and "roll back flag Y".
- **The pressure:** teams ship new systems, so **new request types appear every week**.
- **The ask:** adapt to new tasks **on its own**, without a person retraining it.
- **The hidden constraint:** every self-change is a **regression nobody reviewed**. It must never quietly get worse, and never grant itself more **permission, budget or irreversible reach**.
- **The core idea:** adapt in the **cheapest, most reversible place first**, and send every self-change through the **same gate as a human change**.
- **The shape:** **five rungs** (context, memory, procedure, prompt optimisation, weights), **two loops** (runtime and learning) and **one evaluation gate**.
- **The human boundary:** people approve irreversible actions, permission or budget changes, and re-promotion of a demoted skill.

---

## 1. An operations agent that meets new work every week

### The scenario

- An internal operations agent handles requests such as **"restart service X"** and **"roll back flag Y"**.
- Teams keep shipping new systems, so **new request types appear every week**.
- The ask: an agent that **adapts to those new tasks on its own**, without a person retraining it.

### The hard constraint the ask hides

- **Every change the agent makes to itself is a regression nobody reviewed.**
- The agent needs freedom to change its behaviour.
- Yet it must **never quietly get worse**.
- And it must **never grant itself more permission, budget or irreversible reach**.
- A design that only says "the agent learns from experience" hasn't addressed that constraint yet.

### The terms that carry the whole case

| Term | Meaning |
|---|---|
| **Skill** | A named, parameterised sequence of tool calls, such as `safe_restart(service_name)`, with a precondition, a postcondition and a measured success rate |
| **Rung** | One place where learning can live, from the context of a single request up to the model's weights |
| **Evaluation gate** | The single checkpoint every learned change must pass before it touches live traffic |
| **Shadow testing** | Runs a candidate beside live behaviour on real requests without letting it act |
| **Stratum** | One slice of the evaluation set; here, one task type |
| **LLM** | Large language model: the model that plans and writes the agent's actions |

### The core idea in one sentence

> **Adapt in the cheapest, most reversible place first, and send every self-change through the same gate as a human change.**

**The source figure as a flow (one request and what is learned from it):**

- **New request → known type?**
  - **Yes** → run with current skills.
  - **No** → run in a **tighter fallback mode**.
- **Outcomes and lessons → evaluation gate →**
  - **Pass** → promoted to **memory**, a **skill** or a **prompt**.
  - **Fail** → **discarded**, or the live artefact is **demoted**.

### The design in brief

- **Five rungs of adaptation:** context, memory, procedure, prompt optimisation and weights.
  - Each rung is **about ten times costlier** and harder to undo than the one before.
  - We work **from the cheap end**.
- **Two loops, one gate:**
  - A **runtime loop** serves requests.
  - A **learning loop** proposes changes.
  - They meet at **one evaluation gate**.
- **Every learned change passes a gate before it can affect a run.**
  - A fact learned during a run passes the **four-check memory write policy** before it is stored, and stays **versioned and revertible**.
  - Skills, prompt changes, weight updates and memory candidates mined offline pass the **same evaluation gate a human pull request would**.

---

## 2. Follow one new task through the agent

**The request (the source's running example):** "Restart Orion payment service." The agent has never seen it.

1. **Route.** The capability router finds **no confident match** among the live skills.
2. **Fallback.** The request runs in a **fallback mode with tighter limits**.
   - Reads are allowed freely.
   - Risky writes need a **person's approval**.
3. **Explore.** The agent reads documentation, inspects the service and learns that **Orion must be drained before restart**.
4. **Act.** It drains, restarts, checks health and restores traffic.
5. **External verdict.** External monitoring reports **success**.
6. **Trace.** The run is stored as a trace.
7. **Memory.** "Orion restart requires drain" passes the **memory write policy** and becomes a stored fact.
8. **Skill candidate.** After **repeated successes**, the learning loop proposes a `safe_orion_restart(service)` skill.
9. **Gate.** That skill reaches live traffic only after **held-out evaluation, shadow testing and promotion**.
10. **Demotion.** It is **demoted automatically** if a later Orion API change makes it fail.

- The walkthrough's step 15 walks every step of this trace.

### The human boundary is fixed throughout

- People approve:
  - **Irreversible actions.**
  - **Any change to permissions or budgets.**
  - **Re-promotion of a demoted skill.**
- The agent may learn **how** to do a task, but it **never decides that it is allowed to do more**.

---

## 3. What you need to design

### The task

Design an agentic AI system that can **autonomously adapt to new tasks**. Explain:

1. What **"adapt"** means.
2. How the system **notices a new task**.
3. **Where learning is stored.**
4. How learned behaviour is **evaluated, promoted and removed**.
5. What the agent may **never change about itself**.
6. Then **defend the design against a cost pivot**.

### Who it's for

- An **advanced** case for engineers preparing for **Forward Deployed, solutions or applied-AI** engineering interviews.
- Especially an **agent design round** that asks how a system learns or improves over time.

### What it assumes you know

- LLM agents, tool calling and agent memory.
- Offline evaluation, shadow testing and release gates.

### By the end you should be able to

- Explain the design **end to end**, starting from **the five rungs and the one gate**.
- Answer follow-ups on:
  - Novelty detection
  - The memory write policy
  - Skill promotion and demotion
  - Prompt optimisation
  - When to fine-tune
  - Limits on the agent's autonomy
  - The cost pivot

### Where the source material comes from (caveats)

- **No worked answer exists for this prompt.** It comes from a problem decomposition question bank.
- **The spine** comes from the learning chapter of a book on agentic system design: its **four learning surfaces**, **skill promotion gate** and **data flywheel** answer most of the prompt.
- **The memory write policy** comes from the book's memory chapter.
- **The release gate** comes from its validation chapter.
- **Every number marked as an assumption is a whiteboard illustration, not a sourced figure.**

### How to use the sections

- Read the **walkthrough** first.
- Practise rebuilding the answer from memory with the Practice section, in the full casebook.
- Rehearse the **60-minute plan** aloud with a timer (Practice section of the full casebook).
- Come back to the level calibration (full casebook) and the **Quick review** the night before an interview.

---

## Quick Recall: Lines to Say in the Interview

- "Every change the agent makes to itself is a regression nobody reviewed."
- "Adapt in the cheapest, most reversible place first."
- "Every self-change goes through the same gate as a human change."
- "Five rungs, two loops, one gate."
- "Each rung is about ten times costlier and harder to undo than the one before."
- "Unknown tasks run in a fallback mode with tighter limits: reads free, risky writes approved."
- "The agent may learn how to do a task, but it never decides it is allowed to do more."
