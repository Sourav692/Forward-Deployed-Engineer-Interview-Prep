# Air-Gapped AI System — Quick Review (Interview Format)

> **One sentence:** build outside, prove the bundle offline, then deploy inside. No bundle enters until it has proved, offline, that it is intact, complete and compatible, and every failure keeps the running release untouched.

## 30-Second Cheat Sheet

- **Outcome line:** maintainable AI that runs locally and **never crosses** the enclave's network, artifact, identity or audit boundaries.
- **Defend first:** **no internet at runtime**.
- **Sizing:** ~**22 GB** per replica (24 GB too tight); **477 replicas** → challenge the request mix, never ask for hardware.
- **Architecture:** connected build world + offline runtime, **signing and transfer staging** the only bridge.
- **First production gate:** **intact, complete and compatible**, proved offline.
- **Failure policies:** fail closed, degrade, queue or human. **A library that calls home is a leak.**
- **Records:** ReleaseManifest, ModelDeployment, append-only **OfflineAuditEvent**.
- **Delivery:** four phases, six health metrics, three-row dashboard, explicit rollback triggers.

---

## 1. Recall the boundary, the gate and the recovery path

### Outcome line

- **Maintainable AI that runs locally and never crosses the enclave's network, artifact, identity or audit boundaries.**
- **The boundary is the design.**
- **Defend the no-internet-at-runtime assumption first:** relaxing it later simplifies the design, but assuming the reverse breaks it.
- **Measure success** with **analyst turnaround per case**, which the customer can check from inside.

### Sizing

| Item | Value |
|---|---|
| Users | **1,000** |
| Peak | **20 QPS** |
| Corpus | **50 million pages** |
| GPU pool | **Fixed** |
| Illustrative memory per replica | ~**22 GB**, so a **24 GB** card is too tight |
| Replica formula | 20 QPS × 2,000 tokens ÷ (120 tokens/s × 70%) = **477 replicas** |

- **477 means challenge the request mix:** retrieval, rules, batch, smaller model, offline preprocessing, narrower interactive scope.
- **Never ask for hardware.**

### Architecture

- A **connected build world** and an **offline runtime**, with **signing and the transfer staging zone** as the only bridge.
- **Nine components** in dependency order.
- The **offline registry** is the one system of record for deployable artifacts. **No runtime falls back to an older cached copy.**
- **Requests are synchronous; updates are asynchronous.**

### First production gate

> **Say it word for word:** "No bundle enters the enclave until it has proved, offline, that it is intact, complete and compatible."

- Each release ships as a **signed manifest** listing every artifact hash and declaring every dependency.
- So a missing package **fails before installation, not at runtime**.

### Failure policies

| Condition | Policy |
|---|---|
| Missing transitive package or corrupted artifact | **Fail closed**, keep evidence, leave the running release untouched, add a **closure preflight** |
| Signature and authentication checks | **Fail closed** |
| Stale index | **Degrade** with a freshness warning |
| Ingestion | **Queue** in a bounded buffer |
| GPU memory pressure | Fall back to a **pre-approved smaller model**, or queue |
| Certificate expiry | **Admin actions stop**; permitted reads degrade |
| Trust-root updates and promotion | Need a **human** |

- **Every observability path is local-first**, because **a library that calls home is a leak**.

### Records and code

| Record | Role |
|---|---|
| **ReleaseManifest** | What may deploy |
| **ModelDeployment** | What is live, `staged` to `retired` |
| **OfflineAuditEvent** | Who did what; **append-only** |

- **Promotion** uses **optimistic concurrency**; **analysis and validation** are **idempotent**.
- **Both verifier sketches** use **HMAC scaffolding**. Before production they need:
  - a real asymmetric signature;
  - path containment;
  - proven dependency closure;
  - durable audit.

### Model and index

- **Version them as a compatible pair.**
- New weights that change **embeddings or tokenisation** force a **rebuild or a parallel index**.
- **Keep the old pair serving** until compatibility is proved.

### Trade-offs

| Trade-off | Default |
|---|---|
| Model size | The **smallest model that clears the quality bar** on the customer's documents |
| Packaging | **Containers or an appliance** by the customer's existing standard |
| Update frequency | **Fewer, more trusted releases**, security patches on a **separate track** |
| Placement | **Start central**, fall back to workstations for isolated teams |

### Delivery

1. **Identical staging.**
2. **Rehearsed signed transfer.**
3. **One-node canary.**
4. **Tested rollback bundle with runbooks.**

- Each phase has an **owner and exit gate**.
- **Six health metrics** with owners and alert rules, a **three-row dashboard**, a **four-item risk register** and explicit **rollback triggers**.
- **Success means** analysts use it, documents move faster and **the local team can keep it running**.

---

## Flashcard Drill

<!-- DIAGRAM:quick-review START -->
The HTML version has an interactive flashcard deck built from this page. Every card's answer also appears in the sections on this page, except the cards marked "added", which come from the full casebook's Practice follow-ups.
<!-- DIAGRAM:quick-review END -->

---

## Quick Recall: Lines to Say in the Interview

- "Maintainable AI that runs locally and never crosses the enclave's network, artifact, identity or audit boundaries."
- "If the customer relaxes the no-internet assumption later, the design only gets simpler."
- "22 gigabytes a replica, so a 24 gigabyte card is too tight."
- "477 replicas means the request mix is wrong, not that I need more GPUs."
- "Signing and the transfer staging zone are the only bridge."
- "Intact, complete and compatible, proved offline, before anything enters."
- "A missing package fails closed, keeps the evidence and leaves the running release alone."
- "Version the model and the index as a pair, and keep the old pair serving until compatibility is proved."
- "Success is analysts using it and the local team keeping it running."
