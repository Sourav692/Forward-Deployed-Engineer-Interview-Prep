# Agent Platform for Non-Technical Users — Technical Deep Dives (Interview Format)

> **The goal:** survive the follow-ups on durability, idempotency, multi-worker safety and cost, and tell the two real bugs as stories.

## 30-Second Cheat Sheet

- **One loop, no separate recovery path:** `run_workflow()` and `resume()` both call `_continue()`, starting at `next_step_index`.
- **Three terminal states:** `COMPLETED`, `PAUSED_FOR_APPROVAL`, `HALTED_BUDGET`. `CRASHED` is transient.
- **Key idempotency on the action:** `{tenant_id}:{run_id}:{step_name}:{args_hash}`, checked **before authorisation**.
- **Bug 1:** a **$500** refund passed a **$5** cap because cost was a nominal **0.02 USD** fee. Fix: read `amount_usd`.
- **Bug 2:** a replayed refund was **charged again** and falsely tripped the cap. Fix: idempotency check **before** `authorize_step()`.
- **Scale = same mechanism, new storage:** a unique-constraint row or a Redis lease **with a fencing token**, plus a durable shared idempotency store.
- **Cascade Robotics adds the three-layer map:** spend most of the hour on **Layers 2 and 3**.
- **Cost pivot:** caps per run, a **budget and breaker per tenant**, idempotent actions. Measure, route, bound, cache.

---

## 1. One checkpointed loop for fresh runs and resume

### No separate recovery path

- A recovery path that's **different code** gets tested **only during incidents**.
- So **one loop always starts wherever `next_step_index` says**.
- **The checkpoint is one integer on the Run.** After each completed step, the run saves the next index.
- `run_workflow()` and `resume()` both call the same **`_continue()`** loop, so recovery is exercised **on every run**.
- **Resume never reruns step 0.**

### The demo proves it with a real crash

1. `run_workflow(..., crash_after_step=0)` sets the state to `CRASHED` **after** the checkpoint is saved.
2. `resume()` continues from **step 1**.
3. The **external call count** shows step 0 never ran again.

### Run states

| State | Meaning |
|---|---|
| `COMPLETED` | Terminal: every step done |
| `PAUSED_FOR_APPROVAL` | Terminal until an approver resumes it |
| `HALTED_BUDGET` | Terminal: a budget or cap stopped it |
| `CRASHED` | **Transient**; `resume()` clears it |

- **No fourth "it just stopped and nobody knows" path.**

### The verified happy path: `run_001`

- From `scripts/run_workflow_demo.py`, on `wf_ticket_triage` v1.

1. **Step 0**, the draft reply, applies at **0.02 USD** operating cost.
2. **Step 1**, the refund, is **denied without approval**; the run **pauses**.
3. A process restart, or an approval arriving **an hour later**, resumes at `next_step_index = 1`.
4. The valid approval lets step 1 **execute and record its idempotency key**.
5. The run **completes**.
6. **A repeated step 1** finds the same key already present → **no-op, no duplicate refund**.

> **Soundbite (source):** "There's no separate crash-recovery code path. resume() and a fresh run call the exact same loop. It always starts at next_step_index, whether that's 0 or the middle of a long-running workflow. One loop, one set of bugs to find, not two."

### Approvals that never come, and the lock

- In the demo, an approval that never arrives leaves the run in `PAUSED_FOR_APPROVAL` **indefinitely**. It **doesn't silently expire** into either action.
- An **expiry or escalation policy** would be a production addition, **not existing behaviour**.
- **Decide whether a paused run keeps its entity lock.**
  - If it does, every later event on that ticket is **refused for as long as the approval waits**.
  - So a production lease needs an **expiry tied to the approval timeout**.
  - A resumed run must **check it still holds the lock**.

### Beyond the source

- A checkpoint saved **after** a step can't cover the moment **between an external effect landing and the checkpoint being written**.
- That gap is why the **action-level key** exists, and why production still needs **downstream idempotency or reconciliation**.
- **Don't claim exactly-once external transactions** from the demonstrated crash point alone.

---

## 2. Key idempotency on the action, and cover every side effect

### Why the action, not the run

- A run **legitimately retries** after a transient failure, so a run-level "already started" flag can't stop one step firing twice.
- **At-least-once delivery** can also replay an action around a crash.

```text
idempotency_key = f"{tenant_id}:{run_id}:{step_name}:{args_hash}"
```

> **At-least-once delivery** = a channel may deliver the same message more than once, never zero times.

### How the key evolved

- The reference build keyed on `{run_id}:{step_name}` alone.
- Adding **tenant** and an **arguments hash** stops a retry with different arguments, or another tenant's run, from matching.
- **The hash works only if a retry hashes the same bytes.**
  - Resolve and **canonicalise** the arguments **once**, persist them with the checkpoint, hash the **stored copy**.
  - Re-resolving `50` as `50.0` on a retry → **a new key and a second refund**.
- `_apply_side_effect()` returns True **only the first time** a key is seen.
- **Reruns of the loop are fine; reruns of an applied side effect are not.**
- **Verified result:** before retry, **1** apply; after retry, still **1** apply.

### Durable store and provider keys

- The key needs a **durable store shared across workers**.
- Pass the same key to a **provider** when it supports one. **Stripe**, for example, returns the original result for a retried call with the same key.
- **Two Stripe limits:**
  - It **rejects a reused key whose parameters differ**.
  - Its v1 API may **prune keys after 24 hours**. A run resumed a day later can't rely on the provider key alone: check the platform's own record or **reconcile with the provider** first.

### Channel redelivery is normal

- **Slack's Events API** treats a delivery as failed when no **2xx** arrives within **three seconds**, and retries **up to three times**, each marked with an `x-slack-retry-num` header.
- The adapter should **acknowledge fast, process asynchronously and deduplicate on Slack's `event_id`**.

<!-- DIAGRAM:deep-dives START -->
```mermaid
sequenceDiagram
  participant O as Orchestrator
  participant I as Idempotency store
  participant G as Guardrail
  participant T as Refund tool
  O->>I: replay of step 1: key applied?
  I-->>O: yes, already applied
  O-->>O: no-op, never charged, advance checkpoint
  Note over O,G: Bug 2 was calling authorize_step first,<br/>which re-added the cost and denied the run
  O->>I: new step: key applied?
  I-->>O: no
  O->>G: authorize_step (real amount_usd)
  G-->>O: allow
  O->>T: refund once, record key
```
<!-- DIAGRAM:deep-dives END -->

### Two real bugs: tell them as stories

| | Bug 1: the spend cap checked the wrong number | Bug 2: idempotency covered the side effect but not its cost |
|---|---|---|
| **Symptom** | A **$500** refund on a workflow with a **$5** cap **passed** authorisation | An approved run whose refund was retried **failed with `spend_cap_exceeded`** |
| **Cause** | The cost function charged a **flat nominal fee** per tool call (fine for a draft reply); the cap checked **0.02 USD** every time. It conflated **operational cost** with **dollars spent for the customer**. | The guard skipped the second refund, but the retry still went through `authorize_step()` and its **cost was added again**: a false cap denial |
| **Fix** | A financial tool's cost is the real amount in its own arguments, `args["amount_usd"]`. Keep inference and tool operating cost **separate from money moved**. | Move the idempotency check **before authorisation**. After caller and tenant access checks, a replay is a **free no-op** that never touches budget or approval, and it **may advance the checkpoint**. |

> **Soundbite (source):** "Idempotency has to cover every side effect of a step, not just its most obvious one."

- **Cost accounting is a side effect too**, and so are **audit semantics**: the API call, the budget and the trace must agree that **one action happened**.
- The anchor links bug 1 to a **false-security-alarm bug in the RAG project**: both are safety checks that **look like they measure something while measuring the wrong quantity**.

> **RAG** = retrieval-augmented generation.

- **Caveat when quoting:** the bug story uses a **$5** cap; the Cascade tenant policy uses **$50**. Both are the source's figures, from **different scenarios**.

### Beyond the source

- A retry with **different arguments** has a different `args_hash`: it's a **new action** needing fresh validation and authority, **not inheriting an old approval**.
- A redelivered channel event must map back to **the same logical run**. If every delivery created a fresh `run_id`, the key would **never match**.
- **Durable event-to-run deduplication** is the production piece that makes "redelivery is a no-op" hold across workers.
  - It needs a **stable delivery identifier**, such as Slack's `event_id` or an email **Message-ID**.
  - The six-field canonical event **doesn't carry one**: add one, or derive it from `raw_ref`.

---

## 3. Multi-worker safety and honest gaps

### The scale answer

> **Spoken answer (source):** "Every lock and idempotency key in this demo lives in an in-process dict: correct in shape, wrong in storage. At real volume that becomes a distributed lock (a unique-constraint row in a database, or a Redis lease checked with a fencing token) and a durable idempotency store shared across workers. The mechanism doesn't change; acquire_lock/release_lock stay the same two functions. Only where they're backed changes."

### Why a fencing token

- A lease can **expire while its holder is paused**.
- The protected resource checks a **monotonically increasing token**, so a worker with a **stale lease can't keep writing** after another worker takes ownership (Kleppmann; Redis docs).
- A **database unique-constraint row** is the simpler alternative when one store already owns the entity.

> **Fencing token** = a number that rises on every lock grant; the resource rejects writes carrying an older number.

- **Two limits:**
  - The token must come from something that **increases on every grant**, such as a database sequence. Kleppmann notes **Redlock doesn't produce one**.
  - **Only a resource that checks the token is protected.** A payment provider won't, so for an external refund the **provider idempotency key and reconciliation** remain the safeguard.

### The gap table

| Gap | Status | What to say |
|---|---|---|
| **Planner** | Partial: fixed step list | Swapping in an LLM or rule engine that picks the next tool is a **moderate change**. The architecture stays: a reasoning loop with **deterministic guardrails** around it |
| **Authoring surface** | Partial / not built | The spec is what a builder would serialise to. NL-to-spec needs a real LLM call; its output enters at **DRAFT** behind the same `promote()` gate |
| **Automatic retries** | Not built | `resume()` is correct, but nothing calls it automatically. A retry wrapper with backoff is **low effort** because idempotent resumption is done |
| **Connector secrets** | Not built | A Connector model referencing a vault secret is **moderate**; the vault itself is infrastructure |
| **PII redaction** | Not built | **Low effort.** The RAG project's `redact_pii()` is reusable on step outputs before a human sees them for approval |
| **Custom tools** | Partial | Schema validation and scoping exist. Sandboxed execution and review-before-publish reuse `promote()`'s role-gated pattern |
| **Gradual version migration** | Not built | A `traffic_split` on the spec, consulted by routing |

- **Production also needs:** durable run, lock and idempotency stores shared across workers; scoped connector credentials; observability; a **tenant-level spending breaker**.
- Keep the trace **understandable to the author**: each allow or deny carries a **rule name and a plain reason**.

### What a workflow does when something goes wrong

| Fails | Behaviour |
|---|---|
| A step's arguments don't validate | **Rejected before execution**; run halts with a named reason |
| A destructive step needs approval that never comes | Stays `PAUSED_FOR_APPROVAL` **indefinitely**; doesn't silently expire into either action |
| A workflow runs away (misconfigured self-trigger) | **Halts at the step budget** |
| The process crashes mid-run | **Resumes from the last checkpoint**; the completed step never re-runs |
| An event is redelivered (at-least-once channel semantics) | The **idempotency key** makes the redelivery a no-op |

### The source's punch list

| Effort | Items |
|---|---|
| **Low** | Template library with `clone()`; retry wrapper around `resume()`; PII redaction on step outputs; plain-language run summary |
| **Moderate** | `Connector` model with a vault abstraction; a real planner; sandboxed custom-tool review; canary migration between versions |
| **Large** | A visual builder; a real secrets manager with a distributed lock store |

- **Caveat:** these are the **source project's estimates**, not delivery promises for another deployment.

---

## 4. Cascade Robotics as a worked build

- A **worked, runnable build** of this design. Nothing in it contradicts the walkthrough; it **adds four things**.

### 4.1 The three-layer map

| Layer | Covers |
|---|---|
| **Layer 1** | Canonical event and channel adapters |
| **Layer 2** | Idempotency and checkpointed recovery |
| **Layer 3** | Permissions, approvals, spend caps, staged draft / test / shadow / live rollout |

- **Weak answer:** time on Layer 1, waving at an LLM doing reasoning.
- **Strong answer:** most of the time on **Layers 2 and 3**, where real incidents happen: **double refunds, a skipped human check, a re-run completed step**.

### 4.2 The example data

| Tenant `cascade_robotics` workflow | Priority | Trigger |
|---|---|---|
| `wf_ticket_triage` | **10** | `webhook / ticket.created` |
| `wf_legacy_ticket_tagger` | **1** | `webhook / ticket.created` (to demonstrate the conflict) |
| `wf_slack_escalation` | **10** | `slack / urgent_message` |

### 4.3 The cross-project shape

- The RAG platform, this agent platform and the delivery framework all return **`Decision(allowed, rule, reason)`** from a named policy where **deny overrides**.

| Project | Function |
|---|---|
| This agent platform | `authorize_step()` |
| Delivery framework | `sign_off()` |
| Enterprise RAG | `decide()` |

- **Access control, delivery gates and workflow guardrails** are the same kind of problem in three hats.
- A good **bridge** when the interviewer has seen the Enterprise Knowledge Assistant or Scoping to Deployed Agent design.
- **Caveat:** the shape is shared; the domains and evidence are not, and **a delivery sign-off grants no refund capability**.

### 4.4 The coverage discipline

- Every claim is marked **built and runnable**, or **known but not demonstrated**, with an **effort label** to close it.
- The punch list above is that discipline applied.

> **Spoken answer (source's one-breath restatement, worth memorising):** "We're building the safety and orchestration layer that sits between a non-technical user's plain-English intent and a real, destructive action, so that no matter which channel the trigger came from, the action only runs when it's actually supposed to, runs exactly once, and survives crashes and retries without ever surprising anyone."

### With a laptop

1. `python scripts/run_workflow_demo.py`
2. `python scripts/demo_guardrail_failure.py`
3. `pytest -q` for its **21 deterministic tests**

- These commands belong to the **separate Cascade Robotics project**; this page doesn't include or run them.
- **The most persuasive artefact is the durability demo:** a run crashes mid-flight and resumes, and the completed step **provably never re-runs**.

---

## 5. Stop runaway automations before the invoice does

- **The pivot:** "users built automations and the bill exploded."
- Non-technical users **will build loops** and can't be expected to bound them, so **the platform does**.

### The cost card

| Item | Answer |
|---|---|
| **Dominant driver** | Retries and loops in user-authored automations, with **no budget owner per tenant** |
| **Cheapest lever first** | Per-automation step and token caps; per-tenant budgets with a **circuit breaker**; idempotency keys on every action; deterministic events instead of free-text triggers |
| **Metric that proves it** | Cost per automation run; steps per run; **runaway kills per day**; cost per tenant |
| **Do not** | Trust users to write bounded workflows |
| **60-second line** | "Non-technical users will build loops. The platform bounds them: caps per run, a budget per tenant, idempotent actions, and a breaker that trips before the invoice does." |

### Most levers already exist: say so

- The **step budget** is the per-run cap; `max_steps` is the tighter of workflow and tenant.
- The **spend cap** already meters **real dollars before the action**, not after.
- The **idempotency key** already stops a redelivered event paying twice.

### The additions: a tenant breaker and token metering

- The breaker must meter **money moved as well as tokens**.
- Step and spend caps bound **one run**. A workflow that refunds **$49** to each of **a thousand** customers **passes every per-run check**.
- Only a **tenant-level spend budget** answers the discovery question "can it refund every customer tonight?"
- Meter **model tokens per run** into `total_cost_usd` alongside tool cost; **trip the breaker** when the day's spend crosses its budget.
- **Bug 2 belongs here too:** a replayed step must **not be billed twice**.

### Four verbs, in order

1. **Measure** cost per run and per tenant first.
2. **Route** deterministic events to deterministic handling; use a model only where judgement adds value.
3. **Bound** runs with step caps, spend caps and the breaker.
4. **Cache** safely, and **never across tenants**.

---

## 6. References

- **Fact-checked by the source on 27 September 2026.** Each supports a specific claim above.

| Reference | Supports |
|---|---|
| **Stripe API reference: idempotent requests** | Provider idempotency keys; parameter-mismatch errors; v1 keys prunable after **24 hours** |
| **Slack docs: Events API** | Redelivery is normal: **three-second** acknowledgement, **three** retries, `event_id` |
| **Kleppmann: How to do distributed locking** | A lease lock needs a **fencing token**; Redlock doesn't produce one |
| **Redis docs: Distributed locks with Redis** | Redis lock patterns and their limits |
| **OpenAI: Function calling and other API updates** | Function calling shipped in the API in **June 2023** (the framing step) |

---

## Quick Recall: Lines to Say in the Interview

- "One execution loop, not two: resume and a fresh run share the exact same code path."
- "The checkpoint is one integer, `next_step_index`, and resume never reruns step 0."
- "An idempotency key is on the action, not the run, because a run can legitimately retry."
- "Hash the stored arguments, or `50` becomes `50.0` and you refund twice."
- "Bug 1: the cap checked a 0.02 dollar fee, not the $500 refund."
- "Bug 2: cost accounting is a side effect, so the replay check runs before authorisation."
- "Correct in shape, wrong in storage: move to a fenced lease or a unique row, same two functions."
- "A $49 refund to a thousand customers passes every per-run check; only a tenant breaker stops it."
