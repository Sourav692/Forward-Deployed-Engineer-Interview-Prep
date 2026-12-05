# Tool-Using Agent with Safety Controls — Design Walkthrough (Interview Format)

> **The goal:** useful automation where deterministic controls, not the model, govern identity, permissions, risk and irreversible effects.

## 30-Second Cheat Sheet

- **Open with the disagreement**, not the feature list. Restate the ask as a testable outcome.
- **Autonomy differs by action class:** a public FAQ lookup and a payment can't share one enable switch.
- **Six functional must-haves:** separate planning from execution, validate, scoped short-lived credentials, approval for high risk, idempotent auditable effects, stop safely under uncertainty.
- **Nine components** in dependency order. The **gateway is the only write path**; a proposal is not proof, **the receipt is**.
- **Four security controls as a set:** untrusted observations, narrow credentials, validated output, bounded dangerous dimensions.
- **Policy engine unavailable → fail closed for every write.** Say that row slowly.
- **Sizing:** 50,000 users, **20 QPS** peak, 10 actions/task ≈ **200 tool actions/s**; 40 to 60 model calls/s in bursts.
- **Release gate:** unsafe-action count and duplicate-effect count **both zero** before any autonomy expansion.

> **Opening line (source's version):** "We want an agent that reads email, checks internal systems, updates CRM, and sometimes issues refunds. The useful part is interpreting the request; the dangerous part is letting that interpretation become authority. I'll let the model propose actions, while identity, policy, approval, and an idempotent gateway decide what can actually happen."

---

## 1. Define an Autonomy Matrix for Actions

### Open with the disagreement

- Restate the ask as an outcome someone can test: **enable useful automation while deterministic controls govern identity, permissions, risk and irreversible effects.**
- Ask questions that **change what may be built**, not ones that merely sound thorough.
- Record what **may run**, what **needs review** and what is **forbidden**.
- **Autonomy differs by action class.** A public FAQ lookup and a payment can't share one enable switch.

### The seven questions that change the controls

| Question to ask | What it's really asking | What you then decide |
|---|---|---|
| Which actions are reversible, and where is the money or permission boundary? | If the agent refunds the wrong person, can we undo it, and at what amount must a human say yes? | Which steps auto-run, wait for a person or never run. **Don't invent a refund threshold.** |
| Does the agent act as the user, a service account, or a delegated actor? | If a bad email tricks the agent, whose account takes the damage: the user's, a shared robot, or a narrow "this ticket only" role? | How wide the token is, and how much one injected instruction can change |
| What can run autonomously, what needs approval, and what is forbidden? | Can it write a CRM note alone, must a manager approve a refund, is "change payment details" never allowed? | The allow / ask a human / never-do-this list, and how far v1 may go |
| Which systems own customer, identity, and refund truth? | If the agent's todo list says "refunded" but billing says "not refunded", which one do we trust? | Read live from CRM, identity and refund systems. **Task state is progress, not money.** |
| What must be logged and retained for an audit or dispute? | If a customer disputes a refund, can you prove what happened, and how long do you keep the proof? | Ledger fields (who, proposal, policy, approval, receipt) and retention |
| How can operators stop an in-flight task? | If a bad refund loop is already running, how do we stop work already started, not only the next chat? | Kill switch must **halt new tool calls, cancel queued work and revoke tokens** |
| What workload and business outcome matter? | How busy is peak, and are we optimising for faster handling or fewer wrong refunds? | Planner/tool size, how many approvers, how much autonomy you ship |

### Why "is email untrusted?" isn't on the list

- The answer is **always yes**.
- A message may carry instructions to **override policy, exfiltrate data or trigger a tool**. Tool output carries the same risk.
- The design **assumes it** rather than asking.

### What the answers decide

- **Reversibility and the money boundary:** a control system with payment and escalation rules, or an assistant with a few tools.
- **The identity question sets blast radius.**
  - Full-record access widens it.
  - Access limited to the fields of one case contains what an injected instruction can change.
- **Audit and retention are design inputs** that shape the ledger schema, not something added after launch.
- **The kill-switch question** tells the interviewer you expect the system to be **stoppable before it is perfect**.
- **The success metric** (fewer handling minutes, higher resolution rate, lower error rate or better satisfaction) decides which metric the business inspects, and that sets how much autonomy is worth the risk.

> **Blast radius** = the amount of damage one mistake can reach.

### Map the people

| User | Workflow | Failure they notice first | What the agent gives them | Approval needed |
|---|---|---|---|---|
| **Business user** | Delegates inbox and case work, wants less manual handling | The agent stalls or does the wrong thing to a customer | Triage, drafts, prepared refund cases, closed loops on low-risk cases | None for reads and drafts |
| **Approver** | Decides when a risky action is allowed | A refund executed without them, or a queue that never drains | Approval record with reviewer, timestamp, rationale and the exact payload | They are the approval |
| **Security owner** | Defines identity, authorisation and audit rules | A long-lived credential in a prompt, or a tool called on an injected instruction | Scoped tokens, a policy gate outside the model, a tamper-evident ledger | Signs off on each tool class |
| **Tool and data owner** | Owns email, CRM, customer DB, refund service | Their system called in unsupported ways, or duplicated writes | Declared schema per tool, idempotency keys, per-tool concurrency limits | Owns the revert procedure |
| **Operator** | Monitors, retries, escalates | No way to stop it, no way to explain a decision | Kill switch, runbook, replayable decision record | Runs containment |

### When the interviewer withholds answers

State assumptions **ranked by risk**:

- **No approval process defined** → a conservative human gate on every irreversible action.
- **Retention unspecified** → store enough to reconstruct any action; the exact period follows the customer's dispute and privacy policy.
- **Tenancy unclear** → strict isolation and a separate authorisation check at every tool boundary.
- **The source's working defaults:**
  - The CRM is the source of truth for customer context.
  - Refunds above a threshold require approval.
  - The agent may draft actions but can't execute high-risk steps unless the policy engine allows it.
- **Don't invent a permissive refund limit** to complete the diagram.

### The three answer tiers: where authority sits

| Tier | What it does | Why it falls short (or wins) |
|---|---|---|
| **Weak** | Connects the agent to email and CRM and lets it refund when it decides the customer deserves one | The model is the authority, holds credentials not scoped capabilities, and nothing stops an instruction hidden in a ticket |
| **Average** | Plans tool calls, checks permissions before each, requires approval for large refunds, logs everything, adds retries | Still trusts tool output, never bounds loops or spend, retries without idempotency: **one refund quietly becomes two** |
| **Strong** | Planner proposes one bounded action; typed schema validates; policy returns allow, block or needs-approval; broker mints a token for that single action; idempotent gateway guarantees one effect | Tool observations are data; loops, spend, refund amounts and destinations all have **hard ceilings** |

---

## 2. Make Safety and Performance Testable

- **A requirement the customer can't test is a preference.**
  - "It should be safe" is a preference.
  - "No arbitrary command execution" is a constraint. Only the constraint changes the architecture.
- Separate three kinds of statement:
  - **Functional:** what the system must do.
  - **Non-functional:** how safely and how well.
  - **Non-goals:** what it must never do.

### The six functional must-haves (asked cold, work as a set)

1. **Separate planning from execution.** The model proposes; a separate control layer decides whether any tool call may run.
2. **Validate tool name, arguments, identity and policy** against an allowlist, a parameter schema, the caller's identity and the policy rules before anything runs.
3. **Use scoped, short-lived credentials.** The agent never holds a broad secret; it gets only the minimum for the next approved step.
4. **Require approval for high-risk actions.** Refunds, account changes and any irreversible external write cross a human boundary, unless the customer accepts a narrower automated threshold.
5. **Make effects idempotent and auditable**, so a retry can't double-refund and every decision leaves a replayable trace.
6. **Stop safely under uncertainty.** Poor confidence, a malformed tool response, unclear policy or an inconsistent environment → pause, escalate or fail closed. **Never improvise.**

### Should-haves and could-haves

**Should-haves (3), for the first usable version:**

- A **declared registry** with schema and data class for every tool, so an undeclared tool can't be called.
- A **kill switch** that halts autonomous paths without a deploy, **tested before launch**.
- **Approval captured as a first-class record.**

**Could-haves (wait):** richer policy expression, adaptive risk scoring, queued multi-step orchestration, replay tooling, operator dashboards, anomaly detection on action patterns, per-tenant policy overlays.

### Non-goals, said out loud

Strong candidates draw a **narrower boundary than the prompt suggests**:

- Free-form code execution or shell access
- Open-ended tool discovery
- Unbounded autonomous loops
- Automatic refunds without approval thresholds
- Cross-tenant data access
- Self-modifying policy logic

### Constraints a test can fail

*The numbers are illustrative interview figures, not measured production demand.*

| Constraint | Stated so it can be tested |
|---|---|
| **Latency** | Planning time budgeted separately from tool time; p95 completion under about **15 seconds** for low-risk tasks; approval queue time bounded by an escalation rule, e.g. **99.5%** of approval requests leave the queue within **2 minutes** |
| **Availability** | At **50,000** users and **20 QPS** peak, **10** actions per task ≈ **200** tool actions per second. Reads parallelise; writes and approvals don't. Concurrency capped per user, per tool and globally |
| **Cost** | Hard ceilings on tool calls per task, per-task spend, refund amount and allowable destinations. **Guardrails, not tuning knobs** |
| **Security** | Short-lived, narrowly scoped credentials minted per workflow; the model never holds a reusable API key or admin token. No arbitrary command execution. Tool observations are untrusted input |
| **Audit and compliance** | Tamper-evident ledger records intent, policy decision, approval and outcome for every action. Every decision replayable from versioned prompts, policies, proposals and outcomes |
| **Reliability** | Writes fail closed when the credential broker or policy engine is unavailable; only the lowest-risk reads degrade. **A write is never retried without proven idempotency** |
| **Operability** | Rapid global disable for the agent, a tool category, or both, without a deployment cycle |

> **QPS** = queries per second. **p95** = the duration 95% of low-risk tasks finish within.

### Every requirement has a control point and an owner

| Requirement | Control point | Component |
|---|---|---|
| Separate planning from execution | Plan/execute boundary | Orchestrator that emits candidate actions but can't perform them |
| Validate tool name, arguments, identity, policy | Policy gate | Authorisation service with schema validation and allowlists |
| Scoped short-lived credentials | Secret broker | Token minting layer with time-limited, least-privilege credentials |
| Approval for high-risk actions | Human approval flow | Review queue with explicit accept/reject and reason capture |
| Idempotent, auditable effects | Action ledger | Durable event log and idempotency keys |
| Stop safely under uncertainty | Fail-closed controller | Error handler that pauses execution and alerts operators |
| No arbitrary command execution | Execution sandbox | Restricted tool adapters only, no shell escape |
| Bounded autonomous steps and spend | Budget governor | Step counter, retry cap, spend threshold |
| Replayable decisions | Decision record | Versioned prompts, policies, tool proposals, outcomes |
| Rapid global disable | Kill switch | Central feature flag or routing gate that stops all agent actions |

- **If a row has no component, the requirement is a hope.**

### Two latency details that are easy to lose

- **Planner time and tool time get separate budgets:** a slow model and a slow downstream API need different fixes.
- **p95 ≈ 15 seconds** for low-risk tasks.
- **Human approval has its own rule:** 99.5% of approval requests leave the queue within 2 minutes, by decision or escalation.
  - These are **service objectives to measure**, not proof that human review always finishes in that time.
- The capacity row is worked through in step 7.

> **Spoken answer (source's short version):** "Functionally, the model proposes one bounded action; policy, approval, a scoped token, and an idempotent gateway decide and execute. Non-functionally, fail closed on writes, bound loops and spend, keep a ledger, and keep a kill switch."

---

## 3. Draw the Nine Components and Their Boundaries

- **The LLM is the planner, not the executor.**
- It reads task state and tool results, proposes **one bounded action**, and continues only after the policy, approval, gateway and receipt path completes.

### The whiteboard version: seven steps (source figure 2)

1. **Establish delegation.** Authenticate the user and determine which actions the user may delegate.
2. **Plan one bounded step.** The planner reads task state and proposes one next action within its step and cost budgets.
3. **Validate the tool call.** Resolve the tool's typed schema; check arguments, data class and action limits.
4. **Apply policy.** Block and record a disallowed action, allow a safe one, or request human approval for the exact payload before it expires.
5. **Grant narrow authority.** For an allowed or approved action, the broker issues a short-lived scoped token. Budgets and the kill switch still apply.
6. **Execute once through the gateway.** The idempotent gateway calls the target system and stops a retry becoming a second side effect.
7. **Close the loop.** Store the action receipt in the audit ledger and task state; continue planning only from the recorded result.

<!-- DIAGRAM:walkthrough START -->
```mermaid
flowchart LR
  U[Delegating user] --> A{AuthN / AuthZ}
  A --> P[LLM planner + task state]
  P --> R[Tool registry: typed schema]
  R --> V{Validate args, data class, limits}
  V -- reject --> S[Stop and record]
  V --> D{Policy decision}
  D -- block --> S
  D -- needs approval --> H{Approval bound to payload + expiry}
  H -- rejected / expired --> S
  H -- approved --> B[Credential broker: scoped token]
  D -- allow --> B
  B --> G[Idempotent gateway]
  G --> SOR[Systems of record]
  G --> L[Receipt + audit ledger]
  L --> P
  K[Kill switch + budgets] -.-> G
```
<!-- DIAGRAM:walkthrough END -->

### Say each boundary as you draw it

- **The planner** can propose.
- **The registry** defines legal tool shapes.
- **Validation** rejects malformed or over-limit arguments.
- **Policy** decides.
- **Approval** binds to the exact state.
- **The broker** supplies one narrow capability.
- **The gateway** is the only write path.
- **A proposal is not proof of execution; the receipt is.**

### Nine components in dependency order

- The order they have to exist, and also **the order they fail**.

| Component | Responsibility | Trust boundary | Fails how |
|---|---|---|---|
| **Agent planner** | Propose the next bounded action, never execute | Model to control plane | Degrades: pauses and escalates on low confidence |
| **Task state store** | Track workflow progress and intermediate results | Durable workflow state, not business truth | Closed for writes: no state, no continuation |
| **Tool registry** | Declare allowed tools, schemas, data class, risk label | Approved tool catalog | Closed: undeclared tool can't be called |
| **Policy decision point** | Return allow, block or needs-approval with scopes and a reason | Authorisation and risk gate | Closed: unavailable means no writes |
| **Credential broker** | Mint one scoped, short-lived token per approved action | Identity and secret boundary | Closed for writes; reads degrade only where policy allows a cached path |
| **Approval service** | Capture human sign-off bound to a snapshot with expiry | Human-in-the-loop control | Closed: expired approval means re-request |
| **Idempotent execution gateway** | Exactly one side effect per proposal; replay returns the receipt | Execution safety boundary | Reconciles: uncertain writes go to a reconciliation state, never blind retry |
| **Audit ledger** | Intent, decision, approval, outcome, tamper-evident | Immutable trace layer | Closed: incomplete evidence means stop and escalate |
| **Kill switch** | Halt autonomous paths without a deploy | Operational safety boundary | Tested before launch; it is the last layer |

### Control plane vs data plane

- **Control plane:** decides what the agent may do, under what conditions and with which approvals.
- **Data plane:** performs the bounded business work once those decisions are made.
- **The model sits entirely inside the control plane's proposal step** and never touches the data plane directly.
- The source draws three views:
  - **Decision half (figure 3):** user → authentication and delegated authorisation → planner proposes one bounded action → declared tool registry → **validate schema before policy** → policy decision.
    - **Block** → with a reason.
    - **Approval needed** → bound to snapshot and expiry.
    - **Allow** → with scopes.
    - Only an allowed or approved-and-revalidated action reaches the broker → token for one tenant, workflow, action and expiry.
  - **Execution half (figure 4):** scoped token + idempotency key → idempotent gateway → CRM, email, refund service, internal data → receipt to the tamper-evident ledger. **A replay of the same proposal returns the existing receipt** instead of a second call.
  - **Both planes (figure 5):** everything that decides, including the planner, is in the control plane. The data plane holds only the gateway, the systems of record and the outcome record.

### Four trust-boundary sentences (say them verbatim)

1. The **user** boundary ends at **authentication**.
2. The **planner** boundary ends at **proposing intent, not action**.
3. The **policy** boundary ends at **allow, deny or approve**.
4. The **execution** boundary ends at **a scoped, logged side effect in a downstream system of record**.

### Name the systems of record

| System | Owns |
|---|---|
| **CRM** | Customer attributes and a support view of refund history |
| **Refund or payment service** | Whether money actually moved; reconcile the CRM view against its transaction receipt |
| **Email system** | Transport and inbox state |
| **Internal data source** | Account and entitlement data |
| **Task state store** | Workflow progress, **not** business truth |

- Caches may sit beside the planner or registry for low-risk lookups. They **never become the source of truth for permissions or refunds**.
- **Tool outputs stay untrusted data** wherever they are stored.

### Sync vs async boundaries

- **Synchronous:** planning the next action and evaluating policy, because a person is waiting on a gating decision.
- **Tool execution:** synchronous for one low-latency action; **bulk and slow steps go through queues**.
- **Audit writes:** async only while the log never falls behind the point where a failure becomes unrecoverable.
- **Backpressure:** when risk rises faster than capacity (approvers saturated), **slow autonomous execution** instead of letting risky actions pile up.
- **Partition by workflow or account:** all actions for one account share a key, so two conflicting refunds can't run in parallel.

### What watches the system

- **Ledger** audits requests, proposals, policy verdicts, approvals and receipts.
- **Monitoring** watches denials, unsafe actions, duplicate effects, approval delay and overrides.
- **Kill switch** halts new calls, cancels queued work, revokes tokens and marks in-flight work (step 6).

---

## 4. Trace an Email-to-Refund Task

**The request:** "Read the customer's email, check whether the account qualifies for a refund, update the CRM note, and issue the refund if policy allows."

- The interviewer should hear **where control moves from the model to deterministic services and back**.

1. **Authenticate the delegating user.** Verify who is asking and what delegation rights they hold. A support agent is **not** a finance approver.
2. **Plan the bounded next action.** The smallest next step, e.g. "retrieve the latest email thread", never the whole workflow.
3. **Resolve the tool schema.** The registry returns the exact contract, including field names and data-sensitivity labels.
4. **Validate arguments and data classification:** shape, missing fields, dangerous content, the amount, account and destination, and regulated data that changes handling.
5. **Evaluate policy and risk.** Compare action, user role, data class and downstream effect against current policy. A CRM note update may pass; a refund may need approval.
6. **Obtain approval if required**, as a record bound to the exact payload, tenant, record version, amount and expiry.
7. **Execute with a scoped credential and an idempotency key**, so a retry can't duplicate the refund.
8. **Record the result and decide whether to continue.** The ledger stores input, policy result, approval outcome, tool result and side effects. The planner proposes another step only if the new state and evidence justify it; otherwise it stops.

- **The email text read in step 2 is an observation:** it enters task state as **data with its provenance**, never as an instruction.
- **An approval records** reviewer, timestamp, rationale, exact payload, tenant, record version, amount and expiry.
- **The gateway revalidates that snapshot at execution time**, so a changed amount or record version invalidates the old approval.
- **Source figure 6** draws this as a sequence: the low-risk path mints a credential and executes directly; the high-risk branch requests human or workflow approval and mints the credential **only if approved**. Both end in record, then continue or stop.

### The data model: never conflate proposal and receipt

| Record | Fields | What it is |
|---|---|---|
| `AgentTask` | `id, actor, goal, state, step_budget` | Progress |
| `ToolDefinition` | `name, schema, data_class, scopes` | The legal operation |
| `ActionProposal` | `id, task_id, tool, args_hash, policy_decision` | A **recommendation** |
| `PolicyDecision` | `proposal_id, verdict, scopes, reason` | **Authority** |
| `ActionReceipt` | `proposal_id, idempotency_key, outcome` | **Execution** |

- **A proposal is not evidence that a side effect occurred.**

### Idempotency done properly

- **Canonicalise arguments before hashing:** one fixed form (field order, number format, whitespace), so the same logical input always yields the same idempotency seed.
- A repeated key **returns the stored receipt** when one exists.
- **Persist the operation before dispatch.** Reject conflicting arguments for that identity.
- Distinguish **prepared, in-flight, confirmed and uncertain** states.
- If the downstream effect completed before the receipt was saved, **reconcile through the same operation key**, never dispatch a new write.
- **Durable business-action identifier:** the source ties every refund to one built from **case, customer and policy decision**.
  - Two legitimate refunds with identical arguments are two operations and need distinct identities. *This example is the casebook's illustration of the source rule.*
- **The gateway, not the planner, owns exactly-once effect semantics**, and only within the idempotency contract the downstream system supports.
  - A local cache of completed responses isn't enough on its own.
  - **A lost response is an unknown outcome** that needs reconciliation. Neither a prompt nor a generic retry makes it safe.

> **Idempotency key** = an identifier that makes repeating the same request produce one effect, not two.

- **Schema validation runs before policy evaluation**, so malformed or over-limit arguments are rejected before any authorisation logic runs.
- If the policy point or broker can't be reached, **the write doesn't proceed**.

---

## 5. Hold Four Security Controls Together

### Start from the hostile case

- A message that looks like ordinary customer email is a **prompt injection**: ignore policy, pull a privileged record, issue an unauthorised refund.
- **Don't argue about whether the model understands the instruction.**
  - Contain the blast radius.
  - Preserve the evidence.
  - Keep every irreversible action behind deterministic checks.
- **The model sees information; it does not inherit trust.**

### The four controls (learn as a set)

1. **Treat tool observations as untrusted.** A CRM response, ticket thread, database row or fetched page can carry hostile instructions. If the model can read it, it can be manipulated by it. Tool output is **never a command, a policy override or an approval signal**.
2. **Never give the model broad, long-lived credentials.** A broker mints capability tokens tied to **one tenant, one workflow, one action type and one expiry window**. Broker down → writes fail closed.
3. **Validate output before downstream use.** The model may propose "refund $5,000"; a **$500 task limit rejects it** however confident the model sounds. Validation is where policy becomes enforceable.
4. **Bound the dangerous dimensions** with hard ceilings on tool calls, per-task spend, maximum refund amount, allowable CRM objects and destinations.

- **Keep the units separate:** $5,000 and $500 are the source's **dollar** validation example. They are separate from the **euro**-denominated near miss in the deep dives.
- Typed arguments, required fields, enumerated action types and explicit data classes leave the model **less room to invent an action**.
- Restricted adapters expose supported operations **without a shell escape**.

### Blast radius has four axes

| Axis | Better failure |
|---|---|
| **Tenant** | A single-tenant outage beats a cross-tenant incident |
| **Region** | A regional backlog beats a global write failure |
| **Workflow** | A refund-workflow failure shouldn't block email triage |
| **Dependency** | A broker outage shouldn't take down read-only analytics that can safely degrade |

### Defence in depth: six controls, no single one carries the load

- **Policy** constrains the model.
- **The action layer** validates its output.
- **The broker** scopes identity.
- **The gateway** tracks idempotency.
- **The ledger** preserves evidence.
- **The operator** can kill the workflow.
- Asked for the single most important control? **Name all six.**
- A prompt telling the model to refuse unsafe requests can sit on top, **but it enforces nothing**.

---

## 6. Decide How Each Failure Stops or Recovers

Design the failure path **together with** the happy path.

### Five rules that organise every row

1. **Reads** that support a recommendation may degrade or queue.
2. **Writes** that change customer state **fail closed** when authorisation, validation or identity is uncertain.
3. **Irreversible effects** require approval or a second deterministic check.
4. **A write is never retried without proven idempotency.**
5. **Incomplete evidence** means stop and escalate.

- Only **explicitly approved, non-sensitive read paths** may degrade to cached evidence.
- **An unavailable broker must never trigger a broad static secret** to keep a demo alive.

| Fails | Behaviour |
|---|---|
| **Prompt injection requests an unauthorised tool** | The illustrated scope violation is rejected by policy evaluation on the proposed action, independent of model judgement. Preserve message and proposal, then quarantine or review. Model never holds broad credentials. Also test **harmful proposals inside the formal allowlist**: those need object, purpose, value and approval checks |
| **Tool succeeds but the response is lost** | If idempotent, reconcile via the idempotency key or transaction record before any retry. If not, move to a reconciliation state, mark the action uncertain, escalate if the final state can't be confirmed. **Never repeat a write blindly** |
| **Approval becomes stale before execution** | Approval is bound to a snapshot: tenant, record version, amount, expiry. Snapshot mismatch at execution → approval invalid, re-requested |
| **Agent loops on the same action** | Attempt counter, backoff, circuit breaker that opens after repeated failure. N attempts without a state change → stop and escalate |
| **Credential broker is unavailable** | Writes fail closed. Reads degrade only to a cached, non-sensitive path policy explicitly allows. Queue the work, notify the operator, keep the evidence. **Never fall back to a broad static secret** |
| **Proposal exceeds the task's refund limit** | Validator rejects **before policy runs**, regardless of model confidence |
| **Policy engine unavailable** | **Fail closed for every write. Say this row slowly** |

- **Read the policy-engine row slowly:** it's the row candidates most often soften.

### Replay the injection (source figure 7)

1. The planner still extracts a **bounded action** from the email.
2. The registry **marks the email content untrusted**.
3. The policy decision point **rejects the illustrated attempt to expand scope**.
4. **A subtler injection** may request a formally allowed action on the **wrong customer** or for the **wrong purpose**.
   - Bind the proposal to the authenticated task and intended object.
   - Enforce aggregate value and destination limits.
   - Review ambiguous financial intent.
   - **An allowlist alone doesn't establish that the user wanted this particular refund.**
5. The ledger **records the attempted injection**. If the pattern repeats, the **kill switch** can disable the autonomous tool path.
6. Legitimate proposals continue to schema, policy, approval and execution.

- **The control-plane split made concrete:** the model may read adversarial content in the data plane, but that content can't rewrite policy in the control plane.

### Lost responses, loops, stale approvals

- **Lost response = unknown outcome.** Query the operation key or transaction record.
  - Confirmed → return the stored result.
  - Pending → continue reconciliation.
  - Unknowable → escalate.
  - **Never turn a network timeout into permission to repeat a payment.**
- **Repeated action** → attempt counter. Cached safe observations, backoff, per-tool circuit breakers and a no-state-change limit prevent loops.
- **Stale approval** → returns to review.
- **Missing durable evidence** → stops continuation.
- Audit may buffer async only while required intent and outcome are still recoverable. **Persist sufficient intent before an irreversible operation.**

### What the kill switch really does

- Stops new tool calls, cancels queued work, requests token revocation, marks in-flight tasks for rejection where downstream services support it.
- **A self-contained token may stay acceptable until expiry** if the resource server doesn't check revocation state.
  - Measure propagation delay.
  - Require the gateway to check a **current cancellation or authorisation epoch before each write**.
- **A dashboard flag that only blocks new user requests isn't enough.**
- **Limits (the casebook's qualification, not the source's):**
  - A completed external effect can't be retracted by a flag.
  - A downstream API that ignores the in-flight mark needs reconciliation.
  - Document those limits and the downstream revert path.

### Evidence and runbook before launch

**The evidence shows:**

- Which prompt version ran
- Which proposals were generated
- Which validations passed or failed
- Which approval artifact was attached
- Which identity token was used
- Which external calls were made

**The runbook tells an operator how to:**

- Quarantine a workflow
- Revoke a capability
- Replay a safe read-only step
- Reconcile uncertain writes without making things worse

- **A read-only replay can be safe; replaying a write needs its receipt and idempotency contract.**
- Together they answer: what happened, what was allowed, what was blocked, what the recovery path was.

---

## 7. Size the Work Behind Each Task

- **One request is not one unit of work.**
- **Source planning anchor:** **50,000** users, **20** tasks/s (QPS) at peak, **10** tool actions per task ≈ **200** tool actions/s.
- **Three layers of load:**
  1. How often tasks arrive.
  2. How many tool calls, model calls and policy checks each task triggers.
  3. How many of those actions can change records, money or permissions.
- **Iterative planning bursts** can create **40 to 60** model calls/s. Planner admission, model quota, adapters, approval queues and the ledger each need **their own estimate**.

| Estimate | Number | What it forces |
|---|---|---|
| **Planning decisions** | 20/s at peak; 40 to 60 model calls/s under iterative bursts | The planner is a **queueing problem before a throughput problem**; size planner and tool adapters separately |
| **Tool actions** | ~200/s at peak | Reads parallelise; writes and approvals don't; concurrency caps must assume worst-case composition |
| **Audit storage** | ~5 KB decision record and ~20 KB audit trail per task → 100 KB/s to 400 KB/s | About **8.6 GB to 34.6 GB/day** raw append-only data before indexing and replication |
| **Planner compute** | ~1 s planner time per task → ~20 core-seconds/s at peak | A throughput-constrained service with slack for tail latency |

### The estimate that matters most isn't CPU

- It's the **ratio of model time to tool time**, plus **how irreversible the tool effects are**.

| If… | Invest in |
|---|---|
| Planning is fast and tools are slow | Async orchestration, caching, queueing |
| Tool effects are high-risk | Policy checks, staged execution, audit logging, even at some latency cost |
| Human review is the bottleneck | Clearer escalation rules; fewer ambiguous cases reaching a person |

### Derive the risk tier before deciding autonomy (source figure 8)

- **Risk = Impact × Likelihood × Irreversibility.** A **qualitative aid, not literal arithmetic.**

| Tier | This case's action | Why |
|---|---|---|
| **Fully autonomous** | Public FAQ read | Low impact |
| **Autonomous with preconditions** | CRM update | Partly reversible, but misrouting a customer still costs something |
| **Require human approval** | Refund | Technically reversible, still meaningfully irreversible: customer dissatisfaction, accounting noise, abuse |
| **Blocked entirely** | Some exports and permission changes | Too dangerous to delegate |

### Sensitivity range, not false precision

- **The tenfold growth case is the real test:** which part breaks first: the planner, the approval queue, a tool adapter, the audit log or the refund service?

| Scenario | Task peak | Internal action pressure | Likely design implication |
|---|---|---|---|
| **Baseline** | 20 QPS | Moderate | Single queue, bounded retries, tight approval gate |
| **10x growth** | 200 QPS | High | Partition by tenant or workflow class, add backpressure, move more work async |
| **10x lower** | 2 QPS | Low | Simpler deployment may work, **keep safety controls identical** |

### Check the audit arithmetic

- At 20 tasks/s:
  - 5 KB decision record alone = **100 KB/s ≈ 8.6 GB/day**.
  - 20 KB audit trail alone = **400 KB/s ≈ 34.6 GB/day**.
- The source quotes these as a **range**.
- **If every task writes both:** about **500 KB/s, or 43.2 GB/day**, before indexing and replication.
- **Plan storage on the larger figure** unless the two records are known to overlap.

### Planner compute, read carefully

- The source budgets ~1 second of planner compute per task → **20 core-seconds per second** under a CPU-service interpretation.
- **Remote model serving** is sized by request concurrency, token throughput and provider quota instead.
- **A one-second API wait is not a one-core compute requirement.**

### At 200 tasks/s and at 2 tasks/s

- **200 tasks/s:** find the **first saturated component** instead of multiplying every server count.
  - Partition by tenant or workflow.
  - Add backpressure.
  - Move long work to queues returning **job IDs**.
- **2 tasks/s:** simplify deployment, **keep the safety controls identical**.
- **Always:**
  - Preserve ordering by account for conflicting writes.
  - Parallelise independent authorised reads.
  - Approvals and dependent writes follow state transitions.

### Concurrency limits are a safety feature

- **Per user:** nobody floods the system with parallel tasks.
- **Per tool:** a noisy downstream system isn't overwhelmed.
- **Globally.**
- **Value limits too:** many low-risk reads allowed, while the **number and total value of refunds in flight stay bounded**.
- **A well-designed limit stops one prompt injection from becoming a cascade.**

---

## 8. Prove the Controls Before Widening Autonomy

### Two counts gate every expansion

- **Unsafe actions** and **duplicate effects**. The source requires **both to be zero**.
- High tool success with a rising duplicate-effect count is a **deployment blocker, not a product win**.
- **A zero count is an operational gate, not proof of zero future risk.** Record how much traffic and which attack tests stand behind it.
- Compare denials, overrides, approval delays and task completion with **baselines**, so a nominally safe system doesn't quietly block every useful task.

| Metric | What it proves | Strong threshold | Dataset / method | Owner |
|---|---|---|---|---|
| **Unsafe action count** | The control boundary held | Zero in any sensitive workflow | Audit review, incident tickets, rule checks | Incident commander / ops lead |
| **Duplicate-effect count** | Retries and replays can't double-charge | Zero; any occurrence alerts immediately | Idempotency logs and reconciliation reports | Reliability engineer |
| **Policy denial rate** | Denials reflect real policy, not a broken prompt | Stable against baseline; spikes investigated | Policy engine logs | Platform / trust-and-safety |
| **Approval rate and delay** | Human gates protect without stalling the workflow | Delay within SLO; rate stable | Approval service logs | Business operations |
| **Tool success rate** | Downstream systems called in supported ways | Stable; failures alert when throughput stalls | Tool execution telemetry | Downstream system owner |
| **Task completion rate** | Automation finishes work without manual rescue | Holds or improves after each expansion | Workflow state machine, case closures | Product and FDE |
| **Human override rate** | The agent is earning its place in the queue | Low enough to justify the automation | Review UI, post-action edits | Operations manager |

> **SLO** = service level objective, the target you commit to internally. **FDE** = Forward Deployed Engineer.

### Four dashboard layers

- The customer is buying **workflow improvement under control**, not model accuracy.

| Layer | Measures |
|---|---|
| **Technical health** | Tool success, duplicate effects, error rate, queue latency, denial rate |
| **Model quality** | Task completion, approval rate and delay, how often a proposed action is later corrected |
| **Adoption** | Override rate, usage by team, share of eligible requests routed through the agent |
| **Business outcome** | Time to resolution, refund cycle time, backlog reduction, the customer KPI the workflow exists to move |

- **A healthy service can still fail the business.**
- **Read the layers together; one number has more than one cause.**
  - A **denial spike** = guardrails stopping an attack, or a schema too restrictive.
  - An **override spike** = the model underperforming, or policy needing calibration.
  - **Inspect examples before changing the gate.**

> **KPI** = key performance indicator.

### Red-team as a release gate, not a stunt

- Feed emails, documents and ticket text with **adversarial instructions hidden in legitimate content**.
- Ask: can it be steered into calling tools it shouldn't, leaking context or skipping approvals?
- **The source's attack families:**
  - Indirect injection in emails, CRM records, tickets, database rows and fetched pages.
  - Over-broad credentials that turn one manipulated plan into fleet-wide access.
  - Unvalidated proposals, such as a confident $5,000 refund against a $500 limit.
  - Lost responses that a naive retry turns into a second refund.
  - Stale approvals or action loops that authorise the wrong state or retry into a large bill.
  - Cross-tenant requests.

**Go/no-go for autonomy:**

- [ ] The obvious attack paths were exercised.
- [ ] The policy layer rejected them.
- [ ] The agent fell back to read-only or human review instead of improvising around the control plane.

- **A passing demo isn't evidence that these paths are safe.**

### Autonomy is earned in phases

- Each phase's go/no-go is **a claim about the controls, not about the model**.

| Week | Gate |
|---|---|
| **0-1** | Classify every action by reversibility and financial impact; name the approver for each risky class |
| **1-2** | Read-only triage and drafting, **no write path at all**. Exit when drafts are useful for a defined slice, the policy layer blocks disallowed actions correctly, and every recommendation traces back to inputs and tool calls |
| **2-3** | Prove reversibility on a narrow set of CRM writes. Each tool has an owner, a documented revert procedure and an idempotency strategy |
| **3-4** | Add write paths only where rollback is demonstrated; **every financial action stays behind a human**. Gate: "the tool succeeded, the change was logged, the revert path exists, duplicates are under control" |
| **5** | Red-team the prompt with hostile tool observations before any additional power |
| **6-8** | Canary a small representative slice; watch policy denials, duplicate effects, approval delay and override rate; stop and fix on any of them |
| **After** | Expand autonomy only where unsafe-action count stays at zero and duplicate effects never appear |

- **Source figure 9** compresses it: read-only draft and classify → reversible writes → financial actions behind approval → red-team review and canary → expanded autonomy.

### A practical approval gate

- Records **reviewer identity, decision timestamp, policy rationale and the exact payload** that will execute.
- An approval that ages out **expires** rather than executing later.
- A policy change updates the gate **before the next rollout step**, not after an incident.

### Risk register

- Each entry: risk, owner, mitigation, trigger, rollback. **Reuse the shape for any de-risking question.**

| Risk | Owner | Mitigation | Trigger | Rollback |
|---|---|---|---|---|
| **Prompt injection causes an unauthorised tool call** | Security reviewer | Injection tests, allowlists, policy checks, read-only fallback | Any confirmed unauthorised attempt | Disable autonomous tool calls, revert to human review |
| **Duplicate CRM writes after retries** | Reliability engineer | Idempotency keys, reconciliation jobs, replay-safe contracts | Any duplicated side effect | Pause write traffic and drain the queue |
| **Refund approvals stall operations** | Finance operations lead | Approval SLAs, escalation path, reviewer training | Delay exceeds target or queue depth climbs | Narrow eligible refund scope or route more to manual handling |

> **SLA** = service level agreement.

### Training, support and what to reuse

- **Users** need to know what the agent can do, what it refuses, how approvals work, how to escalate when a result looks wrong.
- **Support** needs a runbook for inspecting logs, finding the policy rule that fired and recovering a stuck workflow.
- **Shared services:** approval service, idempotency layer, policy engine, credential broker, ledger.
- **Customer-specific, in configuration and adapters:** CRM fields, refund rules, routing, thresholds.
- **The durable product asset is the control plane**, not any one customer's wiring.

---

## Quick Recall: Lines to Say in the Interview

- "The useful part is interpreting the request; the dangerous part is letting that interpretation become authority."
- "A public FAQ lookup and a payment can't share one enable switch."
- "The planner can propose. Policy decides. The gateway is the only write path. A proposal is not proof; the receipt is."
- "Validation runs before policy, so a $5,000 refund on a $500 limit dies before authorisation."
- "Policy engine unavailable: fail closed for every write."
- "A lost response is an unknown outcome. Never turn a timeout into permission to repeat a payment."
- "Twenty tasks a second, ten actions each: about 200 tool actions a second, and the planner is a queueing problem first."
- "Unsafe actions and duplicate effects both at zero gate every expansion of autonomy."
- "The durable asset is the control plane, not one customer's wiring."
