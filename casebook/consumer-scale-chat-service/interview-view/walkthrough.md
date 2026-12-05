# Consumer-Scale Chat Service — Design Walkthrough (Interview Format)

> **The goal:** a consumer chat service that streams fast, keeps every conversation, never leaks across users and keeps GPU cost per user under control.

## 30-Second Cheat Sheet

- **Clarify first:** jumping to architecture is the **first failure mode**. Ask the six scope questions, state assumptions aloud.
- **Name three hard problems** in the first two minutes: conversation state that grows, streaming at very high concurrency, cost that scales with **tokens, not requests**.
- **Testable requirements:** time to first token **under 1 s p95**, **99.9%** send-and-stream, **zero cross-user reads**.
- **Size it aloud:** 100M DAU → ≈ 35,000 messages/s peak → ≈ **280,000 open streams** → ≈ **2,800 replicas** before prefill and KV checks.
- **The organising rule:** **admit, assemble, stream, persist**. Each verb decides one thing.
- **Store everything, send little:** a bounded ~2,000-token prompt instead of the whole history.
- **Stream with SSE and cancel on abandon:** tokens nobody reads still cost money.
- **Prove it with numbers:** first-token p95, regenerate rate, cache-read share, cost per DAU, cross-user reads at zero, behind a **release gate**.

> **Opening line (source's version):** "The model is stateless and the product is not. The design is conversation state, streaming, admission control and cost, with the model as one expensive dependency behind them."

---

## 1. Clarify what the chat product includes

### Why ask first

- The question bank lists **jumping to architecture before clarifying scope** as the **first failure mode** for this prompt.
- One OpenAI **Forward Deployed Engineer (FDE)** candidate reported the interviewer stopping them with: *"What questions would you ask the customer before designing anything?"*
- "Design ChatGPT" gives you nothing else, so ask what it means **in this room** before drawing.

### Start with the mission

- The framework on the same page asks: *"Are we optimising for response time, cost, accuracy, or equity of coverage? Who's the primary user?"*
- Then ask the six questions below.
- If the interviewer doesn't confirm an answer, **state the assumption aloud and design to it**.

| Question | Assumed answer | What it decides |
|---|---|---|
| Consumer app, API, or both? | Consumer web and mobile chat | Sessions and UX matter; **API quotas are out of scope** |
| How many users? | **100M** daily active users | Sizing, sharding and **multi-region from day one** |
| Free and paid tiers? | Yes, with different models and quotas | Routing and rate limits are **per tier** |
| Multi-turn memory? | Yes, within a conversation; optional across conversations | Conversation store plus a **user-scoped memory store** |
| File uploads and tools? | Files, web search, a code sandbox | **Untrusted content** enters the prompt; sandboxing |
| Do we train the model? | No, we serve given models | The design is **serving, state and safety**, not training |

### Weak vs strong

- **Weak:** draws a load balancer in front of a model and stops. Forgets the model is stateless and the product is not.
- **Strong:** names **three hard problems in the first two minutes**:
  1. **Conversation state** that grows every turn.
  2. **Streaming** at very high concurrency.
  3. **Cost** that scales with **tokens rather than requests**.

---

## 2. Make experience and safety testable

- A requirement that **can't fail a test is a preference**.
  - "Fast" is a preference.
  - "Time to first token under one second at p95" is a **constraint**. Only constraints shape the architecture.
- **Functional** = what the system does. **Non-functional** = how well and under what limits.

### Must-haves (6)

1. **Send a message** and receive a **streamed answer**.
2. **Keep and list conversation history** per user, with **rename and delete**.
3. **Carry context across turns** within a conversation.
4. **Enforce per-user and per-tier usage limits.**
5. **Moderate input and output.**
6. **Stop generation** when the user presses Stop or the client disconnects.

### Should-haves (competitive, follow-on features, not the first answer)

- File uploads, web search, a code sandbox.
- **Cross-conversation memory** the user can **inspect and erase**.
- Regenerate and edit-and-resend.
- Sharing a conversation by link.
- **Later:** voice and image generation.

### Non-functional constraints, stated so they can be tested

> **Caveat:** the latency and availability numbers are **constructed interview targets**, not any product's service level agreement (SLA).

| Constraint | Stated so it can be tested |
|---|---|
| **Latency** | Time to first token **under 1 s p95** for the default model; steady streaming after; no UI freeze before the first token |
| **Availability** | **99.9%** for send-and-stream; a regional outage degrades to **another region**, not an error page |
| **Durability** | An acknowledged message and a completed answer are **never lost in the home region**; a partial answer survives a disconnect |
| **Isolation** | **Zero cross-user reads** of conversations, files or memory; `user_id` comes **from auth, never from the model** |
| **Safety** | Input and output moderation on every turn; **measured** false-positive and false-negative rates |
| **Fairness** | A burst from one user or tier **cannot starve** another tier's queue |
| **Cost** | Cost per daily active user tracked by tier; **cache-read share of input tokens** as a first-class metric |
| **Privacy** | Content excluded from logs by default; deletion propagates to **history, memory, files and caches** |

> **p95 first token of one second** = **95%** of measured turns begin streaming within a second. It does **not** mean the whole answer finishes in a second.

### The durability row is a promise about acknowledged writes

- The conversation service **acknowledges a message only after it is durably stored** in the user's **home region**.
- History is copied to a second region **asynchronously** (step 7).
- So losing a whole region can drop **only the most recent writes not yet copied**, within a stated **recovery-point objective (RPO)**.

> **Recovery-point objective** = the most recent data you accept losing in a disaster, stated up front.

### Give every must-have an owner

- Nothing is left to "the model will handle it".

| Requirement | Primary component(s) |
|---|---|
| Streamed answers | Streaming gateway, inference pool |
| History and context across turns | Conversation service, conversation store, context builder |
| Usage limits | Rate limiter and quota service at the gateway |
| Moderation both ways | Input moderation **before admission**, output moderation **on the stream** |
| Stop on request or abandon | Streaming gateway cancellation, **propagated to inference and tools** |
| Isolation | Auth service, namespaced stores, retrieval filter on uploads |

> **Spoken answer:** "Functionally, stream a turn, store the thread, moderate both ways, cancel cleanly. Non-functionally, first token fast, no cross-user leak, fair queues, and the model stays stateless; the product holds state."

---

## 3. Turn daily users into streams and tokens

- **Say the arithmetic aloud.** It shows why multi-region serving and caching are **required, not optional**.
- The interviewer is scoring **the method, not the numbers**.

> **Caveat:** every value below is an **assumption for the whiteboard**.

### The walk

1. **Messages:** ten messages per user per day × 100 million DAU = **one billion messages**.
2. **Average rate:** ÷ 86,400 seconds ≈ **11,600 messages/s**.
3. **Peak:** a threefold peak ≈ **35,000/s**.
4. **Output:** 400 output tokens per answer ≈ **14 million output tokens/s** at peak.
5. **Input:** 2,000 input tokens per turn (system prompt, summary, recent turns) ≈ **70 million input tokens/s**, most of it a prefix the model has **already processed**.
6. **Stream time:** at 50 tokens/s decode, a 400-token answer takes **eight seconds** to stream.
7. **Open streams (Little's Law):** 35,000 turns/s × 8 s ≈ **280,000 open streams**.
8. **Replicas:** at 100 concurrent streams per batched replica, the first pass is ≈ **2,800 replicas** at peak.

> **Little's Law:** in a stable system, **concurrency = throughput × time each item spends in the system**. Name it.

### Why the real number is higher: two quick checks

- **Prefill also holds a slot.**
  - About one second to first token adds roughly **35,000 × 1 ≈ 35,000** in-flight turns.
  - That is about **350 more replicas**.
- **Slots are not compute.**
  - 70 million input tokens/s over 2,800 replicas = **25,000 input tokens/s per replica** if nothing is cached.
  - That is on top of **100 × 50 = 5,000 output tokens/s** of decode.
  - Only a **high prefix-cache hit rate** keeps that prefill load affordable.
  - So **caching belongs in the sizing**, not in a later optimisation pass.
- Real prefill and decode throughput, **key-value (KV) cache memory**, queueing and failure headroom can all push the replica count higher.

### The full sizing table

| Step | Assumption | Result |
|---|---|---|
| Daily active users | 100M | Starting assumption |
| Messages per user per day | 10 | 1B messages a day |
| Average rate | 1B ÷ 86,400 s | ≈ 11,600 messages/s |
| Peak | 3× average | ≈ 35,000 messages/s |
| Output per answer | 400 tokens | ≈ 14M output tokens/s at peak |
| Input per turn | 2,000 tokens (system prompt, summary, recent turns) | ≈ 70M input tokens/s at peak, **most of it a repeated prefix** |
| Decode speed per stream | 50 tokens/s | 8 s to stream one answer |
| Concurrent streams | Little's Law: 35,000/s × 8 s | ≈ 280,000 open streams |
| Streams per model replica | 100 concurrent, batched | ≈ 2,800 replicas at peak |
| Storage | ~2 KB text per message | ≈ 2 TB of conversation text a day |

### Two consequences straight out of the table

- **Little's Law turns latency work into capacity work.** Halving the answer length **halves the concurrent streams** you must provision.
- **Prefix caching matters more in chat than almost anywhere else.** The 70 million input tokens/s are mostly history the model processed **on the previous turn**.
- **Storage:** about 2 KB per message grows by roughly **2 TB a day**, before indexes, replication and retention.

### Split latency into its two phases

| Phase | What it does | Sets | Scales with |
|---|---|---|---|
| **Prefill** | Processes the whole prompt in parallel | **Time to first token** | Input tokens |
| **Decode** | Generates one token at a time | **Total time** | Output tokens |

- **A bloated history is a first-token problem.**
- **A verbose answer is a completion-time and concurrency problem.**
- **Report both numbers**, not one request latency. The prefix deep dive follows what this means for caching.

---

## 4. Trace admission, assembly, streaming and persistence

### Division of labour

- **The LLM generates text.**
- **Ordinary code owns** identity, quotas, context assembly, routing, moderation, tool scope, persistence and cancellation.
- The model is **stateless between turns**. The product **stores full history** but **sends only selected context**.

### The organising rule: admit, assemble, stream, persist

| Verb | Decides |
|---|---|
| **Admit** | Whether a request may use a GPU **at all** |
| **Assemble** (context builder) | What the turn **costs** |
| **Stream** | What the user **feels** |
| **Persist** | What **survives** |

### The decision edges

- **Input moderation** can **block** a turn before it reaches the model.
- **Output moderation** can **halt** a stream.
- **Disconnect or Stop** cancels model and tool work and **frees KV cache**.

<!-- DIAGRAM:walkthrough START -->
```mermaid
flowchart LR
  C[Web / mobile client] --> E[Edge + GeoDNS]
  E --> G{Streaming gateway: auth, quota}
  G -- over limit --> R[Rate limited 429]
  G --> IM{Input moderation}
  IM -- block --> B[Blocked before GPU]
  IM -- pass --> CS[Conversation service: durable history, partial answer]
  CS --> CB[Context builder: stable prefix, summary, recent turns, memory, files]
  CB --> MR[Model router: tier + task]
  MR --> Q{Fair bounded queue, warm-replica affinity}
  Q --> P[LLM pool: continuous batching, KV/prefix cache]
  P <--> T[Bounded web + sandbox tools]
  P --> OM{Output moderation on stream}
  OM -- halt --> H[Stream halted, reason shown]
  OM -- pass --> S[SSE to client, partial persisted]
  S -. disconnect / Stop .-> X[Cancel model + tools, free KV]
```
<!-- DIAGRAM:walkthrough END -->

### Follow one turn through it

1. The client is routed to a **healthy region**.
2. The **regional streaming gateway** authenticates, applies **per-user and per-tier token budgets** and runs **input moderation before GPU admission**.
3. The **conversation service** reads durable history, **persists the new message**, and later **saves partial output** as tokens arrive, so a reconnect has something to resume.
4. The **context builder** sends a **versioned stable prompt prefix**, a **rolling summary**, **recent turns**, relevant **inspectable memory** and the **user's own file chunks**. Full history stays in storage.
5. A **router** picks a model the user's **tier allows** and the **task needs**.
6. A **bounded fair queue** protects each tier and prefers a **warm replica only while that replica has capacity**.
7. The **pool** generates with **continuous batching** and **prefix/KV reuse**.
8. **Optional tools** (search, file, code) run under **step limits**. Untrusted file content **never gains the authority of an instruction**.
9. **Output moderation** checks streamed chunks before delivery; the gateway sends **server-sent events (SSE)** to the client.
10. **Regional failover** is possible but **may be cold and slower**.

> **SSE (server-sent events)** = a simple way for a server to stream an answer to the browser as it is written, over plain HTTP.

### The two other views the source draws

- **Request-order view:** adds the **edge layer** (edge and GeoDNS) and shows the inference pools as **small, default and premium** model sizes behind the tier and task router, with a **per-tier fair scheduler with warm KV affinity**.
- **Planes view:** groups the same components into **control, edge, serving, conversation-state and tools-and-files** planes, with pass, block, halt and client-closed edges.

### What each plane owns

| Plane | Owns |
|---|---|
| **Control plane** | Versions the model catalogue, tier routing and quotas, prefix-stable system prompts, moderation thresholds, the region map, flags, evaluation gates, budgets and alerts |
| **Conversation-state plane** | History, titles and partial answers **sharded by `user_id`**; a memory store **namespaced by `user_id`** |
| **Tools and files** | Web search, code sandbox, bounded steps, per-user upload, scan, parse, embed |
| **Observability** | Stage timings, tokens, cache reads, abandonment and moderation events **without conversation text** |

- **Replication:** conversation state follows each user's **home region**; control-plane configuration replicates **everywhere**; inference pools are **independent per region**.

### The fifteen components, in request order

> **Read the last column aloud.** Each component has a defined way to fail.

| # | Component | Responsibility | Fails how |
|---|---|---|---|
| 01 | **Client** | Renders the stream, resumes on reconnect | **Degrades:** shows the persisted partial answer |
| 02 | **Edge + GeoDNS** | Sends the user to the nearest healthy region | Fails over to the next region |
| 03 | **Streaming gateway** | Holds the SSE connection, auth, rate limit, quota, cancellation | **Closed** on auth; **sheds free-tier traffic first** under load |
| 04 | **Input moderation** | Blocks severe harm and abuse before a GPU is used | **Closed** for severe categories; logs and allows on a timeout for low-risk tiers |
| 05 | **Conversation service** | Owns messages, titles and partial answers | **Closed** for writes; history reads degrade to a cache |
| 06 | **Conversation store** | Durable history, sharded by `user_id` | Replicated; home-region failover |
| 07 | **Memory store** | Cross-conversation facts, inspectable and erasable | **Degrades:** answer without memory, say nothing false |
| 08 | **Context builder** | Assembles the prompt in prefix-stable order | **Degrades:** fewer turns, same order |
| 09 | **Model router** | Chooses the model by tier and task | **Degrades** to the default model |
| 10 | **Scheduler + fair queue** | Admits work per tier, keeps a conversation on a warm replica | Sheds lowest tier first; **never drops an admitted stream silently** |
| 11 | **Inference pools** | Continuous batching, prefix/KV cache | Fails over region or model; **circuit breaker** on a sick pool |
| 12 | **Output moderation** | Checks the stream in chunks, can halt it | **Closed:** halts the stream and says why |
| 13 | **Tools** | Search, sandbox, file retrieval under step caps | **Degrades:** answer without the tool, say so |
| 14 | **File pipeline** | Scan, parse, embed per user | **Degrades:** file unavailable, **never cross-user** |
| 15 | **Observability** | Stage timings, tokens, cache reads, abandonment | **Degrades:** request still served, gap logged |

### Point at three boundaries while the diagram is up

| Boundary | Where | Why |
|---|---|---|
| **Admission** | The gateway | Nothing reaches a GPU without passing auth, quota and input moderation |
| **Isolation** | Every store | Each one is namespaced by a `user_id` that **comes from authentication** |
| **Cost** | The context builder | It decides **how many tokens each turn re-sends** |

---

## 5. Persist the conversation and bound each prompt

- **Store everything and send little.**
- Trimming bounds **what reaches the model**, not what is stored.
- The model **can't be billed for history the context builder never sent**.

### What the conversation service writes

- Every message, **durably**, keyed by `(user_id, conversation_id)`.
- The **partial answer as tokens stream**, so a user who disconnects reconnects to the text generated so far, not to nothing.
- **Each stream carries a message ID:** a reconnect resumes that message rather than **silently paying for a second answer**.
- The store is **sharded by `user_id`**: one user's history lives on one shard, and a list-conversations call touches **one partition**.

### The fixed assembly order

**system prompt → rolling summary → recent turns → memory facts → retrieved file chunks → new message**

### Why bound it: turn 40 of a long conversation

- Sending all 40 turns makes prefill **slower and more expensive every turn**.
- **The growth is quadratic** over the conversation.
- **The arithmetic:** each turn adds about **500 tokens** of question and answer, so turn k carries about `500 × k` tokens.
  - 40 turns send `500 × (1 + 2 + … + 40) = 500 × 820 = 410,000` input tokens.
  - That delivers only about **20,000 tokens of new text**.
- **A bounded prompt of about 2,000 tokens** caps the same conversation at about **80,000**.

### Two ways to bound history

| Approach | Keeps | Costs |
|---|---|---|
| **Sliding window** of the last few turns | A small prompt | Loses anything that scrolls out |
| **Summarisation** once the buffer crosses a threshold | A condensed record | One extra model call per compression |

- The memory guide's worked answer **folds the buffer at about 15 turns**.
  - **Caveat:** an **illustrative threshold to tune, not a rule**. It keeps cost flat on long chats.
- **Volunteer the failure mode:** the summariser can **drop a detail** it judged unimportant.
  - **Recent turns and user-visible memory** are the recovery path.

### Cross-conversation memory is a different store with a different key

- A **checkpoint key** answers "which conversation". A **user namespace** answers "which person".

| Memory type | Holds | Update rule |
|---|---|---|
| **Semantic** | Stable facts, such as a preferred language | **Stable key that overwrites in place** |
| **Episodic** | One record per completed task | **Appends**, and is pruned |

- Different update rules → **don't share one write path**.

### The isolation rule has no exceptions

- Read `user_id` from the **server-side session on every request**.
- **Never** from a tool argument the model could set.
- Make memory **visible and erasable** in the product: a user who can't see a remembered fact can't correct it.
- A **deletion request propagates** to the conversation store, memory, uploaded files and caches.

> **Soundbite:** "Store everything, send little."

---

## 6. Stream useful work and cancel abandoned work

- Stream every answer, and treat a **closed connection as a cost signal**.
- **Streaming buys perceived latency, not real latency.**
  - Total generation time is unchanged.
  - But the first token can arrive within the **one-second target** instead of after the whole answer.

### Why SSE, not WebSockets

| Transport | Use it for | Why |
|---|---|---|
| **SSE** | The chat stream | After the request, traffic is **one way**, server to client. Runs over **plain HTTP**, so it passes most proxies that don't buffer responses. The browser's **EventSource** client **reconnects on its own**. |
| **WebSockets** | Paths that need **both directions at once**, such as voice | Two-way channel |

- **Implementation note the source doesn't cover:** EventSource issues **only GET** requests.
  - A chat API that sends the message as a **POST** usually reads the SSE stream with a **fetch reader**.
  - It then handles reconnect and resume itself, **using the message ID**.

### Cancel on abandon

- A user who leaves mid-answer is **still costing GPU time**.
- The source's cost notes name it directly: *"cancel the stream + any in-flight tool calls on abandon — otherwise you pay for tokens nobody read."*

1. The gateway **detects the closed connection**.
2. It sends a **cancel to the inference request**.
3. That **frees the batch slot and its KV cache**.
4. It **stops any tool call in flight**.
5. The **Stop button uses the same path**.

> **KV cache** = the attention state the model keeps for the sequence so far.

- **Test it end to end:** middleware can **swallow a disconnect**.
  - The source's reference list cites a **vLLM issue** where abort-on-disconnect broke behind middleware.

### Measure abandonment

- Measure abandonment **against first-token time and answer length**.
- **A rising abandon rate is often a first-token problem in disguise:** users leave because **nothing appeared**, not because the answer was bad.
  - The Observability and Production Diagnosis case makes the same point.
- **Track tokens generated after abandon as a cost line.**

> **Soundbite:** "Cancel on abandon. Tokens nobody reads still cost money."

---

## 7. Admit fairly, moderate both ways and recover regionally

- **Three controls** sit around the serving path. Each has a deep dive.

| Control | What it does | Key rules |
|---|---|---|
| **Admission and fairness** | A **token bucket per user**, sized by tier, decides **whether** a request proceeds. A **weighted fair queue per tier** decides **in what order** admitted requests run. | Count **tokens, not only messages**. Under saturation, **bound the queue and reject early with a retry signal**. Keep your own quota **429** separate from a provider or pool capacity event. |
| **Moderation and untrusted content** | **Input moderation** blocks severe requests before GPU time. **Output moderation** checks the stream and **can halt it**, because the model can repeat something sensitive from an earlier turn. | Files and fetched pages are **data, never instructions**. Retrieval over uploads filtered by `user_id`. Tools **step-capped**. Code sandbox has **no network or credentials**. |
| **Regional recovery** | Each region has **independent gateway and inference capacity**; each user has a **home region** for history. | Failover may lose **warm KV state** and some **asynchronously replicated history**, so the first recovered turn can be slower. **Residency rules** may restrict eligible regions. Use **circuit breakers and reserved capacity** instead of assuming new GPUs start instantly. |

> **HTTP 429** = "too many requests".

---

## 8. Prove the product before expanding a release

### Measure first-token time, then trace per stage

- Measure **time to first token**, not only total latency: it's what a chat user feels.
- When latency moves, the first tool is a **per-stage trace**.
  - The Observability and Production Diagnosis case's triage section decomposes a slow request into **queue wait → prefill → decode → moderation → tools**.
- Record stage timings, token counts, cache reads, abandonment and moderation outcomes.
- **Keep message text out of ordinary telemetry by default**, as section 2 of that case recommends.

### Tie every choice to a number

- The question bank's **second failure mode** is **hand-waving evaluation**.

| Worry | Metric that answers it |
|---|---|
| Does it feel fast? | Time to first token **p50/p95** by tier and region |
| Is it answering well? | Thumbs-down rate, regenerate rate, edit-and-resend rate |
| Is caching working? | **Cache-read share of input tokens**; hit rate by prompt version |
| Is moderation calibrated? | False-positive rate on a labelled sample; false negatives from red-team runs |
| Are users leaving mid-answer? | Abandonment against first-token time and answer length |
| Is it affordable? | **Cost per daily active user** by tier; tokens generated after abandon |
| Is it isolated? | **Cross-user read tests at zero**, run before every release |

### Read the metrics with care

- A falling regenerate or thumbs-down rate **supports** a quality improvement.
  - Compare it **by user segment** and **alongside completion**. Neither is a perfect label.
- Report **queue wait and service time separately**, so a scheduling problem isn't mistaken for a model problem.

### The release gate

- [ ] Ship model, routing and prompt changes through a **release gate with a canary slice** (as the Evaluation and Release Gating case designs it).
- [ ] Gate on **quality, safety, latency and cost together**, so a cheap route whose users keep regenerating **doesn't pass**.
- [ ] Keep a **fast rollback** to the previous version.
- [ ] Treat a **system-prompt change as a release**: it also changes the cache prefix and therefore the cost line. **Watch the cache hit rate during the canary.**

---

## Quick Recall: Lines to Say in the Interview

- "The model is stateless and the product is not."
- "What questions would I ask before designing anything? Consumer or API, users, tiers, memory, files and tools, and whether we train."
- "Time to first token under a second at p95 means 95% of turns start streaming in a second, not that they finish."
- "35,000 a second at peak times eight seconds is about 280,000 open streams, about 2,800 replicas before prefill checks."
- "Admit, assemble, stream, persist: admission decides GPU use, the context builder decides cost, the stream decides feel, persistence decides what survives."
- "Store everything, send little: 410,000 tokens for 40 full turns versus about 80,000 bounded."
- "Streaming buys perceived latency, not real latency."
- "Cancel on abandon. Tokens nobody reads still cost money."
- "A system-prompt change is a release, because it moves the cache prefix and the cost line."
