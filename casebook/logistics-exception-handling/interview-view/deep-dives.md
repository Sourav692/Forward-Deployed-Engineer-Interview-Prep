# Logistics Exception Handling — Technical Deep Dives (Interview Format)

> **The goal:** the mechanisms behind the follow-ups: throughput and freshness, gate inputs and idempotent execution, residency enforcement, the rerouting variant, operating metrics and cost.

## 30-Second Cheat Sheet

- **200 events/s is not 200 decisions/s.** 17.3M/day is a **capacity upper bound**, not a forecast; measure the **exception fraction** before sizing inference.
- **Stamp three times** on every event: source, ingest, detection. Watch **oldest-event age**, not only queue depth.
- **Each gate input has one owner:** detection supplies the **type**, the agent supplies **action, confidence, reasons**. The agent holds **no carrier-write credentials**.
- **Idempotency key per shipment and resolution version.** An edit **reconciles v1 first** before any v2 dispatch.
- **Audit store down → no action.** Persist intent before dispatch, the receipt after; an outbox is **not** an atomic carrier transaction.
- **Residency has two enforcement points:** storage **and** application sessions. Model inputs are regional data too.
- **Rerouting is the same system:** SAP, weather and **500** managers map onto ingestion, detection and the approval surface.
- **Cost scales with exceptions;** storm latency is a **queue and human** problem, not a model one.

---

## 1. Event rate, exception rate and feed freshness

### Follow the numbers

- Sizing established that **~200 webhook events a second** at peak **does not mean 200 agent decisions** a second.
- **Stream:** a peak sustained for 24 hours = `200 × 86,400 ≈ 17.3M` events. **An upper bound for capacity planning, not a daily forecast.**
- **Humans:** ~**150** agents × **30–50** cases a day = **4,500–7,500** cases in the simple estimate.
- **Inference spend** tracks **detected exceptions and calls per exception**, because cheap detection runs first.
- **Human case capacity is not an upper bound on automated cases.** Measure the **exception fraction** and **auto-resolve share** before sizing inference.

### What the 40 concurrent agents size

- **40 concurrent agents at shift handoff** size the **review interface and the queue SLA**, not stream ingestion.
- **The classic mistake:** scaling the model tier for a load that only the queue and the humans feel.

### Each ingestion path does a different job

- Batch-only carriers report every **2–6 hours**. **No polling trick removes that upstream delay.**

| Path | Job before the shared schema |
|---|---|
| **Webhook ingest** | Validates the payload and **deduplicates carrier retries** (a carrier that did not see our acknowledgement resends the same event) |
| **File ingest** | Parses CSV or EDI and **diffs the latest shipment state**, emitting only changes |
| **Both** | Write the **same regional event schema** |

### Three timestamps

| Stamp | Meaning |
|---|---|
| **Source time** | When the carrier says it happened |
| **Ingest time** | When we received it |
| **Detection time** | When detection classified it |

- `ingest − source` = **the carrier's own delay** (hours for a batch drop).
- `detection − ingest` = **our queue delay**.

### Monitor the right queue numbers

- A **regional queue** absorbs weather bursts.
- Monitor **oldest-event age and detection recall**, not only queue depth.
  - A **deep queue draining quickly** is fine.
  - A **shallow queue whose oldest event is two hours old** is not. Only oldest-event age shows the difference.
- **Recall** shows whether detection still finds exceptions **under load**.

---

## 2. Gate inputs, identity and idempotent execution

### Each input has one owner

| Input | Owner |
|---|---|
| **Exception type** | Detection |
| **Proposed action, confidence, reasons** | The agent |
| **Carrier-write credentials** | **Not the agent.** Even a badly behaved agent has no path to a carrier that bypasses the gate. |

### The gate's order

1. **Customs and regulatory status first.**
2. Then only a **non-customs** shipment **below $500** with **calibrated high confidence** enters auto-execution.
3. A **missing type, value, confidence or policy version** → human review.

- **Store the policy version with the decision**, so an auditor can see which rule set produced a verdict.
- **Test forced-high-confidence customs examples on every release.**

### Trace a timed-out rebook

> **Idempotency key** = an identifier tied to the **specific shipment and resolution version**, so a retry returns the first result.

1. The executor sends "rebook shipment S on the next linehaul" with key `S:resolution-v1` (an illustrative format).
2. The carrier books it, but **the response is lost** and the executor **times out**.
3. A timed-out rebook **could have succeeded**, so a **blind retry risks a second booking**.
4. With the key, the retry carries `S:resolution-v1` again. A carrier that honours keys **returns the first booking**.
5. An ops agent later **edits** the resolution:
   - **First reconcile** `S:resolution-v1` and determine whether it already booked.
   - **Only a distinct, still-needed and approved operation** gets `S:resolution-v2`.
   - **An edit is not permission** to dispatch a second booking while the first is uncertain.
   - The key **tracks the decision, not just the shipment**, so a deliberate change is not mistaken for a duplicate.

<!-- DIAGRAM:deep-dives START -->
```mermaid
sequenceDiagram
  participant G as Policy gate
  participant X as Executor
  participant C as Carrier API
  participant A as Regional audit
  G->>X: eligible: non-customs, under $500, confidence meets threshold
  X->>A: persist intent, verdict, payload hash, operation ID
  X->>C: rebook S, key S:resolution-v1
  C-->>X: (response lost, timeout)
  X->>C: retry with the same key S:resolution-v1
  C-->>X: first booking returned, no second booking
  X->>A: persist authoritative receipt
```
<!-- DIAGRAM:deep-dives END -->

### Carriers without idempotent semantics

- **May stay human-only**, because step 4 has no safe equivalent for them.
- **Limit retries** and use a **circuit breaker** to send work to review when a carrier is unhealthy.

### Audit around the side effect

- Audit **automated and human decisions alike**: the original draft, the agent's edit or rejection, the action result.
- **If the audit store is down, take no action.**
- **Before dispatch:** persist **intent, policy verdict, approved payload hash and operation ID**.
- **After confirmation:** persist the **authoritative receipt**.
- **A crash between the carrier effect and the receipt write** leaves an **uncertain action that must be reconciled**. The pre-action log cannot prove completion by itself.
- **An outbox** couples local state and queued work, but it **does not make the carrier call and the local log one atomic transaction**.

> **Soundbite:** "The pre-action log proves intent, not completion, so an uncertain action is reconciled, never re-sent blind."

---

## 3. Residency at the storage and application layers

### What lives where

| Plane | Holds |
|---|---|
| **One versioned control plane** | Prompts, model routes, policy definitions, UI logic |
| **US, EU and APAC data planes** | Their own **event stores, model inputs and audit logs** |

- **Model inputs are listed on purpose:** a prompt with EU shipment details **is EU data**, so the model call for an EU exception **runs in the EU**.

### Whose rule it is

- EU data never leaves the EU **because the customer requires it**.
- **GDPR alone would allow transfers with safeguards.**
- If the customer later relaxed the rule, the GDPR-compliant transfer route would be a design option. That is why the source **keeps the two apart**.

### Two enforcement points

| Point | What it stops |
|---|---|
| **Storage isolation** | EU records leaving EU stores |
| **Application sessions** | A cross-region query from a service that can reach both regions. **Isolated storage alone does not block it.** |

- The **step 10 release test** checks this from every region's session.

### Cross-region reporting

- Uses **approved aggregate metrics**, not raw shipment records.
- **Aggregation alone does not remove the residency obligation:** small groups, shipment identifiers and low-count slices may still expose shipment data.
- **Review the permitted metric schema** and **suppress disallowed detail** before export.
- A global dashboard **can show** EU exception counts or median time-to-draft, **but not EU shipment rows**.

---

## 4. The rerouting variant: SAP, weather and 500 managers

### The prompt

- "A logistics firm wants an AI agent to handle automated shipment rerouting. They have SAP data, real-time weather APIs, and 500 warehouse managers on different regional systems."
- **Same system, three different nouns.**
- The source's question bank says it tests three things:
  - **Multi-system data unification**
  - **Stakeholder surface area**
  - **Whether evaluation is first-class** (step 10 of the walkthrough covers it)

### Map the anchor onto the prompt

| Rerouting-prompt noun | Where it lands in the anchor | What changes |
|---|---|---|
| **SAP data** | System of record behind "carrier / ops systems" and the event store | SAP becomes an **ingestion source and an execution target**; changes arrive by change feed or batch extract, so **the batch-diff path applies** |
| **Real-time weather APIs** | A detection signal for "weather delay", on the streaming path | Weather is **predictive**: detection can flag before a scan is missed; forecasts need a **freshness stamp** |
| **500 warehouse managers** | The human approval surface, larger than the anchor's **150** agents | **Still low-DAU**; approvers sit in different tools, so the draft must **reach them where they work** |
| **Different regional systems** | The regional data planes of step 7 | **One adapter per regional system**, behind one normalised schema |
| **Automated rerouting** | The auto-resolve action | A reroute is a side effect: **idempotency key, least-privilege scope, gate before execution** |

- **SAP** = authoritative shipment state and a possible write target.
- **Weather** = a predictive signal stamped with freshness.
- **The 500 managers** = distributed approvers.
- **Regional differences** belong in **adapters, not the core**.

### The six-step framework the source narrates

1. **Clarify the mission.** On-time delivery, cost, or fewer manual touches? Primary user: the warehouse manager or a central ops desk?
2. **Name stakeholders and success metrics.**
   - Warehouse managers **approve reroutes**.
   - Central logistics **owns the SAP integration**.
   - Regional IT **owns each regional system**.
   - Customs and compliance **own the always-human rule**.
   - Each group calls success by a different number, so **agree the metrics before the build**.
3. **Map the inputs.** What data exists, in what shape, who owns it, how fresh?
   - SAP is **authoritative but batchy**.
   - Weather is **fresh but probabilistic**.
   - Regional systems differ in schema and in **whether they accept writes at all**.
4. **Decompose and sequence by risk.**
   - **First:** data ingestion and quality. **A reroute based on a wrong shipment state is the worst failure.**
   - **Second:** the agent and gate.
   - **Third:** the manager-facing surface.
5. **Ship a walking skeleton.** The thinnest path from **one SAP extract and one weather feed to one region's managers**, even with a **mocked agent**. It proves the integration story before the model matters.
6. **Adapt live.** Expect "you lost access to the weather feed." **Re-derive without defending the old plan.** Weather-driven detection falls back to **scan-driven** detection, and the draft states weather data was unavailable.

### The data-unification probe

- **Question:** how do you unify customer data split across **SAP, Salesforce and Postgres** for an agent?
- **The anchor's answer:** normalise into **one event schema per region at ingestion**. **Never let the agent query three systems of record live.**
- **Why:** live queries put **three freshness clocks, three permission models and three failure modes** inside every agent step.

---

## 5. Operating metrics after launch

- Step 10 defines the **release suite**. This covers what the team watches **once auto-resolve is live**, and how it feeds back into policy.

### Where each signal comes from

| Signal | Source | What it tells you |
|---|---|---|
| **Detection recall and false alarms** per type | The replay set | Is detection catching and not over-flagging? |
| **Approve-unedited** rate per type | The audit log | The draft was usable |
| **Approve-edited** rate per type | The audit log | A high edit rate on one type: **the agent misunderstands it** |
| **Reject** rate per type | The audit log | Where drafts fail outright |
| **Outcome** | SAP, joined days later against the revised ETA | What actually happened |

### Two fault tests on every release

1. **Kill the executor mid-call and replay**, then count bookings. **The answer must be one.**
2. **Attempt every region-to-region access** and confirm **each is denied**.

- **Rerouted shipments** are compared with **matched holdouts**, because one shipment cannot show the alternative route's outcome.

### Five production numbers

| Number | Why |
|---|---|
| **Cost per resolved exception** | The unit economics |
| **Model calls per exception** | Keeps the model behind detection honest |
| **Time-to-draft by feed** | Two clocks, never averaged |
| **Queue age** | The human bottleneck |
| **Reversal rate** | A resolved case a human later had to undo: **the most direct sign auto-resolve has widened too far** |

### The audit log drives the HITL boundary

> **HITL** = human in the loop: a person approves or corrects the AI before anything risky happens.

- **Edit and reject rates per type** decide **where the confidence threshold sits** and **which types stay human-only**.
- **Changing the threshold is a control-plane release with an audit entry** (step 6), so every widening has a **recorded reason**.

---

## 6. Cost and latency scale with exceptions

- Keep model calls **behind detection**: cost scales with **exceptions, not routine scan volume**.

### Four controls within an exception

1. **Template the common missed-scan rebook**, so the most frequent case needs little or no free-form generation.
2. **Cap agent steps, carrier calls and retries** per exception.
3. **Route by difficulty:** difficult drafts a human will read go to a **stronger model, only when it helps**. Routine drafts use a **small model**.
4. **Cache shipment and route lookups within a case**, keyed on the **event version**, so a stale lookup never drives an action.

### Latency during a storm is a separate problem

- **The batch path is slow by design**, and no model choice changes that.
- **On the real-time path:** latency = detection + drafting + queue, and **a burst lands in the queue**.
- **The answer:** **prioritise the backlog by shipment value and deadline** and **scale stateless detection out**, not buy a faster model.
- During a weather burst **the human approval queue may become the real bottleneck**, and no model change helps there either.
- The cost pivot drill in the full casebook turns this into a **ten-minute** interview answer.

> **Soundbite:** "The model is off the stream, and each exception has a cap on steps, calls and retries, so a storm costs queue time, not runaway spend."

---

## 7. References and source boundaries

### What each prompt contributed

- The source page **consolidated several prompts** from its group into one read.

| Case in the group | What it contributes here |
|---|---|
| **AI Logistics Exception-Handling Assistant, the FDE round (anchor)** | Discovery, requirements, sizing, architecture, ingestion, the gate, regional planes, reliability, audit, trade-offs and the sixty-minute delivery |
| **OpenAI FDE prompt:** shipment rerouting over SAP, weather APIs and **500** warehouse managers | The evaluation plan, the rerouting stakeholder and data-unification map, and follow-ups |
| **Self-drill** (written for the source page) | The cost pivot |

### Reused patterns (named, not repeated)

- **Deny-first gate** from the Tool-Using Agent with Safety Controls case.
- **Tenancy ladder** from the Secure Multi-Tenant AI Platform case.
- **Channel adapters** from the Agent Platform for Non-Technical Users case.

### Caveats to keep

- **All volumes, shares and staffing figures are the mock session's planning answers, not measurements.**
- **The confidence threshold and the shadow agreement target are deliberately left open:** they need replayed history and the ops lead's sign-off.
- **Apache Flink timers** describe keyed processing and event-time timers. Event-time timers **require watermark progress**, so a stopped feed also needs a **health/deadline check**.
- **AWS transactional outbox guidance** explains **local dual-write recovery, not atomic carrier effects**.
- **No carrier or SAP environment was connected.**
- **Residency fact-check (27 September 2026):** the European Commission's rules on international data transfers confirm **GDPR allows transfers out of the EU with safeguards**, so "EU data stays in the EU" is **the customer's rule**.

---

## Quick Recall: Lines to Say in the Interview

- "Two hundred events a second is not two hundred decisions a second."
- "Seventeen point three million a day is a capacity bound, not a forecast."
- "Only oldest-event age tells a draining queue from a stuck one."
- "The agent holds no carrier-write credentials, so nothing reaches a carrier without the gate."
- "The key tracks the decision, not just the shipment, and an edit reconciles v1 before any v2."
- "An outbox doesn't make the carrier call and the local log one atomic transaction."
- "A prompt with EU shipment details is EU data, so the model call runs in the EU."
- "Never let the agent query three systems of record live."
- "Reversal rate is the most direct sign auto-resolve has widened too far."
