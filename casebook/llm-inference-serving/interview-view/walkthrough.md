# LLM Inference Serving — Design Walkthrough (Interview Format)

> **The goal:** a batching service that admits work before the GPU, places each sequence by free KV memory, batches continuously and fails loudly and safely when a GPU dies.

## 30-Second Cheat Sheet

- **Request shape first:** tokens in and out at p50 and p95. Anchor: **1,000 in, 250 out**, **1,000 rps** peak, interactive and streamed.
- **Testable targets:** TTFT p95 **≤ 500 ms**, TPOT p95 **≤ 50 ms**, **≤ 70%** utilisation, **99.9%** complete or fail explicitly, and **goodput** next to throughput.
- **Size three ways:** compute (**0.15** replica-seconds → ~**214** replicas), slots (~**7,000** in flight → ~**110**), memory. **Compute binds.**
- **Admit globally, route by capacity, batch locally.** Only the replica sees its own KV, so it has the final say.
- **Continuous batching:** sequences join and leave at every decode step; **chunked prefill** protects streams.
- **Route by free KV** with **power of two choices** and prefix affinity, never round-robin.
- **Refuse early:** token-weighted tenant buckets, a bounded queue, **429** or **503** with Retry-After.
- **Recover honestly:** retry unstreamed work under a **10%** budget; streamed work re-prefills or returns an explicit partial error.

> **Opening line (source's version):** "A GPU is a stateful server with a memory budget. Prefill sets first-token time, decode sets streaming speed, and the KV (key–value) cache decides how many requests fit at once. I'll design the scheduler around those three facts."

---

## 1. Establish the Request Shape Before Sizing

- **"100,000 requests per second" means nothing** until you know the tokens in each request.
- A **20-token** completion and a **2,000-token** essay differ in decode work by **two orders of magnitude**.
- Ask what kind of request this is. **State an assumption aloud** for each question the interviewer declines.

| Question | Why it matters | Anchor assumption |
|---|---|---|
| Input and output tokens per request, at p50 and p95? | Input drives prefill; output drives decode. They cost GPU time differently | **1,000 in, 250 out** on average |
| Interactive or offline? Streamed or whole? | Interactive needs a first-token target; offline can batch hard | Interactive, streamed |
| Which latency matters: first token, per token or total? | Three different SLOs with three different fixes | First token and per-token both |
| One model or many? Fixed or variable output length? | Variable length rules out static batching | One model, variable output |
| Peak rate, burst shape, tenants and priorities? | Sets headroom, fairness and shedding policy | **1,000 rps** peak, bursty, several tenants |

> **SLO** (service level objective) = the target you commit to internally, such as "95% of answers in under 3 seconds". **p50 / p95** = the median and the value 95% of requests beat.

### One more question the table doesn't carry

- **What should a caller see if a GPU dies after some tokens have already streamed?**
  - The answer chooses between **continuing elsewhere** and an **explicit partial error**.
  - Step 8 depends on it.
- **Model count matters too.** Several models mean **separate pools**: one model's weights and KV can't serve another.

### Weak vs strong answer

| Answer | What it does |
|---|---|
| **Weak** | Draws a load balancer, a queue and a pool of GPUs, then stops. Never says what a batch is or why a GPU fills up. |
| **Strong** | Names the **two phases of inference in the first two minutes**, because every later decision schedules prefill and decode on scarce memory. |

> **Soundbite:** "A GPU is a stateful server with a memory budget. Prefill sets first-token time, decode sets streaming speed, and the KV cache decides how many requests fit at once."

---

## 2. Define Latency, Useful Throughput and Failure Contracts

- **A requirement that can't fail a test is a preference.**
  - "Fast" is a preference.
  - "First token under **500 ms** at p95 at **1,000 rps**" is a constraint.
- The nouns come from the prompt. The must/should split and **every number are the source's assumptions**.

### Must-haves (the anchor's wording)

1. **Accept** generation requests: a prompt, a token limit, sampling parameters and a stream flag.
2. **Batch** them onto GPUs.
3. **Route** each sequence to a GPU with capacity.
4. **Deliver** the response to the right caller, streamed or whole.
5. **Detect** a failed GPU and move its work elsewhere.
6. **Reject or queue** excess load rather than collapse under it.

### Should-haves (make it operable)

- Per-tenant **quotas and priorities**.
- **Cancellation** when a caller disconnects.
- **Prefix reuse** for repeated system prompts.
- **Rolling model upgrades** (drain and canary) without dropping traffic.
- Metrics that separate **queue wait from service time**.

### Non-functional targets a load test can fail

| Constraint | Stated so it can be tested |
|---|---|
| First-token latency (**TTFT**) | p95 **≤ 500 ms** at peak for interactive traffic |
| Per-token latency (**TPOT**) | p95 **≤ 50 ms** between streamed tokens |
| Throughput | **1,000 rps** sustained at peak with the anchor request shape |
| Utilisation target | **≤ 70%** of measured replica capacity, because queueing delay climbs steeply past roughly **70–80%** (rule of thumb) |
| Availability | **99.9%** of requests complete or fail explicitly; none vanish |
| Failover | Losing one GPU loses no un-streamed request; losing one zone keeps service at reduced headroom |
| Fairness | No tenant above its quota can raise another tenant's p95 |
| Goodput | Requests per second that finish inside the SLO, reported next to raw throughput |

> **TTFT** = how long until the first word appears. **TPOT** = how fast the rest streams once started.

### Two definitions to say plainly

- **Goodput** counts only requests that finish within their objective.
  - Raw throughput can rise while goodput falls.
  - That means the fleet does more paid work that **arrives too late to matter**.
- **The 70% utilisation ceiling** is a planning rule that leaves room for bursts and failures.
  - Where tail latency climbs depends on how variable service times are.
  - **Measure the real curve** before trusting the rule.

### Every must-have gets an owner

| Requirement | Primary component(s) |
|---|---|
| Accept and validate requests | API gateway, tokenizer service |
| Batch onto GPUs | Per-replica scheduler with continuous batching |
| Route to a GPU with capacity | Router plus capacity registry |
| Deliver to the right caller | Response demultiplexer keyed by request ID, streaming layer |
| Survive GPU failure | Health checker, router eviction, retry with a budget |
| Reject excess load | Admission controller, bounded queues |
| Fairness | Per-tenant token buckets at admission |

> **Spoken answer (source's short form):** "Functionally, admit, place on a replica with KV room, batch, stream, cancel, fail loud. Non-functionally, TTFT and TPOT SLOs, no lost streams, and tenant fairness. The model only does prefill and decode."

---

## 3. Calculate Compute, Concurrency and Memory Separately

- **GPU count is the answer, never the method.**
- The method: requests → **token work** → **replicas**.
  - A **replica** is one copy of the model serving traffic; here, one GPU.

### The general single-rate formula (source's air-gapped design chapter)

`Replicas = ⌈ (QPS × Tokens_request) / (TokensPerSecond_replica × UtilizationTarget) ⌉`

- **The chapter's warning:**
  - GPU count without throughput → you miss the **bottleneck**.
  - Memory without throughput → you miss the **placement constraint**.
- Prefill and decode run at very different rates, so this case **prices each phase separately**.
- **Three independent checks:** compute, slots and memory.

### Why the rates need H100-class hardware

- Assumptions: an illustrative **8B-class model** on one **80 GB H100-class** GPU.
- **Prefill is compute-bound.**
  - A forward pass costs roughly **2 FLOPs per parameter per token** → about **16 GFLOP** a token for 8B.
  - **20,000 input tokens/s** → about **320 TFLOP/s** before attention overhead.
  - That's about **a third** of an H100 SXM's dense BF16 peak of roughly **989 TFLOP/s**.
  - It's slightly above an A100's **312 TFLOP/s** peak, so **an A100 can't reach this prefill rate**. The numbers don't transfer to older hardware.

| Assumption | Value |
|---|---|
| Prefill rate per replica (assumed, H100-class) | **20,000** input tokens/s |
| Decode rate per replica | **2,500** output tokens/s aggregate, at ~**64** concurrent sequences |
| Anchor request | **1,000** input, **250** output tokens |
| Peak arrival | **1,000 rps** |
| Utilisation target | **70%** |

### Check one: compute

1. `1,000 ÷ 20,000 + 250 ÷ 2,500 = 0.05 + 0.10 = 0.15` replica-seconds per request.
2. `× 1,000 rps` = **150** replicas of pure work.
3. `÷ 0.70` = **214.3** → plan on about **214** (**215** if you round strictly up).
- **Decode is 0.10 of the 0.15**, two-thirds of the bill, so **output length is the biggest cost lever**.

### Check two: slots, by Little's Law

> **Little's Law** = work in flight = arrival rate × time in the system.

1. Each sequence streams at `2,500 ÷ 64 ≈ 39` tokens/s, roughly **26 ms** a token.
2. **Decode is usually memory-bandwidth-bound**, not compute-bound.
   - Each step reads the **16 GB** of weights plus the batch's KV: about **10 GB** for 64 anchor sequences (KV deep dive).
   - At an H100 SXM's **3.35 TB/s**, that's at least about **8 ms** a step.
   - So **26 ms** a token is **deliberately conservative**: room for scheduling, prefill interference and kernel overhead.
3. A request lives about **0.5 s** to first token + `250 × 26 ms ≈ 6.4 s` → about **7 s** total.
4. `1,000 rps × 7 s` ≈ **7,000** sequences in flight.
5. `7,000 ÷ 64` slots a replica → about **110** replicas' worth of slots.

### Take the larger number

- Compute says **214**; slots say **110**. **Compute binds.**
- Provision about **214**, then add **N+1 per zone**, so losing a GPU or a zone doesn't breach targets.
- **Say both checks aloud:** a reviewer trusts the number that survived two independent methods.

### Check three: memory

- The KV cache grows with every token. The KV deep dive does this model's arithmetic.
- The source borrows the air-gapped design's **replica budget** to show the **shape** of the check:

| Budget line | Size |
|---|---|
| Quantised weights | **12 GB** |
| Runtime overhead | **2 GB** |
| KV cache and activations | **6 GB** |
| Batch buffers and fragmentation slack | **2 GB** |
| **Total** | roughly **22 GB**: too tight for a **24 GB** card even when compute fits |

- **Treat it as the shape, not this model's numbers.**
  - Its 6 GB KV line would hold **fewer than 40** of this case's 1,250-token sequences at **128 KiB** a token.
  - The KV deep dive's figures (16 GB fp16 weights + about 10 GB for 64 sequences) fit an 80 GB card with room to spare.
- **The same design's rule:** if the replica count exceeds the hardware pool, **challenge the request profile** rather than ask for more GPUs.

### The caveat

- All three results move with the real model, hardware, batch occupancy and token distributions.
- They're **a way to reason in the room, not a purchase order**.

> **Soundbite:** "0.15 replica-seconds a request, about 214 replicas at 70%, cross-checked at about 110 by Little's Law, so compute binds."

---

## 4. Admit Globally, Route by Capacity, Batch Locally

### Model vs code

- **The LLM does:** prefill and token-by-token decode.
- **Code owns:** request identity, quotas, admission, placement, scheduling policy, health, the retry budget and response routing.

### The organising rule: admit → route → batch per GPU

- **Admission and routing are global and hold no GPU state.**
  - Admission keeps per-tenant token buckets and queue depth.
  - Routing reads the capacity registry.
  - Neither knows which KV blocks a replica has free **right now**.
- **Batching is local**, because only the replica can see its own memory.
  - **Replica-local memory checks have final authority** over whether a sequence fits.

### The request path, step by step (Figure 2)

1. **Gateway:** authenticates, assigns a request ID, validates limits and **tokenises on CPU**. Token work is known before any GPU time is spent.
2. **Admission:** charges the tenant's token bucket by **estimated tokens** and places the request in a **bounded priority queue**.
   - When the objective can't be met, it signals at once: **429 with Retry-After**, or **deferral to a batch tier**.
3. **Router:** samples healthy replicas using **free KV blocks, queue length and shared-prefix warmth**.
   - The chosen replica does the **final capacity check**, which stops several routers herding onto one replica from stale registry data.
4. **Replica scheduler:** adds waiting sequences and removes finished ones **at each decode step**.
   - **Chunked prefill** stops a long incoming prompt from stalling running streams.
5. **GPU:** runs prefill and decode while **paged KV blocks** are allocated on demand.
6. **Demux:** tokens are matched to callers **by request ID**, detokenised and streamed.
7. **Health probes** evict sick replicas.
   - Unstreamed requests may retry under a budget.
   - After partial output, the product either **resumes by re-prefilling** (with caveats) or returns an **explicit partial error**.
8. **Disconnect or stop** cancels the sequence and **frees its KV**. Rollouts **drain** replicas and **canary** new versions rather than dropping active requests.

<!-- DIAGRAM:walkthrough START -->
```mermaid
flowchart LR
  C[Client] --> G[Gateway: auth, validate, CPU tokenise, request ID]
  G --> A{Admission: tenant token bucket + bounded queue}
  A -- over limit --> R429[429 / 503 + Retry-After or batch tier]
  A -- admitted --> RT[Router: free KV, queue, prefix affinity]
  REG[(Capacity registry)] --> RT
  RT --> S{Replica scheduler: final KV check, continuous batch}
  S -- does not fit --> RT
  S --> GPU[GPU: chunked prefill, decode, paged KV]
  GPU --> D[Demux by request_id, detokenise]
  D --> ST[SSE token stream]
  ST -. disconnect .-> X[Cancel sequence, free KV]
  GPU -. heartbeat ~1 s .-> REG
  H[Health checker] -. evict / drain .-> REG
```
<!-- DIAGRAM:walkthrough END -->

### The other views the source draws

| Figure | What it adds |
|---|---|
| **Figure 3: request path in detail** | **Power-of-two choice** with prefix affinity at the router, the **429 or batch-defer** exit at admission, a **disconnect that frees the KV slot immediately**, SSE stream back to the client |
| **Figure 4: capacity and health loop** | Replica **heartbeats about every 1 s** fill a registry of free KV blocks, waiting, running and health; a **three-layer health checker** (liveness, readiness, 1-token probe) evicts or drains |
| **Figure 5: the whole system** | **Control plane** at the left (model registry, autoscaler, tenant quotas, drain-and-canary); **two replicas** heartbeating to one capacity registry; the full path with its **429 and cancel** exits |

### The control plane

- Versions the **model registry**, tenant quotas, routing and health policy, and SLO targets.
- Runs **drain-and-canary** rollouts.
- The **autoscaler uses queue depth and KV use, not CPU**.
- The service reports **TTFT, TPOT, queue wait vs service time, goodput, KV use and errors**.

### Thirteen components

- **Closed** = refuses rather than guesses. **Degrades** = keeps serving with less.

| # | Component | Responsibility | Fails how |
|---|---|---|---|
| 01 | **Gateway** | Authenticates, validates, assigns `request_id`, tokenizes | **Closed:** bad request rejected before any GPU work |
| 02 | **Tokenizer** | Text to token IDs on CPU; counts tokens for admission | **Degrades:** add CPU replicas; never on the GPU hot path |
| 03 | **Admission controller** | Per-tenant token buckets weighted by estimated tokens; bounded queue | **Closed:** 429 with Retry-After, never an unbounded wait |
| 04 | **Router** | Picks a replica by free capacity, with prefix affinity | **Degrades:** least-loaded fallback if the affinity target is hot |
| 05 | **Capacity registry** | Each replica's free KV blocks, queue and running count | **Degrades:** stale data tolerated by random-two choice plus replica-side check |
| 06 | **Replica scheduler** | Continuous batching: admits and evicts sequences every decode step | **Degrades:** preempts lowest priority when KV is full |
| 07 | **GPU worker** | Prefill and decode on a paged KV pool | **Fails:** evicted by health checker, work rerouted |
| 08 | **Health checker** | Liveness, readiness and a one-token synthetic probe | **Closed:** an unready replica gets no traffic |
| 09 | **Demultiplexer** | Returns each sequence's tokens to its caller by `request_id` | **Closed:** an unmatched ID is dropped and logged, never misdelivered |
| 10 | **Detokenizer and post-processor** | Incremental text, stop sequences, safety or schema checks | **Degrades:** skip optional checks, never required ones |
| 11 | **Streaming layer** | SSE or websocket, flushes per token | **Degrades:** fall back to whole response |
| 12 | **Autoscaler** | Scales on queue depth and KV use, not CPU | **Degrades:** headroom absorbs the minutes a new replica often takes to provision and load |
| 13 | **Rollout controller** | Drains a replica before upgrade; canaries a new model version | **Closed:** a failing canary stops the rollout |

### Three boundaries to point at

1. **Admission is the only place load is refused**, so no downstream queue grows without limit.
2. **The router decides where a request runs, never how**, because only the replica sees its memory.
3. **The request ID is the thread through everything**, so a response can never reach the wrong caller.

> **Soundbite:** "Admit globally, route by capacity, batch locally: only the replica sees its memory, so it has the final say."

---

## 5. Tokenise at the Edge and Stream Back by Request ID

### Tokenise at the gateway

- Tokenisation is **CPU work**. On the GPU's request thread it steals time from the most expensive machine in the building.
- **Tokenising early buys three things:**
  1. Admission charges a tenant by **real tokens**, not request count.
  2. The router **estimates KV memory** before picking a replica.
  3. A malformed or oversized prompt **fails before it reaches a queue**.
- **Cap input length at the gateway** with a clear error: one **100,000-token** prompt can monopolise a replica's prefill.

### Detokenise incrementally

- Some tokens are **partial characters**, so the streaming layer **buffers until a complete character exists**.
- **Stop sequences are checked on assembled text**, not on tokens, for the same reason.

### Streaming changes perceived latency, not total latency

- A user reading the first sentence after **500 ms** experiences a fast system, even if the answer takes **seven seconds**.
- Stream over **server-sent events (SSE)** or a **websocket**, flushing per token.
- **Watch for buffering proxies:** one buffering hop turns streaming back into a seven-second wait.
- **Report TTFT and TPOT as separate objectives**, because they break for different reasons.

### Cancellation is a cost control

- If any hop fails to pass the disconnect on, the sequence **keeps decoding**, burning GPU time on tokens nobody reads.
- **The source's references show both halves:**
  - vLLM's server **aborts a request when the client disconnects**.
  - A reported vLLM issue shows the abort **breaking when middleware fails to forward the disconnect**.
- **Propagate the disconnect through every hop** to the scheduler, which evicts the sequence and frees its KV blocks at the next step.
- **Test the middleware** rather than assuming it.

> **Soundbite:** "Streaming changes perceived latency, not total latency; one buffering proxy undoes it."

---

## 6. Batch at the Iteration That Can Release Work

- A GPU is efficient only when it **multiplies many rows at once**, so batching is the whole point.
- The design question: **when does a batch form and when does it end?**

| Strategy | How a batch forms | How it ends | Right for |
|---|---|---|---|
| **Static** | Wait for N requests | When the **longest sequence** finishes | Fixed-shape offline work only |
| **Dynamic** | Flush at N requests or after a max wait, such as **10 ms** | When the batch's forward pass finishes | Fixed-shape models: embeddings, classifiers, rerankers |
| **Continuous (iteration-level)** | New sequences join at **every decode step** | Each sequence **leaves the moment it finishes** | Generative LLMs with variable output length |

### Static fails generative traffic

- A batch finishes only when its longest member finishes.
- **Example:** a **10-token** answer batched with a **1,000-token** answer is done after 10 steps, and its slot **sits idle for the remaining 990**.

### Dynamic suits fixed-shape models

- Flushes when full or when the oldest request has waited a max time, such as **10 ms**.
- Every item takes **one forward pass**, so nobody waits for a longer neighbour.

### Continuous schedules every decode step

- Every iteration the scheduler **removes finished sequences** and **admits waiting ones** into the freed slots.
- **Same pair:** the 10-token answer leaves after step 10; a waiting request takes its slot at **step 11** while the long answer keeps decoding.

### Prefill complicates it: chunked prefill

- A long prompt's prefill can **stall every decoding sequence** for **tens of milliseconds**, seen as a per-token latency spike.
- **Split long prefills into chunks** and interleave them with decode steps.
- **The trade:** a little first-token time for the new request, against smooth streaming for everyone else.
- Say it aloud: it's the same **throughput-versus-latency tension** the case opened with.

### Batch size is a knob, not a constant

- Larger batches **raise throughput** and **raise per-token latency**.
- Tune against the **TPOT objective and goodput**, not the largest raw token-throughput number.
- Let the scheduler **cap concurrency** when per-token latency drifts up.

> **Soundbite:** "Static batches wait for the longest output; continuous batches release each sequence the step it finishes."

---

## 7. Route by Free Memory and Refuse Overload Early

### Why not round-robin

- Round-robin assumes every request costs the same. **Here none do.**
- Long and short prompts land on the same GPU in turn, and the **long ones pile up**.

### "Which GPU has capacity?" → a capacity registry

- Each replica publishes on a **heartbeat of about one second**, and **piggybacks it on every response**:
  - Free KV blocks
  - Sequences running
  - Sequences waiting
  - Health
- The router scores a replica by **free KV left after reserving the new request's estimated tokens**. Queue length breaks ties.

### Power of two choices

- Registry data is **always slightly stale**.
- If every router picks the single best replica, they all pick the same one and **herd onto it**.
- **Instead:** sample **two replicas at random** and send to the better.
  - Spreads load almost as well as perfect knowledge and **tolerates stale data**.
- **The replica makes the final check:** if it can't fit the request, it **rejects quickly** and the router tries its next choice.

### Prefix affinity

- Hash the prompt's **shared prefix** (such as a system prompt) to a preferred replica, so its cached prefix blocks get reused.
- **Override affinity when that replica is hot.** A cache hit isn't worth a queue.

### Admission decides how much work gets in

- **An unbounded queue** turns overload into latency for everyone, then **timeouts for everyone**. Refuse early and explicitly.
- Each tenant holds a **token bucket charged by estimated tokens**, not request count, so one tenant's long prompts can't starve another's short ones.
- The queue behind it is **bounded**.

| Condition | Response | Why |
|---|---|---|
| Tenant over its own budget | **429 Too Many Requests** | The tenant exceeded its quota |
| Shared queue full | **503 Service Unavailable** with Retry-After | More accurate: the caller did nothing wrong |

- **Both** tell well-behaved clients when to come back.

### The bound follows from Little's Law

- `queue wait = queue length ÷ drain rate`.
- A queue deeper than the latency objective allows **only serves requests that already failed their objective**.
- Those requests **consume GPU time and still arrive late**.

### Backpressure flows upstream

**replicas signal saturation via the registry → router stops sending → admission tightens → gateway rejects**

- **Shed by priority:** interactive traffic stays; offline traffic moves to a **batch tier**.
- The **Observability and Production Diagnosis** case answers its provider-limits scenario the same way.
- The **High-Volume Batch Inference Pipeline** case applies it at batch scale: **admission control belongs before the quota breach, not after**.
- **Measure queue wait separately from service time**, or peak overload looks like a slow model.

> **Soundbite:** "Route by free KV with two random choices; refuse overload at admission with 429 or 503 and Retry-After."

---

## 8. Recover a Failed Worker Without Amplifying Failure

- A GPU fails in ways **a process check can't see**: the process stays alive while the device throws memory errors or **hangs mid-kernel**.
- **Three health-check layers**, each answering a different question:

| Check | Question it answers | Action on failure |
|---|---|---|
| **Liveness** | Is the process running? | Restart the process |
| **Readiness** | Is the model loaded and the scheduler accepting? | Remove from the registry; send no traffic |
| **Deep probe** | Can it generate one token inside, say, **200 ms**? | Drain and evict; alert on repeated failure |

### Recovery depends on what the caller has seen

- A failed replica **takes its KV cache with it**, so in-flight sequences can't simply continue elsewhere.

| Caller has seen | Action | Caveat |
|---|---|---|
| **No token streamed** | Retry from scratch on another replica | Caller sees only extra latency |
| **Tokens streamed** | **Re-prefill** the original prompt plus emitted tokens on a new replica and continue, if the product's continuation contract allows | **Greedy** decoding: very likely to match, **not guaranteed** (batch size and GPU kernels change floating-point results). **Sampling:** text may diverge |
| **Tokens streamed, no continuation contract** | **Explicit error carrying the partial output** | The honest alternative; the product decides which |

### Retries need a budget

- When a zone degrades, **naive retries multiply load just as capacity drops**: a **retry storm**.
- **Cap retries** at a fixed share of traffic, such as **10%**, with **jittered backoff**.
- **Key them by request ID**, so a duplicate is detected rather than re-run.
- Keep **N+1 headroom per zone** and **fail over between zones at the router**.

### Headroom, not autoscaling, absorbs a sudden loss

- A new GPU replica often takes **minutes** to provision, pull its image and load weights.
- The source's references: **weight loading alone can take seconds** with a fast streamer; **provisioning is what takes minutes**.
- **Upgrades follow the same logic:** drain before upgrading, canary the new version, **stop the rollout when the canary fails**.

> **Soundbite:** "Unstreamed work retries under a budget; streamed work needs an explicit continuation or partial-error contract."

---

## 9. Prove the Design With the Actual Traffic

- The replica count is **arithmetic on assumed rates**. The design isn't finished until a **load test with the real model** confirms it.

### Load-test

- [ ] The actual prompt and output **distributions**
- [ ] **Long-prefill interference**
- [ ] **Stale capacity heartbeats**
- [ ] **Overload**
- [ ] **Cancellation**
- [ ] Loss of **a worker** and of **a zone**

### Track

| Metric group | What to track |
|---|---|
| Latency | p50 and p95 **TTFT** and **TPOT** |
| Queueing | **Queue wait** and **service time**, separately |
| Throughput | **Prefill** and **decode** throughput |
| Memory | **Prefix-cache hit rate**, **KV occupancy** and **preemptions** |
| Contracts | **Cancellation delay**, **explicit failures** |
| Outcome | **Goodput** |

### The falsifying metric

- **Goodput** is the number that would prove the design wrong.
- **If throughput rises while goodput falls**, the fleet is finishing more work too late.

> **Soundbite:** "If throughput rises while goodput falls, the fleet is finishing more work too late."

---

## Quick Recall: Lines to Say in the Interview

- "A GPU is a stateful server with a memory budget."
- "Prefill sets first-token time, decode sets streaming speed, and the KV cache decides how many requests fit."
- "First token under 500 ms at p95 at 1,000 rps is a constraint; 'fast' is a preference."
- "0.15 replica-seconds, about 214 replicas at 70%; Little's Law says about 110, so compute binds."
- "Admission is the only place load is refused."
- "The router decides where, never how; the replica has the final KV check."
- "Two random choices tolerate stale registry data; round-robin ignores memory."
- "Retries are capped at about 10% of traffic and keyed by request ID."
- "Goodput, not raw throughput, proves the design."
