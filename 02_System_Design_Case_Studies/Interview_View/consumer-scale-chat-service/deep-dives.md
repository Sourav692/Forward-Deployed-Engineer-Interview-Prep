# Consumer-Scale Chat Service — Technical Deep Dives (Interview Format)

> **What this part covers:** the mechanisms behind the follow-ups. Prefix caching, routing, admission, moderation, regions, the Claude wording and the source's dated references.

## 30-Second Cheat Sheet

- **Chat is the best case for prefix caching:** each turn is the previous turn plus a little. Matching is **byte-exact**; one changed byte invalidates everything after it.
- **Caches expire and live on one machine:** stable parts first, volatile parts last, **soft session affinity** to a warm replica.
- **Routing has a number:** moving **80%** of traffic from Opus 5.5 to Haiku 4.5 cuts that slice about **4×**, all traffic about **2.5×**. But a **cascade forfeits the cache**.
- **Two questions, two mechanisms:** a **rate limit** decides whether; a **fair queue** decides in what order.
- **Two kinds of 429:** yours is **policy**; a provider's or full pool's is **capacity**.
- **Moderate both ways:** output moderation catches what the model repeats from earlier turns. Files and pages are **data, never instructions**.
- **Failover is cold, not closed:** shed the free tier, circuit-break the sick pool, respect residency.
- **The Claude wording:** same design, more time on **batching, queues and failover**.

---

## 1. Prefill, decode and byte-stable prefix reuse

### Why chat is the best case

- Each turn is **the previous turn plus a little**.
- **Prefill** processes the input and builds attention state before the first output token. **Decode** extends the answer one token at a time.
- If the provider or serving engine can **reuse the prefill of a prefix it has already seen**, turn 41 pays prefill **only for what is new**.

### The matching rule is strict

| Vendor | Matching | Scope | Lifetime |
|---|---|---|---|
| **Claude API** (from the cost notes) | **Byte-exact** prefix, rendered in the order **tools → system prompt → messages**. One changed byte invalidates everything after it. | Per model | Default entry lives **five minutes**, refreshed each time it is read; a **one-hour** option whose cache write costs more |
| **OpenAI prompt cache** | Exact prefixes | Per model | Automatic cache typically keeps a prefix for **5 to 10 minutes** of inactivity, longer on some models |

- **Provider caches expire.** A chat user who pauses longer than the lifetime **pays full prefill** on the next turn.
- So **the gap between turns matters as much as byte stability**.

### Build the prompt stable-first

- **Freeze the system prompt** per version.
- **Order the tool list deterministically** and serialise JSON keys in a fixed order.
- Put **timestamps, request IDs and the user's new message after the last cache breakpoint**.

### The silent invalidators behind a sudden drop in cache hits

1. A `datetime.now()` value in the system prompt.
2. **Unsorted JSON keys.**
3. A tool list whose **order varies** between requests.
4. A **prompt-version bump**.
5. A **model swap**.

- **Prove the cause with the cache-read token counter**, not by guessing.

### A cache is only warm on the machine that holds it

- **Route every turn of a conversation to the replica that served the previous one**, so its KV cache may still hold the history.
- A **self-hosted prefix cache** keeps a finished sequence's blocks only until memory pressure evicts them, **least recently used (LRU) first**.
  - A user who replies **ten minutes later** on a busy replica will often find them gone.
  - **Measure the hit rate against the gap between turns**, rather than assuming affinity guarantees a hit.
- **Soft session affinity** trades some load-balancing freedom for a large cut in prefill work, and it **yields to capacity and health**.
- **When that replica is gone,** the turn still succeeds, only slower: a new replica must **prefill the whole history** from the durable store.
- **On self-hosted serving, KV reuse saves compute.** It is **not a per-token price discount** the way a provider's cache-read rate is.

### Summarisation interacts with caching

- Rewriting the summary **changes the prefix after it**.
- Folding history **every turn would defeat the cache**.
- **Fold in large steps**, where quality allows.

> **Soundbite:** "Prefix caching is a byte-exact prefix match. Stable first, volatile last."

---

## 2. Model routing can sacrifice cache savings

### Route on two axes

| Axis | Sets |
|---|---|
| **The user's tier** | Which models a user may reach, and at what quota |
| **The turn's difficulty** (task) | Which of those models this turn needs. A greeting doesn't need the premium model; a long proof might |

### Put a number on it (the source's cost notes)

- On Claude's list prices **as of September 2026**, output costs **five times** input on every tier. Other vendors' ratios differ.

| Model | Input per million tokens | Output per million tokens |
|---|---|---|
| **Opus 5.5** | $4 | $20 |
| **Haiku 4.5** | $1 | $5 |

- **The sentence to say:** a router that moves **80%** of traffic from Opus 5.5 to Haiku 4.5 **cuts unit cost on that slice by about four times**.
- **Across all traffic** (same token mix), the saving is smaller:
  - `0.2 + 0.8 × 0.25 = 0.4` of the original unit cost.
  - About **2.5 times cheaper**, **before cache effects**.

> **Caveat:** treat the prices as the case's **dated inputs, not current offers**. Haiku 4.5 is now a **previous-generation** model. Claude's pricing lists **Haiku 5.5** at **$0.10 input and $0.50 output** per million tokens for prompts **up to 100K tokens**. That keeps the five-to-one output ratio but **changes the routing arithmetic**, so **recompute with the prices on the day**.

### The trade-off: a cascade forfeits the cache

- Prompt caches are **scoped to a model**.
- A cheap → medium → premium cascade keeps a **separate cold prefix on each model**.
- On a chat product whose input is mostly repeated history, a cascade can **forfeit more in cache reads than it saves in price**.
- **Every escalation adds an attempt.**

### The source's rules

- **Measure one strong model at lower effort before building the cascade.**
- **Route at the start of a conversation** where possible.
- **Keep a conversation on one model** unless the user changes it.
- Compare options on **cost per successful conversation** and **regenerate rate**, not on list price per token.

> **Soundbite:** "A cascade forfeits the cache. Measure one model at lower effort first."

---

## 3. Admission, fair queues and two kinds of 429

### Two mechanisms, two questions

- Section 7 of the **Secure Multi-Tenant AI Platform** case draws the line.

| Mechanism | Question it answers | Where |
|---|---|---|
| **Rate limit** (token bucket) | **Whether** this request may proceed at all | Gateway, per user, sized by tier |
| **Fair queue** (weighted, per tier) | **In what order** admitted requests are served under load | In front of the shared inference pools |

### The token bucket

- **Per user at the gateway**, sized by tier: **messages per window** and **tokens per day**.
- Refills at a **fixed rate**; lets a request through only while tokens remain.
- Allows **short bursts** but **caps the average**.
- **Count tokens, not only requests:** one long request can cost as much as, say, fifty short ones.

> **Token bucket** = a counter that refills at a fixed rate; each request spends from it, and an empty bucket means wait or reject.

### The weighted fair queue

- One per tier, feeding the shared inference pools.
- Each tier gets a **share of service in proportion to its weight**.
  - A **free-tier surge waits longer** while **paid users keep their latency**.
  - **No tier is starved outright.**
- **Keep the queues bounded:** reject or defer **before the wait would break the latency objective**.
- **Never drop an admitted stream silently.**

### Separate the two kinds of HTTP 429 (too many requests)

- The cost notes: *"Separate provider 429s from your own gateway limits."*

| 429 from | What it means | Response |
|---|---|---|
| **Your gateway** | A **policy decision** | The user is over their quota or rate |
| **A model provider or a full pool** | A **capacity event** | **Short term:** retry with jitter onto a fallback model or region; shed non-interactive traffic. **Long term:** buy capacity and queue non-urgent work rather than retrying into the same wall. |

### Abuse is a rate-limit problem too

- **Per-account and per-IP** limits.
- **Detect anomalous bursts.**
- **Stricter quotas** for new or unverified accounts.

> **Soundbite:** "A rate limit decides whether; a fair queue decides in what order."

<!-- DIAGRAM:deep-dives START -->
```mermaid
sequenceDiagram
  participant U as Client
  participant G as Gateway (token bucket)
  participant Q as Fair queue per tier
  participant P as Inference pool
  participant F as Fallback model / region
  U->>G: send turn
  G-->>U: own 429 if over quota (policy)
  G->>Q: admitted
  Q-->>U: reject early with retry if queue bound hit
  Q->>P: dispatch to warm replica
  P-->>Q: provider / pool 429 (capacity)
  Q->>F: retry with jitter on fallback
  F->>U: stream tokens
```
<!-- DIAGRAM:deep-dives END -->

---

## 4. Moderation, files and tools as untrusted input

### Moderate both ways

- **Input before it reaches a GPU, output before it reaches a screen.**
- **Why both (the production guide):** the model can **repeat something sensitive the user said two turns ago**, and an input-only check **never sees that response**.

| Option | Cost | Catches |
|---|---|---|
| **Input-only** | Cheaper: classifies only the user's message | Misses the multi-turn case |
| **Input plus output** | Two checks | **The multi-turn case.** A consumer chat product is multi-turn **by definition** |

### How each side runs

- **Input moderation:** a **fast classifier at the gateway, before admission**, so a blocked message never spends GPU time.
  - **Fails closed** for severe categories.
  - For **low-risk tiers**, the source allows **logging and passing** the message if the classifier **times out**.
- **Output moderation:** runs **on the stream in chunks** and can **halt it mid-answer with an explanation**.
  - **Text already shown can't be withdrawn**, so **choose the chunk size by how much exposure the policy tolerates**.

### Thresholds and policy are the application's job

- Moderation APIs score a **fixed set of categories**.
- At default thresholds, **milder or app-specific abuse can still pass**.
- The guide names **two independent layers**: the model's **trained refusals** and the **moderation classifier**. **Neither substitutes for an app-specific policy.**
- **Measure false positives as closely as false negatives** on a labelled sample: **over-blocking is the failure users notice first**.

### Files and tools carry indirect prompt injection

> **Indirect prompt injection** = instructions hidden in a document or web page that try to steer the model.

- The question bank lists it as a **Tier 2 probe**.
- An uploaded PDF or a fetched page is **data**, and data **must not gain the authority of instructions**.

### The upload pipeline and bounded tools

**upload → user-scoped object store → scan → parse (async) → chunk and embed per user**

- Retrieval over uploads is **filtered by `user_id` at query time**.
  - The same **two-layer idea** as section 6 of the **Enterprise Knowledge Assistant** case.
- **Bounded tools:** web search, the code sandbox and file retrieval.
  - **Tool steps are capped per turn.**
  - **Each tool call has a timeout.**
- **The code sandbox** runs with **no network and no credentials**, and is **destroyed after the session**.

---

## 5. Regional recovery has data and capacity limits

- Serve each user from the **nearest healthy region**. A regional failure should cost **latency, not availability**.
- **GeoDNS or anycast** sends the client to a regional edge.
- **Each region runs its own** gateway, services and inference pools, so one region's failure **doesn't queue behind another's**.

### History: home region plus async replica

- Each user has a **home region** for the conversation store, **replicated asynchronously** to a second region.
- A failover then reads **slightly stale history rather than none**.
- Inside the home region the **acknowledged-write rule still holds**.
- The **recovery-point objective** states how much recent history a whole-region loss can drop.

### Control plane: central for policy, regional for enforcement

- The balance **section 8 of the Secure Multi-Tenant AI Platform** case argues for.
- **Residency rules** can pin some users' data to a region.
  - The **region map in the control plane** records them.
  - **Failover must not bypass them.**

### Failover is cold by nature

- The new region has **no KV cache** for the conversation and **may have less spare capacity**.
- **Accept the slower first turn.**
- **Shed the free tier before the paid tier.**
- **Hold reserved capacity** while new GPUs warm.
- **Circuit breaker on a sick pool**, so requests stop paying to rediscover a failure.

| Circuit-breaker state (the production guide) | Behaviour |
|---|---|
| **Closed** | Normal operation |
| **Open** | After repeated failures: stop sending work |
| **Half-open** | After a cooldown, let **one probe** through |

### Model outage

- Degrades to **another model in the same tier**.
- **Never to an error page** while any healthy model the user may reach remains.
- **If no permitted path is left:** an explicit **unavailable-and-retry** state with the **saved conversation still readable**.

> **Soundbite:** "Failover is cold, not closed."

---

## 6. Answer the Claude-service wording

### Same design, different emphasis

- "Design the Claude chat service" is the **same prompt** as "Design ChatGPT". The design above answers it **unchanged**; the source records **no content difference**.
- **The emphasis differs**, and saying so shows you read the room.
- The question bank frames the Anthropic questions directly: *"AI/ML framing, but they fundamentally test distributed-systems fundamentals: batching, queuing, load balancing."*
- **Neighbouring Anthropic prompts:** inference batching, GPU routing and a **100,000-requests-per-second** token service. The source groups them with the **LLM Inference Serving** case.

### Where to spend more of the hour

1. The **Little's Law sizing**.
2. The **fair queue**.
3. **Continuous batching** with **session affinity**.
4. **Failover**.

### Two expected follow-ups (from the batching prompt)

| Follow-up | Answer |
|---|---|
| "How do you determine which GPU has capacity?" | The scheduler tracks **per-replica queue depth and free KV memory** and **prefers the replica already holding the conversation** |
| "How do you handle failover?" | The degradation ladder below |

### The Tier 2 safety probe carries extra weight here

- **Circuit breakers, rate limiting and graceful degradation** when the model is unavailable.

**The degradation ladder, said as a list:**

1. **Shed free-tier and non-interactive traffic** before paid traffic.
2. **Open the circuit breaker** on the sick pool and stop sending it work.
3. **Fall back to another healthy model** in the same tier.
4. **Fail over to another eligible region**, accepting a cold first turn.
5. **Only when no permitted model remains**, show an explicit unavailable state with the saved conversation.

---

## 7. Source references and limits

> **Caveat:** the source fact-checked its serving, cancellation, pricing, cache and moderation claims on **27 September 2026**. **Treat the prices as dated arithmetic**, and **verify cancellation, transport and cache behaviour for your actual runtime and middleware before launch.**

| Reference | Claim it supports |
|---|---|
| [Artificial Analysis LLM leaderboard](https://artificialanalysis.ai/leaderboards/models) (TTFT column) | Real first-token times range from **hundreds of milliseconds to over a second**, not a few milliseconds |
| [WHATWG HTML Standard: Server-sent events](https://html.spec.whatwg.org/multipage/server-sent-events.html) | SSE over plain HTTP, EventSource auto-reconnect, and **proxies that drop idle connections** |
| [vLLM docs: OpenAI-compatible server](https://docs.vllm.ai/en/stable/serving/openai_compatible_server/) | A disconnect **aborts the request and frees its slot**; self-hosted KV reuse saves compute, not a per-token price |
| [vLLM issue #10087](https://github.com/vllm-project/vllm/issues/10087) | **Abort on disconnect can break behind middleware**, so cancellation must be propagated and tested |
| [Claude docs: Models overview](https://platform.claude.com/docs/en/about-claude/models/overview) | **Opus 5.5** is the current Opus model; **Opus 5** is legacy |
| [Claude docs: Pricing](https://platform.claude.com/docs/en/about-claude/pricing) | Opus 5.5 at **$4/$20** and Haiku 4.5 at **$1/$5** per million tokens, a **4×** gap; output is **5×** input on every Claude tier |
| [Claude docs: Prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) | Caches are **per model**, matched on an **exact prefix** in tools, system, messages order, and **broken by volatile content** |
| [OpenAI API docs: Prompt caching](https://developers.openai.com/api/docs/guides/prompt-caching) | Exact-prefix matching and per-model caches at a **second vendor** |
| [OpenAI API docs: Moderation](https://developers.openai.com/api/docs/guides/moderation) | Moderation returns **category scores**; thresholds and policy remain the application's job |

**Supporting references:**

- [Claude prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching): the five-minute and one-hour lifetimes.
- [Claude pricing](https://platform.claude.com/docs/en/about-claude/pricing): current model prices.
- [OpenAI prompt caching](https://platform.openai.com/docs/guides/prompt-caching): cache retention.
- [vLLM automatic prefix caching](https://docs.vllm.ai/en/latest/design/prefix_caching.html): least-recently-used eviction of cached blocks.

---

## Quick Recall: Lines to Say in the Interview

- "Prefix caching is a byte-exact prefix match. Stable first, volatile last."
- "A `datetime.now()` in the system prompt silently kills the cache; prove it with the cache-read counter."
- "Soft affinity keeps a conversation on a warm replica, and it yields to capacity and health."
- "Eighty percent from Opus 5.5 to Haiku 4.5 is about four times cheaper on the slice, 2.5 times overall, before cache effects."
- "A cascade forfeits the cache. Measure one model at lower effort first."
- "A rate limit decides whether; a fair queue decides in what order."
- "Our 429 is policy; a provider's 429 is capacity."
- "Moderate output too: the model can repeat what the user said two turns ago."
- "Failover is cold, not closed."
