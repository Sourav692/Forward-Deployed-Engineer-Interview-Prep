# Personal Assistant With Memory — Technical Deep Dives (Interview Format)

> **What this part covers:** the mechanisms behind follow-up questions. Pruning, index search, the 300 ms budget, isolation and deletion, failure modes and the cost pivot.

## 30-Second Cheat Sheet

- **Cap episodes at 100 per user** and fold older ones into a **rolling digest**, never into nothing.
- **TTL expiry is a sweep**, not a read check, in the LangGraph store: schedule the sweeper or check age on read.
- **Index, not scan:** fine at 5 facts, slow at 500. Filter by `user_id` **during** the search, or partition by user.
- **Critical path ≈ 115 ms** (5 + 40 + 60 + 10): the **longest chain**, not the sum of every row.
- **`user_id` from auth, never from the model.** Leaks → audit namespace derivation first.
- **Deletion reaches everything:** prior versions, episodes, vectors, digest, checkpoints, summaries, caches, plus a **deletion marker** against queued writes.
- **Ten failure modes**, most visible in **stored state** before users complain.
- **Cost pivot:** storage is cheap; the cost is **model calls to write memory and tokens to read it back**. Measure, route, bound, cache.

---

## 1. Prune Episodes Into a Digest, Not Into Nothing

- **Cap episodic memory per user, because nothing else will.**
  - Every completed task is a fresh append with **no natural ceiling**.
  - A year-long user's row count only climbs; their search **slows and gets noisier**.
- The source answer keeps the **most recent 100 per user** and **folds older ones into a rolling digest** rather than deleting them outright.

### What the digest is

- Keeps the **gist of older activity at a fixed size**.
  - "Booked four trips to Lisbon this year" survives even after the four booking episodes are pruned.
- **Approximate:** it keeps the **pattern, not every booking detail**.
- **Read by key** alongside the semantic facts.
- The **pruner runs as a background job** on the write path, so pruning **never costs a reply any latency**.
- **If it falls behind**, the index grows for a while and **an alert fires**.

### Session memory needs the same discipline

- A **TTL** marks entries for expiry.
  - **Sliding expiry** extends the session on activity.
  - **Fixed expiry** ends it at a set time.
- **The gotcha:** in the **LangGraph store**, expiry is **enforced by a sweep, not checked on every read**. An expired entry can still be returned until the sweeper runs.

| Store (checked by the source in September 2026) | TTL behaviour |
|---|---|
| **SqliteStore** | Sweep only; expired rows can be returned |
| **PostgresStore** (default) | Sweep only; expired rows can be returned |
| **PostgresStore** with `omit_expired` | Hides expired rows on read |
| **InMemoryStore** | **No TTL at all** |

- **Fix:** schedule the sweeper, or **check the entry's age on read** if a few seconds of staleness matter.
- **Recheck these library details against the version you deploy.**

---

## 2. Search With an Index, Not a Scan

- **Search by relevance**, because a scan's cost grows with how much has been stored.
  - An unfiltered scan over a namespace is **invisible at 5 facts** and **slow and noisy at 500**.
- The source answer puts an **embedding index on the semantic and episodic namespaces**.
  - Recall at **1,000+** saved items becomes a vector query, not a full scan.
  - That keeps **p95 under 300 ms** as history grows.

### Why demos pass and pilots fail

- Many simple memory demos skip this: long-term search is an **unfiltered scan** or a **similarity check by the model**, with no real embedding index.
- That's the difference between working with **10** memories and working with **10,000**.
- It's why a demo can pass while a **long-tenure pilot user gets slow answers**.

### Use each search shape for what it does best

| Worry | Search shape |
|---|---|
| What is this user's time zone? | **Get by stable key**; no search at all |
| What did I book for them last week? | **Vector search on episodes**, filtered by `user_id`, sorted by recency |
| Who is the manager of the person who organised that trip? | **Graph memory:** triples and a bounded-hop traversal |
| Did they ever mention a peanut allergy? | **Keyword or field lookup**, because exact recall matters more than similarity |

### How the user filter runs matters

- **Semantic facts are few** (about **50** in the sizing), so **fetch them all by key**. The index on that namespace matters only if facts grow well past that.
- **Search is for episodes**, and it must carry the **`user_id` filter** so it never ranks another user's records.
- **The post-filter trap:**
  - A **global approximate nearest-neighbour index** ranks all **100M** episode vectors, then filters to one user's **100**.
  - It can return **fewer than k results, or none**, because that user's records rarely reach the global top candidates.
  - **Fix:** partition the index by user, or use an engine that **applies the filter during the search**.
- **Inside one user's slice:** at 100 episodes, an exact comparison is about **100 × 1,024** multiply-adds and **needs no approximate index**.
  - The index earns its place **across the whole store**, not inside one user's capped slice.
- **Allergy → exact lookup**, because a similar-sounding but wrong result is **dangerous**.
- **Graph memory** earns its extraction cost only when answers **chain facts never stated together**. **Mention it; don't build it by default.**

> **Approximate nearest-neighbour (ANN) index** = a vector index that trades exactness for speed by searching only likely candidates.

---

## 3. Spend the 300 ms Budget Deliberately

- **Budget memory like any other dependency:** a slow memory read can dominate p95 as easily as a slow retriever.
- **Spend the 300 ms on reads in parallel; move every write after the reply.**

| Step | p95 assumption | Critical path? |
|---|---|---|
| Resolve `user_id` from the auth session | **5 ms** | Yes |
| Embed the query for episode search | **40 ms** | Yes, in parallel with key reads |
| Episode vector search, filtered by user, top-k | **60 ms** | Yes, after the embedding |
| Semantic facts, digest, session state by key | **15 ms** | Yes, in parallel |
| Thread checkpoint load | **20 ms** | Yes, in parallel |
| Context assembly | **10 ms** | Yes |
| **Critical-path total** | **≈ 115 ms** (5 + 40 + 60 + 10) | Leaves headroom for tail latency |
| Fact extraction, episode embed and index, summary fold, pruning | **1–3 s** | **No:** queued after the reply |

> **Caveat:** the figures are **assumptions**.

### The total is the longest chain, not the sum

1. **Identity (5 ms)** must finish first.
2. **Embedding (40 ms) → episode search (60 ms)** is the slowest branch.
3. **Key reads (15 ms)** and **checkpoint load (20 ms)** run beside it and finish inside it.
4. **Context assembly (10 ms)** waits for everything.
5. → **5 + 40 + 60 + 10 ≈ 115 ms**, leaving headroom under 300 ms.

- **Adding per-step p95 estimates is a planning exercise, not a measured end-to-end p95.** Load-test the combined path **with one store slowed down**.

### Why every write can leave the critical path

- A fact said **in this thread** is already in the checkpoint, so the long-term write can **lag by seconds** without anyone noticing.
- The only freshness promise that matters is **cross-conversation**, and a queue that drains in seconds meets it.
- **Watch queue age**, so a backlog shows up before users notice a missing preference.

### Timeouts

- **A timeout on each read.**
- **Episode search misses its timeout** → answer without it and **log the miss** rather than blowing the budget.
- **Identity failure is different:** it **blocks memory reads entirely**.

> **Soundbite:** "About 115 ms on the critical path: the longest chain, not the sum. Then I load-test it with one store slowed."

---

## 4. Take user_id From Auth, Never From the Model

- **Read the isolation key from the server-side session on every request**, because **anything the model can set, a prompt can set**.
- The source answer: `user_id` comes from the **server-side session or auth config**, never from a **tool-call argument** the model could fill in.
- **Every namespace tuple includes it.**

### Debugging, both directions

<!-- DIAGRAM:deep-dives START -->
```mermaid
sequenceDiagram
  participant U as User turn
  participant M as Model
  participant I as Identity service
  participant S as Semantic store
  U->>M: text that asks for another user's facts
  M->>S: tool call with user_id in the arguments
  S-->>M: rejected, namespace not taken from tool args
  I->>S: namespace (semantic, user_id from auth)
  S->>M: only this user's rows
```
<!-- DIAGRAM:deep-dives END -->

| Bug | Symptom | Usual cause |
|---|---|---|
| **Cross-user leak** | Two users see each other's memories | A `user_id` sourced **from the wrong place**. Audit namespace derivation first. |
| **Collapse to per-conversation** | Preferences vanish in each new chat | A **`thread_id` used by mistake as the long-term namespace** |

### Channels must agree on identity

- A **web app and a chat bot** both need to resolve to the **same `user_id` at the identity layer**.
- The memory system **doesn't care which channel wrote a fact**.

### Governance follows from the same design

| Governance ask | Design answer |
|---|---|
| What does the assistant know about me? | **Query the namespaces directly and show the rows**, not the model's summary of itself |
| Forget that I said X | Delete the semantic key **and its prior version**; scrub matching **episodes, their vectors and the digest**; **redact** the fact from retained **thread checkpoints and running summaries**, or an old conversation repeats it |
| Delete my account | The deletion job clears **checkpoints, session state, facts, episodes, digest, vectors and caches**, then **confirms** |
| How long is each thing kept? | Named **per scope:** thread retention, session TTL, facts until changed, newest 100 episodes |
| EU data stays in the EU | The **residency map** pins the user's stores to a region; the index is **sharded by user**, so it follows |

### Two answers worth explaining

- **"What does it know about me?" queries the stores**, because a model's summary of its own memory **can omit or invent entries**.
- **Residency works because the index is sharded by user:** pinning a user's stores moves their vectors with them.
  - **Sharding is only the precondition.** The **shard map** must place each user's shard in the pinned region, and **replicas and backups** must stay there too.

### One safeguard this casebook adds (not in the source)

- **Deletion must stop an already-queued write from recreating a forgotten fact.**
  - Record a **deletion marker** per key or per user that writers **check before committing**.
- Make sure **no cache serves data outside the user's pinned region**.

---

## 5. Name the Failure Modes Before They Do

- **Volunteer how the design breaks**: a design with no failure modes hasn't been examined.
- **The source lists ten.**

| Failure | Symptom | Fix |
|---|---|---|
| **Random key per write** | "Remember X" three times makes three rows | Key facts by what they are |
| **Trimmed prompt, untrimmed store** | Storage grows while prompts look bounded | Retention policy on checkpoints |
| **Summary reset by stray input** | The running summary never accumulates | Pass only fields meant to overwrite; add a merge rule |
| **Unbounded episodes** | A year-long user's search slows and gets noisy | Cap at 100, fold into the digest |
| **Scan instead of index** | Fine at 5 facts, slow at 500 | Embedding index with a user filter |
| **`user_id` from the model** | One user reads another's facts | Identity from auth only |
| **Expired session still readable** | A read returns an entry past its TTL | Scheduled sweeper, or check age on read |
| **Stale preference wins** | Assistant uses last month's value | Overwrite with one version kept; ask when a new statement contradicts an old one |
| **Extractor over-stores** | Transient details become "facts" | Policy filter on categories; promote only restated preferences |
| **Memory poisoning** | Text from an email or web page is saved as a user preference | Write only from the user's own turns; never from tool output |

### Most are visible in stored state before users complain

- That's why the **evaluation suite (walkthrough step 8) checks state as well as answers**.

| Failure | Where it shows |
|---|---|
| **Random keys** | **More than one row per stable key** |
| **Untrimmed store** | Checkpoint storage rising while prompt tokens stay flat |
| **Unbounded episodes** | Episodes per user above the cap |
| **Scan** | Read latency rising with tenure |
| **Model-supplied `user_id`** | **Only cross-user read tests**, so they run **before every release** |
| **Reset summary, stale preference, over-eager extractor** | **In answers:** recall after a fold, conflicting-preference cases, the false-memory rate |
| **Memory poisoning** | Caught by **recording the source turn on every fact** and rejecting any candidate not from the user's own turn |

---

## 6. Answer the Cost Pivot

- **The pivot:** "memory made the bill go up; what do you cut?"
- **Answer with the cost-drill card.**

| Card field | Answer |
|---|---|
| **Main cost driver** | **Input tokens:** memory, summary and history re-sent on every turn; then the **extra model calls** for summarising and extracting |
| **Cheapest lever first** | Send **top-k episodes, not all**; fetch facts **by key**; fold history past **~15 turns**; keep the **stable prefix first** so it caches; run extraction on a **small model, in batches, off the reply path** |
| **Metric that proves it** | Input tokens per turn **by section** (facts, digest, episodes, summary, turns); extraction and summary calls **per 1,000 turns**; **cost per active user per day**; **recall on the harness** |
| **Do not** | Stuff every memory into every prompt, or extract on every turn with the premium model |
| **60-second line** | "Storage is cheap; the cost is the model calls to write memory and the tokens to read it back. Retrieve a few relevant memories, summarise in steps, extract with a small model after the reply, and prove recall held with the harness." |

### The first driver explains most surprises

- Input tokens **grow with context**.
- Teams count the user's question and **ignore the system prompt and the hidden history**, so the bill rises **while traffic stays flat**.
- Its fix list reads like this design: **trim prompts, compress context, summarise history, cache static prompt parts**.

### The FDE answer (non-engineer version)

> **FDE** = Forward Deployed Engineer.

- **Cost scales with how often memory is written and searched, not with how much is stored.**

### Four verbs, in order

1. **Measure** tokens per prompt section first, so you know whether facts, digest, episodes, summary or recent turns dominate.
2. **Route** extraction and summarising to a small model.
3. **Bound** episodes, summary length and top-k.
4. **Cache** safely, with the stable prefix first and the **user's scope in every key**.

- **Then rerun the recall harness:** a cut that saves tokens by dropping memory the user relied on has **moved the cost into wrong answers**.

> **Spoken answer (source's 60-second line):** "Storage is cheap; the cost is the model calls to write memory and the tokens to read it back."

---

## 7. References

> **Caveat:** the source checked these on **27 September 2026**. Library behaviour may have changed since.

| Reference | What it shows |
|---|---|
| [LangGraph TTLConfig source](https://github.com/langchain-ai/langgraph/blob/main/libs/checkpoint/langgraph/store/base/__init__.py) | `refresh_on_read` gives sliding expiry; `omit_expired` defaults to off; sweeping deletes expired items |
| [LangGraph SqliteStore source](https://github.com/langchain-ai/langgraph/blob/main/libs/checkpoint-sqlite/langgraph/store/sqlite/base.py) | `get` doesn't filter expired rows; `sweep_ttl` and `start_ttl_sweeper` delete them |
| [LangGraph PostgresStore source](https://github.com/langchain-ai/langgraph/blob/main/libs/checkpoint-postgres/langgraph/store/postgres/base.py) | Optional `omit_expired` read filter; the sweeper must be **started explicitly** |
| [MemGPT: Towards LLMs as Operating Systems](https://arxiv.org/abs/2310.08560) | The model edits its own memory through function calls |

---

## Quick Recall: Lines to Say in the Interview

- "Newest 100 episodes per user; older ones fold into a digest, not into nothing."
- "In the LangGraph store, TTL is a sweep, not a read check, so I schedule the sweeper."
- "A global index that filters afterwards can return fewer than k results for one user. Filter during the search."
- "For a peanut allergy I use an exact lookup: a similar-sounding wrong answer is dangerous."
- "About 115 ms on the critical path, and I load-test it with one store slowed."
- "Anything the model can set, a prompt can set, so user_id comes from auth."
- "Forget means the key, its prior version, episodes, vectors, digest, checkpoints and summaries, plus a marker against queued writes."
- "Cost scales with how often memory is written and searched, not how much is stored."
- "Measure, route, bound, cache, then rerun the recall harness."
