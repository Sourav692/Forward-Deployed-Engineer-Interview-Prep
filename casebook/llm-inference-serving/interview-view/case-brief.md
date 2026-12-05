# LLM Inference Serving — Case Brief (Interview Format)

> **The case in one line:** batch LLM requests onto stateful GPUs, pick the GPU that has KV memory for the next request, and keep serving when a GPU dies mid-stream.

## 30-Second Cheat Sheet

- **The prompt:** an end-to-end system that **batches LLM requests onto GPUs**, decides **which GPU has capacity** and **survives a GPU failure**.
- **How it's graded:** as a **distributed-systems** question about queues, batches, load balancing, health checks and **backpressure**.
- **The hard part:** each GPU is a **stateful server with a fixed memory budget**, not an interchangeable worker.
- **Two phases:** **prefill** sets time to first token (TTFT); **decode** sets time per output token (TPOT) and total duration.
- **The KV cache** grows with every token, so **KV memory, not request count**, decides where a request can run.
- **The tension:** a bigger batch buys throughput, and every request in it pays in latency.
- **The core idea:** admit before the GPU, place by free KV, batch continuously, stream by request ID.
- **Every capacity number is a constructed example**, not a benchmark. Say so in the room.

---

## 1. Batch Language-Model Requests on Stateful GPUs

### What the interviewer asks

- An end-to-end system that **batches large language model (LLM) requests onto GPUs**.
- It decides **which GPU has capacity** for the next request.
- It **keeps working when a GPU fails**.
- It sounds like an AI question. It is graded as a **distributed-systems** question: queues, batches, load balancing, health checks and backpressure.

> **Backpressure** = pushing "slow down" signals back toward the caller.

### Why it's hard: the GPU holds state

- Each GPU is a **stateful server with a fixed memory budget**, not an interchangeable worker.
- A model generates text in **two phases**:

| Term | Meaning |
|---|---|
| **Prefill** | Reads the whole prompt in one parallel pass and produces the first output token. Sets **time to first token (TTFT)**. |
| **Decode** | Produces one token per step. Sets **time per output token (TPOT)** and total duration. |
| **KV (key-value) cache** | The attention keys and values the GPU keeps for every token a sequence has seen. Grows with every token until the sequence ends. |
| **Backpressure** | "Slow down" signals pushed back toward the caller. |

- **Request count says little about load.** KV memory decides where a request can run.

### The one tension

- A **bigger batch buys throughput**.
- **Every request inside it pays** for that throughput in latency.

### The core idea (Figure 1 as a flow)

**tokenise and assign an ID → queue has room? → route by free KV → batch continuously → stream by request ID**

- **Queue full** → refuse early ("retry later") instead of letting the request wait.
- That early refusal is the one branch that matters most.

### Trace one request

1. A caller sends a **1,000-token prompt** and asks for a streamed answer.
2. The **gateway** counts its tokens on CPU and gives it a **request ID**.
3. **Admission** checks two things:
   - The caller's tenant has **token budget**.
   - The **bounded queue** has room.
   - If not, the caller gets an immediate **"retry later"**, not a **seven-second** wait that times out.
4. An admitted request goes to a GPU with enough free KV for about **1,250 tokens**.
5. That GPU's **scheduler** slots it into the running batch at the **next decode step**.
6. Each generated token travels back to the caller, **matched by its request ID**.

### The caveat to say aloud

- Every capacity number in this case is a **constructed example, not a benchmark** of a real engine.

> **Soundbite (source's line):** "I would replace these with a load test of the actual model."

---

## 2. The Anchor Prompt and Four Related Prompts

- **Five interview prompts share one foundation.**
- The anchor asks for the whole batching system. The other four **shrink, scale, critique or debug** it.
- Understand the anchor and you can answer all five.

| Case | Shared foundation | What changes | Where it's taught |
|---|---|---|---|
| **Batching system (anchor):** end-to-end batching for LLM queries, with "which GPU has capacity?" and "how do you handle failover?" | Admission → capacity-aware routing → local scheduler → streamed result | Balanced interactive service with failover | Design walkthrough, cost pivot (full casebook) |
| **One GPU, up to 100 synchronous inputs per batch** | Same request IDs and batching | Size-or-time flush, futures and one bounded queue | Deep dive: One GPU with synchronous callers |
| **Token-generation service at 100,000 requests/s** | Same token-work method | Independent cells, global backpressure, large reserved headroom | Deep dive: One hundred thousand requests per second |
| **Review a junior developer's batching design** | Same invariants | Rank flaws: static generative batches, unbounded FIFO, round-robin routing | Deep dive: Review a junior design |
| **Diagnose high latency in an LLM inference pipeline** | Same spans | Diagnose tokenization, network, queue, prefill, KV, decode, post-processing | Deep dive: Walk the latency stack |

### Where the prompts come from

- The source labels the first four as **Anthropic prompts**.
- It labels the latency prompt as an **OpenAI favourite**.
- The latency walk is shared with the **Observability and Production Diagnosis** case.

### Who it's for

- Engineers preparing for **Forward Deployed, solutions or applied-AI** rounds.
- Especially rounds about **LLM serving, request batching or GPU capacity**.

### What it assumes you know

- How a **transformer generates tokens**
- Basic **GPU memory**
- Queueing with **Little's Law**
- **Load balancing**

### The dangerous constraint

- **KV memory, not request count, decides placement.**
- **A GPU can fail mid-stream.**

### By the end you should be able to

- Explain the system **end to end**, starting from that constraint.
- Answer follow-ups on:
  - Prefill and decode capacity
  - Continuous batching
  - KV budgeting
  - Routing and failover
  - Backpressure
  - Latency diagnosis
  - Cost

### Scope

- The case **serves an existing model**. It does not train one.

### How the sections divide the work

- **Design walkthrough:** the interview answer, in order.
- **Technical deep dives:** KV arithmetic and the four related prompts.
- **Practice** (full casebook): self-checks, the 45-minute plan and the cost pivot.
- **Quick review:** the card for the night before.

---

## Quick Recall: Lines to Say in the Interview

- "This is a distributed-systems question about queues, batches and backpressure."
- "A GPU is a stateful server with a memory budget, not an interchangeable worker."
- "Prefill sets first-token time; decode sets streaming speed."
- "KV memory, not request count, decides where a request can run."
- "A bigger batch buys throughput, and every request in it pays in latency."
- "A full queue refuses early instead of a seven-second wait that times out."
- "I would replace these numbers with a load test of the actual model."
