# Consumer-Scale Chat Service — Quick Review (Interview Format)

> **One sentence:** admit safely, assemble bounded user-scoped context, stream from continuously batched pools, persist partial answers and cancel abandoned work.

## 30-Second Cheat Sheet

- **Ask first:** consumer or API, DAU and turns, tiers, history and memory, files and tools, serve or train.
- **The model is stateless; the product is not.** Store every turn, send only summary, recent turns and relevant memory.
- **Assumed sizing:** 100M DAU → ≈ 35K/s peak → ≈ **280K open streams** → ≈ **2,800 replicas** before token and KV checks.
- **A rate limit decides whether; a fair queue decides when.**
- **Byte-exact stable prefix + warm replica** save input prefill; a **model cascade may lose that cache**.
- **Streaming improves perceived latency; cancellation saves actual GPU cost.**
- **User scope comes from authentication** at every store and retrieval boundary.
- **Measure** first-token latency, fairness, isolation and cost per user, and **gate every prompt change**.

---

## 1. Recall the turn and its limits

### Ask first

1. **Consumer or API?**
2. **Daily active users and turns?**
3. **Tiers?**
4. **History and memory?**
5. **Files and tools?**
6. **Serve or train models?**

### The whiteboard path

**client → regional gateway (auth, quota, input moderation) → conversation store → bounded context → tier and task router → fair queue → LLM pool → output moderation → SSE stream with partial persistence**

- **Disconnect cancels** model and tools.
- **User scope comes from authentication** at every store and retrieval boundary.

### Assumed sizing (not production data)

| Item | Value |
|---|---|
| Daily turns | 100M DAU × ten turns = **1B a day** |
| Average rate | ≈ **11.6K/s** |
| Peak (3×) | ≈ **35K/s** |
| Input tokens at peak | **70M/s** |
| Output tokens at peak | **14M/s** |
| Open streams | Eight-second answers → about **280K** |
| Replicas | 100 streams per replica → about **2,800**, **before token-throughput and KV checks** |

### Five lines to remember

1. **The model is stateless; the product is not.** Store every turn, send only the summary, recent turns and relevant memory.
2. **A rate limit decides whether a request runs; a fair queue decides when.**
3. **A stable byte-exact prefix and a warm replica save input prefill**; a model cascade may lose that cache.
4. **Streaming improves perceived latency; cancellation saves actual GPU cost.**
5. **Sixty-second close:** "Admit safely, assemble bounded user-scoped context, stream from continuously batched pools, persist partial answers and cancel abandoned work. Measure first-token latency, fairness, isolation and cost per user."

---

## 2. Decisions and failure responses

| Area | Decision or failure response |
|---|---|
| **Clarify** | Clarify the product and **state assumptions** before drawing; the prompt gives nothing else |
| **Requirements** | Testable: first token under a stated **p95**, **zero cross-user reads**, measured moderation error rates |
| **Sizing** | The walk from daily users → open streams → replicas shows why **admission, streaming and caching are mandatory** |
| **Diagram** | One diagram shows **admit, assemble, stream, persist**, with boundaries at the **gateway, the stores and the context builder** |
| **State** | Store every message durably; send the model only a summary, recent turns and user-scoped memory. **Summaries can drop a detail.** |
| **Streaming** | Stream with **SSE**, persist partial answers, and **cancel generation and tools** when the client leaves |
| **Routing** | Route by **tier and task**, and **count the prompt cache a cascade forfeits** |
| **Admission** | A **per-user token bucket** decides admission; a **weighted fair queue per tier** decides order. **Keep your 429s separate from provider 429s.** |
| **Moderation** | Moderate **input and output**, and treat every **file and fetched page as untrusted data** |
| **Caching** | Keep the prefix **byte-stable** and each conversation on a **warm replica**, so history is a cache read |
| **Regions** | Serve per region with a **home region** for history. **Failover is cold, not closed; residency still holds.** |
| **Release** | Measure **time to first token, regenerate and abandon rates and cost per daily active user**, and **gate every prompt change** |
| **Claude wording** | The **same design**, with more time on **batching, queuing and failover** |
| **Cost pivot** | **Stable prefix, stepped summaries, short answers, route down, cancel on abandon** |

### The short spoken answer to close on

> **Spoken answer:** "I would clarify the product and request shape first, then say the model is stateless but the product is not. A regional gateway authenticates, rate-limits and moderates before GPU admission. A conversation service stores every turn and partial answer, while a context builder sends only a stable prompt prefix, summary, recent turns and user-scoped memory. A tier/task router feeds a bounded fair queue and continuously batched LLM pools. Output is moderated as it streams; disconnect cancels generation and tools. I would size from messages per second to open streams and GPU capacity, but label those figures as assumptions. The hard trade-offs are history versus token cost, cache warmth versus model routing, and fairness versus latency under overload. I would prove the design with first-token latency, abandon rate, isolation tests and cost per daily active user."

---

## Flashcard Drill

<!-- DIAGRAM:quick-review START -->
The HTML version has an interactive flashcard deck built from this page. Cards marked "added" come from the full casebook's Practice follow-ups; every other card's answer also appears in the sections above.
<!-- DIAGRAM:quick-review END -->

---

## Quick Recall: Lines to Say in the Interview

- "The model is stateless; the product is not."
- "Store every turn; send only the summary, recent turns and relevant memory."
- "1B turns a day, 35K a second at peak, about 280K open streams, about 2,800 replicas before KV checks."
- "A rate limit decides whether; a fair queue decides when."
- "A byte-exact prefix and a warm replica save prefill; a cascade may lose that cache."
- "Streaming improves perceived latency; cancellation saves actual GPU cost."
- "Keep my 429s separate from provider 429s."
- "Failover is cold, not closed; residency still holds."
- "Stable prefix, stepped summaries, short answers, route down, cancel on abandon."
