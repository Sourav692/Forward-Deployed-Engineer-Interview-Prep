# Configurable Platform for Customer Workflows — Case Brief (Interview Format)

> **The case in one line:** one workflow product, ten customers who each want their own fields, approvals, branding and integrations, and a design that gives them that without ten forks.

## 30-Second Cheat Sheet

- **The product:** a customer employee submits a request, it moves through **approvals**, and it **updates other systems** when it finishes.
- **The pressure:** **ten customers** each want their own form fields, approval chain, branding and integrations.
- **The risk:** satisfying each one with its own copy of the code, a **fork**, until nobody can upgrade the ten codebases together.
- **The hard constraint:** customisation must be **safe, versioned and supportable**.
- **The authors are not experts:** much of the configuration is written by **customer administrators**, so the platform can't assume careful authors.
- **The core idea:** each configuration becomes a **version that never changes**, a **per-tenant flag** decides which version runs, and **rollback flips the flag back**.
- **Two choices make it work:** the **control plane is split from the data plane**, and published versions are **immutable**, tracked by an append-only **deployment ledger**.

---

## 1. Ten customers, one workflow product

### The product and the risk

- A vendor sells **one workflow product**:
  - A customer employee submits a request.
  - The request moves through approvals.
  - It updates other systems when it finishes.
- **Ten customers** now want it. Each wants its own **form fields, approval chain, branding and integrations**.
- Everyone agrees on the headline, **"one platform for similar workflows"**, and on very little underneath it.
- **The risk:** the team satisfies each customer with its own **fork** and ends up with **ten codebases** nobody can upgrade together.

### The terms that carry the whole case

| Term | Meaning |
|---|---|
| **Fork** | A customer's own copy of the code |
| **Tenant** | One customer's isolated slice of the shared platform |
| **Configuration** | Data a tenant supplies (field definitions, approval rules) that changes how the shared product behaves for that tenant **without changing its code** |
| **Control plane** | Where configurations are written, checked, versioned and promoted |
| **Data plane** | Where live workflows run for real users |
| **FDE (Forward Deployed Engineer)** | Sits with the customer, works out the real problem and ships a working system in the customer's environment |
| **Deployment ledger** | An append-only record of which version is live for each tenant |

### The hard constraint: safe, versioned and supportable

- **No change may skip authorisation** or switch on behaviour nobody reviewed.
- **Every tenant can see** which workflow definition is live.
- **Support can trace a fault** and roll a bad configuration back.
- Much of the configuration is written by **customer administrators, not engineers**, so the platform can't assume its authors are careful or expert.

### The core idea in one sentence

- Each configuration becomes a **version that never changes**.
- A **per-tenant flag** decides which version runs.
- A **rollback flips the flag back**.

**The figure as a flow:** admin edits a configuration → save a draft → validate and authorise → (fails → rejected, **nothing written**) → (passes → **published version**) → tenant flag exposes it to **one tenant**, then a **cohort** → serves live workflows.

### Two choices make that path work

1. **Split the control plane from the data plane.**
   - Risky change management stays away from the workflows customers are running.
2. **Make published versions immutable.**
   - A tenant flag switches a version on for one tenant, then a cohort.
   - An append-only **deployment ledger** records which version is live.
   - Because the ledger only grows, **a rollback is a new event** pointing at an earlier version, not an edit that erases history.

---

## 2. Follow one change from edit to live

**The tenant:** the source's own worked tenant, `acme`.

- **The request:** add a **compliance approval** after the manager approval on a purchase workflow, and sync completed requests to the **CRM**.
- The administrator edits Acme's configuration against the versioned template **`tpl-9`**.

> **CRM** = customer relationship management system, the sales and customer system of record (for example Salesforce).

> **Caveat:** the compliance step and the CRM sync are **illustrative**. The tenant, template and version numbers come from the source's deployment walkthrough.

1. **Save.**
   - The draft is stored quickly and durably.
   - Nothing is live yet.
2. **Validate.**
   - The validator checks the draft's **structure**, its **approval rules** and its **adapter mappings**.
   - Suppose the new rule sends compliance back to the manager under a condition that **never turns false**. The approval graph then contains a **cycle**, and publication **fails closed**.
3. **Test.**
   - The **tenant test harness** replays Acme's contract tests: a form submission, approval routing, odd inputs and a **stubbed CRM call**.
4. **Publish.**
   - The registry stores **configuration version 17** as an **immutable artifact** with its schema version, author and release metadata.
5. **Expose.**
   - An operator creates a deployment for Acme with an **idempotency key**.
   - A tenant flag exposes **version 17 to Acme only**.
   - Other tenants keep running their own versions.
6. **Observe, then promote or roll back.**
   - Support watches **step latency**, **adapter errors** and **loop detection**.
   - If the release misbehaves, a rollback **appends a new ledger event** pointing Acme at its previous version.

> **Idempotency key** = a client-chosen identifier that lets the server recognise a retry, so the same request never creates two deployments.

### The split of responsibility (the case in miniature)

| Who | Decides |
|---|---|
| **Acme administrator** | What the fields and approvals **mean for their business** |
| **Platform** | Whether the configuration is **well formed, permitted and safe to run** |
| **Vendor operator** | Signs off each change before production (**an assumption** we state in discovery) |

---

## 3. What you need to design

### The task

- Design the configurable platform **at interview depth**, starting from its outcome:
  - **One stable product core.**
  - Customisation that is **safe, versioned and supportable**.
- **The dominant constraint:** ten customers' differences must **never become ten forks**.

### Be ready for follow-ups on

- **Peak deployment load**
- **Validation at publish time**
- **Idempotent deployment calls**
- **Sandboxed extensions**
- **Approval loops**
- **Tenant isolation**

### Who it's for

- Engineers preparing for **Forward Deployed, solutions or applied-AI** engineering interviews.
- Especially a round on **multi-tenant SaaS**, **low-code or workflow products**, or any customer request for "configuration" that could turn into a fork.

### What it assumes you know

- Multi-tenant SaaS
- API design and **idempotency**
- Basic release practice: **feature flags** and **rollback**

### How to use the sections

| Section | What it holds |
|---|---|
| **Design walkthrough** | The **eight steps**, in order. Each answers a question an interviewer will ask. |
| **Technical deep dives** | The records, API contracts, publish-path code and the source's notes on gaps |
| **Practice** (full casebook) | Attempt the worksheet before opening the worked answers, then reread the steps where your answer fell short. Its **level calibration** is worth reviewing the night before. |
| **Quick review** | The card for the night before |

- The source's separate interactive worksheet isn't connected to the site. Its prompts and model answers are reproduced in **Practice in the full casebook**.

---

## Quick Recall: Lines to Say in the Interview

- "Ten customers' differences must never become ten forks."
- "Keep one stable product core, and allow customisation that is safe, versioned and supportable."
- "Each configuration is a version that never changes; a tenant flag decides which one runs."
- "Rollback flips the flag back, and the ledger records it as a new event."
- "The control plane changes configuration; the data plane runs live workflows."
- "The customer decides what a field means. The platform decides whether it's safe to run."
- "A cycle in the approval graph fails closed at publish."
