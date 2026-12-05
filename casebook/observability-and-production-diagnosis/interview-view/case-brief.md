# Observability and Production Diagnosis — Case Brief (Interview Format)

> **The case in one line:** trace every "slow and sometimes wrong" complaint to the hop that caused it, without turning telemetry into a second copy of customer data.

## 30-Second Cheat Sheet

- **The complaint:** users of a customer-facing AI app say it is **slow and sometimes wrong**.
- **The job:** trace each complaint to the step behind it: a slow search, a model that ignored good evidence, a failing tool call or a backed-up queue.
- **The hard part, privacy:** the evidence lives in the same requests that carry **prompts, documents and identifiers**.
- **The shape:** one **correlation ID** per request, **structured spans** through retrieval, model and tools, exported **asynchronously**, **redacted before storage** and **sampled toward errors and slow traces**.
- **Access:** authorised support sees **only its own tenant**.
- **Diagnosis runs top down:** user outcome → slow or failing span → retrieved evidence compared with the answer.
- **The dangerous constraint:** telemetry never stores raw prompts, documents or secrets, and support never reads another tenant's data.

---

## 1. Find the hop behind "slow and sometimes wrong"

### The problem

- Users of a customer-facing AI application say it is **slow and sometimes wrong**.
- The team must trace each complaint to the step that caused it:
  - A slow search.
  - A model that ignored good evidence.
  - A failing tool call.
  - A queue that backed up.
- **The difficulty is privacy.** The evidence that explains a failure lives in the same requests that carry customer prompts, documents and identifiers.
- The telemetry **must not become a second copy** of that data.

### The terms that carry the whole case

| Term | Meaning |
|---|---|
| **Telemetry** | The operational data a system emits about itself: timings, error codes, counts and outcome labels |
| **Span** | One timed record of one step, such as "retrieval took 1.2 seconds and returned 3 documents" |
| **Trace** | The set of spans for one request, linked together |
| **Correlation ID** | One identifier attached to a request on arrival and carried through every service, queue and integration. It lets us join spans from different systems into one trace. |
| **Tenant** | One customer organisation on a shared platform. Acme and Globex are two tenants; neither may see the other's data. |
| **p95 / p99** | The response times that 95% and 99% of requests beat. They describe the slow tail that averages hide. |
| **RAG** | Retrieval-augmented generation: fetch relevant documents first, then have the model answer only from them. A wrong answer can start in the search step or in the model. |

### The design in brief

- Every request gets a **correlation ID** and **structured spans** through retrieval, model and tools.
- Spans leave the request path **asynchronously**.
- They are **redacted before storage**.
- They are **sampled so errors and slow traces are kept**.
- **Authorised support staff see only their own tenant.**
- **Diagnosis runs from the complaint down:** the user's outcome first, then the slow or failing span, then the retrieved evidence compared with the answer.

### The core idea as a flow

**user complaint → correlated trace (via its correlation ID) → did retrieval find good evidence?**

- **No** → the fault is **upstream in retrieval**. Changing the model will not help.
- **Yes, but the answer contradicts it** → fix the **model or the prompt**.
- **Both look right** → the remaining suspects are **tool calls and latency**.

- The figure is the whole method in one path.

---

## 2. Follow one request: Acme's German refund flow

**The request:** an Acme user asks the assistant about a refund in German.

1. **Correlation ID at authentication.** The request gets its ID together with its tenant, Acme.
2. **Each hop records its time and outcome:** retrieval, model call and tool call.
   - The **raw prompt is not recorded** by default.
3. **A classifier redacts sensitive values before anything is stored.**
   - Kept: "Retrieval 1.2s, 3 docs".
   - Not kept: a full **SSN** (social security number, the United States personal identity number).
4. **Tenant-scoped support.** When the user complains, support staff working for Acme open **Acme's traces only**.
   - A level-one (**L1**) support agent cannot open Globex tickets "to help debug".
5. **The trace separates cases that look identical to the user:**
   - A slow **first token** versus a slow **last sentence**.
   - An **empty retrieval** versus a **made-up answer** versus a tool returning **HTTP 500**.
6. **Errors and outliers are always kept.** Most successful, ordinary traffic is **sampled**: only a fraction of it is stored.

- **The loop:** trace the path, hide the secrets, find the hop.
- **Throughout, telemetry must not stall the user.**

---

## 3. What you need to design

### The slice

- **One correlation ID through the AI path**, redacted spans and tenant-scoped debugging.
- It is one slice of a larger product and **adds no product feature**.

### The dangerous constraint

- Telemetry must **never store raw prompts, documents or secrets**.
- It must **never let support read another tenant's data**.

### By the end you should be able to

- Explain the system **at interview depth**, starting from that constraint.
- Answer follow-ups on:
  - Redaction
  - Sampling
  - Root-cause method
  - Failure policy
  - The two production incidents
  - Rollout

### Who it's for

- **Forward Deployed, solutions and applied-AI** engineering interviews.
- Especially a **production operations round** that asks you to debug a live large language model (**LLM**) application, or handle a **latency or cost incident**.

### What it assumes you know

- Distributed tracing
- Percentile latency
- RAG pipelines
- Multi-tenant access control

### The related prompts the same traces answer

Each reads the anchor's spans at a different depth.

| Related case | Shared foundation | What changes |
|---|---|---|
| **Latency spike** | Correlated stage spans | Diagnose stacked retrieval, reranker, queue and provider delays |
| **Cost spike** | Versioned request and token metadata | Find prompt expansion, model-route change and unsafe cache-key regression |
| **Latency questions** | Per-hop timing | Separate application queueing from inference prefill and decode |
| **Poor RAG quality** | Retrieval and answer evidence | Separate retrieval, synthesis, prompt, output and user-experience faults |
| **Cost/latency pivots** | Tenant/workflow attribution | Apply measure → route → bound → cache safely |

### How the sections divide the work

- **Design walkthrough:** the answer you would give in the room. Work through it first.
- **Technical deep dives:** the mechanisms, both incidents in full and the neighbouring prompts.
- **Practice** (in the full casebook): rebuild the design from a blank page and rehearse every source question and pivot card.
- **Quick review:** the one-page recall sheet for the night before.

---

## Quick Recall: Lines to Say in the Interview

- "Slow and sometimes wrong: I need to find the hop, not add more logging."
- "One correlation ID from authentication through every service, queue and integration."
- "Retrieval 1.2 seconds, 3 docs is kept; the SSN is not."
- "Spans leave asynchronously, are redacted before storage and sampled toward errors and slow traces."
- "Acme's support sees Acme's traces only; L1 can't open Globex tickets to help debug."
- "If retrieval found nothing good, changing the model won't help."
- "Trace the path, hide the secrets, find the hop, and never stall the user."
