# LLM Inference Serving — Technical Deep Dives (Interview Format)

> **The goal:** the mechanisms behind follow-up questions: KV arithmetic, then the four related prompts (one GPU, 100,000 rps, a junior design review, a latency diagnosis).

## 30-Second Cheat Sheet

- **KV per token:** `2 × 32 × 8 × 128 × 2 = 131,072` bytes = **128 KiB**. Anchor sequence ~**160 MB**; **64** of them ~**10 GB**; an **8,000-token** sequence ~**1 GB**.
- **Context length divides concurrency**, so the router tracks free KV, not request counts.
- **Paged KV** in **16-token** blocks; share only identical prefixes; **preempt, never crash** when the pool fills.
- **One GPU:** size-or-timeout flush (**100** or **20 ms**), futures by request ID, queue bounded at **two batches (200)**, then **503**.
- **100,000 rps:** price the request shape first; fleets range ~**2,570** to ~**21,400** replicas. Then cells, token admission, backpressure, headroom.
- **Junior review:** lead with **static batches, the unbounded FIFO and round-robin**. Three ranked fixes, not eleven findings.
- **Latency stack:** ask **which latency** first. Frozen screen → prompt, queue, prefill. Drags → output, batch, decode. Gap at the end → post-processing.

---

## 1. KV Arithmetic, Paged Allocation and Preemption

- **The KV cache, not compute, usually caps how many sequences fit on a GPU.**
- Every token, prompt or generated, adds a **key and a value vector per layer**. They stay resident until the sequence ends.

### The assumed architecture

- These are **assumptions**. A different attention design or cache datatype changes the result.

| Input | Assumed value |
|---|---|
| Layers | **32** |
| KV heads (grouped-query attention) | **8** |
| Head dimension | **128** |
| Bytes per value (fp16) | **2** |

### Per token

`2 (keys and values) × 32 layers × 8 KV heads × 128 dimensions × 2 bytes = 131,072 bytes = 128 KiB`

> **Grouped-query attention (GQA)** = several query heads share one key-value head. That's why the count is 8, not the full number of query heads, and it shrinks the cache.

### Scale it

| Sequence | KV needed | What fits |
|---|---|---|
| Anchor: **1,250** tokens (1,000 in, 250 out) | about **160 MB** (**156 MiB**) | |
| **Sixty-four** anchor sequences | about **10 GB** | Fits beside **16 GB** of fp16 weights on an **80 GB** card |
| One **8,000-token** sequence | about **1 GB** | A ~**50 GB** KV pool holds only about **50** sequences |

- **Context length divides concurrency.** That's why the router must track **free KV**, not request counts.

### Paged allocation

- **Reserving each sequence's max length up front** wastes most of that memory, because most sequences stop early.
- **Paged attention** allocates KV in small **fixed-size blocks on demand**. vLLM's default block holds **16 tokens**.
- Blocks **need not be contiguous**, so fragmentation mostly disappears.
- Blocks **can be shared:** requests with an identical system prompt point at the same prefix blocks. That's **prefix caching** at the serving layer.
  - **Share only identical prefixes.**

### Preemption

- When the pool fills anyway, the scheduler **chooses a victim**.

| Option | How | Where |
|---|---|---|
| **Recompute** | Preempt the lowest-priority or youngest sequence; recompute its KV later | **vLLM V1's default** |
| **Swap** | Move it to CPU memory | Engines that support it (vLLM's older **V0** engine offered swap) |
| **Never** | Let an allocation failure crash the replica | Turns one long prompt into an outage for the **64** callers sharing the GPU |

- These engine behaviours are the source's captured references, **checked in September 2026**. **Confirm the block size and preemption options** of the runtime you actually deploy.

<!-- DIAGRAM:deep-dives START -->
```mermaid
sequenceDiagram
  participant R as Router
  participant S as Replica scheduler
  participant K as Paged KV pool
  participant C as Caller
  R->>S: Admitted request, ~1,250 tokens of KV
  S->>K: Allocate 16-token blocks on demand
  K-->>S: Pool full
  S->>S: Preempt lowest-priority sequence (recompute later)
  S-->>C: Tokens keep streaming; the replica does not crash
```
<!-- DIAGRAM:deep-dives END -->

> **Soundbite:** "128 KiB a token: 160 MB for the anchor, 1 GB at 8,000 tokens. Context length divides concurrency."

---

## 2. One GPU With Synchronous Callers

- **The anchor with the distribution removed:** one GPU, up to **100** inputs per batch, callers who **block** until they get an answer.
- The design shrinks to **intake → batcher → GPU → back to the right caller**.

### Trace one call

1. The HTTP handler assigns a **request ID**, parks a **future** for it and enqueues the input.
2. A batcher thread **flushes at 100 inputs** or when the oldest has waited, say, **20 ms**, so a lone request at quiet times isn't stuck waiting for company.
3. The GPU worker runs the batch.
4. The demultiplexer **resolves each future by request ID**, and the handler returns.
5. A **timeout on the future** turns a stuck batch into an error rather than a hung connection.

> **Future** = an object the handler waits on until a result is filled in.

### Say the arithmetic

| Step | Value |
|---|---|
| Full batch of 100 takes (assumed) | **200 ms** |
| Max throughput | `100 ÷ 0.2 s` = **500 rps** |
| At **400 rps** | GPU about **80%** busy, if batch time scales roughly with batch size |
| Caller latency | batching wait + queue time + 200 ms |
| Open connections (Little's Law) | `400 rps × ~0.3 s` ≈ **120**: trivial until overload, when it grows without limit |

- **Caveat:** if a smaller batch takes nearly as long as a full one, the GPU is busier than 80%. **Measure batch time against batch size** before trusting the figure.
- Queues start to form **in bursts**.

### Bound the queue

- Bound it, for example, at **two batches (200 requests)**. Beyond that, **503 with Retry-After**.
- Two batches means a new arrival waits **at most about two batch times** before its own batch runs.
- **Pick the bound from the latency callers can tolerate**; two isn't universal.

### The follow-up that changes the answer

- **Variable-length output?** A static batch of 100 finishes at its longest member.
- **Move to continuous batching, even on one GPU.** The number of devices doesn't remove the longest-sequence problem.

> **Soundbite:** "Size-or-timeout flush, futures by request ID, a queue bounded at two batches, then 503."

---

## 3. One Hundred Thousand Requests Per Second

- **At this scale the request shape decides everything.** Price it before drawing anything.
- Same replica-seconds method, same assumed rates, same **70%** target.

| Request shape | Input / output tokens | Replica-seconds each | Replicas at 100,000 rps and 70% |
|---|---|---|---|
| **Chat answer** | 1,000 / 250 | **0.15** | ~**21,400** |
| **Short completion** | 200 / 20 | **0.018** | ~**2,570** |
| **Scoring, one token out** | 500 / 1 | **0.0254** | ~**3,630** |

### Work two rows

- **Short completion:** `200 ÷ 20,000 + 20 ÷ 2,500 = 0.010 + 0.008 = 0.018`.
- **Scoring:** `500 ÷ 20,000 + 1 ÷ 2,500 = 0.025 + 0.0004 = 0.0254`.
  - It emits **one token yet costs more** than a short completion: its longer prompt makes **prefill dominate**.
- **Fleet column:** `× 100,000 ÷ 0.7`.

### Challenge the mix, not the count

- The spread is **almost an order of magnitude**: about **2,570** to about **21,400** replicas.
- **The air-gapped chapter's advice:** expect an absurd replica count from some mixes, and **challenge the mix instead of defending the count**.
- These are **planning comparisons on assumed rates, not purchase counts**.

### Four things the architecture adds

| Addition | What it does |
|---|---|
| **Cells** | Independent cells of **a few hundred replicas**, each with its own router and registry, behind a **global load balancer** across cells and regions. A bad deploy or hot tenant damages one cell, not the service |
| **Admission by tokens** | At 100,000 rps, **request counts lie**. Charge each tenant's bucket by estimated tokens; **shed lowest priority first** |
| **Backpressure across layers** | Cells report saturation upward; the global balancer **shifts traffic before a cell's queue deepens** |
| **Headroom over autoscaling** | New replicas often take **minutes** to provision and load: autoscaling follows the daily curve, **reserved headroom absorbs bursts and failures** |

- **Prefix caching and short output caps are the cheapest capacity** at this size: they cut replica-seconds per request directly.

> **Soundbite:** "What is each request? Chat and short completion differ almost tenfold in fleet size."

---

## 4. Review a Junior Design

- **Not a design question.** It hands over a design and asks what to change, so **the anchor becomes the rubric**.

### The order

1. **Open with what works.**
2. **Clarify the requirements** the design assumed.
3. **Name the top three risks by severity**, rather than every flaw you can find.

- The table is the **checklist to search with**, not the script to read aloud.

| Look for | Why it breaks | Change it to |
|---|---|---|
| **Static batches** for generative output | Short answers wait for the longest in the batch | Continuous batching |
| **Flush only when the batch is full** | At low traffic, a request waits forever for company | Size-or-timeout flush |
| **One global FIFO queue, unbounded** | Overload becomes timeouts for everyone; no fairness | Bounded per-tenant admission, 429 early |
| **Round-robin routing** | Ignores memory; long prompts pile onto one GPU | Route by free KV, power of two choices |
| **Sizing by GPU count** | No link between traffic and capacity | Token work per request, Little's Law cross-check |
| **Health check is a TCP ping** | A hung GPU stays in rotation | Readiness plus a one-token probe |
| **Unlimited retries** | Retry storm when a zone degrades | Retry budget, jitter, `request_id` dedupe |
| **No request ID through the pipeline** | Responses can reach the wrong caller | Demux by `request_id` end to end |
| **No cancellation** | Abandoned requests burn GPU time | Propagate disconnect, free KV |
| **Tokenizing on the GPU thread** | CPU work stalls the most expensive resource | Tokenize at the gateway |
| **One latency metric** | Queue wait looks like a slow model | Separate TTFT, TPOT, queue wait and service time |

> **FIFO** = first in, first out. **TCP** = the protocol that gives an ordered, reliable byte stream between two machines; a TCP ping proves the host answers, and a hung GPU still answers.

### Lead with the first three rows

- Each one **breaks the service for everyone**:
  1. **Static batches** waste most of the GPU on variable output.
  2. **An unbounded global FIFO** turns overload into universal timeouts with no fairness.
  3. **Round-robin** ignores the memory that actually limits placement.
- **Then inspect the rest:** size-only flush, weak health checks, unlimited retries, missing request IDs, no cancellation, tokenisation on the GPU thread.

### Deliver it as a conversation, not a verdict

- **Three ranked fixes**, each with the failure it prevents → shows seniority.
- **Eleven findings read aloud** → shows only that the list was memorised.

> **Soundbite:** "Three fixes, ranked: continuous batching, bounded token-weighted admission, routing by free KV."

---

## 5. Walk the Latency Stack

- The prompt asks for the **full stack**: tokenisation, network, batch size, KV cache and post-processing.
- The **Observability and Production Diagnosis** case answers it from the application's traces. **This section answers it from inside the serving layer.**
- **First ask which latency is slow:** first token, per token or total. Each points at different layers.

| Layer | Symptom | Likely cause | Check |
|---|---|---|---|
| **Tokenization** | Slow before the request reaches a queue | Long inputs tokenized on a starved CPU pool | Gateway span time; CPU saturation |
| **Network** | Slow for one region or client | Cross-region hop, TLS setup, a buffering proxy | Client-to-gateway span; TTFT by region |
| **Queue wait** | TTFT slow only at peak; p99 up, p50 flat | Utilisation past the knee | Queue wait against service time |
| **Batch size** | TPOT slow while throughput looks healthy | Batches too large for the per-token SLO | TPOT against running sequences |
| **Prefill** | TTFT slow on long prompts | Prompt growth, prefills stalling decode | TTFT by input tokens; chunked prefill on or off |
| **KV cache** | Latency spikes, preemptions | Pool full; low prefix-cache hit rate | KV use, preemption count, prefix hit rate |
| **Decode** | Starts fast, then drags | Output length grew | Output tokens per request |
| **Post-processing** | Gap after the last token | Safety filter, schema validation, detokenization | Span after final token |

> **TLS** = the encryption that protects data in transit (the S in HTTPS). **p99** = the value 99% of requests beat.

### The rule that carries most diagnoses

| What the user sees | Points at | Check |
|---|---|---|
| **Frozen screen** (slow first token) | The prompt, the queue or prefill | Client and network, CPU tokenisation, queue wait, long-prompt prefill, KV preemption |
| **Starts fast, then drags** (slow per-token) | Output length, oversized batches, decode saturation or prefill interference | Output tokens, TPOT against running sequences |
| **Gap after the last token** | Detokenisation, safety or schema post-processing, or a buffering proxy | Span after final token |

### The peak-only follow-up

- **p50 flat, p99 rising only at peak** → **queueing**.
- Separate queue wait from service time, then **tighten admission** and **shed non-interactive traffic**.
- **Changing the model doesn't fix** a buffering proxy or a starved CPU tokenizer.

> **Soundbite:** "Which latency is slow? A frozen screen and a dragging answer point at different layers."

---

## 6. References and Source Notes

- The source **fact-checked these references on 27 September 2026**.

| Reference | Claim it supports |
|---|---|
| [NVIDIA H100 datasheet](https://resources.nvidia.com/en-us-gpu-resources/h100-datasheet-24306) | The assumed 20,000 tokens/s prefill for an 8B model needs H100-class compute |
| [Hugging Face tokenizers: Decoders](https://huggingface.co/docs/tokenizers/api/decoders) | Streaming decode must buffer partial characters |
| [Agrawal et al. 2024, Sarathi-Serve](https://arxiv.org/abs/2403.02310) | A long prefill stalls co-batched decodes; chunked prefill fixes it |
| [vLLM docs: Optimization and Tuning](https://docs.vllm.ai/en/latest/configuration/optimization.html) | vLLM V1 preempts by recompute by default; chunked prefill |
| [Kwon et al. 2023, PagedAttention](https://arxiv.org/abs/2309.06180) | KV memory caps concurrency; max-length reservation wastes memory; paged, non-contiguous blocks |
| [vLLM API: CacheConfig](https://docs.vllm.ai/en/latest/api/vllm/config/cache.html) | Default KV block size of 16 tokens |
| [Mitzenmacher 2001, The Power of Two Choices in Randomized Load Balancing](https://dl.acm.org/doi/10.1109/71.963420) | Two random choices spread load almost as well as full information |
| [Mitzenmacher 2000, How Useful Is Old Information?](https://perso.ens-lyon.fr/loris.marchal/scheduling/Mitzenmacher.pdf) | Two choices tolerate stale load data |
| [Thinking Machines 2025, Defeating Nondeterminism in LLM Inference](https://thinkingmachines.ai/blog/defeating-nondeterminism-in-llm-inference/) | Greedy output can differ across batch sizes and kernels |
| [NVIDIA blog: Reducing cold-start latency with Run:ai Model Streamer](https://developer.nvidia.com/blog/reducing-cold-start-latency-for-llm-inference-with-nvidia-runai-model-streamer) | Weight loading alone can take seconds; provisioning is what takes minutes |
| [Azure SDK blog: Load models up to 6x faster with Run:ai Model Streamer](https://devblogs.microsoft.com/azure-sdk/eliminate-llm-cold-starts-load-models-up-to-6x-faster-with-azure-blob-storage-and-runai-model-streamer/) | Faster weight streaming for cold starts |
| [vLLM docs: OpenAI-compatible server](https://docs.vllm.ai/en/stable/serving/openai_compatible_server/) | The engine aborts a request when the client disconnects |
| [vLLM issue #10087](https://github.com/vllm-project/vllm/issues/10087) | The abort breaks when middleware fails to pass the disconnect on |

### Where the design comes from

- **General serving practice:** continuous batching, paged attention and the engines that use them.
- **The site's air-gapped design case:** the replica memory budget and sizing formula.
- **The site's cost and latency material:** the prefill, decode, Little's Law and goodput arithmetic.
- **Internal companion notes** not part of the captured page:
  - An **additions file**: the two phases, Little's Law, the utilisation knee, goodput and cancellation.
  - A **decomposition-questions file**: "which latency is slow?".
  - A **cost-drivers file**: cold starts.
  - Their claims are kept where the page stated them; **the notes themselves couldn't be checked**.
- **Hardware figures:** peak BF16 compute and memory bandwidth from NVIDIA's [H100](https://www.nvidia.com/en-us/data-center/h100/) and [A100](https://www.nvidia.com/en-us/data-center/a100/) specifications.
- **Status codes:** [RFC 6585, section 4](https://www.rfc-editor.org/rfc/rfc6585#section-4) and [RFC 9110, section 15.6.4](https://www.rfc-editor.org/rfc/rfc9110#name-503-service-unavailable).

---

## Quick Recall: Lines to Say in the Interview

- "131,072 bytes, 128 KiB a token, with eight KV heads under grouped-query attention."
- "An 8,000-token context needs about 1 GB, so a 50 GB pool holds about 50 sequences."
- "Paged KV in 16-token blocks; share only identical prefixes."
- "When the pool fills, preempt and recompute; never crash the replica for 64 callers."
- "One GPU: 100 inputs or 20 ms, a queue of two batches, then 503 with Retry-After."
- "Scoring emits one token yet costs more than a short completion, because prefill dominates."
- "Challenge the request mix instead of defending the replica count."
- "Lead the review with static batches, the unbounded FIFO and round-robin."
- "p50 flat and p99 up only at peak means queueing, not a slow model."
