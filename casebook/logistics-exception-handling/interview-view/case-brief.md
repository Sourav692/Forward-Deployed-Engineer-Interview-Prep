# Logistics Exception Handling — Case Brief (Interview Format)

> **The case in one line:** an assistant that spots stalled shipments and drafts a fix, where the agent proposes, a separate gate decides and customs never reaches the automatic path.

## 30-Second Cheat Sheet

- **The customer:** a logistics operator shipping across the **US, the EU and APAC** through many carriers.
- **An exception:** a shipment that should have moved and did not (customs hold, missed scan, weather delay).
- **Today:** about **150 ops agents** decide what to tell the customer or the carrier.
- **The assistant:** watches feeds, spots exceptions, proposes a resolution. A **narrow set of low-risk cases** auto-resolves; everything else is a **draft** an ops agent approves, edits or rejects.
- **Rule 1:** **customs and regulatory holds always go to a human**, whatever the model thinks.
- **Rule 2:** **no automated carrier action runs twice or runs without an audit row**.
- **Rule 3 (the customer's):** **EU shipment data stays in the EU**.
- **The pattern:** the **agent proposes and the gate decides**.

---

## 1. A shipment that should have moved and did not

### The problem

- A logistics operator ships goods across the **US, the EU and APAC** through **many carriers**.
- Some shipments stall:
  - A **customs hold** stops a parcel at a border.
  - A carrier **misses a scan**, so nobody knows where the parcel is.
  - A **storm** delays a whole route.
- Each stall is an **exception**: a shipment that should have moved and did not.
- Someone in operations then decides what to tell the customer or the carrier. About **150 ops agents** do that work today.

### What the operator wants

- An assistant that **watches the shipment feeds**, **spots exceptions** and **proposes a resolution**:
  - The **next expected scan**.
  - A **message for the customer**.
  - A **carrier call**, such as a rebooking.
- A **narrow set of low-risk cases** may resolve automatically.
- Everything else becomes a **draft** that an ops agent **approves, edits or rejects**.

### The rules that dominate the design

- **Users are few and the stakes are high.**
- **Customs and regulatory holds always go to a human**, whatever the model thinks.
- **No automated carrier action may run twice or run without an audit row.** A duplicated rebooking or refund is real money and a real mess.
- **EU shipment data must stay in the EU.** This third rule comes from the customer.

### The core idea (the source's figure, as a flow)

**carrier feeds → exception detection → agent drafts a resolution → gate → (run once + audit row) or (ops agent queue)**

- **Carrier feeds** produce events.
- **Detection** decides which events are exceptions.
- **The agent** drafts a resolution for each exception.
- **The gate** is a separate, deterministic component. It answers one question: **may this draft run automatically?**
  - **Yes** → the action runs **exactly once** and is recorded.
  - **No** → the draft goes to a human.

### Terms that recur

| Term | Meaning |
|---|---|
| **Exception** | A shipment that should have moved and did not |
| **Webhook** | A carrier pushing an event to us the moment it happens |
| **Batch drop** | A carrier leaving a CSV or EDI file on a schedule |
| **EDI** | Electronic data interchange: the long-standing structured format for trade documents |
| **Idempotency key** | An identifier on an action, so repeating the request returns the first result instead of doing the work twice |
| **Circuit breaker** | Stops calling a dependency that keeps failing and sends the work elsewhere, here to a human |
| **Policy gate** | The deterministic component that decides auto-run versus human |

---

## 2. Follow a missed scan in Frankfurt

The source traces one exception end to end: a parcel due to be scanned at a Frankfurt hub, and the scan never arrived.

1. **Normalise.** The carrier's webhook, or the next line of its batch file, becomes **one normalised event**.
2. **Detect.** Detection recognises a **missed scan** and pulls the shipment's **value**, its **route** and any **freeze rules** that apply.
3. **Gate.** The policy gate looks at the case.
   - A **weather delay with a known playbook** might auto-message the customer.
   - A **customs hold always queues a human**.
4. **Draft.** The ops agent sees a draft (next expected scan, customer text, proposed carrier call) instead of discovering that the system silently wrote to a carrier.
5. **Execute once.** If the gate allows auto-resolution, the action runs **once** through an **execution gateway** and writes an **audit row**.
6. **Later variants** add SAP and weather signals. **The gate does not get looser** when they arrive.

- **The whole path:** feed → detect → policy → draft or narrow auto-action → audit.
- **The design kept out:** "just ping the carrier for every blip." That puts a model and a carrier call behind every routine event: **expensive and dangerous**.

### The trace with numbers

> **Caveat:** these numbers are **illustrative, not from the source**.

1. The Frankfurt parcel is worth **$320**. The route is one the carrier has rebooked many times.
2. The agent proposes "rebook on the next linehaul and tell the customer the new date", with confidence **above the agreed threshold**.
3. **Customs first.** Detection typed this case as a missed scan, so it is **provisionally non-customs**.
   - Before auto-action, **confirm current carrier/customs status from authoritative fields**. A detector label alone can be wrong.
   - **Unknown, conflicting or stale status → human.**
4. **Value and confidence.** **$320 is under $500** and confidence meets the threshold.
5. **Execute.** The rebooking runs **once** with an **idempotency key**.
6. **Audit.** The log records the **verdict, the draft and the result**.
7. **Change one fact:** detection types the case as a **customs hold**. The same confident draft goes to an ops agent. **Nothing the agent says can change that.**

---

## 3. What you need to design

### The task

- Design the **exception-handling assistant** for **one mid-size logistics customer**.
- Explain it **end to end at interview depth**, starting from its **dangerous constraint**.
- Then hold up under follow-ups on:
  - Event ingestion and sizing
  - The policy gate
  - Idempotent execution
  - Regional data residency
  - Evaluation and rollout

### Who it's for

- Engineers preparing for **Forward Deployed, solutions or applied-AI** engineering interviews.
- Especially a round asking for an **event-driven agent that takes real actions under a policy gate**.

### What it assumes you know

- **Event streaming and batch ingestion**
- **LLM agents with tool calls**
- **Idempotent writes** to external systems

> **LLM** = large language model: reads and writes text. Powerful, but it will confidently make things up if you let it.

### The related prompt (same system)

| Variant | What changes |
|---|---|
| **Shipment rerouting** over SAP data, real-time weather APIs and **500** regional warehouse managers | **SAP** becomes both a source and a target. **Weather** adds a predictive signal. The **approval surface widens**. **The gate does not get looser.** |

- The walkthrough builds the **anchor design first**. The rerouting variant has its own deep dive.
- Practice drills (follow-ups, the cost pivot, the hour plan) live in **the full casebook**.

---

## Quick Recall: Lines to Say in the Interview

- "The agent proposes and the gate decides."
- "Customs and regulatory holds always go to a human, whatever the model thinks."
- "No carrier action runs twice, and none runs without an audit row."
- "EU data stays in the EU, because the customer requires it."
- "A detector label alone can be wrong, so confirm customs status from authoritative fields."
- "Pinging the carrier for every blip is expensive and dangerous."
- "SAP and weather arrive later, and the gate does not get looser."
