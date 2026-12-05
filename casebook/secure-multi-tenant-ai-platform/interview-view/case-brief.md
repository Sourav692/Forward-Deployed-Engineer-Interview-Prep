# Secure Multi-Tenant AI Platform — Case Brief (Interview Format)

> **The case in one line:** one affordable AI platform for about 500 customer organisations, where no tenant's bytes ever reach another tenant through a row, a cache, a log, a queue or a prompt.

## 30-Second Cheat Sheet

- **The product:** one shared AI platform hosting **LLM inference**, **RAG assistants** and **bounded agents** for many customer organisations.
- **The scale:** about **500 tenants**.
- **The promise:** **no cross-tenant read, write, cache hit or model-context leak**. Acme never sees Globex's documents.
- **Why a `tenant_id` column isn't enough:** it protects one table, and only when every query remembers to filter on it.
- **The shape:** derive tenant context **once** from verified identity, **freeze** it, and enforce it at **seven independent layers**: row, object, cache, queue, log, vector index and key.
- **The money and fairness rules:** meter spend **before** the model call; **fair queues** stop one heavy tenant from slowing the rest.
- **The default:** **shared infrastructure**, with a **dedicated tier** decided by policy, not by customer size.
- **The dangerous failure:** a query, cache lookup, queue message or export that runs **without a tenant predicate** and reads whatever matches.

---

## 1. One platform, many customers, no shared bytes

### The situation

- A provider wants **one AI platform for many customer organisations**.
- **Why one platform:** building and operating a separate stack per customer costs too much.
- **Acme** and **Globex** both use the platform.
- Acme must never see Globex's documents, whether the leak comes through:
  - a **database row**
  - a **cache hit**
  - a **log line**
  - the **text placed in a model's prompt**

### The terms that carry the whole case

| Term | Meaning |
|---|---|
| **Tenant** | A customer organisation: a company with its own users, documents, policies, budget and contract |
| **Tenant context** | The tenant a request acts for, derived once from verified identity and frozen on the request |
| **Tenant predicate** | The `tenant_id = …` condition that scopes a read or write to one tenant |
| **Dedicated tier** | Its own cluster, region or keys, for tenants whose residency, risk or performance needs justify the cost |

### Why one row label fails

- Putting a `tenant_id` column on every row **does not deliver the promise**.
  - It protects **one table**.
  - It works **only when every query remembers** to filter on it.

### What the design does instead

- **Derives tenant context once** from verified identity and **freezes** it on the request.
- Has **seven layers** enforce it **independently**: row, object, cache, queue, log, vector index and key.
- **Meters spend before the model call.**
- Uses **fair queues** so one heavy tenant can't slow the rest.
- Applies **region rules to logs and backups** as well as primary data.
- **Offboarding proves** that keys and copies are gone.

### The core idea in its smallest form

**verify identity → freeze tenant context → quota check**
- **Within quota** → tenant-scoped retrieval → model call → audit.
- **Over quota** → degrade **only that tenant**.

### Shared by default

- **Shared infrastructure is the default.**
- A **dedicated tier** (own cluster, region or keys) exists for tenants whose **residency, risk or performance** needs justify the extra cost.
- The platform decides that **by policy, not by customer size**.

---

## 2. Follow Maya's request through the platform

**The request:** Maya works at Acme and asks the platform's assistant about her company's contracts. Six things happen, and each one is a design decision this case explains.

> **SSO (single sign-on)** = one company login for every application. **IdP (identity provider)** = the service that holds Acme's user accounts.

1. **SSO proves Maya belongs to Acme.**
   - The platform receives a **signed token** from Acme's IdP.
   - It maps that verified identity to tenant `acme` and **freezes** the tenant on the request.
   - Nothing later in the request can change it.
2. **Quotas and region rules apply.**
   - Acme may be **Frankfurt-only**.
   - That rule covers its **logs and backups**, not only its documents.
3. **Retrieval, cache and the model see only Acme bytes.**
   - Every store the request touches is scoped to Acme.
   - The retrieved text is **checked once more** before it enters the prompt.
4. **If Globex is noisy, Maya is protected.**
   - **Fair queues** keep Globex's burst from making Maya wait.
   - **No hot cache entry** is shared across tenants.
5. **Spend is metered before the model call.**
   - Acme's traffic can't consume Globex's budget.
   - A bill after the fact is **never the only control**.
6. **If Acme leaves the platform,** the provider reports these **separately**:
   - verified deletion
   - any inaccessible retained backups
   - pending key destruction
   - named retention exceptions
   - It must **not claim every copy is gone** before those lifecycle steps finish.

> **Soundbite:** "Verify the tenant once, enforce it everywhere, then meter and isolate."

- **Arbitrary tenant plugins stay out of the platform core.** Code the tenant supplies would run inside the boundary the platform is trying to protect.

---

## 3. The design task and what it covers

### The task in one sentence

Design **one affordable AI platform for about 500 tenants** with **no cross-tenant read, write, cache hit or model-context leak**.

| What it hosts | In plain words |
|---|---|
| **LLM (large language model) inference** | The model that reads and writes text |
| **RAG (retrieval-augmented generation) assistants** | Fetch relevant documents first, then ask the model to answer from them |
| **Bounded agents** | Agents with limits on what they may do |

- The model receives **only tenant-scoped inputs**.
- It **never decides** which tenant a user belongs to or what that user may do.

### The dangerous failure

- A **query, cache lookup, queue message or export** that runs **without a tenant predicate** and reads whatever matches.
- **Why it's far worse than a bad answer:** it discloses another customer's data.
- A good design makes a missing predicate **impossible rather than unlikely**.

### Variants that share this platform's foundation

This case is the **anchor** for a group of problems that reuse the same tenant context and request path and change what dominates.

| Variant | Shared foundation | What changes |
|---|---|---|
| **Secure platform for 500 tenants** | Identity-derived scope, layered isolation, quotas, regional routing | Full platform design and the shared-versus-dedicated choice |
| **Per-customer GenAI budgets** | Same tenant context and request path | Meter before the model call; attribute spend and key caches by tenant and permission |
| **One unusually active tenant** | Same admission and usage ledger | Tell healthy adoption from a loop or abuse before throttling |
| **Cross-tenant retrieval incident** | Same retrieval and access-control boundary | Detect a mismatched request and document tenant, roll back the filter, purge the cache, notify the affected customer |

### The four source cases (all kept)

| Source case | What it supplies |
|---|---|
| **Anchor case** | Design, requirements, sizing, enforcement, evaluation, rollout and delivery plan |
| **Per-customer budgets** | The cost drill |
| **High-usage tenant** | A scenario answer |
| **Cross-tenant retrieval leak** | An incident with its telemetry |

- **Where they appear:** the design in the walkthrough, the mechanisms in the deep dives, the drills in Practice (in the full casebook).
- **Boundary with a sibling case:** the **Enterprise Knowledge Assistant** case owns the detailed two-layer retrieval enforcement. This case applies it to tenants and extends isolation to **every path that doesn't involve retrieval**.

### Who it's for

- Engineers preparing for **Forward Deployed, solutions or applied-AI** interviews.
- Especially a round asking for a **shared AI platform** or **tenant isolation**.

### What it assumes you know

- Single sign-on
- Database **row-level security**
- Caching
- Retrieval
- Basic cloud architecture
- Each is explained where the design relies on it.

### How to use the sections

- **Design walkthrough:** work through it in order.
- **Technical deep dives:** for follow-up questions.
- **Practice** (in the full casebook): attempt it before opening the answers. The source's external worksheet isn't connected; Practice includes a local worksheet instead.
- **Quick review:** return to it the night before an interview.

---

## Quick Recall: Lines to Say in the Interview

- "One platform for about 500 tenants, with no cross-tenant read, write, cache hit or model-context leak."
- "A `tenant_id` column protects one table, and only when every query remembers it."
- "Tenant context is derived once from verified identity and frozen on the request."
- "Seven layers enforce it independently: row, object, cache, queue, log, vector index and key."
- "Spend is metered before the model call; a bill after the fact is not a control."
- "Shared by default; dedicated by policy, not by customer size."
- "The model never decides which tenant a user belongs to."
