# Personal Assistant With Memory — Case Brief (Interview Format)

> **The case in one line:** a daily assistant that remembers each user across weeks, keeps every user's memories apart and adds at most 300 ms at p95 to a turn.

## 30-Second Cheat Sheet

- **The product:** an assistant used **daily by the same people for months** that remembers their name, time zone, last week's asks and the trip they're planning.
- **The honesty rule:** asked about "the flight you booked last Tuesday", it finds **that user's booking**, never a plausible invented one.
- **The privacy rule:** it must **never show one person's memories to another**.
- **The speed rule:** memory adds **at most 300 ms at p95** to each turn.
- **A bigger context window doesn't solve it:** the window is rebuilt every turn, starts empty in a new conversation and gets slower and dearer as you stuff it.
- **The design:** **four scopes** (thread, session, semantic, episodic), each with its own key, write rule, lifetime and way of going wrong.
- **The turn rule:** resolve the user from auth → read memory **in parallel** → assemble a **bounded** prompt → reply → **write after the reply** from a queue.
- **The tension (source's words):** remember enough to feel personal, forget enough to stay fast, correct and private.

---

## 1. What the Assistant Has to Remember

### What it must do

- Remember each user **across weeks**:
  - The **name they prefer**.
  - Their **time zone**.
  - **What they asked last week.**
  - **The trip they're planning.**
- Asked about "the flight you booked last Tuesday", find **that user's booking** rather than invent one.
- **Never show one person's memories to another.**

### It also has to stay fast

- Memory may add **at most 300 ms at p95** to each turn.
- Occasional slow store reads **count against** that limit.

> **p95** = the 95th percentile: 95 of every 100 measured turns must meet the limit.

### Why a bigger context window doesn't solve it

> **Context window** = the text a large language model (LLM) reads on one call.

- It's **rebuilt every turn** and **starts empty** in a new conversation, so it remembers nobody on its own.
- Stuffing more history into it makes **every turn slower and dearer**.

### What the design has to do

- Keep the **prompt flat** as history grows.
- Keep **users apart**.
- Make **deleting a fact remove it everywhere**.

> **Soundbite (source's tension):** "Remember enough to feel personal, and forget enough to stay fast, correct and private."

---

## 2. Four Scopes, One Turn

> **Scope** = one kind of memory with its own key, write rule, lifetime and way of going wrong.

| Scope | Holds | Key | How it's kept |
|---|---|---|---|
| **Thread memory** | One live conversation | `thread_id` | A **checkpointer** persists it so a restart can resume |
| **Session memory** | Short-lived login context, such as "planning the Lisbon trip" | `session_id` | Expires after a **TTL** |
| **Semantic memory** | Stable facts: time zone, preferred name | `(semantic, user_id)` | **One stable key per fact** |
| **Episodic memory** | Completed tasks, such as "booked flight to Lisbon" | `(episodic, user_id)` | **One new record per task** |

| Term | Meaning |
|---|---|
| **Checkpointer** | The component that saves conversation state after each step |
| **TTL** | Time to live: the period an entry stays valid |
| **Namespace** | The key prefix that scopes a set of records to one owner |

### The core idea as one turn (source figure, as a flow)

**user turn → resolve the user from auth → read four memory scopes in parallel → assemble a bounded prompt → reply → write memory from a queue**

- **Read it as a rule:**
  - Read memory **in parallel, inside the budget**.
  - Keep the prompt **bounded**.
  - **Write after the reply.**
- The `user_id` that selects every long-term namespace **always comes from the authenticated session, never from the model**.

---

## 3. Follow One Request Through Memory

> **Caveat:** this trace is **illustrative**. The source doesn't narrate one.

**The setup:**

- **Three weeks ago** the user told the web app "call me Sam."
- **Two days ago** the assistant booked them a flight to Lisbon.
- **Today** they open the chat app and ask: "Can you move the flight you booked to Friday?"

**The trace:**

1. **Identity.**
   - The gateway authenticates the chat account.
   - The identity service resolves it to the **same `user_id` as the web account**, so both channels share one memory.
2. **Five reads fan out in parallel.**
   - **Thread checkpoint:** empty, because this is a new conversation.
   - **Session state.**
   - **Every semantic fact** for the user, including `preferred_name = Sam`.
   - **The episode digest.**
   - **A vector search over that user's episodes.** It embeds the question and returns "booked flight to Lisbon."
3. **Assemble and answer.**
   - The context builder puts those pieces into a **fixed-order prompt**.
   - The model replies to Sam about the Lisbon flight and calls the **booking tool**.
4. **Write after the reply.**
   - After the reply streams, the turn is **checkpointed by `thread_id`**.
   - The queue receives the writes: **a new episode** for the changed booking.
   - "Move it to Friday" is a **one-off task detail**, so **no new semantic fact** is stored.

### Two failure paths

- **Episode search misses its timeout** → the assistant answers without it and **says it couldn't find the booking** instead of guessing.
- **The identity service can't resolve a user** → **no memory is read at all**.

### Separately

- The user can open a **settings page** that lists the stored rows and **erase any of them**.

---

## 4. What You Need to Design

### The prompt (verbatim from the source)

> "Design the memory layer for a personal assistant used daily by the same users over months. It needs to hold a live conversation, recall stable preferences from weeks ago, remember what tasks it did recently, and never mix up two users' data. Keep p95 added latency from memory under 300ms."

### Your job

- Choose the **scopes and their keys**.
- **Bound** both what the model sees and what the stores keep.
- Find the **right memory inside the budget**.
- Make **isolation and deletion** hold.
- Show how you'd **prove recall**.
- Then defend the design against **follow-ups** and a **cost pivot**.

### The four source cases

| Source case | What it contributes here |
|---|---|
| **Mock design: "Real-time personal assistant that remembers you across weeks"** | The prompt, the **8-point** scoring rubric and the **7-point** strong answer (walkthrough steps 5 to 7; deep dives on search, latency and isolation; the rubric in the full casebook's Practice) |
| **Memory and state interview tutorial, sections 1 to 5** | Scopes, the memory taxonomy, gotchas and trade-offs (steps 5 to 8 and the deep dives) |
| **Notes on agent state and memory, and a supervisor-to-deep-agent case study** | Three scopes of state, per-user isolation and a real **30-day** thread-retention decision (steps 2 and 5, isolation deep dive) |
| **Cost and latency notes** | The cost pivot (cost deep dive and its drill in the full casebook) |

### Caveat on the numbers

- **The underlying source is short.** Section **6** of the memory tutorial gives a prompt, a rubric and **seven bullets**, about **25 lines** in all.
  - No diagram, no sizing and no cost.
- **Everything else, including every sizing and latency figure, is a worked assumption for the whiteboard, not a measurement.**

### Who it's for

- Engineers preparing for **Forward Deployed, solutions or applied-AI** engineering interviews.
- Especially a round on **assistants, copilots or agents that must remember users over time**.

### What it assumes you know

- LLM **context windows**
- **Key-value stores**
- **Vector search**
- Basic **latency budgeting**

### By the end you should be able to

- Explain the design **end to end**, starting from the **four scopes and their keys**.
- Answer follow-ups on:
  - The read budget
  - Write rules
  - Pruning
  - Index search
  - Isolation
  - Measuring recall
  - Cost

### How to use it

1. Work through the **walkthrough** in order.
2. Score your own answer against the **rubric in the full casebook** (Practice).
3. Rehearse the **45-minute plan** aloud with a timer (full casebook).
4. Reread **Quick review** and the level calibration (full casebook) the night before.

---

## Quick Recall: Lines to Say in the Interview

- "Memory adds at most 300 milliseconds at p95, and slow store reads count against it."
- "A bigger context window remembers nobody: it starts empty every conversation."
- "Four scopes, four keys: thread_id, session_id, and two user_id namespaces."
- "Facts get one stable key; tasks get one new record each."
- "Resolve, read in parallel, assemble, reply, then write from a queue."
- "user_id comes from the authenticated session, never from the model."
- "If episode search times out, I say I couldn't find it rather than guess."
- "No identity, no memory read."
