# Air-Gapped AI System — Case Brief (Interview Format)

> **The case in one line:** run useful AI inside a network with no route out, and leave the customer's own people able to keep it running.

## 30-Second Cheat Sheet

- **The setting:** an **enclave**, a restricted network with **no route to the internet**.
- **The work:** analysts get documents **classified**, fields **extracted** or passages **redacted**, from documents that can never leave.
- **The hard constraint:** nothing crosses the enclave's **network, artifact, identity or audit** boundaries at runtime.
- **The core idea:** **build outside, prove the bundle offline, then deploy inside.** Nothing at runtime reaches out.
- **Two flows:** a **document request** (synchronous, all local) and a **release** (slow, asynchronous, run by operators).
- **Where the case is won or lost:** the release. A bundle missing one **transitive dependency** must **fail closed**.
- **The fixed facts:** **1,000 users**, **20 QPS peak**, **50 million pages**, a **GPU pool that cannot grow**.

> **Outcome line (learn it word for word):** "maintainable AI that runs locally and never crosses the enclave's network, artifact, identity or audit boundaries."

---

## 1. Run useful AI inside a network with no way out

### What the customer wants

- They run an **enclave**: a restricted network with no route to the internet.
- They want AI inside it, and they want **their own people** to keep it running after the build team leaves.
- Analysts need answers from documents that **can never leave** the enclave:
  - classify a packet of documents;
  - extract specific fields;
  - redact sensitive passages.
- Every model, index and software package arrives through an **approved transfer**. Nothing inside can download anything.

### The hard constraint is the boundary

- Nothing crosses the enclave's **network, artifact, identity or audit** boundaries at runtime.
- The system can't fetch a model, pull a package or reach a telemetry endpoint when it needs one.
- **An ordinary cloud app behind a firewall fails this test** the first time:
  - its installer fetches a package;
  - its model calls an external endpoint;
  - its crash reporter phones home.
- The source states the goal as **one outcome line**, and every later decision is tested against it.

### The key terms

| Term | Meaning |
|---|---|
| **Enclave** | A restricted network with no route to the internet |
| **Air gap** | The physical or logical separation that keeps the enclave offline |
| **Bundle** | A signed release package: models, services, dependencies and a manifest |
| **Manifest** | A list of every artifact in the bundle and its hash |
| **Pinned dependencies** | Exact, locked versions |
| **Transitive dependency** | A package needed by another package, not named directly |
| **Attested** | Given a signed record of how it was built |
| **Trust roots** | The locally held keys that decide which signers are trusted |
| **Canary node** | One node that takes the new release first |
| **Fail closed** | Refuse the action and keep the current state when a check can't pass |
| **OCR** | Optical character recognition: turns scanned pages into text |

### The core idea in one flow

**connected build world → signed release bundle → transfer staging zone → offline checks (intact? complete? compatible?)**
- **Pass** → offline registry → local model and retrieval in the enclave.
- **Fail** → stop, and **keep the evidence**.

- A bundle that passes enters the **offline registry** and becomes deployable.
- A bundle that fails **stops where it is**, and its evidence is kept for investigation.
- **There is no third path** where the system reaches outside to fix the problem.

---

## 2. Follow one document and one release

Two flows run through the system, and the design treats them very differently.

### The document request (synchronous, all inside)

1. An analyst inside the enclave **submits a packet** of documents.
2. The **local identity provider** confirms who the analyst is.
3. The **document pipeline**:
   - runs OCR;
   - parses and chunks the text;
   - retrieves context;
   - calls the **local model server**;
   - scores the output;
   - applies redaction.
4. The analyst receives a **typed result tagged with the model version** that produced it.
5. The **local telemetry stack** records an audit event.

- Every step happens inside the enclave, **synchronously**, with **no external dependency**.

### The release (asynchronous, run by operators)

1. A new model or patch is **built on the connected side** from pinned dependencies.
2. It is **scanned, attested, signed** and exported as a bundle with a **manifest**.
3. The bundle waits in a **quarantined staging zone**.
4. It is **verified offline** against the enclave's own **trust roots**.
5. It is **imported** to the local registry.
6. It is tried on a **canary node**.
7. It is **promoted or rolled back**.

- This flow is **slow, asynchronous and run by operators**. Users never wait on it.

### The failure that decides the case

1. The signed bundle arrives.
2. One **transitive dependency** never made it into the offline mirror.
3. With no network, **a retry can't conjure a file nobody copied in**.
4. Correct behaviour: **fail closed**.
   - Refuse to promote.
   - Keep the evidence.
   - Leave the running release untouched.

> **Soundbite:** "The release flow is where this case is won or lost. A retry can't create a file nobody copied in, so a missing dependency fails closed."

---

## 3. What you need to design

### The task

- You are the **FDE** (Forward Deployed Engineer): you work with the customer, find the real problem and ship a working system in their environment.
- Bring generative AI into this air-gapped environment and **make the boundary the centre of the design**.

### Five groups care about the outcome

| Group | What they need |
|---|---|
| **Security officer** | Proof the boundary holds and every change can be audited |
| **Operations** | A system it can repair on site at 2 a.m. without calling the vendor |
| **Analysts** | Trustworthy results faster than manual work |
| **Program sponsor** | A gain they can measure from inside the enclave |
| **External build team** | A clean handoff |

### The four fixed facts

| Fact | Value |
|---|---|
| Users | **1,000** |
| Peak load | **20 queries per second** (QPS) |
| Corpus | **50 million pages** |
| GPU pool | **Fixed: it cannot grow** |

- **Every other figure** in the source (memory per replica, tokens per request, throughput, rollout weeks, thresholds) is an **illustrative assumption by the source author, not a measurement**.
- This prototype **guarantees no model, hardware performance, accreditation or commercial platform**.

### Who it's for

- Engineers preparing for **forward deployed, solutions or applied-AI** interviews set in **regulated, defence or on-premises** settings.

### What it assumes you know

- Retrieval-augmented generation (RAG).
- Serving a model on your own GPUs.
- Basic release engineering: artifact registries, signing and rollback.

### How the sections divide the work

- **Design walkthrough:** the interview answer, in order.
- **Technical deep dives:** the records, the verifier code and the trade-offs.
- **Practice** (in the full casebook): the source worksheet, drills and model answers as exercises with worked answers behind reveals.
- **Quick review:** the card for the night before.

---

## Quick Recall: Lines to Say in the Interview

- "Build outside, prove the bundle offline, then deploy inside. Nothing at runtime reaches out."
- "Nothing crosses the network, artifact, identity or audit boundaries at runtime."
- "A cloud app behind a firewall fails the first time its installer fetches a package."
- "Document requests are synchronous and local; releases are asynchronous and run by operators."
- "A missing transitive dependency fails closed: refuse to promote, keep the evidence, leave the running release alone."
- "Four fixed facts: 1,000 users, 20 QPS peak, 50 million pages, a GPU pool that can't grow. Everything else is illustrative."
- "Maintainable AI that runs locally and never crosses the enclave's boundaries."
