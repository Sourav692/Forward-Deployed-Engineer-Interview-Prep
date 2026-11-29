# Personal Assistant With Memory — Design Walkthrough (Interview Format)

> **The goal:** a memory layer with four scoped stores, parallel reads inside 300 ms at p95, writes after the reply, `user_id` from auth and a harness that proves recall.

## 30-Second Cheat Sheet

- **Clarify first:** "remembers you" hides **four promises**. Settle that the **300 ms** budget covers **reads**, and writes run after the reply.
- **Testable requirements:** recall a fact **20 turns later** and across conversations, **zero cross-user reads**, flat prompt tokens, deletion everywhere.
- **Size it aloud:** 1M users × 30 turns → ≈ **1,050 turns/s** at peak, ≈ **2,100** long-term reads/s, **≤ 100M** episodes, ≈ **400 GB** of vectors.
- **Architecture:** resolve → read → assemble → reply → write. Three boundaries: **identity service**, **parallel fan-out**, **queue**.
- **Four scopes, four keys:** `thread_id`, `session_id`, `(semantic, user_id)`, `(episodic, user_id)`.
- **Bound the prompt:** summarise past **~15 turns** plus recent raw turns, in a **fixed order**, stable prefix first so it caches.
- **Write rule pair:** a fact that can change gets a **stable key**; a fresh event gets a **fresh key**. Keep **one prior version**.
- **Measure recall, not fluency:** planted-fact recall, **false-memory rate**, rows per key = **1**, Recall@k, cross-user tests at **zero**.

---

## 1. Clarify What "Remembers You" Means

- Ask what the user expects remembered **before drawing a box**.
- **"Remembers you" hides four promises:**
  1. **Hold the conversation.**
  2. **Keep preferences for good.**
  3. **Recall what it did last week.**
  4. **Keep one user's life out of another's view.**
- Each promise needs a **different store with a different lifetime**, so each clarifying question settles a design decision.

| Question | Why it changes the design |
|---|---|
| What must it recall weeks later: preferences, past tasks, or both? | Decides whether **episodic memory** exists at all |
| Which channels does one user reach it through? | Web, phone and chat must resolve to **one `user_id`** before memory can be shared |
| Can the user see, correct and erase what it remembers? | Decides whether memory is a **user-facing product surface** or a hidden cache |
| What must never be stored? | **Health, payment or third-party data** may be barred from long-term memory |
| Where must the data live? | **Residency rules** decide where each store physically runs |
| Is "300ms" added latency on read, write, or both? | Decides **which work may run after the reply** |

### The last question decides the architecture's shape

- If the interviewer won't answer it, **answer it yourself**:
  - The **300 ms** budget covers **reads on the critical path**.
  - **Writes run after the reply** is sent.
- That assumption lets **fact extraction, embedding, summarising and pruning** leave the reply path (step 4).
- **Saving the turn to the thread checkpoint is a separate, durable step.** Only the **promotion** of that turn into long-term memory is deferred.

> **Soundbite:** "I'll take the 300 ms as read latency on the critical path; writes run after the reply."

---

## 2. State Requirements as Testable Constraints

- **A requirement that can't fail a test is a preference.**
  - "Remembers preferences" is a **preference**.
  - "Recalls a preference stated **30 days** ago in a new conversation" is a **constraint**: a test can plant it, open a new conversation later and check the answer.

### Functional requirements (the four promises, plus correction and restart)

| # | Requirement |
|---|---|
| **F1** | Hold a live multi-turn conversation, resolving "it" and "that one" to earlier turns |
| **F2** | Recall stable preferences (time zone, preferred name, dietary rule) in any new conversation |
| **F3** | Recall recently completed tasks ("the flight I booked last Tuesday") |
| **F4** | Update a preference when the user restates it, **without duplicating it** |
| **F5** | Show the user what is remembered, and **forget on request** |
| **F6** | **Survive a server restart** mid-conversation |

### Non-functional constraints

- **Four** come from the source prompt or its take-home (marked *source*).
- **Durability, freshness and deletion** are added by this case so each promise has a test.

| Constraint | Stated so it can be tested |
|---|---|
| **Latency** | Memory adds **under 300ms at p95** to each turn (*source*) |
| **Isolation** | **Zero cross-user reads**; `user_id` comes from auth, never from the model (*source*) |
| **Recall** | A fact planted early is recalled **20 turns later**, measured on an eval set (*source take-home*) |
| **Bounded growth** | Prompt tokens per turn **flat after the summary threshold**; episodes capped per user (*source*) |
| **Durability** | A completed turn and a saved fact **survive a process restart** |
| **Freshness** | A fact written in one conversation is readable from a new conversation **within seconds** |
| **Deletion** | "Forget X" and account deletion propagate to **every store, index and cache** |

### Every requirement gets an owner

- So a failed test **points at a component**.

| Requirement | Primary component(s) |
|---|---|
| **F1, F6** | Thread checkpointer, context builder |
| **F2, F4** | Semantic store with stable keys, memory writer |
| **F3** | Episodic store, vector index, episode digest |
| **F5** | Memory API behind the user's settings page, deletion job |
| **Latency** | Parallel read fan-out, vector index, async write queue |
| **Isolation** | Identity service, namespaces keyed by `user_id` |

### Two rows shape later decisions

- **F5** makes memory a **user-facing product surface** with its own API and settings page, not a hidden cache.
  - That's why the **deletion job** in step 4 has to reach **every store**.
- **Freshness** only promises **"within seconds"** across conversations.
  - That's what allows **long-term writes to queue**.

---

## 3. Size the Memory Before the Model

- **Say the arithmetic aloud:** it shows why the design needs an **index** and a **pruning policy**.
- **Every number is an assumption for the whiteboard.** The **method** is what gets scored.

| Step | Assumption | Result |
|---|---|---|
| Daily active users | **1M** | Starting assumption |
| Turns per user per day | **30** | **30M** turns a day |
| Average turn rate | 30M ÷ **86,400** s | ≈ **350** turns/s |
| Peak | **3×** average | ≈ **1,050** turns/s |
| Memory reads per turn | 1 semantic fetch + 1 episodic search | ≈ **2,100** long-term reads/s at peak |
| Completed tasks per user per day | **5** | **5M** episode writes a day |
| Episodes kept per user | **100** (source cap) | **≤ 100M** live episodes |
| Stable facts per user | **50** | ≈ **50M** semantic rows |
| Vector size | **1,024** dims × **4** bytes | ≈ **4 KB** per episode vector, ≈ **400 GB** at the cap |
| Summary calls | One per **~15** turns (source threshold) | **2** per user a day, ≈ **2M** extra model calls, about **7%** on top of 30M |

### Follow the chain

1. **1M users × 30 turns** = 30M turns a day.
2. **÷ 86,400 s** ≈ 350 turns/s; a **3× peak** ≈ 1,050.
3. **One semantic fetch + one episodic search** per turn → peak long-term reads ≈ **2,100/s**.
4. **The full fan-out is five store reads a turn** (adds thread checkpoint, session state and digest) → about **5,250/s** at peak (**1,050 × 5**). Still modest throughput.
5. **5 tasks/user/day** = 5M episode writes a day.
6. **Cap of 100 episodes/user** → at most **100M** live.
   - At five tasks a day, a user hits the cap in about **20 days** (**100 ÷ 5**).
   - So anything older than about **three weeks** is recalled **only through the digest**.
7. **1,024 dims × 4 bytes** ≈ 4 KB a vector → about **400 GB** for the capped vectors.
   - **Raw vectors only:** index structures, metadata and replicas add to it.
8. **Summarising every ~15 turns** at 30 turns/day = **two folds per user per day** → 2M extra model calls, about **7%** on top of the 30M turns.

### Three conclusions

- **The episode cap bounds the index.** Without it, 5M writes a day grow without limit, and each user's search runs over an ever-larger set.
- **The read rate is modest.** About 2,100 reads a second is easy throughput, so **latency depends on the index, not on raw capacity**.
- **The summary calls are a real line on the bill.** The **~15-turn** threshold is a **cost lever** as well as a quality setting.

---

## 4. Draw the Architecture End to End

- **Organising rule:** **resolve → read → assemble → reply → write.**
  - **Identity first**, because every key depends on it.
  - **Reads fan out in parallel** inside the budget.
  - **Writes happen after the reply**, off the critical path.
- The source draws the system as **two diagrams**: a request path and an async write path.

### Request path (source figure, as a flow)

**web / phone / chat client → gateway → identity service derives `user_id` from the auth session → five parallel reads (thread checkpoint, session state, semantic facts, episode search, episode digest) → context builder → assistant with calendar, mail and booking tools → stream reply → checkpoint turn by `thread_id` → enqueue async writes**

1. A client reaches the **gateway**.
2. The **identity service** derives `user_id` from the auth session. **Nothing below it can choose a different user.**
3. **Five reads run at once**, each keyed by its own namespace:
   - Thread checkpoint by `thread_id`.
   - Session state by `session_id`.
   - Semantic facts and the episode digest by `user_id`.
   - An episode search **filtered to that user**.
4. The **context builder** places them in a **fixed order** with the new message: system prompt, facts, digest, top-k episodes, summary, recent turns, the message.
5. The assistant answers and may call **calendar, mail or booking** tools; the reply streams.
6. **Only then** is the turn checkpointed and the long-term writes enqueued.

### Async write path (source figure, as a flow)

**queue → memory writer (extract → policy filter → upsert by stable key, one prior version kept) | episode writer (append once per task → embed → index) | summariser (after ~15 turns → running summary) | pruner (newest 100 per user, older → rolling digest) | forget / account delete → deletion job across every store and index**

- **Memory writer:** candidate facts → policy filter → **stable-key upserts**, previous value kept **one version back**.
- **Episode writer:** appends **one record per completed task**, then embeds and indexes it.
- **Summariser:** folds older turns into the running summary after about **15 turns**.
- **Pruner:** enforces the **100-episode cap** and feeds the digest.
- **Deletion job:** a forget or account-delete request removes data from **every store and index**.

<!-- DIAGRAM:walkthrough START -->
```mermaid
flowchart LR
  C[Client: web, phone, chat] --> G[Gateway: auth, rate limit]
  G --> I{Identity service: user_id from auth}
  I -- no identity --> X[No memory read]
  I --> R[Parallel reads: checkpoint, session, facts, digest, episode search]
  R -- search timeout --> B[Context builder: fixed order, token budget]
  R --> B
  B --> M[Assistant model + tools]
  M --> S[Stream reply]
  S --> K[Checkpoint turn by thread_id]
  K --> Q[Write queue]
  Q --> W[Memory writer: policy filter, upsert by key]
  Q --> E[Episode writer: append, embed, index]
  Q --> P[Summariser and pruner]
```
<!-- DIAGRAM:walkthrough END -->

### The control plane around both paths

- The source asks you to **version**:
  - The category-specific **memory policy**.
  - **Retention and caps** per scope.
  - The **~15-turn** summary threshold.
  - The **100-per-user** episode cap.
  - The **session TTL**.
  - The **extraction prompts**.
  - **Residency.**
  - The **evaluation gates**.
- Each of those **changes what the assistant remembers**, so each is versioned and **gated by the evaluation suite** in step 8.
- **Monitor** read latency, hits and writes by category **without logging memory text**: the text is the private data the design protects.

### The same flow in three lanes (source's second drawing)

| Lane | What's in it | Budget |
|---|---|---|
| **Control plane** | Memory policy (allowed categories), retention and caps (15-turn summary, 100 episodes, session TTL), versioned extraction prompt | Changes only by release |
| **Request path** | Client → gateway → identity service → parallel read of five stores → context builder → assistant model with tools | **The only lane inside the 300 ms** added |
| **Async write path** | Write queue → memory writer, episode writer, summariser, pruner, deletion job | **After the reply** |

### The fourteen components, in request order

| # | Component | Responsibility | Fails how |
|---|---|---|---|
| 01 | **Gateway** | Auth, rate limit, streams the reply | **Closed** on auth failure |
| 02 | **Identity service** | Resolves one `user_id` across every channel | **Closed:** no identity, no memory read |
| 03 | **Thread checkpoint** | Conversation state per `thread_id`, saved after each step | Replicated; a restart resumes from the last step |
| 04 | **Session state** | Short-lived context per login session, with a TTL | **Degrades:** session context lost, conversation continues |
| 05 | **Semantic store** | Stable facts under stable keys, one prior version kept | **Degrades:** answer without preferences, never invent one |
| 06 | **Episodic store + index** | One record per completed task, vector-searchable, filtered by user | **Degrades:** skip recall past a timeout, say so if asked |
| 07 | **Episode digest** | Rolling summary of episodes older than the newest 100 | **Degrades:** answer from recent episodes only |
| 08 | **Context builder** | Assembles the prompt in a fixed order within a token budget | **Degrades:** fewer episodes, same order |
| 09 | **Assistant model + tools** | Answers and acts | **Fails over** to a fallback model |
| 10 | **Memory writer** | Extracts candidate facts, applies policy, upserts by key | **Retries** from the queue; a lost write is re-extracted next turn |
| 11 | **Episode writer** | Appends, embeds and indexes a finished task | **Retries** from the queue |
| 12 | **Summariser** | Folds old turns into the running summary | **Degrades:** window trimming until it recovers |
| 13 | **Pruner** | Enforces the 100-episode cap, feeds the digest | **Degrades:** index grows for a while, alert fires |
| 14 | **Deletion job** | Propagates "forget" and account deletion everywhere | **Closed:** retried until every store confirms |

### Three patterns in the "fails how" column

- **Fail closed:** gateway, identity service, deletion job.
  - Without a trusted `user_id`, **no namespace is safe to read**.
  - A deletion that stops early **leaves data the user asked to remove**.
- **Degrade:** most read-side components. The assistant answers with **less memory but never invents** what it couldn't read.
- **Retry from the queue:** the writers.
  - The source adds that a lost fact write is **re-extracted on the next turn**.
  - That recovery **depends on the user speaking again**, so **keep the source turn on the queue** as well, so a retry doesn't need a new turn.

### Point at three boundaries while the diagram is up

- **The isolation boundary is the identity service.** Every namespace below it carries a `user_id` it supplied.
- **The latency boundary is the parallel fan-out.** The **slowest store** sets the turn's added latency.
- **The write boundary is the queue.** Nothing after it can slow a reply.

---

## 5. Separate Four Scopes and Give Each Its Own Key

- Each kind of memory answers a **different question**:
  - A `thread_id` answers **"which conversation."**
  - A `user_id` namespace answers **"which person."**
- **Only the first** → it forgets everyone between conversations.
- **Confuse them** → it leaks memory across users.

| Scope | Holds | Key | Write rule | Read rule | Lifetime |
|---|---|---|---|---|---|
| **Thread** (short-term) | The live conversation | `thread_id` | Checkpoint after each step | Summary plus recent turns | Retention policy, for example **30 days** |
| **Session** | Login-session context, such as "planning the Lisbon trip" | `session_id` | Overwrite | Get by key | TTL, sliding or fixed |
| **Semantic** (long-term) | Stable facts: time zone, preferred name | `(semantic, user_id)` + stable key | Overwrite in place | Get all keys for the user | Until changed or erased |
| **Episodic** (long-term) | Completed tasks: "booked flight to Lisbon" | `(episodic, user_id)` + fresh key | Append one per task | Vector search, top-k | Newest **100**, older folded into a digest |

### Read the write and read rules as pairs

- **Thread:** checkpoints every step, but sends the model **only a summary and the recent turns**.
- **Session:** overwritten and **read by key**.
- **Semantic:** overwritten in place and **read all at once**, because there are only about **50** per user.
- **Episodic:** appended and **searched**, because there can be up to **100** and only a few matter for any question.

### "Short-term" describes scope, not lifetime

- A **durable checkpointer** keeps thread history on disk across restarts. That's the point: **F6** requires surviving a restart mid-conversation.
- One source case study records a **real deployment** that stored thread checkpoints in a table with **30-day retention**.
  - Chosen so conversations **survived an endpoint restart** and **stayed auditable**.
  - **Thirty days is that deployment's decision, not a default for every customer.**

### Procedural memory: the fifth kind

> **Procedural memory** = instructions that change the assistant's own behaviour.

- **Keep it out of scope** for a personal assistant unless asked.
- If it appears, **gate every change behind human approval**.
- Keep that approval **outside the model's reach**: an approval passed as a tool argument **lets the model approve itself**.

### Keep enterprise knowledge out of memory entirely

- A **stale preference** fails as mildly wrong personalisation.
- An **outdated policy** fails as a **wrong answer**.
- They refresh on **different cadences**, so they live in **different stores**.
- Company documents belong in a **retrieval system with its own governance**.

> **Soundbite:** "thread_id answers which conversation; user_id answers which person. Confuse them and you leak."

---

## 6. Bound What the Model Sees on Every Turn

- **Store every turn; send the model only what this turn needs.**
- Full replay makes tokens and latency **grow linearly** with turns.
- The source answer **summarises once the buffer crosses about 15 turns**, so cost stays flat on long chats.

| Option | Costs | Buys | Choose when |
|---|---|---|---|
| **Full history replay** | Tokens and latency grow with every turn | No information loss | Short conversations only |
| **Sliding window** | Anything outside the window is gone | Flat, bounded cost | Only the last few turns matter |
| **Summarisation** | One extra model call per fold, and it's **lossy** | Bounded cost and a record of older turns | Long conversations where old facts still matter |

### Pick summarisation with a window of raw recent turns

- **Illustration (source's):** at turn **40** of a long chat, the model sees the running summary of older turns plus the latest few raw turns.
  - The prompt is roughly the size it was at turn **16**, not two and a half times larger.

### Volunteer the failure mode

- The summariser can **drop something it judged unimportant** that matters later.
- **The semantic store is the safety net:** a preference already extracted into a stable key, such as `preferred_name`, **no longer depends on the summary** keeping it.

### Two gotchas that separate a practitioner from a reader

1. **Trimming the prompt doesn't trim the stored checkpoint.** Only an explicit removal or a **retention policy** shrinks storage.
2. **A running-summary field with no merge rule can be reset** by a stray input on the next call, so the summary appears never to accumulate.
   - Pass **only the fields meant to overwrite**, and give the summary an **explicit merge**.

### Fixed assembly order

**system prompt → semantic facts → episode digest → top-k episodes → running summary → recent turns → new message**

- **Stable parts go first**, so a provider's **prefix cache** can reuse them across turns.

> **Prefix cache** = the provider's reuse of an identical prompt opening, which cuts input cost and time to first token. Reuse **stops at the first token that differs**.

- **What caches:** the system prompt, the user's facts and the digest, while the same user keeps talking inside the cache lifetime.
  - **Five minutes by default** on Anthropic's API, **refreshed on each hit**.
- **What doesn't:** everything from the **top-k episodes onward** changes with the question and is billed at **full input price every turn**.
- **Minimum prefix length:** providers skip caching below it.
  - **1,024 tokens** on Claude Sonnet 5, **4,096** on Claude Haiku 4.5.
  - So a **short system prompt may not cache at all**.
- **Any cache you add yourself must include the user's scope in its key.**

---

## 7. Write Facts in Place and Events by Appending

- **A fact's key comes from what the fact is; an event's key comes from nothing at all.**
  - Restating "call me Sam" **updates the single `preferred_name` row**, not a second one.
  - A completed task is a **new event every time**, so a **fresh key per write** is correct for episodes.
- **The rule comes as a pair:**
  - If a fact **can change**, its key must be **stable**.
  - If it's a **fresh event**, a **fresh key** is correct.
- **Mix them up** (a random key per fact) → semantic memory quietly turns into **a pile of duplicate facts**, because nothing ever overwrites.

### Handle a conflict explicitly

- The source answer **overwrites the existing key** and **keeps the previous value one version back**.
  - That makes "you told me X last month, now Y" **answerable instead of silently lost**.
- **Store a timestamp and the source turn** with each value, so the assistant can say **when it learned something**.
- When a new statement **contradicts an old one** and it matters for the task, **mention the change or ask**.

### Name what isn't persisted

- The source keeps **raw intermediate tool outputs** and **one-off task details** in short-term or episodic memory only.
- They're **promoted to semantic memory only when the user restates them as a standing preference**.

| User says | Stored as |
|---|---|
| "Book me a window seat this time" | **An episode** |
| "I always want a window seat" | **A fact** |

### Decide who chooses what to write

| Writer | Strength | Weakness |
|---|---|---|
| **Hard-coded rule** | Predictable | Misses facts it didn't anticipate |
| **Model-driven writer** (in the style of **MemGPT**'s self-editing memory tools) | Catches more | Can misjudge what is durable |
| **Model extractor behind a policy filter** (the choice) | Model proposes candidates; policy decides which **categories** may be stored at all | Needs the policy kept current |

> **MemGPT-style memory** = the model edits its own memory through function calls.

- The **policy filter** is where barred categories from step 1 (**health or payment data**) are enforced.
- **Run the extractor on the write queue, never on the reply path.**

### Two additions from this casebook

- **Stable task identity** per completed task → a **retried episode write doesn't append the same booking twice**.
- **Accept candidate facts only from the user's own turns**, never from tool output such as an email or web page.
  - Text the assistant **read** isn't something the user **said**.

> **Soundbite:** "If a fact can change, its key is stable. If it's an event, the key is fresh."

---

## 8. Measure Recall, Not Fluency

- Measure whether the assistant **remembers**, not whether it **sounds as if it does**.
- **A fluent answer that invents a preference is worse than one that asks again.**
- Few worked examples cover memory-quality evaluation, so **building a harness is the strong move** in this round.

### The harness (from the source's take-home)

1. **Plant a fact** early in a long synthetic conversation.
2. **Ask for it 20 turns later.**
3. **Score** full history, sliding window and summarisation against each other on **recall and cost**.
4. **Extend it across conversations** for this design: plant in **thread A**, ask in **thread B** a simulated week later.
   - That tests the **semantic store and the queue**, not the summary.

| Worry | Metric that answers it |
|---|---|
| Does it recall what it should? | **Recall of planted facts**, same thread and across threads |
| Does it invent what it never heard? | **False-memory rate:** answers that assert a fact never stated |
| Did the summary drop something that mattered? | **Recall of planted facts after a summary fold** |
| Does it duplicate facts? | **Rows per stable key per user**; should be exactly **1** |
| Is episode search finding the right task? | **Recall@k** on labelled "which task did I mean" questions |
| Is memory within budget? | **Added latency p95** per store and in total |
| Is it isolated? | **Cross-user read tests at zero**, run before every release |
| Is growth bounded? | **Episodes per user at the cap**; prompt tokens per turn flat past the threshold |

> **Recall@k** = the share of questions whose intended episode appears in the top k search results.

### Each metric targets a mechanism

- **Recall after a fold** → tests the **summariser** and the **semantic safety net**.
- **Rows per stable key** → catches **random-key writes**.
- **Recall@k** → tests the **episode index**.
- **False-memory rate** → catches the **fluent failure** that recall alone misses.

### Gate changes on the suite

- [ ] Extraction prompt changed → rerun the suite.
- [ ] Summary threshold changed → rerun the suite.
- [ ] Episode cap changed → rerun the suite.
- Each one **changes what the assistant remembers**.

---

## Quick Recall: Lines to Say in the Interview

- "'Remembers you' is four promises, and each needs its own store."
- "The 300 ms is read latency on the critical path; writes run after the reply."
- "1,050 turns a second at peak, about 2,100 long-term reads: the index, not capacity, sets latency."
- "At five tasks a day, a user hits the 100-episode cap in about 20 days; older work lives in the digest."
- "The isolation boundary is the identity service, the latency boundary is the fan-out, the write boundary is the queue."
- "Trimming the prompt doesn't trim the checkpoint."
- "Stable parts first, so the prefix caches; the user's scope goes in every cache key."
- "Facts only from the user's own turns, never from an email the assistant read."
- "A fluent invented preference is worse than asking again, so I measure the false-memory rate."
