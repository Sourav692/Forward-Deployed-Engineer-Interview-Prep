# Stage 1: Build the MVP

Alice, a procurement analyst in Tenant A, wants to draft a supplier email from text she provides and reopen the saved answer later. This stage builds that one request path. Document search, background jobs and separate services come later, when a requirement calls for them.

This is an educational design for a hypothetical customer. Every workload, latency, quota, retention and token figure below is an illustrative assumption. The executable lab runs a real local slice with fixture identity and a deterministic model. It does not deploy an enterprise service or call a hosted model.

The stage follows five learning phases: understand the problem, learn and design, observe and experiment, think like a Staff engineer, then validate and carry forward.

Before this lesson, read the [Stage 0 overview](../00-enterprise-overview/guide.html) for the complete customer journey and target architecture. Then return here to build the first saved-draft path.

## 1. Understand the Problem

**In this part:** what Alice needs, the five promises the design must keep, what this stage teaches, and the first way the obvious design fails.

### 1. Before This Stage

No system exists yet. There is no previous stage to inherit, no benchmark and no identity integration. Alice copies text into an unmanaged drafting tool and saves the result by hand. That workflow is a hypothetical starting point, not observed customer research.

```mermaid
flowchart LR
    U[Enterprise User: Alice, Tenant A] --> R[Requirement: draft and reopen supplier email]
    R --> N[No API, model adapter, or request store exists]
```

Before diagram. Text alternative: Alice has a requirement; the platform has no implemented components.

The smallest useful outcome has four properties:

- A trusted identity says the caller is Alice.
- A server sends approved text to a model.
- The server saves the completed answer before it reports success.
- A later read returns only Alice's own saved request.

### 2. The Customer Contract

Start with what Alice does with the answer. She reviews the email and sends it herself. The application never sends messages or makes procurement decisions. It has no internal document connectors, so it must not claim to answer from company policy or cite sources it cannot see.

Each moment in Alice's workflow maps to one engineering idea. Learn the consequence first, then the name:

| Supplier-email moment | Name for the idea | Guarantee and limit |
| --- | --- | --- |
| Alice proves which account she uses; Bob still cannot open her saved draft | Authentication identifies the caller; authorisation checks access | Trusted code checks tenant and user on every history read; model text cannot grant access |
| Alice is willing to wait about five seconds for a saved draft | Service-level objective (SLO) | A measured target for a defined request population; a fast example does not prove it |
| Saving the answer and its completed label must agree | Database transaction | Local changes commit together or roll back; the separate provider is not inside that transaction |
| Alice double-clicks Submit after a network pause | Idempotency | Reusing the same scoped key can return the existing result; it does not guarantee one provider execution after every possible crash |
| Alice sees "saved" and expects to reopen the answer | Acknowledgement boundary | Report completion after the answer commit; partial or unsaved text is not a completed saved draft |

The requirements turn those moments into testable criteria:

| Requirement | Illustrative acceptance criterion | Design consequence |
| --- | --- | --- |
| Draft from supplied text | One authenticated POST returns an answer and request ID | Synchronous API with a model adapter |
| Reopen a draft | A committed completed answer can be read by its owner | Durable relational request history |
| Isolate history | Tenant B cannot list or fetch Tenant A requests | Trusted tenant/user predicates on every read |
| Stay responsive | Healthy pilot p95 below five seconds | Deadline hierarchy and measured latency breakdown |
| Bound spending | Expected 1,200 input and at most 300 output tokens | Provider token limits and usage counters in the real integration |
| Protect supplied text | Only approved non-sensitive pilot text; credentials stay on server | Explicit provider boundary, no prompt/token logging |
| Retain briefly | Proposed 30-day history policy | Deletion/backup policy must be implemented before a real pilot |

**The five-second target.** It is a proposed SLO, not something this lesson has proved. The p95, or 95th percentile, is the latency that 95% of measured requests meet. The service-level indicator (SLI) behind it is the time from server receipt to final response, for valid authorised draft requests, with timeouts counted as failures. Track the rejection rate separately, so rejecting requests cannot make latency look healthy. Also measure user-side latency, to catch network delay the server cannot see.

**The scope.** One active pilot user sends 200 requests during an eight-hour workday, with a brief peak of 0.5 requests per second. Tenant B is a negative-test fixture, not a second launched customer. Before a real pilot, confirm demand, how the provider handles text, the deployment region and identity requirements.

**Go deeper:** [Define working with SLIs and SLOs](https://forwarddeployedprep.com/learn/production-ai/observability-and-diagnosis/define-working-with-slis-and-slos) shows how to choose the request population and window. [Requirements you can test](https://forwarddeployedprep.com/learn/forward-deployed/requirements-and-solution-design/requirements-you-can-test) practises turning a customer outcome into acceptance criteria like the table above.

### 3. Learning Contract

| Taught at mapped depth | Depth | What you should be able to do |
| --- | --- | --- |
| 1.1 Requirements and architecture methodology | D3 | Turn user outcomes into boundaries, alternatives, and failure tests |
| 1.2 Estimation and capacity planning | D3 | Compute demand and identify which limit the units describe |
| 2.1 Networking fundamentals | D2 | Locate DNS, connection, TLS, and HTTP failures on the path |
| 2.2 APIs and streaming protocols | D3 | Build/debug a request contract and defend JSON versus streaming |
| 6.1 Database architecture | D2 | Explain keys, indexes, transactions, and the external-call gap |
| 7.1 End-to-end AI application design | D3 | Implement the representative auth-to-model-to-history slice |

Those six rows are the whole first-teaching assignment for Stage 1. "Taught at mapped depth" describes the lesson and its exercises. Learner mastery still needs the exit gates. Stage 1 revisits no modules.

D3 means you can explain a topic, choose between designs, build a representative slice, observe its failure and fix it. D2 means you can explain and place it in the architecture, and complete a small design exercise.

Nearby concepts appear only as context here:

| Module | Treatment here | First-teaching stage and target depth |
| --- | --- | --- |
| 1.3 Design documentation and communication | Context only: use an ADR, without teaching a documentation portfolio | Stage 12, D3 |
| 2.3 Gateway and service communication | Context only: name an ingress role; do not teach service-to-service architecture | Stage 6, D3 |
| 13.1 Identity and access control | Context only: trusted caller scope and fixture checks | Stage 6, D3 |
| 4.3 Background execution systems | Deferred: no durable jobs or worker recovery | Stage 2, D3 |
| 8.1 Document ingestion and indexing | Deferred: supplied text only, no internal knowledge pipeline | Stage 3, D3 |

The other 50 modules keep their own first-teaching stages in the [curriculum map](../../progress/curriculum-map.json). A context-only mention does not count as coverage. [Coverage status](../../progress/coverage-status.csv) records authored checks separately from learner status.

Plan for seven to nine study hours. You need to read basic Python, JSON, SQL and HTTP. Stop at the MVP boundary: retrieval, durable workers, caches, Kubernetes, GPU hosting and tenant scheduling wait until a requirement motivates them.

### 4. First Walk Through the Failure

Suppose the server calls the model, sends Alice the text at once, and only then tries to save it. The database write fails. Alice saw a success, but when she reopens the request, nothing is there. A model response on its own breaks the customer contract.

Fix it by moving the acknowledgement boundary:

1. Insert a `processing` row and commit it.
2. Call the provider, with no database write transaction open.
3. Update the row to `completed` with its answer, and commit.
4. Only then return success.

If the final write fails, return a storage error. The earlier row may stay `processing` and need investigation.

This ordering leaves one honest gap. The provider might generate, and charge for, an answer the database never records. A database transaction cannot include an independent hosted-model API. So keep the request ID, do not retry automatically, and make the gap visible. Stage 2 strengthens job recovery. This lesson does not claim the model runs exactly once.

## 2. Learn and Design

**In this part:** the smallest architecture that keeps the contract, how identity and the network fit on the path, and the exact API and database contracts.

### 5. Choose the Smallest Architecture

| Option | Where it wins | Cost or failure boundary | Decision here |
| --- | --- | --- | --- |
| One API process, synchronous JSON, SQLite | One host, light writes, short requests, simple local learning | Host-local file, serial writes, no automatic failover | Choose for the baseline and executable slice |
| One API process with a managed relational server | Independent storage operations, backups, several app hosts | Network dependency and database administration/cost | Credible pilot alternative when durability/operations require it |
| Browser directly calls model and saves history later | Disposable personal experiments | Exposes provider credentials unless separately mediated; splits policy and persistence | Reject for the customer contract |
| Durable job API with queue and workers | Long tasks must survive worker loss | More states, delivery semantics, recovery operations | Defer until the next motivating requirement |

**SQLite** is a relational database that runs inside the application process, so the exercise needs no database server. It allows one writer at a time, which makes short transactions important. It is not evidence that several hosts could share the file safely. A real pilot also needs a durable volume and a tested restore: an ephemeral serverless file cannot hold saved history. The [SQLite isolation documentation](https://www.sqlite.org/isolation.html) describes how its writers and readers interact.

**Logical roles, one process.** The API Gateway, Identity/Policy Service and Model Gateway named below are roles inside the AI App Service. A separate deployed service for each box would add network failure paths and help nothing at this workload. Keep each role a clear boundary in the code, so a later stage can split one out with an explicit decision.

#### Checkpoint 1: Answer Before Revealing

Why is the model call outside the database write transaction? What problem would keeping that transaction open fail to solve?

<details>
<summary>Reveal the explanation after answering</summary>

<p>Keeping it open would extend database lock time while an external service responds. It would not make the hosted provider part of the local transaction. Commit the processing row first; then expose and handle the remaining external-call/commit gap.</p>

</details>

### 6. Architecture After the Change

```mermaid
flowchart LR
    C[Client: Enterprise User Alice]
    subgraph Trusted[Trusted application host]
        API[AI App Service: API Gateway ingress]
        I[Identity/Policy Service role]
        M[Model Gateway: hosted-model adapter]
        D[(Metadata DB: SQLite)]
        T[Telemetry: metadata only]
        API -->|verify identity and policy| I
        API -->|commit processing; commit completed or failed| D
        API -->|bounded generation call| M
        API -->|status, duration, request ID| T
    end
    C -->|HTTPS JSON and bearer token| API
    M -->|HTTPS; approved text and server credential| P[External hosted model]
```

After diagram. Text alternative: Client crosses the application boundary over HTTPS. The AI App Service checks trusted identity/policy, stores request state in Metadata DB, invokes the model through its adapter, and emits metadata-only telemetry. The hosted model is outside the application trust boundary. The lab replaces external identity and generation with local fixtures.

Each part has one job:

- **Client:** an API consumer. The lab builds no production web client.
- **Application:** owns request policy, response shape and persistence.
- **Model adapter:** converts to the provider's payload and translates its deadlines and errors.
- **Metadata DB:** owns request state.
- **Telemetry:** a design contract here. The lab installs no production trace or metrics exporter.

#### Identity and Tenant Scope

**Authentication** establishes who made the request. **Authorisation** decides which resources that identity may use. Take `(tenant_id, user_id)` from trusted identity, never from the request body or the model's output, and apply both fields to every history query. Return the same `404` for a missing request and for another tenant's request, so the response never confirms that someone else's request exists. This follows the server-side enforcement in the [OWASP authorisation guidance](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html).

The exercise maps the public fixture tokens `demo-a` and `demo-b` to identities. It implements no login or OAuth. In a deployment, use an identity provider and validate the token's signature or introspection result, issuer, audience, expiry and algorithm, as that provider specifies. If identity cannot be established, fail closed. Anyone holding a bearer token can use it, so protect tokens in transport and storage ([RFC 6750](https://www.rfc-editor.org/rfc/rfc6750.html)). Plain HTTP on localhost is allowed only for the fixture lab.

**Go deeper:** [Authorise every object](https://forwarddeployedprep.com/learn/engineering-foundations/apis-and-backend/authorise-every-object) works through object-level checks like the history read. [SSO, OIDC and tokens](https://forwarddeployedprep.com/learn/fde-deploying-in-the-estate/networks-and-identity/sso-oidc-and-tokens) covers the real token validation this lab replaces with fixtures.

#### Networking on This Path

In a deployment, the Client looks up the application's hostname through the domain name system (DNS). A fresh HTTP/1.1 or HTTP/2 connection sets up TCP, then transport layer security (TLS), and only then carries HTTP. Reusing a connection skips that setup. The lab runs over loopback, with no DNS lookup and no TLS. HTTP/3 is out of scope.

The application makes its own lookup and connection to the hosted provider. Give the real adapter connect, read and total deadlines: a read timeout alone may not stop a slow trickle of bytes. A DNS error, a refused connection, a TLS certificate error, an HTTP `401` and an HTTP `504` each mean a different boundary failed. Do not retry them all as if the model were slow. Check phase timings and dependency status before blaming the model.

**The deadline hierarchy.** Use these proposed budgets: provider total four seconds, app 4.5 seconds, ingress 5.5 seconds, Client six seconds. Each outer layer waits a little longer than the one inside it. Reserve time for identity and the two database transactions before you set the provider timeout. If the non-provider work runs over, shorten the provider allowance from what remains. Cancelling a local wait does not prove the provider stopped computing or billing.

### 7. API and Data Contracts

Stage 1 returns one complete JSON response. Alice needs a saved draft, and the illustrative healthy path fits inside five seconds. The application returns `201` only after it has saved the answer.

| Protocol | When to choose it | What changes in the failure contract |
| --- | --- | --- |
| Synchronous JSON over HTTP | Short, bounded request and final saved answer | One success boundary after answer commit |
| Server-sent events (SSE) | User benefits from progressive one-way text | Partial tokens can arrive before durable completion; explicit final saved event needed |
| WebSocket | Bidirectional, frequent live interaction | Connection lifecycle and application message/recovery protocol become your responsibility |

Streaming shortens the wait for the first visible text. It does not prove the final answer is saved, and it does not reduce the model's total work. If you add streaming later, separate partial content from a final saved request ID, and recover from a disconnect by reading history. [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110.html) defines HTTP request, response and status semantics. The idempotency policy below is this application's own contract.

**Go deeper:** [Build a streaming chat endpoint](https://forwarddeployedprep.com/learn/engineering-foundations/apis-and-backend/build-a-streaming-chat-endpoint) builds the SSE alternative end to end. [Define the API contract with typed schemas](https://forwarddeployedprep.com/learn/engineering-foundations/apis-and-backend/define-the-api-contract-with-typed-schemas) shows how to enforce a contract like the one below in code.

```http
POST /requests HTTP/1.1
Authorization: Bearer demo-a
Content-Type: application/json
Idempotency-Key: supplier-draft-001

{"prompt":"Draft a short email asking our supplier to confirm the delivery date."}
```

Successful response shape, with an illustrative ID:

```json
{"id":"example-request-id","status":"completed","answer":"Draft: Please confirm the supplier delivery date before replying."}
```

| Operation or condition | Result | Caller action |
| --- | --- | --- |
| New valid request | `201`, committed ID and answer | Show saved draft |
| Same key, same prompt, already completed | `200`, same saved answer | Reuse result without a new model call |
| Same key, changed prompt | `409 key_conflict` | Choose a new key for an intentionally new operation |
| Same key still processing or failed | `409` with ID and state | Inspect history; no automatic generation retry |
| Invalid identity | `401` with bearer challenge | Re-establish identity; do not call provider |
| Invalid input or JSON | `400` | Correct request; no provider call |
| Encoded body above 20,000 bytes | `413` | Reduce body; no provider call |
| POST body is not application/json | `415` | Set the correct media type; no provider call |
| Provider timeout, failed state saved | `504` with request ID | Inspect failed history; provider outcome can be uncertain |
| Database unavailable | `503` | No completed success; inspect whether earlier row exists |
| `GET /requests/<id>` | Owner gets `200`; other tenant gets `404` | Show persisted state, not guessed model progress |
| `GET /requests` | Latest 50 own request IDs and states | Reopen one by ID; pagination is deferred |

**Validation.** Check every request before creating a row or calling the model:

- The body is a JSON object of at most 20,000 encoded bytes, checked before parsing, sent as `application/json`.
- The prompt is not blank and has at most 4,000 characters, counting surrounding whitespace.
- The `Idempotency-Key` is not blank and has at most 100 characters.
- The lab's optional `mode` field accepts only `success` or `timeout`. It exists only for fault injection.
- Extra fields such as `tenant_id` never override trusted identity.

These size rules protect memory and input handling. They do not enforce a token quota.

**Idempotency.** The key names one operation, not one HTTP connection. When the network leaves the outcome uncertain, reuse the same key with the same prompt and check history. A new key deliberately allows a new provider attempt, so never turn a `503` or `504` into an automatic retry with a new key. Errors stay bounded codes: the API never returns SQL errors, prompts, credentials or provider internals.

The uniqueness key is `(tenant_id, user_id, request_key)`, so a key reused by another tenant never collides with Alice's. The lab compares prompts exactly. A real adapter must include every parameter that affects generation in that comparison. The test-only `mode` field stays outside the request's business identity.

**Go deeper:** [Idempotent writes and long-running jobs](https://forwarddeployedprep.com/learn/engineering-foundations/apis-and-backend/idempotent-writes-and-long-running-jobs) covers key scope and what happens when the work outlives the request, which Stage 2 builds on.

#### Schema and Transaction Boundaries

```sql
CREATE TABLE requests (
    id TEXT PRIMARY KEY,
    tenant_id TEXT NOT NULL,
    user_id TEXT NOT NULL,
    request_key TEXT NOT NULL,
    prompt TEXT NOT NULL,
    status TEXT NOT NULL CHECK(status IN ('processing','completed','failed')),
    answer TEXT,
    error TEXT,
    created_at REAL NOT NULL,
    UNIQUE(tenant_id, user_id, request_key)
);
CREATE INDEX history_scope ON requests(tenant_id, user_id, created_at DESC);
```

- **Primary key:** finds one request.
- **Unique constraint:** settles duplicate submissions atomically.
- **History index:** matches the two equality filters, then the sort order. An index costs extra writes and storage to save scanning on this one access path. Prove the choice with `EXPLAIN QUERY PLAN` rather than indexing every column.

Use parameterised SQL, which sends values separately from the statement. The [Python sqlite3 documentation](https://docs.python.org/3/library/sqlite3.html) explains parameter binding and transaction handling. The runnable code opens one connection per operation, keeps transactions short and always filters by tenant.

**Two transactions, none around the model.** A transaction makes a set of local changes commit or roll back together. Here the insert is one transaction and the final state change is another. Neither surrounds the external call. History reads the same database, so once the answer commits, a read sees it, with no replica lag to worry about. Durability on disk still depends on database settings, storage and operating procedures. This stage makes no replication or disaster recovery claim.

**State transitions.** The application allows only `processing → completed` and `processing → failed`. A crashed process can leave a row in `processing` forever, because this stage has no recovery worker. Treat a stale row as evidence to investigate, never as permission to repeat a charged call. Before production, add a reconciliation policy and, if needed, an explicit "unknown outcome" state.

**Go deeper:** [Transactions, locking and isolation](https://forwarddeployedprep.com/learn/engineering-foundations/sql-and-data-modelling/transactions-locking-and-isolation) explains what a transaction does and does not protect, beyond SQLite.

#### Checkpoint 2: Answer Before Revealing

What goes wrong if the API returns HTTP 201 before the answer commit? What should the same key do after a completed response is lost?

<details>
<summary>Reveal the explanation after answering</summary>

<p>An early 201 tells Alice the draft is saved when the final write could still fail. A completed duplicate with the same key and prompt should return 200 with the stored answer and no new model call. A processing or failed duplicate returns 409 for inspection.</p>

</details>

## 3. Observe and Experiment

**In this part:** one request traced step by step, the capacity and latency numbers worked before buying anything, and a lab that runs the real slice and its failures.

### 8. Trace One Request

```mermaid
sequenceDiagram
    participant C as Client
    participant A as AI App Service
    participant I as Identity/Policy role
    participant D as Metadata DB
    participant M as Model adapter
    participant P as Hosted model (stub in lab)
    C->>A: POST prompt + bearer + request key
    A->>I: Verify identity; derive tenant/user
    I-->>A: Trusted scope or reject 401
    A->>D: Insert processing row; commit
    D-->>A: Request ID durable
    A->>M: Generate within remaining budget
    M->>P: Bounded generation; no automatic retry
    alt Provider succeeds and final commit succeeds
        P-->>M: Answer
        M-->>A: Normalised answer
        A->>D: Update completed + answer; commit
        D-->>A: Committed
        A-->>C: 201 saved answer + ID
    else Provider times out
        M-->>A: ProviderTimeout
        A->>D: Update failed; commit
        A-->>C: 504 + ID if failed-state commit succeeds
    else Final storage operation fails
        D-->>A: Write/commit error
        A-->>C: 503; no completed answer acknowledgement
    end
```

Sequence diagram. Text alternative: Verify identity, commit a processing row, call the model, commit completed or failed state, then respond. If storage fails, report an error and preserve uncertainty. Invalid identity exits before persistence or generation. Duplicate keys are resolved before a new provider call.

Alice sends key `supplier-draft-001`, and her trusted scope is `(A, alice)`. The database reserves a new request ID. In the lab, the adapter returns a deterministic supplier-email draft. The completed row commits before the `201`. Alice then fetches the returned ID. Bob, with a Tenant B token, gets `404` for that ID and an empty history list.

#### Request Lifecycle: Advance One Boundary at a Time

Open the [clickable request walkthrough](guide.html#request-walkthrough). Choose success, provider timeout or final-write failure, then step through with Previous and Next, predicting the visible state before each step. The walkthrough explains the application contract. It is not an execution trace or a latency benchmark.

| Step and responsible component | Input | Output or durable state | Possible failure |
| --- | --- | --- | --- |
| 1. Client submits | Prompt, bearer token, scoped operation key | JSON request sent to API ingress | Invalid JSON, oversized body, wrong media type, or blank prompt is rejected before generation |
| 2. Identity/Policy role verifies | Bearer identity plus attempted resource | Trusted `(A, alice)` scope | Unknown identity returns 401; caller tenant claims cannot grant access |
| 3. Metadata DB inserts | Trusted scope, key, prompt, new request ID | Committed `processing` row | Insert failure returns 503; duplicate key resolves before another provider call |
| 4. Model adapter generates | Approved prompt and provider budget | Answer, or provider timeout | A timed-out wait does not prove remote work stopped; do not automatically repeat it |
| 5. Metadata DB commits final state | Answer or timeout outcome plus request ID | `completed` with answer, or `failed` with error | Final write failure leaves the earlier `processing` row and an uncertain remote outcome |
| 6. AI App Service responds to Client | Result of the final state write | 201 saved answer, 504 saved failure, or 503 storage error | A lost response requires inspection/reuse of the same key, not a blind new attempt |

The three branches end like this:

- **Success:** `completed` commits before `201`.
- **Provider timeout:** `failed` commits before `504`.
- **Final-write failure:** the row stays `processing` and the response is `503`.

The walkthrough assumes identity and the first insert succeed. Earlier failures (validation, authentication, duplicates, insert) are explained at their own steps, not as extra branches.

### 9. Work the Numbers Before Buying Capacity

Three different limits appear in these numbers. **Request rate** measures arrivals. **Concurrency** measures how much work is in flight at once. **Tokens** measure the provider's workload. The calculations assume a steady (stationary) workload, not measured latency distributions.

| Quantity | Calculation | Interpretation |
| --- | --- | --- |
| Average arrival rate | `200 / (8 × 3,600) = 0.00694 requests/s` | Workday mean hides bursts |
| Illustrative peak | `0.5 requests/s = 30 requests/min` | Must check provider RPM separately |
| Mean in-flight work at peak | `L = λW = 0.5 × 2.62 = 1.31 requests` | Little's-law estimate in a stable regime; not a safe hard concurrency limit |
| Expected tokens/request | `1,200 input + 300 output = 1,500 tokens` | Output cap does not cap arbitrary input |
| Peak token demand | `30 × 1,500 = 45,000 tokens/min` | If a provider counts combined tokens this way; confirm actual quota rules |
| Workday token demand | `200 × 1,500 = 300,000 tokens/day` | 240,000 input and 60,000 output |
| Thirty-day logical storage | `200 × 30 × 8 KiB = 46.875 MiB` | Expected row payload only; add indexes, file overhead, backups, and headroom |

**Little's law** (`L = λW`) says the average work in flight equals the arrival rate times the average time each request takes. It describes a stable average, so do not use it as a hard concurrency limit.

**Which quota binds first.** Take an illustrative quota of 60 requests per minute and 50,000 combined tokens per minute. The peak uses 50% of the request quota but 90% of the token quota, so tokens are the tighter limit. These quotas are invented for planning, not vendor limits. Variable text lengths and bursts can exceed them even when the average fits. This stage does not build admission control or fairness, which come later.

**Cost.** If input costs `p_in` per million tokens and output costs `p_out`, the expected daily model cost is `0.24 × p_in + 0.06 × p_out`. Add platform and storage cost separately. Failed or disconnected requests may still be billed. The lesson assumes no current provider price.

**Characters are not tokens.** The lab caps input at 4,000 characters as a simple body limit. Non-ASCII characters can take several UTF-8 bytes, and token counts vary by model. A real adapter needs model-specific token counting, or a conservative rejection rule, plus the provider's context and output limits. The 8 KiB row size is an average planning assumption, not a maximum.

**Go deeper:** [Capacity, latency, and cost at scale](https://forwarddeployedprep.com/learn/production-ai/scaling-and-reliability/capacity-latency-and-cost-at-scale) extends these estimates to larger workloads. Stage 4 revisits them when traffic grows.

#### Latency Budget

Take a deterministic healthy example: 50 ms network, 30 ms identity and app work, 20 ms request insert, 2,500 ms provider and 20 ms answer update. Total: `50 + 30 + 20 + 2,500 + 20 = 2,620 ms`.

The non-provider work costs 120 ms. With a 4,000 ms provider deadline, a late model gives `4,000 + 120 = 4,120 ms`, then a `504` if the failure-state write succeeds. The 4.5-second app budget leaves 380 ms spare in this example, which real scheduling, network tails, authentication and disk delay can use up. Adding up typical component times does not give a p95. Adding up component p95 values does not give the end-to-end p95 either.

### 10. Lab: Move the Deadline, Observe the Outcome

Open the [offline interactive lab](guide.html#lab). It varies provider duration (500 to 6,000 ms) and provider deadline (1,000 to 4,000 ms), with a fixed 120 ms overhead. It shows the trade-off between latency and outcome without calling a model.

The toy rule: a provider duration at or below the deadline completes, and a longer one times out. The equality case is a modelling convention. Real deadline races need margins and integration tests.

| Scenario | Duration | Deadline | Client duration | Persisted state and response |
| --- | --- | --- | --- | --- |
| Healthy default | 2,500 ms | 4,000 ms | 2,620 ms | `completed`, `201` |
| Slow dependency | 5,000 ms | 4,000 ms | 4,120 ms | `failed`, `504` |
| Tight budget | 2,500 ms | 2,000 ms | 2,120 ms | `failed`, `504` |
| Boundary convention | 4,000 ms | 4,000 ms | 4,120 ms | `completed`, `201` in this toy model |

The visual lab assumes every database operation succeeds, folds the state-write cost into the fixed overhead, and has no network variation, rate limits or retries. It cannot prove the five-second SLO. A shorter deadline can cut waiting but raises failures. It does not make the provider faster. The static cases above stay readable without JavaScript.

#### Build and Debug the Representative Slice

The [Python API](labs/mvp.py) uses the standard-library HTTP server and SQLite. Identity and the model are fixtures, but the HTTP requests and database commits are real. Read the adapter interface, the state transitions and the scoped queries before you run it. The public fixture tokens authenticate local test identities only. Do not expose this server or treat it as a production identity stack.

Run from the repository root, with Python 3.10 or newer and SQLite support:

```bash
python3 courses/staff-ai-system-design/stages/01-mvp/labs/test_mvp.py
```

In a separate terminal, use a fresh disposable database path:

```bash
python3 courses/staff-ai-system-design/stages/01-mvp/labs/mvp.py --database /tmp/stage1-demo.sqlite --port 8767
```

Send one request:

```bash
curl -i http://127.0.0.1:8767/requests \
  -H 'Authorization: Bearer demo-a' \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: supplier-draft-001' \
  --data '{"prompt":"Draft a supplier email asking for the delivery date."}'
```

What to expect:

- The first call returns `201` and an ID.
- The exact same command returns `200`, the same ID and answer, and makes no new model call.
- `GET /requests` with the same token lists Alice's history.
- `/requests/<returned-id>` with `demo-b` returns `404`.

These test tenant scope. They do not prove enterprise isolation.

Inject the representative failure with a new key:

```bash
curl -i http://127.0.0.1:8767/requests \
  -H 'Authorization: Bearer demo-a' \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: supplier-timeout-001' \
  --data '{"prompt":"Draft a supplier email.","mode":"timeout"}'
```

Expect `504 provider_timeout`. History shows `failed`, and repeating that key returns `409` with no second model call. The stub fails immediately, so the elapsed time here is not the 4,120 ms from the timing simulation.

**The external-call gap, reproduced.** The test suite also adds a SQLite trigger that rejects the final `completed` update after generation. Expect `503 storage_unavailable`, a row left in `processing`, and `409` for the same key. Inspect the row and the model call counter. Deleting the row and generating again would hide the ambiguity. Restarting the app against the same file keeps completed answers: the suite recreates the App object to check this, without claiming an abrupt power-loss test.

**Exercises.** For the D2 database exercise, run `EXPLAIN QUERY PLAN` on the scoped history query, explain why the compound index helps, and say when a managed relational database would replace the file. For the D3 extension, build a real adapter only in an approved test environment: cap tokens, enforce total deadlines, test its error mapping, and keep every ownership and idempotency test.

#### Checkpoint 3: Answer Before Revealing

Generation succeeded, the final update failed, and the row still says processing. Should you delete it and retry with a new key?

<details>
<summary>Reveal the explanation after answering</summary>

<p>No. The provider may already have generated and charged for the answer. A new key can repeat the work and hide the evidence. Keep the row, inspect storage and the request ID, and use an explicit reconciliation policy. Durable recovery is deferred to Stage 2.</p>

</details>

## 4. Think Like a Staff Engineer

**In this part:** how to tell which boundary failed from what you can observe, what to record and alert on, and five interview questions on the design.

### 11. Operations and Failure Diagnosis

| Observable signal | Likely boundary | Immediate action | Persistent fix or next check |
| --- | --- | --- | --- |
| `401`, no request row, no provider attempt | Identity verification | Check token validity and trusted issuer/audience | Repair identity configuration; never bypass scope checks |
| Provider timeouts with normal database latency | Dependency or deadline | Stop automatic retries; inspect provider outcome/latency | Revisit timeout budget and provider integration |
| `503`, provider call happened, row processing | Final storage operation | Treat outcome as unknown; inspect storage and request ID | Restore storage, reconcile row, design later recovery |
| Old processing rows after restart | Process died between commits | Check age and request traces before retry | Explicit recovery policy; durable execution in a later stage |
| Fast server timing, slow Client | DNS/connect/TLS/network | Compare phase and end-to-end timings | Connection reuse and correct timeout configuration |
| History contains another user's request | Authorisation regression | Block affected access and investigate scope | Fix trusted predicates and run negative tests before reopening |

**What to record.** Log the request ID, route, outcome and status, elapsed time, provider duration, database duration, input and output usage where available, and a protected tenant identifier. Never put bearer tokens or raw prompts and answers in ordinary logs. Count request outcomes, provider attempts, completed commits and storage failures. A gap between attempts and commits points to the external-call gap. A metrics exporter and an alerting backend are proposed operations work, not part of this lab.

**When to alert.** Alert when the timeout or error rate breaches its agreed window, and when a `processing` row is older than the client budget plus an investigation margin. Set the thresholds after measuring the pilot. This lesson invents no incident data.

**Bad release.** Stop new generation, keep the database and roll back to compatible code. A rollback cannot recover an answer that was never saved. Before a real pilot, test backups, restore, secret handling, identity, retention deletion, request size controls and real-provider deadlines.

**Go deeper:** [Logs, metrics, and traces](https://forwarddeployedprep.com/learn/production-ai/observability-and-diagnosis/logs-metrics-and-traces) covers which signal answers which question. [Backups, RTO, RPO and restore drills](https://forwarddeployedprep.com/learn/fde-deploying-in-the-estate/releases-cutover-and-recovery/backups-rto-rpo-and-restore-drills) covers the restore test this list asks for.

### 12. Staff Interview Practice

#### Why Start With One Application?

**Prompt:** A reviewer wants separate gateway, identity, model, and history microservices on day one. Defend your design.

**Spoken answer:** "The pilot needs one saved drafting flow for one active user. I keep identity policy and the model adapter as clear code boundaries inside one application. That makes the acknowledgement contract and failure trace easy to inspect. Separate services add deployments, credentials, and network failure points before we have independent scaling or ownership needs. I would split a role when its workload, team ownership, or isolation requirement justifies the operational cost."

**Trade-off:** Simpler operation shares a failure domain. **Follow-up:** If two teams need independent release schedules, identify the first boundary to extract and its migration contract.

#### What Does Success Guarantee?

**Prompt:** The model answered but the final database write failed. Can you return `200` and retry the save later?

**Spoken answer:** "The user asked for a saved draft, so a successful response must follow the answer commit. I return a storage error if that commit fails. The earlier processing row lets us see an attempt existed, but it cannot prove what the provider did. I will not automatically call the provider again, because it may already have charged or generated. I need reconciliation and a stronger execution design before promising recovery."

**Trade-off:** Durable acknowledgement may withhold generated text during a storage incident. **Follow-up:** If partial text is acceptable, specify a separate provisional-content state instead of silently weakening completed success.

#### Is the Pilot Small Enough to Ignore Capacity?

**Prompt:** Two hundred daily requests sounds tiny. Which limit could still fail first?

**Spoken answer:** "Daily mean hides the brief 0.5 request-per-second peak. At 1,500 expected tokens per request, that peak is 45,000 tokens per minute. Against our hypothetical 50,000-token quota it has little headroom even though request quota is only half used. Average in-flight work is about 1.31 requests at 2.62 seconds, but that is not a safe concurrency cap. I would measure burst and token distributions, then enforce limits when the workload requires them."

**Trade-off:** Planning estimates guide limits but do not replace load measurements. **Follow-up:** Double input length and recompute the token bottleneck without changing RPS.

#### Why Not Stream Every Answer?

**Prompt:** A product manager wants immediate visible tokens. Does SSE solve the five-second target?

**Spoken answer:** "SSE can improve time to first visible text, but the total answer still needs generation and persistence. If tokens arrive before the answer commit, I must label them provisional and emit a distinct saved-completion event. A disconnect needs a history lookup, not an assumption that the operation failed. For this short pilot path I choose complete JSON first. I would adopt streaming after measuring the user benefit and defining the final commit contract."

**Trade-off:** Simpler final responses offer less progressive feedback. **Follow-up:** Describe what the Client displays when a stream disconnects after the last token but before the saved event.

#### How Do You Prevent Cross-Tenant History Reads?

**Prompt:** Alice puts `tenant_id: B` in the body and guesses Bob's request ID. What enforces isolation?

**Spoken answer:** "The trusted identity adapter determines tenant and user. The body cannot override them. Every read uses both scope fields, and an out-of-scope ID returns the same not-found response as a missing row. The model has no authorisation role. I test list and item reads with two identities. This is the baseline application control; enterprise identity lifecycle and stronger isolation options need later work and real integration tests."

**Trade-off:** Application predicates are simple but demand consistent enforcement. **Follow-up:** If database row-level policy is introduced later, explain how it complements trusted application scope.

## 5. Validate and Carry Forward

**In this part:** the decision this stage records, what Stage 2 inherits, a self-test and the exit gates.

### 13. Decision and Carry-Forward

[ADR-001](../../architecture/decisions/ADR-001-synchronous-mvp.md) accepts a synchronous single-application MVP for this educational architecture. [Current system](../../architecture/current-system.md) records version `v0.1-stage-01`. It is an accepted teaching baseline, not a deployment approval.

Keep the request schema, scoped history, adapter interface, no-automatic-retry rule and commit-before-success contract. Stage 2 begins when document processing or another long task blocks interactive requests or must survive a worker crash. It can introduce durable jobs with a migration decision. No Stage 2 artifacts are generated here.

Questions still open before a real pilot: real identity and provider contracts, durable hosting, retention and backup deletion, a recovery policy for uncertain rows, measured load and latency, and cost and quota values. Keep them visible instead of calling the platform production-ready.

#### Complete Stage Package

Distribute the whole Stage 1 package, not the two guides alone. The archive `courses/staff-ai-system-design/dist/stage-01-mvp.zip` preserves the `10_AI_System_Design/` root, including this guide's labs/tests, plan/state, validation, font licences, curriculum/coverage records, current architecture, and ADR-001. Extract it into an empty directory and run the documented Python test command from that directory. The HTML needs no server, build, model key, or network.

The package excludes caches, render captures, databases, credentials, and the archive itself. See [validation](validation.md) for clean-extraction checks and untested production boundaries. Do not treat presence of a file or a passed fixture test as learner completion.

### 14. Self-Test and Recall

1. **What prevents a model response becoming an unsaved success?** Commit `completed` with the answer before returning `201`; return an error if the commit fails.
2. **Why not keep the transaction open during generation?** It extends lock duration over an unpredictable external call without making that provider part of the transaction.
3. **What changes if the same idempotency key has a different prompt?** Reject `409`; a new intended operation needs a new key.
4. **Why does a shorter provider deadline not prove a better SLO?** It can replace slow completions with failures. Count errors and measure the actual request population.
5. **Can the lab prove identity, TLS, and hosted-provider behaviour?** No. Those boundaries are simulated or absent and need separate integration checks.

For a 60-second memory card, recall these seven cues: user outcome first; trusted tenant/user scope; short transaction before model; bounded adapter call; final commit before success; external outcome may be unknown; RPS, concurrency, and tokens use different units.

### 15. Exit Gates

These boxes are learner work, not claims of mastery. Review after about one, seven, and 21 days.

- [ ] Explain the saved-draft contract and acknowledgement boundary without notes in two minutes.
- [ ] Draw the Client, AI App Service roles, Metadata DB, hosted-model boundary, and success/failure sequence.
- [ ] Defend synchronous JSON and local relational persistence against two credible alternatives under stated constraints.
- [ ] Diagnose timeout and final-write failure using status, durable state, and an observable signal.
- [ ] Run, modify, and debug the representative slice; retain tenant and duplicate tests while changing the adapter.

Stop after these gates. Defer distributed execution, recovery workers, retrieval, and production infrastructure to their assigned stages.

### References

- [RFC 9110: HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110.html): primary reference for HTTP methods and status semantics; application retry/idempotency choices remain explicitly local.
- [RFC 6750: Bearer Token Usage](https://www.rfc-editor.org/rfc/rfc6750.html): why bearer credentials need protected handling and transport.
- [OWASP Authorisation Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html): deny by default and verify resource access in trusted code.
- [Python sqlite3](https://docs.python.org/3/library/sqlite3.html): parameter binding and transaction API used by the executable.
- [SQLite Isolation](https://www.sqlite.org/isolation.html): local database concurrency/isolation constraints.

Sources checked 2 November 2026. Site deep-dive links checked 21 December 2026. Examples and budgets are authored assumptions. Local verification results and limitations are recorded in [validation.md](validation.md) and `stage-state.json`.
