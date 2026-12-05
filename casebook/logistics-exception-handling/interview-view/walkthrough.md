# Logistics Exception Handling — Design Walkthrough (Interview Format)

> **The goal:** two ingestion paths feeding one exception pipeline, with an independent customs-first policy gate in front of every carrier action, regional data planes and an evaluation plan you raise unprompted.

## 30-Second Cheat Sheet

- **Ask four questions first:** feed freshness and rate, who approves, the auto-versus-human boundary, regional topology. **Each answer moves a box.**
- **Requirements must be able to fail a test:** "zero customs holds auto-resolved, ever" is a **constraint**, not a preference.
- **Size by event throughput, not users:** ~**200 events/s** peak, upper bound ~**17.3M events/day**, against **4,500–7,500** human cases/day.
- **Model behind detection:** cost and latency scale with **disruptions**, not scans.
- **Streaming and batch converge after ingestion.** Batch lateness is **surfaced**, never averaged away.
- **Customs first in a separate gate**, then **under $500** and confidence meets threshold. **Any missing field → human.**
- **Shared control plane, regional data planes:** EU data never leaves the EU, enforced in **storage and application**.
- **Idempotency key + circuit breaker + audit before action**, then evaluation: **offline replay → shadow → staged auto-resolve**.

> **Spoken answer (source's short requirements line):** "Functionally, ingest feeds, detect, draft, then a policy gate, customs always human. Non-functionally, no double actions, EU stays in EU, and we don't call the model on every webhook."

---

## 1. Ask the four questions that decide the design

### The format

- The source runs this as an **FDE round**, in interview order. **Clarifying questions come first.**
- Record each answer and **say out loud what it changes**.
- The questions shape the design. **The interviewer scores whether you adapt to them.**

> **FDE** = Forward Deployed Engineer: sits with the customer, finds the real problem and ships a working system in their environment.

### The prompt

- The FDE is embedded with a **mid-size logistics customer**.
- The customer wants an **AI exception-handling assistant** that watches the shipment pipeline and detects **customs holds, missed carrier scans and weather delays**.
- It either **auto-resolves** them or **drafts a resolution** for a human ops agent to approve.
- It works across **multiple carriers** and a **mix of real-time and batch feeds**.

### Five questions worth asking

| Ask | Design consequence |
|---|---|
| How fresh is each carrier feed and at what peak rate? | Webhook and batch ingestion need **different adapters and latency promises** |
| Who acts on a draft, and how many cases arrive per shift? | Sizes the **human queue and its SLA** |
| Which cases may auto-resolve, and which are always human? | Defines the **policy gate** before any carrier write |
| What are the shipment-value and confidence rules? | Sets the **narrow auto path** and the calibration work |
| Which regions may store or access shipment data? | Determines **regional data planes** and application access |

> **SLA** = service level agreement: the promise to the customer, usually with penalties. Looser than the SLO.

### The four answers from the mock session

| Asked | Answer | Implication |
|---|---|---|
| **Data volume and freshness per carrier?** | Mixed. About **60%** of carriers push real-time webhooks (scan events, status changes), about **200 events/s** combined at peak. About **40%**, mostly smaller regional carriers, send batch file drops (CSV/EDI) every **2–6 hours**, a few thousand records each. | Ingestion needs **a streaming path and a scheduled batch path** feeding the same pipeline, not one uniform interface. |
| **Who are the users, and what scale?** | Internal only: the customer's ops team. About **150 agents** across **three shifts**, about **40 concurrent** at peak during shift handoff, each handling **30–50 cases a day**. | **Low DAU, high stakes per interaction.** Scale pressure comes from **event throughput, not concurrent users**: a very different profile from a consumer assistant. |
| **Auto-resolve vs human-approval boundary?** | Value- and confidence-based. **Under $500** with high confidence auto-resolves. **Customs and regulatory holds always go to a human**, regardless of confidence. **Over $500**, or below the confidence threshold, always goes to a human. | The core risk-boundary decision. A **policy layer in front of every auto-resolution**, with customs as a **distinct always-gated path**, separate from the low-confidence case. |
| **Regional or multi-tenant topology?** | One customer, one assistant experience, across **US, EU and APAC** with different carriers per region. **EU data stays in the EU.** That is **their requirement**; GDPR itself allows transfers with safeguards. | Rules out a **single global deployment or data store**. Regional data isolation behind one coherent experience. |

> **DAU** = daily active users.

### Each answer moved a box

- **Mixed feeds** → ingestion split into two paths.
- **Low DAU** → sizing moved from users to **event throughput**.
- **Auto-versus-human rule** → the **policy gate** with its own customs path.
- **EU residency** → **regional data planes**.
- That visible adaptation is **what the round scores**.

- **The source's example auto-resolvable case:** rebooking a **missed scan on a known route**. It becomes the **first cohort the rollout enables**.

### Place it beside its sibling

| Case | Shared foundation | What changes |
|---|---|---|
| **Logistics exception assistant (anchor)** | Two feed types, one detection path, resolution draft, independent policy gate | **150** ops agents; value/confidence boundary; EU residency |
| **Shipment rerouting over SAP and weather** | Same event normalisation, gate, action and audit pattern | SAP becomes source and target, weather adds a predictive signal, **500** regional managers expand the approval surface |

### Where the mock session ended

- The architecture prompt that step 4 answers: "Walk me through your high-level architecture. What are the major components, and how does an event, say a missed carrier scan, flow through the system from ingestion to either auto-resolution or a human agent's queue?"
- **Practise picking up from there.**

---

## 2. State requirements as testable constraints

- **Functional** = what the system does. **Non-functional** = how well, and under which constraints.
- **A requirement that cannot fail a test is a preference.**
  - "Reliable" is a preference.
  - "**Zero customs holds auto-resolved, ever**" is a constraint. It is the one that shapes the architecture.

### What the system must do (in order)

1. Ingest **webhooks and CSV/EDI drops**.
2. **Normalise and deduplicate** them.
3. **Detect** disruptions.
4. For each exception, **propose a resolution** with its signals and a confidence.
5. Enforce the **customs-first, value and confidence** policy.
6. **Auto-execute only eligible actions**, idempotently.
7. Let agents **approve, edit or reject** everything else.
8. **Audit every verdict and every action.**

- **A new carrier is an adapter, not a rewrite of the core.**

### Functional requirements with acceptance tests

| Priority | Functional requirement | Accepted when |
|---|---|---|
| Must | Ingest shipment events, real-time and batch | Both paths write the **same normalised schema**; a batch diff emits **only changed shipments** |
| Must | Detect customs holds, missed scans, weather delays | **Recall per exception type** on a labelled replay set (step 10) |
| Must | Classify each exception by type, value and confidence | Every exception at the gate carries all three; **a missing field routes to a human** |
| Must | Auto-resolve low-risk, low-value, high-confidence cases | Only **under $500**, only when confidence meets the threshold, **never customs** |
| Must | Draft a resolution for everything else and route it to an ops agent | The draft shows **the action, the signals and the confidence** |
| Must | Let an ops agent approve, edit or reject a draft | Each choice logged with **the agent's identity and the original draft** |
| Must | Full audit trail of every decision, automated or human | Any resolution **reconstructable from the audit log alone** |
| Should | Extend to new carriers without redeploying the core | A new carrier is **an adapter plus config**, no pipeline release |

### Non-functional requirements (the short interview version)

| Requirement | Example target / constraint |
|---|---|
| **Safety** | **Zero** customs holds auto-resolved; missing type, value or confidence → human |
| **Residency** | EU data stays in the EU (**the customer's rule**; GDPR itself allows transfers with safeguards) |
| **Reliability** | No silently lost exception or double action |
| **Freshness** | **Separate metrics** for real-time and batch feeds |
| **Latency / cost** | Low time-to-draft; cost per resolved exception |
| **Security** | Least-privilege carrier credentials |
| **Load (illustrative)** | ~**60%** of carriers on webhooks, ~**200 events/s** combined peak; **40%** send files every **2–6 h**. ~**150** agents, ~**40** concurrent, **30–50** cases a day each. Upper bound ~**17.3M** events/day against ~**4,500–7,500** human cases/day. **Detect cheaply on all events; call the model only on exceptions.** |

> **GDPR** = General Data Protection Regulation: the EU's data-privacy law, including where data may live.

### Quality requirements in testable form

| Quality | Source requirement | Testable form |
|---|---|---|
| **Residency** | EU data never leaves the EU | A cross-region query from a US session is **refused**; replication config has **no EU→non-EU path** |
| **Reliability** | A missed exception is a real shipment sitting stuck | Detection recall per type **tracked daily**; **zero dropped events** on the queue |
| **Latency** | Low latency from detection to draft | Time-to-draft p95 tracked **separately for real-time and batch** carriers |
| **Auditability** | Every auto-resolution and human decision traceable | **100%** of gate verdicts and agent actions in the immutable log |
| **Cost** | Cost-efficient at a modest, bounded scale (150 agents, not millions of consumers) | Cost per resolved exception, with the model called **only on detected exceptions** |
| **Extensibility** | New carriers without a core redeploy | **Adapter contract test** passes before a carrier goes live |

### The customs rule dominates

- The gate holds it as an **invariant for every input**, including a model that is **wrong and confident**.
- **Nobody tunes it** the way they tune a threshold.

---

## 3. Size by event throughput, not by users

- **Event throughput and correctness** constrain this system, not user count.
- **40 concurrent agents** suggest modest interface concurrency, but do not establish one server's capacity or availability requirements.
- **200 events a second, bursting during a regional storm**, is the real sizing problem.
- **Say this aloud:** it decides where the model sits.

| Quantity | Figure | Consequence |
|---|---|---|
| Real-time events at peak | ~**200 events/s** | Stream and detection must absorb bursts; **a queue sits in front** |
| Upper bound per day at the peak rate | `200 × 86,400 ≈ 17.3M` events | **Far too many for an LLM**; detection must be cheap |
| Human-handled cases per day | `150 agents × 30–50 ≈ 4,500–7,500` | Human capacity is thousands/day; **total exception and draft volume still needs measurement** |
| Concurrent approvers at peak | ~**40**, during shift handoff | **The approval queue, not the model**, is the human bottleneck |
| Batch drops | Every **2–6 hours**, a few thousand records each | Batch exceptions **surface hours late by design** |

### The gap is the design

- **17.3M is an upper bound:** it assumes the peak holds for a full **24 hours**, which it will not.
- Even so, the gap to human cases is **three orders of magnitude**.
- Most events are **routine scans** that only need to update shipment state.

### Where the model sits

| Placement | Cost and latency scale with |
|---|---|
| Model **on the event stream** | **Every scan** |
| Model **behind detection** | **Disruptions** only |

- So detection is a **rules-and-classifier layer** on the stream.
- The resolution model runs only on **the small fraction of events that are exceptions**.
- The throughput deep dive works through the rest of the arithmetic.

---

## 4. Draw the architecture end to end

- **Two ingestion paths, one exception pipeline, and a policy gate before anything acts.** The diagram should say that before you explain any box.
- **The agent drafts** an action and a confidence. **A separate deterministic policy gate** decides whether it may run.
- **Shared, versioned logic** deploys into **US, EU and APAC** regional data planes. EU records and audit data **never replicate out of the EU**.

<!-- DIAGRAM:walkthrough START -->
```mermaid
flowchart LR
  W[Webhook ingest: validate + dedupe] --> N[Normalised event schema + regional queue]
  B[Batch ingest: parse + diff] --> N
  N --> D{Detection: rules + classifier}
  D -- routine scan --> S[Update state only]
  D -- exception --> A[Resolution agent: draft + confidence + reasons]
  A --> C{Customs / regulatory hold?}
  C -- yes or unknown --> Q[Regional human approval queue]
  C -- no --> V{Value under $500 and confidence meets threshold?}
  V -- no or missing --> Q
  V -- yes --> X[Executor: idempotency key + circuit breaker]
  Q -- approve or edit --> X
  X -- carrier circuit open --> Q
  X --> K[Carrier / ops systems]
  Q -- reject --> L[(Regional immutable audit)]
  X --> L
```
<!-- DIAGRAM:walkthrough END -->

### The source's diagrams, in words

- **End-to-end view:** carriers (**60%** real-time, **40%** batch) → webhook ingestion and scheduled EDI/CSV batch ingestion → one normalised event stream → detection (customs hold, missed scan, weather delay) → resolution agent (action + confidence) → policy gate → permitted auto-resolution **or** human queue (approve, edit, reject) → carrier or ops systems, with **every decision audited**.
- **Trust-boundary view:** batch rows are **diffed against last state with late detection tagged**. The gate has **three outcomes**:
  - **Customs, regulatory or unknown** → human queue.
  - **Other cases outside threshold** → human queue.
  - **Under $500 and confidence meets threshold** → execution with **scoped carrier permission and an idempotency key**.
  - Two of the three outcomes reach a **regional operator**. All paths reach an **immutable regional audit**.
- **Planes view:** one shared, versioned **control plane** deployed over **three regional data planes**.
- **Mermaid and regional views:** the customs check sits **before** the value-and-confidence check, an **open carrier circuit returns work to the human queue**, and **every branch writes to the regional audit log**.

### Two planes

| Plane | Holds | Copies |
|---|---|---|
| **Control plane** | The logic: prompts, tools, routing, policy, UI | Shared, **versioned identically everywhere** |
| **Data plane** | Shipment data and its audit trail | **One per region** |

### Three rules that go with the picture

- **Version the same** prompts, tools, routing, customs rule, **$500 threshold**, confidence threshold, UI, carrier adapters, evaluation gates and releases in each region.
- **Nothing executes before policy.** Circuit breakers protect carrier calls.
- **Keep regional:** event stores, audit verdicts, actions, confidence and decision summaries. **EU data never leaves the EU.**

### The twelve components, in the order an event meets them

> **Fails how:** fails **closed** (stops and refuses), **degrades** (keeps working with less) or **alerts**. This column matters most in follow-ups.

| # | Component | Responsibility | Fails how |
|---|---|---|---|
| 01 | **Webhook ingest** | Validates, deduplicates, pushes real-time events onto the stream immediately | **Closed** on a bad payload; events buffer at the carrier's retry |
| 02 | **Batch file ingest** | Picks up EDI/CSV drops on schedule, parses, diffs against last known state per shipment | **Degrades:** a late drop is flagged, not silently skipped |
| 03 | **Event normalisation and stream** | One schema for both paths, queue-backed | **Degrades** to backlog; alert on depth |
| 04 | **Disruption detection** | Classifies into customs hold, missed scan, weather delay | **Degrades:** an unclassifiable event routes to a human |
| 05 | **Resolution Agent** | Drafts an action with confidence and reasons; **never executes** | **Degrades:** no draft, case goes to the queue bare |
| 06 | **Policy Gate** | Customs first, then value and confidence; the auto-versus-human verdict | **Closed:** any missing field or error means human |
| 07 | **Auto-resolve executor** | Executes with an idempotency key behind a circuit breaker | **Degrades** to the human queue when the carrier API is flaky |
| 08 | **Human approval queue** | Ops agents approve, edit or reject drafts | **Alerts** on depth during shift handoff |
| 09 | **Carrier / ops systems** | Systems of record that move the shipment | Outside the design; guarded by **least-privilege scopes** |
| 10 | **Audit log** | Every verdict and action, with confidence and reasoning | **Closed:** an action that cannot be logged does not run |
| 11 | **Shared control plane** | Logic, routing, policy definitions, UI, versioned identically per region | A bad release **rolls back everywhere at once** |
| 12 | **Regional data plane** | Event store, any vector store, audit log; never replicates across regions | **Closed** at the region boundary |

### Walk a missed scan through it in seven steps

1. **Ingest.** Webhooks are validated and deduplicated. Files are parsed and diffed, so only shipment-state differences are emitted. Both become **one regional event schema**, with batch detection lag kept visible.
2. **Queue and detect.** The queue **absorbs storms**. Rules or a small classifier find customs, missed-scan and weather exceptions. **Routine scans only update state.**
3. **Draft.** The resolution agent returns an action draft, a confidence and its signals. **It cannot call carrier write APIs directly.**
4. **Customs first.** The independent gate checks customs and regulatory status, using **detection's type, not the agent's label**. Customs or unknown → human.
5. **Value and confidence.** For a non-customs case, only **under $500** with confidence meeting the agreed threshold may auto-resolve. All others enter the **regional approval queue**.
6. **Execute.** Scoped carrier credentials, an **idempotency key** and a **circuit breaker**. A flaky or non-idempotent carrier **falls back to human handling**.
7. **Audit.** Every verdict, draft, approval, edit, rejection and execution is logged in the **regional audit store**. EU data and access stay in the EU.

### Point at three things while the diagram is up

- **The gate is its own box**, not a check inside the agent (step 6 explains).
- **Both ingestion paths converge after ingestion**, not before (step 5).
- **The region boundary cuts through storage, not logic** (step 7).

---

## 5. Converge streaming and batch after ingestion

- About **40%** of carriers only send files.
- **Forcing them onto a fake real-time interface buys nothing:** polling a drop every few seconds makes the infrastructure more complex, not the data fresher.
- **A poll cannot make a carrier report sooner than it reports.**

### The two paths

| Path | What it does |
|---|---|
| **Webhook ingest** | Validates and deduplicates each event, pushes it onto the stream **immediately**. Detection must be **low-latency** here. |
| **Batch ingest** | Picks up the drop on its schedule, every **2–6 hours**, parses it and **diffs against the last known state** of each shipment, so only changes enter the stream. |
| **Both** | Write the **same normalised event schema** |

### What the shared schema still needs

- **Provenance, event time, ingest time, carrier sequence/version and feed freshness.**
- **Reject duplicate IDs.**
- **Prevent an older batch row from overwriting a newer webhook state.**
- Resolve conflicting statuses through **carrier-specific authority rules, not arrival order**.

### The diff, with numbers (illustrative)

- A batch file has **three thousand rows**: **2,950** shipments unchanged since the last drop.
- **Without the diff:** detection sees **3,000** events and might re-flag yesterday's exceptions.
- **With it:** detection sees **50** changed shipments.

### The failure the diff cannot find

- A shipment that **stays unchanged past its expected next scan**.
- **Fix:** persist its **expected-scan deadline** and schedule a **keyed timer** or a **periodic due-state sweep**.
- At the deadline, check **late-event allowance and feed health**.
- **A stale batch feed means "cannot establish movement"**, not proof the parcel is physically stuck.
- An unchanged row or no webhook **must not remove the deadline check**.

### Surface the lateness

- A missed scan on a batch carrier is **detected late by design**. Surface it to agents, because it changes **how urgently they should act**.
- **Tag every batch-sourced exception with its detection lag**, and show it on the draft.
- Keep **separate time-to-detect p50 and p95** for webhook and batch feeds.
- **An average** would blend a seconds-scale clock with an hours-scale one and **describe neither**.

> **p95** = the time within which 95% of exceptions are detected. **p50** = the median.

- **Same idea elsewhere:** channel adapters in the Agent Platform for Non-Technical Users case. Here the channels are carrier feeds, and **a new carrier is a new adapter**, not a change to detection.

---

## 6. Put customs first in the policy gate

- **The gate is its own component**, not a side-check inside the Resolution Agent.
- The customer said customs must never be bypassed, so the gate must be **testable and auditable on its own**.

### The source's gate, as a flow

**proposal (action, confidence, value, exception type) → customs or regulatory exception? → yes: always human approval / no: value under $500 and confidence meets threshold? → yes: automatic resolution / no: human approval**

- The **exception type comes from the detection service**, not the agent's output.
- A **missing or unknown type** goes to the Human Approval Queue **exactly like a customs hold**.

### Why the order matters

- The customs check runs **first and short-circuits** everything else.
- **A confidence score cannot outvote a rule it is never compared with.**
- This mirrors the customer's framing: customs is a **hard compliance boundary** and never competes with a confidence score.

### Trace the wrong order

1. A candidate checks **confidence first** and treats customs as one more reason for low confidence.
2. A customs hold arrives where the model is **0.99** confident in a rebooking (illustrative value).
3. The case **passes the confidence check**. Only a later rule might catch it.
4. In principle a high-confidence model could **auto-resolve a customs hold**: the one outcome the customer ruled out.
5. **With customs first**, the same case never reaches a confidence comparison.

- **Same structure** as deny-rules-first in the Tool-Using Agent with Safety Controls tool gateway, with the same short-circuit logic.

> **Soundbite:** "Customs is an invariant checked first, so no confidence score is ever compared with it."

### Three details make the gate trustworthy

- **Detection is independent of the drafting model, but not infallible.**
  - Require **current carrier/regulatory evidence** for a non-customs verdict.
  - Test **misclassified customs cases**, not only correctly labelled cases with forced high confidence.
- **The $500 rule needs an explicit currency and valuation basis.**
  - **Exactly $500**, an unknown currency or a missing approved conversion → **human review**.
  - A bare numeric comparison cannot authorise a multi-region shipment.
- **The remaining details:**
  - **Take the type from detection, not the agent.** An agent that mislabels a customs hold as a weather delay must not talk its way past the gate.
  - **Fail closed on any missing field.** No value, no type, no confidence or **a missing policy version** → human.
  - **Version the policy definitions in the control plane.** A threshold change is **a release with an audit entry**, not a config edit, and the policy version travels with every decision.

---

## 7. Share the logic, isolate the data by region

- The customer requires **EU data to stay in the EU**, so **a single global deployment is out**.
- **It is the customer's rule, stricter than GDPR**, which allows transfers out of the EU with safeguards.
- **Say so:** it tells the interviewer you know **where the constraint comes from and who could relax it**.

### The pattern: shared logic, isolated data

| Half | Holds | Rule |
|---|---|---|
| **Shared control plane** | Agent logic, model routing, policy definitions, UI | Deployed **identically in each region** |
| **Regional data plane** | Event store, any vector store, audit log | **Never replicates across regions** |

- **Figure, in words:** shared versioned logic, policy and UI → US data and audit; EU data and audit (**never leaves the EU**); APAC data and audit.
- An ops agent in any region sees **the same UI and the same policy**.
- **Partitioned by region:** execution, storage, model calls, telemetry and support access.
- **Name the pattern** instead of only drawing three boxes. It is the **tenancy ladder** from the Secure Multi-Tenant AI Platform case, applied at the **region level** instead of the customer level.

### Mirror residency in the application layer

- By default an **EU session cannot query US shipment data**, and a **US session cannot query EU data**.
- **Storage isolation alone** leaves the application free to join across regions: a service with credentials in two regions could read both and combine them.

### The cost: reporting

- Cross-region analytics needs an **aggregation layer that respects residency**.
- The source's example ships **aggregated metrics only**, no raw EU data. The residency deep dive covers the enforcement points.

---

## 8. Make every action safe to retry and every carrier safe to lose

### Two different failures

| Failure | What it means |
|---|---|
| **Missed exception** | A shipment sitting stuck |
| **Duplicated action** | A double booking or a double refund |

### Stateless behind a queue

- Keep detection and resolution **stateless behind a queue**. State lives in the **event store and the audit log**.
- A regional weather event then **smooths into backlog** instead of overwhelming detection.
- Detection **scales out**, because no instance holds state of its own.

### Duplicates come from timeouts

- A client that times out **cannot tell a failed rebooking from a slow one**, so it retries.
- **Every auto-resolve action gets an idempotency key**: the retry returns the first result instead of booking twice.
- **Legacy carrier APIs that cannot honour a key** carry a real cost: they may be forced into **human-only handling regardless of confidence**.
- The execution deep dive traces a timed-out rebooking step by step.

### Circuit breakers and retry limits

- A flaky carrier should **degrade to "route to human"**, not pile up retries that delay every other exception behind it.
- **Limit retries too**, so a breaker that has not yet opened cannot become a **retry storm**.

### Two failures with their own measurements

- **Lateness.** Track time-to-detect **separately for real-time and batch**. An average hides that a meaningful share of exceptions are **detected hours late by design, not by failure**.
- **Human capacity.** Put **SLAs on the approval queue**. With **40** concurrent agents, a queue that grows faster than agents clear it at shift handoff is **a capacity problem the AI cannot solve**. **Alert on queue depth**, not only event latency.

### The main guide's remaining failure rules

- [ ] **Customs is an invariant, not a threshold**: a high-confidence model cannot override it.
- [ ] **A missing field fails to the human queue.**
- [ ] **An unavailable audit store blocks action.**
- [ ] **Queue depth and approval age are separate SLOs**, each with its own alert.

> **SLO** = service level objective: an internal target, tighter than the SLA.

---

## 9. Audit every decision and explain every draft

- The customer's compliance posture depends on **traceability**: every auto-resolved action and every human decision must be **reconstructable after the fact**.

### The audit log is a first-class store

- Not a side effect of other components.
- Records **every gate verdict** (customs → human, or value-and-confidence → auto or human).
- Records **every ops agent action**: approve, edit or reject.
- Each entry is **immutable** and carries the model's **confidence and reasoning trace**.
- **Dispatch requires durable intent**, so missing pre-action evidence **blocks execution**.
- **Completion evidence still needs reconciliation** after crashes or lost responses: monitor **unresolved operations** as well as missing audit rows.

### Least privilege

- The execution path holds **only the scopes needed to rebook or reschedule**, never broad account-level credentials.
- **Regional access control** is enforced at the application layer (step 7).

### Explainability at the point of approval

- The draft must say **why the model proposed it**: which signals, which confidence.
- **An agent approving a black box under time pressure** is how a wrong suggestion becomes a wrong human decision too.
- **Human review is a control only when the human can see what they are reviewing.**
- **For the Frankfurt parcel**, the draft shows:
  - The **missing hub scan**.
  - The **last known location**.
  - The **route history** behind the rebooking.
  - For a batch carrier, **how late the exception was detected**.

---

## 10. Evaluate it before anyone asks

- The rerouting prompt ends: "how do you build it, and how do you evaluate it?"
- The source's question bank names **hand-waved evaluation** as the **second failure mode** of the round. Most candidates fumble "how do you know your AI system is actually working well?"
- **Tie every design choice to how it would be evaluated, and raise the plan unprompted.**

### One question, one instrument per layer

| What could go wrong | First evaluator |
|---|---|
| Did detection catch the disruption at all? | **Recall per exception type** on a labelled replay of historical shipments |
| Did it flag routine scans as disruptions? | **Precision per type**; false-alarm rate per agent shift |
| Would the gate ever auto-resolve a customs hold? | **Invariant test:** adversarial customs cases with forced high confidence; **required result zero** |
| Is the confidence score honest? | **Calibration curve** on the replay set; error rate of auto-resolved cases at or above the threshold |
| Are drafts good enough to approve? | **Approve-unedited, approve-edited and reject rates** per exception type |
| Did the resolution unstick the shipment? | **Outcome join:** delivered within the revised ETA, from SAP, days later |
| Does a retry ever double-book? | **Fault-injection test:** kill the executor mid-call, replay, count bookings |
| Can an EU record reach a US session? | **Residency test** from every region's session, on every release |
| Is batch lateness hidden? | Time-to-detect **p50/p95 split by feed type** |

### Three terms

| Term | Meaning |
|---|---|
| **Recall** | Share of real exceptions detection caught |
| **Precision** | Share of flagged events that were real exceptions |
| **Calibration** | Does stated confidence match observed accuracy? At **0.9** on a hundred cases, roughly ninety should be right. Matters most **at and above the auto threshold**, because those cases run without a human. |

> **ETA** = estimated time of arrival.

### Three stages

1. **Offline.** Replay months of historical shipment and weather data through detection and the agent, **with no carrier writes**. Compare against what the ops team actually did. This **builds the golden set and calibrates the threshold**.
2. **Shadow.** The agent drafts for live exceptions, but **humans act on everything**. Compare draft with human decision per type. **Auto-resolve stays off** until the agreement rate on **sub-$500** cases clears a target **agreed with the ops lead**.
3. **Staged auto-resolve.** **One region and one well-integrated carrier** first, on **missed scans on known routes** (the source's own example). Watch outcome and reversal rates. Then widen.

### The rerouting evaluation trap

- **The route not taken is never observed**, so "the reroute helped" cannot be read off a single shipment.
- Measure against a **matched holdout** of comparable exceptions handled the old way: **delay hours and cost per exception**.

### The release gate

- [ ] Detection recall **must not drop**.
- [ ] Customs auto-resolutions **stay at zero** on adversarial cases.
- [ ] The residency test **passes**.
- [ ] The audit is **complete**.

- **Draft fluency is not on the list.** A gain in draft wording does not compensate for a customs gate failure.

---

## 11. Weigh the trade-offs out loud

- Every decision costs something. **Name each cost** rather than presenting the design as free.

| Decision | Advantage | Trade-off |
|---|---|---|
| **Unified stream (webhook + batch)** | One detection code path; simpler to add carriers | Batch exceptions **detected late by design**, so surface the lag |
| **Policy Gate as a separate component** | Independently testable; customs rule **cannot be bypassed by a confidence-score bug** | **Extra hop** in the critical path |
| **Regional data planes, shared control plane** | Compliant by construction; consistent UX and policy | Cross-region reporting needs a **residency-respecting aggregation layer** |
| **Queue-backed ingestion** | Absorbs bursts | **Latency under normal load**; backlog needs monitoring |
| **Idempotent auto-resolve** | Safe to retry | Every carrier must support idempotency keys; **legacy ones may not, forcing some carriers to human-only** |

> **Soundbite (the source's one-line summary):** "The design centres on one non-negotiable, the Policy Gate. Everything else feeds it correctly and acts on its verdict safely."

---

## Quick Recall: Lines to Say in the Interview

- "Each of the four answers moved a box."
- "'Reliable' is a preference; zero customs holds auto-resolved, ever, is a constraint."
- "Two hundred events a second is the sizing problem, not forty agents."
- "The model sits behind detection, so cost scales with disruptions, not scans."
- "A poll cannot make a carrier report sooner than it reports."
- "The exception type comes from detection, never from the agent's own label."
- "Exactly $500, an unknown currency or a missing field goes to a human."
- "Shared logic, isolated data, enforced in storage and in the application."
- "Offline replay, then shadow, then one region and one carrier on known-route missed scans."
