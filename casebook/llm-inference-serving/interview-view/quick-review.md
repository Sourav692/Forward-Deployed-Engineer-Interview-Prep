# LLM Inference Serving — Quick Review (Interview Format)

> **One sentence:** tokenize and admit before GPU work, route by free KV, schedule continuously, stream by request ID, cancel abandoned work and handle GPU failure with a bounded, honest retry policy.

## 30-Second Cheat Sheet

- **Ask first:** tokens in and out at p50 and p95, interactive or batch, TTFT or TPOT, variable output, peak and tenants, the **mid-stream failure contract**.
- **The path:** gateway → token-weighted bounded admission → router by free KV → continuous batch → prefill and decode on paged KV → demux by ID → stream.
- **The anchor sum:** **0.15** replica-seconds → ~**214** replicas at 70%; ~**7,000** streams ÷ **64** slots ≈ **110**, so **compute binds**.
- **KV:** ~**128 KiB** a token → ~**160 MB** an anchor sequence, ~**1 GB** at **8,000** tokens.
- **Placement:** KV memory, not request count.
- **Failure:** unstreamed → retry under a budget; streamed → explicit continuation or partial error.
- **Overload:** refuse early with bounded queues; optimise **goodput**, not raw throughput.
- **All rates are illustrative H100-class assumptions**, not benchmarks.

---

## 1. Ask First and Draw the Path

### Ask first

1. **Input and output tokens** at p50 and p95?
2. **Interactive or batch?**
3. Is the target **TTFT** (time to first token) or **TPOT** (time per output token)?
4. Does **output length vary**?
5. **Peak rate, tenants and priorities?**
6. What's the **contract after a mid-stream failure**?

### The whiteboard path

**gateway tokenises and assigns an ID → token-weighted bounded admission → router by free KV → replica continuous batch → LLM prefill and decode on paged KV → demultiplex by ID → stream**

- **Health checks** evict sick GPUs.
- **A disconnect** cancels the sequence and **frees its KV**.

---

## 2. Recall the Arithmetic and Five Rules

### The assumed anchor arithmetic

| Item | Value |
|---|---|
| Replica-seconds per request | `1,000/20,000 + 250/2,500` = **0.15** |
| Compute-bound fleet | `1,000 rps × 0.15 ÷ 0.70` ≈ **214** replicas |
| Slot-bound fleet | about **7,000** in-flight streams ÷ **64** slots ≈ **110** replicas |
| Which binds | **Compute** |
| KV per token | about **128 KiB** |
| KV per anchor sequence | about **160 MB** |
| KV at **8,000** tokens | about **1 GB** |

- **The rates are illustrative H100-class assumptions, not benchmarks.**

### Five rules

1. **Prefill sets TTFT**; **decode sets TPOT** and total time.
2. **Static** generative batches wait for the longest output; **continuous** batches release finished sequences.
3. **KV memory, not request count**, decides GPU placement.
4. **Unstreamed** failed requests retry under a budget; **streamed** ones need an explicit continuation or partial-error contract.
5. **Refuse early** with bounded queues, and optimise **goodput, not raw throughput**.

---

## 3. Recall the Variants and Close

| Variant | What to say |
|---|---|
| **One GPU** | Size-or-timeout batch of **100**, request-ID futures, a queue bounded at about **two batches** |
| **100,000 rps** | **Price the request shape first**, then independent cells, token admission and global backpressure |
| **Junior-design review** | Lead with **static batches, the unbounded FIFO and round-robin routing** |
| **Latency diagnosis** | **Ask which latency first**, then split queue and prefill from decode and post-processing |
| **Cost** | **Measure, route, bound, cache safely**, proven by **goodput per GPU-hour** |

> **Sixty-second close:** "Tokenize and admit before GPU work, route by free KV, schedule continuously, stream by request ID, cancel abandoned work and handle GPU failure with a bounded, honest retry policy."

---

## Flashcard Drill

<!-- DIAGRAM:quick-review START -->
The HTML version has an interactive flashcard deck built from this page. Every card marked "page" has its answer in the sections above; cards marked "added" come from the full casebook's Practice self-checks.
<!-- DIAGRAM:quick-review END -->

---

## Quick Recall: Lines to Say in the Interview

- "Which latency matters: first token, per token or total?"
- "What does the caller see if a GPU dies mid-stream?"
- "0.15 replica-seconds, about 214 replicas; about 110 by slots, so compute binds."
- "128 KiB a token: 160 MB for the anchor, 1 GB at 8,000 tokens."
- "KV memory, not request count, decides placement."
- "Continuous batches release each sequence the step it finishes."
- "Refuse early with bounded queues; optimise goodput, not raw throughput."
- "Cost is measure, route, bound, cache safely, proven by goodput per GPU-hour."
