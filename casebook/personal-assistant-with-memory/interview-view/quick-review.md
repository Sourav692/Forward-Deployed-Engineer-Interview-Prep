# Personal Assistant With Memory — Quick Review (Interview Format)

> **Closing answer:** four scopes with four keys, reads in parallel inside 300 ms, writes after the reply, `user_id` from auth, and a recall harness that proves the assistant remembers the right person's facts and nothing it never heard.

## 30-Second Cheat Sheet

- **Each turn:** resolve `user_id` from auth → read the scopes **in parallel** → assemble a **bounded** prompt → reply → **write from a queue**.
- **Three boundaries:** isolation = **identity service**, latency = **parallel fan-out**, write = **queue**.
- **Four scopes:** thread, session, semantic, episodic, each with its own key and write rule.
- **Budget:** **300 ms** p95 is for **reads**; critical path ≈ **115 ms**.
- **Writes:** key facts by what they are, **append events**, keep **one prior version**.
- **Ten failure modes** to volunteer, from random keys to **memory poisoning**.
- **Measure recall and false memories, not fluency.** The rubric has **eight lines**.
- **Memory cost** is writes and read-back tokens: retrieve a few, summarise in steps, extract small and late.

---

## 1. The Architecture and the Four Scopes

**resolve `user_id` from auth → read the scopes in parallel → assemble a bounded prompt → reply → write from a queue**

- **Isolation boundary:** the identity service.
- **Latency boundary:** the parallel fan-out.
- **Write boundary:** the queue.

| Scope | Key | Write rule | Read rule | Lifetime |
|---|---|---|---|---|
| **Thread** | `thread_id` | Checkpoint after each step | Summary plus recent turns | Retention such as **30 days** |
| **Session** | `session_id` | Overwrite | Get by key | TTL with a **scheduled sweeper** |
| **Semantic** | `(semantic, user_id)` + a stable key | Overwrite in place with **one prior version** | Fetch all (**~50**) by key | Until changed or erased |
| **Episodic** | `(episodic, user_id)` + a fresh key | Append per task | Vector search **filtered by user** | Newest **100**, then a digest |

- **Procedural memory** needs **human approval outside the model's reach**.
- **Enterprise knowledge** stays in **retrieval, not memory**.

---

## 2. Numbers and Decisions

| Topic | What to say |
|---|---|
| **Clarify** | The **four promises**; settle that the **300 ms p95** budget is **for reads** |
| **Requirements** | Testable: recall **20 turns later** and across conversations, **zero cross-user reads**, flat prompt size, deletion everywhere |
| **Context** | Store every turn; send a running summary past **~15 turns** plus recent turns, in a **fixed order**, stable prefix first. **Trimming the prompt doesn't trim storage.** |
| **Writes** | Key facts by what they are, append events, keep one prior version, persist transient details **only as episodes**, extract with a model **behind a policy filter on the queue** |
| **Reads** | About **115 ms** on the critical path (**5 + 40 + 60 + 10**), timeouts on every read, answer without episodes when search times out |
| **Governance** | Show stored rows; delete everywhere including **prior versions, digest, vectors and caches**; name retention per scope; **pin residency per user** |

### Sizing (assumptions, not measurements)

| Item | Value |
|---|---|
| Users × turns | **1M × 30** |
| Peak turn rate | About **1,050 turns/s** |
| Long-term reads at peak | **2,100/s** |
| Store reads at peak (five-way fan-out) | About **5,250/s** |
| Raw episodes per user | About **20 days** at five tasks a day |
| Episode writes | **5M** a day |
| Live episodes at the cap | **≤ 100M** |
| Vectors at the cap | About **400 GB** |
| Summary folds | About **7%** more model calls |

---

## 3. Failures and the Closing Answer

### Volunteer the ten failure modes

1. Random keys
2. Untrimmed stores
3. Reset summaries
4. Unbounded episodes
5. Scans
6. Model-supplied identity
7. Expired sessions still readable
8. Stale preferences
9. Over-storing extractors
10. Memory poisoning

### Evaluate and pace

- **Measure recall of planted facts and false memories, not fluency.**
- **The rubric has eight lines** (in the full casebook's Practice).
- **The 45 minutes go to scopes, bounds and isolation.**

### Cost in one line

- **Memory cost is writes and read-back tokens:** retrieve a few, summarise in steps, extract small and late.

> **Closing answer:** "Four scopes with four keys, reads in parallel inside 300 ms, writes after the reply, user_id from auth, and a recall harness that proves the assistant remembers the right person's facts and nothing it never heard."

---

## Flashcard Drill

<!-- DIAGRAM:quick-review START -->
The HTML version has an interactive flashcard deck built from this page. Cards marked "added" come from the full casebook's follow-ups. Every page card's answer also appears in the sections above.
<!-- DIAGRAM:quick-review END -->

---

## Quick Recall: Lines to Say in the Interview

- "Resolve, read in parallel, assemble, reply, then write from a queue."
- "Identity service, fan-out, queue: the isolation, latency and write boundaries."
- "Semantic facts overwrite with one prior version; episodes append and get pruned to 100."
- "The 300 ms is for reads; the critical path is about 115."
- "1,050 turns a second at peak, about 400 GB of vectors at the cap."
- "Trimming the prompt doesn't trim storage."
- "Measure recall and false memories, not fluency."
- "Retrieve a few, summarise in steps, extract small and late."
