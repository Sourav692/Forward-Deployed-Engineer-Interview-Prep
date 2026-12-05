# Configurable Platform for Customer Workflows — Quick Review (Interview Format)

> **One sentence:** keep one small, stable workflow core; put tenant differences into validated, immutable, flag-exposed configuration with an append-only ledger; deny arbitrary code; fail closed on loops; widen only on reuse.

## 30-Second Cheat Sheet

- **Outcome:** one stable core, customisation **safe, versioned and supportable**, so ten customers never become **ten forks**.
- **Authorship is architecture:** customer admins need **validation, previews, narrow building blocks and safe defaults**.
- **Publish is not exposure:** an immutable version goes live through a **tenant flag**; rollback flips it back.
- **The ledger says what's live:** `ConfigDeployment`, not `TenantConfig`.
- **Publish order:** parse → validate → authorise-by-policy → persist.
- **Idempotency:** same key and body → same deployment; changed body → **422**; still in flight → **409**.
- **Numbers:** 1,000/day ≈ **42/hour**; **250/hour** in the 2-hour window; validation **2–10 s**.
- **Exceptions have four homes:** configuration, adapter, shared service or core.

---

## 1. Recall the decisions

| Decision | What to say |
|---|---|
| **Outcome** | One stable product core with customisation that is safe, versioned and supportable, so ten customers never become ten forks. **Measure** variations shipped with no fork, hotfix or escalation, **not** configurable fields. |
| **Authorship is architecture** | Customer admins need validation, previews, narrow building blocks and safe defaults |
| **Two planes** | The control plane writes, checks, versions and promotes; the data plane runs live workflows. Risky change stays **off the hot path**. |
| **Publish is not exposure** | An immutable version goes live through a tenant flag, **one tenant then a cohort**; rollback flips the flag back |
| **The ledger says what is live** | The append-only `ConfigDeployment`, not `TenantConfig`, so **rollback is a new event** |
| **Publish order** | parse → validate → authorise-by-policy → persist; cheap checks fail fast and **nothing is written until all pass** |
| **Idempotency** | Same key and body returns the same deployment; a changed body gets **422**; a retry still in flight gets **409** |
| **Code is off by default** | Approved extensions run **sandboxed** with least privilege, resource caps and outbound limits |
| **Loops fail closed** | Cycle detection at publish or a **max-hop guard** at runtime; the tenant falls back to the **last known-good version** |
| **Exceptions have four homes** | Configuration, adapter, shared service or core, **tested in that decision order** |

---

## 2. Recall the numbers and gates

### Numbers

| Item | Value |
|---|---|
| **Average rate** | 1,000 versions a day ≈ **42 an hour** |
| **Peak** | Half of them in a **2-hour** window ≈ **250 an hour**, roughly **6x**, before retries |
| **Validation cost** | An assumed **2–10 seconds** → save is fast and durable, validation is queued and bounded, deployment is idempotent and retryable |
| **Deployment capacity** | Set by **fan-out** across tenants, regions and integrations, not by human edits |
| **Partition key** | **Tenant ID** |
| **At 10,000 versions/day** | Separate queues, worker pools, tighter plugin caps |
| **At 100,000 versions/day** | Per-tenant quotas, sharded queues, firmer isolation |
| **Sketch caps (illustrative)** | **50** fields, **10** approvals, **20** integrations, SLA of **1–168 hours** |

### Rollout gates

- [ ] The pattern is stable
- [ ] The customer accepts support and rollback
- [ ] Config cuts custom work
- [ ] Customers two and three reuse it
- **Widen only while fork count stays at zero.**

### Publish only when

- [ ] Validation passes
- [ ] Adapters are healthy
- [ ] Rollback is rehearsed
- [ ] The champion agrees

### Roll back on

- Repeated validation failures
- Unexpected integration errors
- Rising early-tenant incidents
- Unstable approvals

---

## 3. Close in one answer

> **Sixty-second close (source's version):** "Keep one small, stable workflow core and put tenant differences into declarative configuration that is validated, published as immutable versions and exposed one tenant at a time behind a flag, with an append-only ledger that makes every rollback a new event; deny arbitrary code by default, fail closed on loops, and widen the configuration surface only when a second and third customer reuse it without a fork."

---

## Flashcard Drill

<!-- DIAGRAM:quick-review START -->
The HTML version has an interactive flashcard deck built from this page. Cards marked "added" come from the Practice follow-ups in the full casebook. Every page card's answer also appears in the sections above.
<!-- DIAGRAM:quick-review END -->

---

## Quick Recall: Lines to Say in the Interview

- "Ten customers must never become ten forks."
- "Measure variations shipped with no fork, hotfix or escalation."
- "Publishing a version is not exposing it; a tenant flag does that."
- "ConfigDeployment says what's live, so a rollback is a new event."
- "Parse, validate, authorise-by-policy, persist."
- "Same key, changed body: 422. Still in flight: 409."
- "42 an hour on average, 250 an hour in the window, 2 to 10 seconds a validation."
- "Configuration, adapter, shared service or core, in that order."
