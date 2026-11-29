# Reliable Workflow Orchestration — Technical Deep Dives (Interview Format)

> **What this part covers:** the records, API contracts, saga code, tests, retry maths and trade-offs behind the design, plus the source's own view of where it is thin.

## 30-Second Cheat Sheet

- **Make the state machine concrete:** it picks the next move after a step succeeds, fails or is replayed. Get it wrong and cards are charged twice.
- **Four records carry the design:** `WorkflowInstance`, `HistoryEvent`, `ActivityReceipt`, `Timer`. The orchestrator records a payment but is **never the financial ledger**.
- **Four endpoints:** start, signals, history, repair. **409** while a same-key request is in flight, **422** for a reused key with a different payload.
- **One key per side-effecting action:** `pay:`, `crm:`, `mail:`, `refund:`. A deliberate new payment attempt needs a **new key** such as `pay:o-123:2`.
- **Read the saga's catch block critically:** it wraps the email too, so a permanent email failure would refund a paid order.
- **Two tests carry the claims:** a same-key start returns the same instance; a crash after payment refunds once and **never charges twice**.
- **Backoff:** `min(cap, base × 2^n) + jitter`; AWS favours **full jitter**. No setting helps a charge that already landed.
- **Orchestrated saga over choreography:** with choreography nobody can point to where a run stands.

---

## 1. Durable Records and API Contracts

### Why the state machine is the part to make concrete

- **Boxes on a whiteboard don't convince an interviewer.** Durable records, strict contracts and one code path that runs the riskiest part safely do.
- **The riskiest part is the state machine** that picks the next move after a step succeeds, fails or is replayed.
- The approval screen and email sender matter far less.
- **Get the state machine wrong** and the customer suffers however healthy the rest is: cards charged twice, lost approvals, workflows that look frozen for good.

### Four records carry the design

- Each record has a **purpose, a key, a lifecycle and a retention rule**.

| Record | Purpose | Primary key | Lifecycle | Retention |
|---|---|---|---|---|
| `WorkflowInstance(id, definition_version, state, next_event)` | The single row that owns one business process: where it stands and where it resumes | `id` | Created at start, changed on each transition, archived or kept as policy requires | Live row while running; a slimmer historical copy afterwards if audit or replay needs one |
| `HistoryEvent(instance_id, sequence, type, payload_ref)` | Append-only trail that rebuilds the exact order of events without memory or short-lived logs | `(instance_id, sequence)` | New events appended; **past events never edited** | While debugging, audits and replay need them; then cold storage or deletion by policy |
| `ActivityReceipt(idempotency_key, external_ref, status)` | A note of each side effect tried or finished, so a retry can't pay again, email twice or repeat an update | `idempotency_key` | Written **just before or just after** the external effect, depending on how the dependency behaves | **As long as duplicates must be blocked** |
| `Timer(instance_id, fire_at)` | Wakes a workflow after a long wait, expires an approval or checks an outside job | `(instance_id, fire_at)`, or whatever key the scheduler uses | Inserted when a wait starts, deleted when it ends, inserted again on retry | Not stated in the source |

**Ownership is split:**

- **The orchestrator holds** workflow state, step history and the intent to retry.
- **External systems own** payments, document approval, email delivery and CRM updates.
- The orchestrator may **record** a payment, but it **never acts as the financial ledger**.

**Order `o-123` in the records:**

1. The instance row moves from **waiting for approval → charging → onward**.
2. Each move appends a `HistoryEvent` with the **next sequence number**.
3. The charge leaves an `ActivityReceipt` keyed **`pay:o-123`** holding the provider's reference.
4. The seven-day wait is a `Timer` row whose `fire_at` is **a week after the request**.

### Four API contracts

| Endpoint | Purpose | Auth | Duplicate guard | Response and errors |
|---|---|---|---|---|
| **`POST /v1/workflows/{type}`** | Begin a workflow (type, business payload, caller context, optional correlation metadata) | Normal caller auth, scoped to the tenant or customer | Caller's **idempotency key**: a retried call never yields a second instance | Instance ID, starting state, stable status reference. **400** malformed; **401 or 403** authn/authz fails; **409** while a same-key request is still in flight; **422** same key with a different payload, or inputs that make no business sense |
| **`POST /v1/workflows/{id}/signals`** | Accept input from a person or another system | Permission to signal that workflow or tenant | **Signal ID + payload hash**, or a caller key, filters double-clicked approvals and repeated callbacks | The accepted signal and the transition it caused, or a **no-op** if already applied |
| **`GET /v1/workflows/{id}/history`** | Return the audit trail | Read rights for the workflow's tenant and policy scope | Never writes | Pages sorted by sequence. **404** no such workflow; **403** access policy hides it |
| **`POST /v1/workflows/{id}/repair`** | Operators, or automation they approved, **resume, replay or compensate** | **Elevated, narrowly scoped** operator authorisation | Each repair has **its own idempotency token**, so a double click doesn't double side effects | Must state its action: retry a step, compensate a finished step or resume from a known checkpoint |

- Each endpoint is quick to explain yet strict enough that **no client can slip vague work into the engine**.

> **Caveat on 409/422:** the split follows the **IETF Idempotency-Key header draft**, which had **expired by September 2026**. It's an Internet-Draft, **not an RFC**, so present it as **a convention you adopt, not a standard you comply with**.

- **Duplicates behave predictably:** the first call with a key takes the money and saves a receipt; the second returns **that receipt** or a "completed already" response.

---

## 2. The Saga Step in Code

### The source slice

- **One saga step:** wait for approval → take payment idempotently → update the CRM → compensate if a downstream step fails for good.
- **Narrow on purpose.** Production also needs a scheduler, queue workers, persistence, serialisation, distributed locking and stronger typing. The source keeps only the transitions an interviewer cares about most.

```python
from dataclasses import dataclass
from typing import Protocol

class PermanentError(Exception):
    pass

@dataclass(frozen=True)
class Order:
    id: str
    amount_cents: int
    customer_email: str

@dataclass(frozen=True)
class PaymentReceipt:
    idempotency_key: str
    external_ref: str
    status: str

class Activities(Protocol):
    async def charge(self, order: Order, idempotency_key: str) -> PaymentReceipt: ...
    async def update_crm(self, order: Order, idempotency_key: str) -> None: ...
    async def send_receipt(self, order: Order, idempotency_key: str) -> None: ...
    async def refund(self, payment: PaymentReceipt, idempotency_key: str) -> None: ...

async def order_workflow(order: Order, activities: Activities, wait_for_approval):
    if order.amount_cents <= 0:
        raise ValueError("order amount must be positive")

    approved = await wait_for_approval(order.id, timeout_days=7)
    if not approved:
        return "rejected"

    payment_key = f"pay:{order.id}"
    payment = await activities.charge(order, idempotency_key=payment_key)

    try:
        await activities.update_crm(order, idempotency_key=f"crm:{order.id}")
        await activities.send_receipt(order, idempotency_key=f"mail:{order.id}")
    except PermanentError:
        await activities.refund(payment, idempotency_key=f"refund:{order.id}")
        raise

    return "completed"
```

### Read it in the order you would explain it

1. **`Order` and `PaymentReceipt`** are typed objects at the boundary, so the code never passes loose blobs around.
2. **`PermanentError`** separates failures worth a business retry from failures that should start compensation.
3. **`Activities` is a protocol** (an interface), not a concrete dependency. Easy to test, and vendor SDK details stay out of workflow logic.
4. **`order_workflow(...)`** coordinates the saga. Its opening check rejects plainly bad input **before any side effect**: typed validation at the workflow's edge.
5. **Waiting for approval** creates a pause that must survive restarts. In production **a timer and stored state** back it, not a bare function call.
6. **`payment_key = f"pay:{order.id}"`** guards the charge, so a retry, a worker crash or a redelivered message can't trigger a second one.
7. **`activities.charge(...)`** touches the outside world. The orchestrator reads the return value as a receipt; **the payment ledger stays the source of truth**.
8. **`update_crm(...)` and `send_receipt(...)`** run after payment. `except PermanentError` compensates with a refund, and **re-raising keeps the failure visible**, so the orchestrator records the terminal state in history.

**Read the catch block critically:**

- It wraps the **email as well as the CRM update**, so a permanent email failure would **refund a paid order**, while the failure-policy table lets email **degrade** to queued sending.
- In a production definition, **only steps whose failure voids the order** trigger the refund.
- A refund after the CRM write succeeded **also needs a CRM compensation**, or the record shows a sale that was reversed.

**The source's saga figure:** validate → wait for approval → charge with `pay:` → update CRM with `crm:` → send receipt with `mail:` → refund with `refund:` on a permanent error.

**How fine-grained are the keys? (expect the question)**

- **Each business action with a side effect gets its own key** (`pay:`, `crm:`, `mail:`, `refund:`). The workflow as a whole doesn't share one.
- **If it did:**
  - The CRM retry would collide with the payment's stored result.
  - A refund could be **suppressed as a "duplicate"** of the charge.
- That detail moves an answer from a whiteboard sketch to something a team could run.
- **The limit of one key per action:**
  - Stripe saves the **first response once execution starts**, including a decline or a `500` error.
  - So a retry under `pay:o-123` returns **that saved failure**.
  - A deliberate new payment attempt (for example after the customer updates their card) needs a **new key** such as `pay:o-123:2`, **written to history before the call**.

> **Idempotency key** = a unique label on a request so a repeat with the same key returns the first result instead of acting again.

### What the whiteboard version leaves out on purpose

| Omitted piece | What production adds |
|---|---|
| **Optimistic concurrency** | Each `WorkflowInstance` update checks a version number: "update where version = expected_version". If another worker got there first, retry or abort. Answers the worksheet's **sixth failure mode**: two workers moving the same instance forward. |
| **Schema and contract versioning** | `definition_version` lets old and new definitions run side by side. An in-flight instance stays on its starting version unless an explicit migration policy says otherwise. |
| **Idempotency at every write boundary** | Payment is one case. Repair actions, email sends, CRM updates and approval signals should be as safe to replay, where feasible. |
| **Observability** | Every transition emits metrics, trace spans and structured logs tagged with step name, outcome and `instance_id`. **The history table is the system of record; telemetry is for fast diagnosis.** |
| **Policy checks around model output** | An LLM (large language model) might classify, route or summarise inside a step. Before its output changes state or fires an external action, it passes **typed validation and policy checks**. |

> **Soundbite:** "The model may propose; it must not quietly decide."

**The contrast an interviewer listens for:**

| Weak | Strong |
|---|---|
| "We'll add retries, and that makes it reliable." | Workflow state belongs to the orchestrator, each side effect has an idempotency key, each transition is versioned, each replay is **driven by history** and compensation is **spelled out, never implied** |

---

## 3. Tests That Make the Design Believable

### Contract test and failure-injection test

| Test | What it asserts |
|---|---|
| **Contract test** | `POST /v1/workflows/{type}` twice with the same idempotency key → **both responses carry the same instance ID** |
| **Failure-injection test** | `charge(...)` succeeds, the CRM update fails permanently, the workflow refunds, and **replay finds the payment made and skips the charge** |

```python
@pytest.mark.asyncio
async def test_start_workflow_is_idempotent(client):
    payload = {
        "workflow_type": "order_approval",
        "business_payload": {"order_id": "o-123", "amount_cents": 5000},
        "correlation_id": "corr-1",
    }
    headers = {"Idempotency-Key": "start:o-123"}
    first = await client.post("/v1/workflows/order_approval", json=payload, headers=headers)
    second = await client.post("/v1/workflows/order_approval", json=payload, headers=headers)
    assert first.status_code == 201
    assert second.status_code in (200, 201)
    assert second.json()["instance_id"] == first.json()["instance_id"]

@pytest.mark.asyncio
async def test_worker_crash_after_payment_does_not_double_charge(orchestrator, fake_activities):
    order = Order(id="o-123", amount_cents=5000, customer_email="a@example.com")
    async def approval(order_id, timeout_days):
        return True
    async def charge_succeeds(*args, **kwargs):
        return PaymentReceipt(idempotency_key="pay:o-123", external_ref="payref-1", status="captured")
    fake_activities.charge.side_effect = charge_succeeds
    fake_activities.update_crm.side_effect = PermanentError("crm unavailable")
    with pytest.raises(PermanentError):
        await order_workflow(order, fake_activities, approval)
    # On replay, the orchestrator should consult history/receipts and not charge again.
    await orchestrator.replay_from_history(order.id)
    assert fake_activities.charge.await_count == 1
    assert fake_activities.refund.await_count == 1
```

- **Together they show:** the API contract is idempotent in practice, and the central drill holds. A failure after a successful payment ends in a refund; **replay never charges twice**.
- **Caveats:**
  - The `client`, `orchestrator` and `fake_activities` fixtures **aren't defined in the source**.
  - Read the second test as **the shape of the check**; it needs a real orchestrator with persisted history to run.
  - A true **crash-and-resume** test (kill the worker between the two steps) works the same way: replay reads history, skips the charge, continues at the first unfinished step.

### The no-double-charge invariant

- **The source's second sketch:** crash at the worst moment; replay must **still not repeat an irreversible side effect**.
- A **teaching sketch** sized for an interview: no persistence details, dependency wiring or full engine. Production would put the event log on durable storage, add validation and pin library versions.

```python
class FakePayments:
    def __init__(self):
        self._charges = {}
    def charge(self, order_id: str) -> str:
        self._charges[order_id] = self._charges.get(order_id, 0) + 1
        return f"charge-{order_id}"
    def charge_count(self, order_id: str) -> int:
        return self._charges.get(order_id, 0)

class CrashAfterCharge(Exception):
    pass

class WorkflowEngine:
    def __init__(self, payments: FakePayments):
        self.payments = payments
        self.history = []
        self.completed = set()

    async def run_until_crash(self, order_id: str, crash_after: str | None = None):
        if "charge" not in self.completed:
            self.history.append(("intent", "charge", order_id))
            self.payments.charge(order_id)
            self.history.append(("done", "charge", order_id))
            self.completed.add("charge")
            if crash_after == "charge":
                raise CrashAfterCharge()

    async def resume_workflow(self, order_id: str):
        if "charge" not in self.completed:
            self.history.append(("resume", "charge", order_id))
            self.payments.charge(order_id)
            self.history.append(("done", "charge", order_id))
            self.completed.add("charge")
        self.history.append(("next", "crm", order_id))

@pytest.mark.asyncio
async def test_crash_after_payment_does_not_charge_twice():
    payments = FakePayments()
    engine = WorkflowEngine(payments)
    order_id = "order-123"
    with pytest.raises(CrashAfterCharge):
        await engine.run_until_crash(order_id, crash_after="charge")
    await engine.resume_workflow(order_id)
    assert payments.charge_count(order_id) == 1
```

- **The lesson: "attempted" ≠ "completed".**
  - The engine writes an **`intent`** entry before the charge and a **`done`** entry after.
  - Recovery **checks completion** before deciding to repeat the effect.
- **What the sketch does not prove:**
  - `completed` lives on the **same in-memory object** that survives the simulated crash, and this crash falls **after `done` was recorded**.
  - In a real system that set must be **rebuilt from durable history**.
  - **The harder case:** a crash **between `intent` and `done`**. Only the provider's idempotency key, or a lookup of its receipt, can tell whether money moved.
- **A production version would also:** validate arguments, persist state, log in a structured format, handle timeouts and pass an explicit idempotency key to the payment gateway.

<!-- DIAGRAM:deep-dives START -->
```mermaid
sequenceDiagram
  participant S as Scheduler
  participant W as Worker
  participant P as Payment provider
  participant H as History + receipts
  S->>W: dispatch charge (pay:o-123)
  W->>P: charge, key pay:o-123
  P-->>W: success
  Note over W: worker crashes before receipt
  S->>H: no completion; read history
  S->>W: redeliver, same key pay:o-123
  W->>P: charge, key pay:o-123
  P-->>W: existing charge returned
  W->>H: completion receipt
```
<!-- DIAGRAM:deep-dives END -->

---

## 4. Retry, Backoff and Compensation

- **The formula:** `backoff_n = min(cap, base × 2^n) + jitter`.

| Variable | Meaning |
|---|---|
| `n` | The retry attempt number |
| `base` | The first delay |
| `cap` | The longest allowed delay |
| `jitter` | Random variation, so many clients retrying at once **don't fire in sync** |

> **Thundering herd** = many clients retrying at the same instant and overwhelming a recovering dependency.

**Illustrative schedule** (values chosen in the casebook, **not taken from the source**):

- With `base` = 1 second and `cap` = 60 seconds, attempts wait about **1, 2, 4, 8, 16 and 32 seconds**, then **60 seconds** for every later attempt, each plus jitter.
- **The cap** stops the delay growing without bound.
- **The jitter** spreads a thousand workers' retries across the interval instead of stacking them on one instant.
- **Caveat:** adding jitter **after** the cap lets a delay **overshoot the cap**.
- **AWS's comparison favours "full jitter"**: a random delay between zero and `min(cap, base × 2^n)`. It did **less total work** than variants keeping a fixed share of the backoff.

**Choose `cap` and jitter as operational trade-offs, never by habit:**

| Setting | Gain | Cost |
|---|---|---|
| **Low cap** | Recovers user-facing work faster | Can swamp a flaky dependency |
| **High cap** | Protects the dependency | Customers wait longer to see progress |

- **Neither setting does anything for a charge that already landed.** That needs the compensation path in the saga code.

---

## 5. Trade-offs to Defend

### Orchestrated saga

- **One control plane** holds state transitions, retries, compensation and visibility.
- **Trace `o-123`:** the scheduler records payment completed → dispatches the CRM update → sees it fail permanently → dispatches the refund.
- An operator asking "where is `o-123`?" reads **one history**.
- **Suits** long-lived, audit-heavy processes that must survive worker crashes and manual steps.
- **Cost:** a central dependency that needs **high availability and careful versioning**.

### Choreography

- Services share the work by **reacting to each other's events**, with no central coordinator.
- **Trace `o-123` again:** the payment service emits "charged" → the CRM service reacts and fails → **some service must notice** and emit a refund request.
- **Gain:** less central coupling; each service's ownership can look tidier.
- **Cost:** nobody can easily tell **where a run has got to or what halted it**; cross-service compensation and human review get harder.
- **Where it fits:** a small event-driven system. Once the customer wants visible state, controlled retries and **recovery support can run**, orchestration is easier to operate.

> **Spoken answer (to "why not let events drive it all?"):** "Choreography lowers coupling, but then nobody can point to where a run stands, which rules it out when the customer needs visible state and support-run recovery."

- **Scale alone doesn't settle the question either way.**

### History size and debuggability

| Choice | Gain | Cost |
|---|---|---|
| **Keep every transition, input, output and retry** | Replay the path a decision took and see where it failed | Growing storage, heavier reads, more care with redaction |
| **Cut history** | Saves overhead | Throws away the forensic record operators and support depend on |

- **The defensible position:** keep what you need to **replay and explain each decision**, compress or summarise older segments once safe, and hold the audit trail **as long as customer policy says**.
- **"Keep everything forever" is not the answer.**

### Automatic compensation and human review

| Approach | Works when | Examples or cost |
|---|---|---|
| **Automatic compensation** | The undo is **deterministic and safe** | Cancel a reservation, void a pending authorisation, flag a record as failed, send a correcting notification |
| **Human review queue** | A side effect is **irreversible, unclear or regulated** | Slower, yet legal, financial or high-risk operational lines may demand it |

- **The tension is speed against correctness.** Full automation cuts latency and manual effort but **can magnify a wrong call**.

### Workflow code and declarative definitions

| Approach | Gain | Cost |
|---|---|---|
| **Workflow code** | Rich branching, shared helper logic, complex compensation flows | Harder versioning, more testing |
| **Declarative definitions** | Easier to inspect and validate; non-engineers can follow them | Can prove **too rigid** for the branching real enterprises need |

- **Balanced position:** a declarative model for the common shape, **code for business-specific logic** where it must.

---

## 6. Cost, Build or Buy, Governance and AI Risk

### Where the source rates itself partial

- The source author scored the tutorial **twice** against a fixed **20-item** decomposition rubric.
- **Sixteen full, three partial** (unit economics, regulation and governance depth, responsible-AI framing), **one absent** (build or buy and vendor choice).
- **Why the gaps fall there:** the design goes deep on durable execution, idempotency and crash recovery, and **doesn't invent detail** on cost modelling and compliance frameworks it can't back up.

| Phase | Item | Source rating | Where it is taught |
|---|---|---|---|
| Problem framing and discovery | 1. Feature request turned into a business outcome | Full | Turn the feature request into an outcome |
| Problem framing and discovery | 2. Stakeholders and personas | Full | Separate the four jobs |
| Problem framing and discovery | 3. Questions that reshape the architecture | Full | The question tree |
| Problem framing and discovery | 4. Splitting and ranking requirements | Full | Must, should and could |
| Problem framing and discovery | 5. A clear fence around scope | Full | MVP non-goals |
| Estimation and architecture | 6. Rough sizing of scale and capacity | Full | Sizing |
| Estimation and architecture | 7. What drives unit cost | **Partial:** cost is an SLI but no per-workflow figure is worked out | Cost per workflow |
| Estimation and architecture | 8. Architecture and data flow end to end | Full | Architecture and flow |
| Estimation and architecture | 9. Records and API contracts | Full | Records and APIs |
| Estimation and architecture | 10. Build or buy, vendor and model choice | **Absent:** touched once in the follow-ups | Build or buy |
| Trade-offs, security and reliability | 11. Named trade-offs with fair verdicts | Full | Four trade-offs |
| Trade-offs, security and reliability | 12. Threats and controls | Full | Four security controls |
| Trade-offs, security and reliability | 13. Failure and reliability drills | Full | Five drills |
| Trade-offs, security and reliability | 14. How we test it | Full | Tests |
| Delivery, governance and communication | 15. Layered metrics and observability | Full | Six-layer scorecard |
| Delivery, governance and communication | 16. Staged rollout, risks and rollback gates | Full | Phases and risk register |
| Delivery, governance and communication | 17. Depth on regulation and governance | **Partial:** audit, retention, residency and minimisation, but no named framework | Governance |
| Delivery, governance and communication | 18. Responsible AI beyond the obvious failure | **Partial:** LLM policy checks mentioned in passing | AI risk |
| Delivery, governance and communication | 19. Adoption and change management | Full | Operator training and adoption metrics |
| Delivery, governance and communication | 20. Planned talk track and self-scoring | Full | Interview rehearsal (full casebook) |

- **The four subsections below are the source author's own view** of how to close each gap live, using only the architecture already built. They're that author's perspective, **not part of the core design**.

### Cost per workflow (item 7)

- **Start from parts already sized:** the base case holds about **400 GB** of raw history as `HistoryEvent` rows.
- **At the AWS US East list prices the source checked in September 2026:**

| Storage | List price | Monthly for ~400 GB |
|---|---|---|
| **S3 Standard** | **$0.023** per GB-month | About **$9** |
| **gp3 block storage** | **$0.08** per GB-month | About **$32** |

- Both **before replication**. Small next to the manual repair count the scorecard already tracks.
- **The author's bet: people, not machines, drive cost.**
  - `cost per workflow ≈ infrastructure marginal cost + (manual repair rate × loaded operator cost per incident)`
  - Both inputs come from metrics **already collected**: compensation rate and manual repair count. **No new metric is needed.**
  - The loaded operator cost per repair is **a customer fact**, so it waits for discovery.

> **Spoken answer (source's line):** "We already have the inputs; we just haven't multiplied them yet."

### Build or buy (item 10)

- The **state machine, history store and replay engine** form the durable-execution core. **Managed durable-execution products already do that job well.**
- **Sensible default for most teams:** **buy the execution runtime**, **build the workflow definitions and activities**.
- **Spend build effort only where you differ:**
  - The **compensation policy** for each business action (the failure-policy table).
  - Where each **idempotency key's boundary** sits (the saga keys).
  - The **domain saga logic**, which is the `order_workflow` function itself.

> **Soundbite (the rule to say aloud):** "Buy the commodity execution layer and let the vendor answer for keeping it durable and available; build only the business state machine and policy layer, because no vendor can get those right for you."

### Regulation and governance (item 17)

- Name the frameworks an interviewer is likely fishing for, and **pin each to something already built**.

| Framework | When it applies | Pinned to |
|---|---|---|
| **PCI DSS** (Payment Card Industry Data Security Standard) | If the orchestrator would ever handle card data | Push card data to the payment gateway and hold **only opaque references**: matches "keep secrets out of history" and **shrinks PCI scope**. Caveat from the PCI tokenisation guidance: **tokens that can start a transaction may stay in scope**. |
| **SOX-style controls** (Sarbanes-Oxley Act) | If an approval counts as a **financial authorisation** | The `ActivityReceipt` record and audit-log fields already give the auditor the evidence trail |
| **GDPR** (General Data Protection Regulation) and data minimisation | If an internal system handles **PII** (personally identifiable information) | The **retention policy on `HistoryEvent`**, in line with **Article 5**'s minimisation and storage-limitation principles |

- **Frame governance as rules on records you already keep**, not a new stream of work.

### Responsible AI past the obvious failure (item 18)

- **The design touches AI in one place:** before an LLM-driven step changes state, it must pass typed validation and policy checks.
- **Push it with a concrete case:** an LLM misreads or misroutes an approval.
  - It could **quietly approve** something a person should have seen.
  - That's an irreversible business effect of **exactly the kind the failure-policy table says to fail closed on**.
- **No new framework needed:**
  - Treat any model output that could **start a payment, complete an approval or trigger a repair** as **untrusted input**.
  - Route it through the **same human-review lane** already kept for irreversible or ambiguous compensation.

---

## 7. References

- The source checked these on **27 September 2026**. The notes record what each supports here; the casebook **doesn't re-verify current prices or draft status**.

| Reference | What it supports |
|---|---|
| **IETF draft-ietf-httpapi-idempotency-key-header-07** | **400** for a missing key, **409** while the first request is in flight, **422** for a reused key with a different payload |
| **Datatracker: Idempotency-Key header draft status** | An **expired Internet-Draft, not an RFC** |
| **Stripe API: Idempotent requests** | Provider-side keys; keys **can be pruned after 24 hours**, so a much later retry can't rely on the provider alone and needs the stored `ActivityReceipt`, or, if the crash came before the receipt, a **lookup at the provider by a business reference** such as the order ID stored with the charge. The first response is saved once execution begins, **including errors**; a concurrent same-key request is **refused without saving a result**. |
| **AWS Architecture Blog: Exponential Backoff and Jitter** | Capped exponential backoff with jitter |
| **AWS Price List API: Amazon S3, us-east-1** | S3 Standard at **$0.023** per GB-month |
| **Amazon EBS pricing** | gp3 at **$0.08** per GB-month in US East |
| **PCI SSC: PCI DSS Tokenization Guidelines** | Tokenisation can reduce PCI DSS scope; tokens that can start a transaction may stay in scope |
| **GDPR Article 5 (EUR-Lex)** | Data minimisation and storage limitation principles |

---

## Quick Recall: Lines to Say in the Interview

- "The orchestrator records the payment; it is never the financial ledger."
- "409 while a same-key request is in flight, 422 for the same key with a different payload, and that's an expired draft I adopt as a convention."
- "One key per side-effecting action. One key for the whole workflow would suppress the refund as a duplicate of the charge."
- "A deliberate new payment attempt gets a new key, `pay:o-123:2`, written to history before the call."
- "Attempted is not completed: intent before the call, done after the acknowledgement."
- "A crash between intent and done is the hard case; only the provider's key or receipt lookup can say whether money moved."
- "No backoff setting helps a charge that already landed."
- "Buy the commodity execution layer; build the business state machine and policy layer."
