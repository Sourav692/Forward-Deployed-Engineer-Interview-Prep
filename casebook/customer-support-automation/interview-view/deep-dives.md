# Customer Support Automation — Technical Deep Dives (Interview Format)

> **What this part covers:** the mechanisms behind the design. How state is stored, how writes stay safe, how security is layered, how it scales, two variants of the same system, and six concrete implementations.

## 30-Second Cheat Sheet

- **Three records run the workflow:** `Case`, `ProposedAction`, `Handoff`.
- **Optimistic concurrency:** every write carries the version it expects, so the machine never overwrites a human's newer decision.
- **Idempotency on every write:** a retried request returns the **same** result, never a duplicate case or payment.
- **A timeout means "unknown outcome"**, not "try again". Check the ledger first.
- **Security is a chain of four links:** untrusted text, least-privilege tools, identity before account tools, immutable audit.
- **Contain the blast radius** by tenant, region, workflow and dependency.
- **Scale by partitioning**, not by adding servers: stateless services, partitioned RAG, a safe FAQ cache, async actions.
- **Variants change one thing:** multi-tenant adds a **tenant predicate everywhere**. ITSM adds **change control**.

---

## 1. Durable Case State and Write Contracts

### The three records

| Record | Fields | Job |
|---|---|---|
| **Case** | `id, customer_id, channel, intent, risk, state, version` | The live object. Kept hot while the support window is open. |
| **ProposedAction** | `id, case_id, tool, args_hash, decision` | The proposed or executed step. **Immutable** once its outcome is recorded. |
| **Handoff** | `case_id, summary, evidence_refs, attempted_actions` | What a human gets when the machine stops. Makes the agent faster and safer. |

### Case lifecycle

`new` → `triaged` → `waiting_approval` → `escalated` → `resolved`

### Optimistic concurrency (the `version` field)

- A write says **"I expect version N"**.
- If a human already changed the case, the version no longer matches and the write **fails cleanly**.
- **Why:** the machine never silently overwrites a human's newer decision.

### `args_hash` explained simply

- A hash of the action's arguments.
- **Spots duplicate requests** without storing raw sensitive values.
- **Caveat:** hashing low-entropy values (short IDs, small amounts) doesn't make them anonymous. Keep sensitive arguments only under the data policy.

### What the Handoff also carries

- Identity status
- Checks that ran
- Error codes
- The **precise stop reason**

### The API: small and boring

| Endpoint | Purpose |
|---|---|
| `POST /v1/support/messages` | New customer message → create or update a case |
| `POST /v1/cases/{id}/actions` | Propose or run an action |
| `POST /v1/cases/{id}/escalate` | Hand off to a human |
| `POST /v1/cases/{id}/quality-review` | Record a QA outcome |

**Every request:**

- Is **authenticated** and **tenant-scoped**.
- **Validates** its schema.
- Defines **idempotency** for every write.

**Versioning:**

- Payload schemas and API contracts are versioned **separately from risk policy**.
- A case written at an old version stays readable after the policy engine learns a new risk label.

**Error codes:**

- **409 Conflict:** the state transition is no longer allowed.
- **422 Unprocessable:** typed validation failed.

### Drill 1: duplicate message

1. Client sends `POST /v1/support/messages` with `Idempotency-Key: msg_9f1c`.
2. The server creates `case_123`, but the **response times out**.
3. Client **retries** with the same key.
4. Server returns the **same `case_123`**. It does **not** create `case_124`.
5. Logs: "duplicate deduplicated at the write boundary".

First (and repeated) response:

```json
{"case_id": "case_123", "state": "triaged", "risk": "medium", "next_action": "draft_for_agent"}
```

### Drill 2: refund timeout

- A timeout is an **unknown outcome**, not permission to pay again.
- Check the **action record or ledger**.
- Then **confirm**, **keep pending** or **escalate**.

<!-- DIAGRAM:deep-dives START -->
```mermaid
sequenceDiagram
  participant C as Client
  participant API
  participant DB as Case store
  C->>API: POST /messages (Idempotency-Key msg_9f1c)
  API->>DB: create case_123
  API--xC: response times out
  C->>API: retry, same key
  API->>DB: key seen → return case_123
  API->>C: case_123 (no case_124)
```
<!-- DIAGRAM:deep-dives END -->

### Ordering and sync vs async

- **Order queues** by conversation, customer or account ID, so retries don't reorder replies or handoffs.
- **Acknowledgement ≠ completion.**
  - A refund or shipping investigation may continue in the background.
  - Tell the customer it was **submitted** until authoritative completion arrives.

> **Soundbite:** "Every write is idempotent and versioned. A retry returns the same case, and a timeout triggers reconciliation, never a second payment."

---

## 2. Security as a Chain, and Containing the Blast Radius

### Identity first

- **"The customer sounds right" is not authentication.**
- Billing, PII, address changes, password resets and account access all need identity confirmed through the **approved path** first.
- Verification returns an **assurance level**. The gateway checks it on **every action**.
- Pre-authenticated FAQ traffic stays in a limited generic mode with **no account tools at all**.

### The four links in the chain

**1. Untrusted text**

- Customer text can carry:
  - Prompt injection
  - Malformed account numbers
  - Copied ticket history
  - Hostile instructions or social engineering
- Customer messages, retrieved articles and old tickets go in the **message channel**, never treated as privileged instructions.
- The model **can still propose a malicious tool call** after reading injected text.
- The **gateway rejects it** unless independently authenticated scope, validated arguments and current policy allow it.
- **Key point:** separating channels helps interpretation but **does not enforce authorisation**.

**2. Least-privilege tools**

- Tools are scoped **per workflow**.
- An order-status assistant **never** gets refund, cancellation or payment-history power.
- Credentials are scoped the same way.

**3. Identity before account tools**

- As above.

**4. Immutable audit**

- Who requested the action
- Which **model version** suggested it
- Which **tool** ran
- Which **fields** were validated
- Which **policy version** was in force
- Whether a **human reviewed or overrode** it
- The evidence **survives the incident**.

> **Why a chain:** any single control can fail. Permissions live in retrieval **and** tool execution, even when the prompt also states them.

### Blast radius in four layers

| Contain by | So that… |
|---|---|
| **Tenant** | One bad policy prompt doesn't break support for every customer |
| **Region** | A queue outage doesn't corrupt the global audit log |
| **Workflow** | A refund-tool failure doesn't affect FAQs |
| **Dependency** | A language-routing outage doesn't take down ticketing or audit |

- **Allowed adaptations:** ingress sheds enrichment, retrieval narrows to a safe mode, the human queue prioritises by risk.
- **Never allowed:** stale account facts becoming fresh promises.

### Confident wrong policy answer: what to do

**Ask three questions first, before patching the wording:**

1. Was any **irreversible action** taken?
2. Was a customer sent down a **harmful path**?
3. Can we **preserve** the raw prompt, model output and policy version?

**Then:**

- Stop automated delivery.
- Keep the evidence.
- Hand off.
- Add the failure to **regression tests**.
- Fix **retrieval, versioning and validation** before touching the model.

---

## 3. Scaling from a Support Pilot to Global Traffic

> **Units warning:** this is the separate consumer scenario of **1M → 10M conversations a day**. Don't mix it with the 2M-tickets-a-month example.

### Seven scaling moves

1. **Stateless services:** gateways, orchestrators and model routing behind load balancers, each scaling on its own.
2. **Partitioned RAG:** split by product, region, language and business unit. Not one search over everything.
3. **Semantic FAQ cache** after the intent classifier:
   - "What is your return policy?" → served from cache, never reaches the orchestrator.
   - "Where is my order?" → needs live customer data. **Never** served from another customer's answer.
   - Cache keys include **tenant, permission and content version**.
   - **Never cached:** identity, account status, authorisation decisions, money state.
4. **Async workflows** for refunds, warranty cancellations and shipping investigations.
5. **Rate limits** per user, tenant and tool, plus **circuit breakers** on dependencies.
6. **Enterprise identity on every tool call** (OAuth, RBAC or ABAC, with audit).
   - The LLM **never bypasses** application authorisation.
   - Business systems stay the source of truth.
7. **Model routing by task.**

> **RBAC** = role-based access control. **ABAC** = attribute-based access control.

### Going global

- **Regional** gateways and orchestrators.
- Indexes **partitioned by geography** where data residency requires it.
- **Active-active** stateless services.
- Separate **online answers** from **offline summaries**.
- Isolate **human escalation** from **routine classification**, so a surge in one doesn't starve the other.

---

## 4. Multi-Tenant Support and IT Service Management

The same pipeline, two more forms. **Each changes one thing.**

### Variant A: multi-tenant SaaS support

**What changes:** tenant isolation becomes the dangerous constraint.

- The agent handles a tenant-specific question using that tenant's entitlements, configuration and logs.
- It must **never expose another tenant's data**.
- **The fix:** a **tenant predicate on every retrieval and every tool call**, carried through cache keys and logs too.

**Records that gate visibility:**

| Record | Fields |
|---|---|
| **Tenant** | `id, plan, region, data_residency, features` |
| **Entitlement** | `tenant_id, feature, limits` |
| **RetrievalACL** | `tenant_id, role, doc_id` (ACL = who may see a document) |

**Red-team targets:**

- Cross-tenant leakage
- Wrong entitlement advice
- Exposed internal logs
- Credits issued without approval

**Release gate:**

- An ACL red-team suite asks the same question as users from different tenants and roles.
- **Zero permission violations** is required to release.

### Variant B: ServiceNow-style IT service management (ITSM)

**What changes:** change control and the CMDB.

**The flow:**

1. New ticket arrives.
2. Classify **category and priority**.
3. Retrieve the KB article or runbook.
4. Ask the requester for **missing information**.
5. Draft a response.
6. Propose an **assignment group**.
7. Perform workflow actions **only within policy**.

**Records that make every decision explainable:**

| Record | Fields |
|---|---|
| **Ticket** | `id, requester, category, priority, description, status, assignment_group` |
| **Asset** (from the CMDB) | `ci_id, owner, service, criticality` |
| **KBArticle** | `id, category, validity, approval_status` |
| **AssignmentRule** | `id, condition, group, confidence` |
| **WorkflowAction** | `id, ticket_id, action, approval_required, executed_by` |

> **CMDB** = configuration management database: the IT inventory of services, owners and dependencies.

**Risks:**

- Wrong priority or assignment group
- Tickets closed incorrectly
- Unauthorised access changes
- Leaked requester PII
- Injection in the ticket description

**ITIL change control (mention once):**

- Proposed configuration changes go through the customer's **existing change process**.
- The agent **prepares the change record**. It doesn't bypass approval.
- Reading the CMDB for context is a **separate authorised lookup**.

---

## 5. Six Implementation Examples, with Local Thresholds

> **Use these when the interviewer asks "how exactly?"** Each adds one implementation detail. They are examples, not required choices, and their numbers belong to their own scenarios.

### Quick comparison

| # | Example | Framework area | The one detail to remember |
|---|---|---|---|
| 1 | Multilingual ticket triage | LangChain foundations | Router with a **required default arm**; latency budget split per step |
| 2 | Human-gated ticket agent | LangGraph fundamentals | **Interrupt inside the risky tool**, durable checkpointer |
| 3 | Agentic RAG support assistant | RAG and retrieval | Two indexes, **hybrid BM25 + vectors**, 400 ms retrieval budget |
| 4 | Fragmented, growing KB | Advanced RAG | **CRAG over Self-RAG**, per-source α, cross-encoder rerank |
| 5 | Travel-booking agent | Agents | Supervisor + **one write-capable specialist**, refund amount by pure logic |
| 6 | Growing KB, parent docs | Parent-document retrieval | **Small child chunks match, large parents give context** |

### 1. Multilingual ticket triage (LangChain foundations)

- **Pipeline:** detect language → classify intent → route → draft → translate back.
- The framework brings batching, streaming and retries.
- **Routing:**
  - Branch with named intents and a **required default arm**.
  - An unrecognised class never falls through silently.
  - An unknown language is never dropped.
- **Example latency budget (p95 < 3 s):**

| Step | Budget |
|---|---|
| Language detection | ~200 ms |
| Classification | ~300 ms |
| Streamed draft | ~1.5 s |
| Back-translation | ~500 ms |
| **Total** | **~2.5 s** |

- That's an **allocation to verify**, not a measurement.
- **Bounded retries** on every LLM step.
- **Fallback provider for the classifier**: it must never strand a ticket.

### 2. Human-gated ticket agent (LangGraph fundamentals)

- **Structured output:** `{category, risk_level}`.
- **The interrupt lives inside the refund or deletion tool**, not before the whole turn.
  - Read-only lookups never pause.
  - Only the irreversible action does.
- **Durable Postgres checkpointer** keyed on ticket ID → a pod restart resumes mid-approval.
- **Idempotency key:**
  - `ticket_id + action_type` works **only** if a ticket allows one action of that type.
  - For multiple partial refunds, store a **distinct logical-operation ID** with the approved argument hash.
  - Reuse that ID on retries. **Reject changed arguments** under it.
- **Parallel reads** (order history, account status, prior tickets) are fine.
- **A failed graph step doesn't undo external calls already made.** Reconcile and keep writes idempotent.
- **After an interrupt, the node restarts from the top.** Put the payment **after** approval and protect it against replay.
- **Self-correction loop:** max **three** iterations, then escalate.
- **Below the confidence threshold:** human review by default.

### 3. Agentic RAG support assistant (RAG and retrieval)

- **Two separate indexes:** product docs and runbooks.
- **Hybrid search:** BM25 lexical + vectors, so an **exact error code** still surfaces.
- **Cheap semantic router** chooses the index without an LLM call.
- **Retrieve 20 per source** concurrently.
- **Rerank to 5** only when the top scores are close.
- **Hard 400 ms retrieval budget.** Fall back to whichever source answered in time.
- **Prompt rules:**
  - Cite which source each claim came from.
  - Say "I don't have that in my docs" below the relevance threshold.
- **Weekly recall@k** on a labelled set from real tickets **gates any retrieval change**.

### 4. Fragmented, growing knowledge base (advanced RAG)

- **Three sources:**
  - 5,000-article wiki
  - Ticket history with exact error codes
  - Release notes with version numbers
- Grows ~50 items/day. Target **p95 < 1.5 s**.
- **Hybrid search per source**, with the lexical/vector weight **α tuned separately**.
  - Tickets skew token-heavy. Wiki articles skew semantic.
- **CRAG, not Self-RAG:**
  - **CRAG** (corrective RAG) grades retrieval and falls back.
  - Chosen because the real failure is **coverage gaps for new error codes**, not hallucination.
- **Below threshold:** log for a human. **Don't** search the public web.
- **Cross-encoder reranks the fused top 20.** An LLM judge would eat most of the budget.
- **Incremental appends** with a `source` metadata field. No nightly reindex.
- **Live fallback rate = the coverage-gap signal.**

### 5. Travel-booking support agent (agents)

- **Supervisor + three specialists:**

| Specialist | Power |
|---|---|
| `booking_lookup` | Read-only |
| `policy_qa` | RAG, no side-effect tools |
| `change_or_cancel` | **Only agent with write access** |

- Every routing decision is logged **in one place**.
- **Refund amount is computed by pure logic**, not by the model.
- **Over $200 → interrupt** before the refund tool (the mock's threshold, not universal).
- **Refund is idempotent** on booking ID + request ID.
- **Memory:**
  - Thread state → durable checkpointer, one thread per conversation.
  - Cross-session customer memory → separate store, read once at thread start.
- **Limits:** hard cap of **15 steps** plus a **per-conversation cost ceiling** → forces resolution or handoff.
- **Retry policy applies to the booking API**, not to LLM calls.
- A malformed tool call **re-plans through the supervisor**.
- "What's your baggage allowance?" **never enters the agent**. It's a direct lookup wired as a workflow.

### 6. Growing KB with parent-document retrieval

- **Child chunks (~400 chars)** match support phrasing closely.
- **Parent chunks (~2,000 chars)** supply context and cap the worst-case prompt.
- These are LangChain's example sizes. **Tune on your data.**
- **One Postgres** for vectors and documents. Add an **HNSW index** once exact scans eat the latency budget.
- **Daily 20-article job** writes idempotently, keyed on `hash(article ID + last-modified)`.
- **Latency budget (p95 < 2 s), dominated by streamed generation:**

| Step | Budget |
|---|---|
| Query embedding | 100–150 ms |
| Vector search (50,000 vectors) | 50–100 ms (generous; HNSW is often a few ms) |
| Document fetch | 20–50 ms |
| Streamed generation | ~1.5 s |

- **Final k = 3 or 4.**
- Below the similarity threshold: **"I don't have a confident answer."**
- Real index latency depends on data and hardware.

> **HNSW** = hierarchical navigable small-world: a fast approximate nearest-neighbour index.

---

## 6. References and Source Boundaries

### Two recovery facts to remember

- **Graph recovery doesn't undo remote side effects.**
- **A resumed interrupted node can run again.**
- Check backend idempotency-key scope and retention for **the payment provider you actually use**.

### How to treat the numbers

- Intercom's **76% Fin resolution rate** is **vendor-reported context**, not a promise or launch gate.
- Framework paths and chunk sizes are **historical implementation references**, not current guarantees.
- References were checked on **27 September 2026**.

### Reference list

| Reference | What it supports |
|---|---|
| Intercom blog: *From resolutions to outcomes* | Vendor-reported 76% resolution rate and deflection range |
| LangGraph docs: *Interrupts* | Interrupt inside the tool; durable checkpointer resuming by thread ID |
| LangGraph docs: *Use the graph API* | Parallel branches in a superstep succeed or fail together |
| Yan et al. 2024, *Corrective RAG* | CRAG retrieval grading with fallback |
| Asai et al. 2023, *Self-RAG* | Trained self-critique (the alternative to CRAG) |
| Sentence-Transformers: *Retrieve & Re-Rank* | Cross-encoder reranking of a small candidate set |
| pgvector README | Exact search by default, HNSW index option |
| LangChain `ParentDocumentRetriever` source | 400 / 2,000-character example chunk sizes |
| Supabase: *pgvector v0.5.0 HNSW* | HNSW query latency at small scale |

---

## Quick Recall: Lines to Say in the Interview

- "Writes carry an expected version, so the machine never overwrites a human."
- "Same idempotency key, same case. A retry never creates case_124."
- "A timeout is an unknown outcome. Reconcile against the ledger before anything else."
- "Channel separation helps interpretation. The gateway enforces authorisation."
- "Contain the blast radius by tenant, region, workflow and dependency."
- "Cache the return policy, never the order status or the identity."
- "Multi-tenant means a tenant predicate on every retrieval, tool call, cache key and log."
- "Put the interrupt inside the risky tool, and the payment after approval."
- "CRAG over Self-RAG when the failure is coverage gaps, not hallucination."
