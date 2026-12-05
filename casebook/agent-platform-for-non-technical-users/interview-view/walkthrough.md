# Agent Platform for Non-Technical Users — Design Walkthrough (Interview Format)

> **The goal:** a multi-tenant workflow platform where every dangerous decision is made by deterministic code, every real action runs once, and a crash or retry never pays twice.

## 30-Second Cheat Sheet

- **Frame it as trust, not tool selection**, in the first two minutes. Function calling has been a standard API feature since June 2023.
- **Anchor on one refund:** Cascade Robotics' **$500** request against a **$50** cap is **refused, never clamped**.
- **Requirements are testable constraints**, each with an owning component. The source demo proves them with **21 deterministic tests**, no LLM.
- **The pipeline:** adapter → canonical event → priority match → entity lock → checkpointed orchestrator → typed args → idempotency check → guardrail → scoped tool → checkpoint. **Three exits:** completed, paused for approval, halted.
- **Route twice:** **priority** says which workflow should run; the **entity lock** says whether two can run at once.
- **Control flow is data:** the orchestrator walks a versioned spec; the model fills **only typed values**.
- **Five ordered deny rules, two allows:** step budget, spend cap, shadow, not live, needs approval. **Deny overrides allow.**
- **Autonomy is earned:** `DRAFT → TESTING → SHADOW → LIVE → AUTONOMOUS`, one stage at a time, **never self-approved**.

> **Opening line (source's framing):** "Anyone can wire an LLM to a tool call. The hard part is letting someone who has never seen a stack trace configure that safely, which means the system has to make the dangerous decisions itself, deterministically, and never delegate them to the model's judgement in the moment."

---

## 1. Frame the round as trust, not tool selection

### Why this framing first

- Say the framing sentence in the **first two minutes**.
- A design that starts with an LLM choosing tools spends **forty minutes on the wrong thing**.
- Function calling has been a **standard model API feature since June 2023** (OpenAI: function calling and other API updates).

### The prompt

- As quoted in a company's system-design prep guide: *"Design an AI agent platform for non-technical users to configure workflow automations across multiple channels."*
- Four phrases carry it:

| Phrase in the prompt | What it really means |
|---|---|
| **"AI agent"** | Looks at an event and **takes an action** (reply, refund, escalate, tag), not only answers a question |
| **"platform"** | Not one workflow: **many tenants**, each defining **many workflows** |
| **"for non-technical users to configure"** | The builder is **not a programmer** and should never need to read a stack trace |
| **"across multiple channels"** | The same automation fires from **email, Slack, a chat widget, a web form or a raw webhook** |

### Five clarifying questions, in this order

| Question to ask | What it's really asking | What the answer decides |
|---|---|---|
| How non-technical is the author: forms, templates or plain-English creation? | Do they pick a template, fill a form, or type "refund angry VIP emails"? | **Authoring UI and the reviewable spec.** Whether natural-language authoring is a nice-to-have or the whole product. |
| Which channels, and who owns each integration? | Is Slack ours, and if two copies of the same email arrive, who dedups? | **Adapters, threading and dedup.** Slack and webhook are easy; email threading and web-form dedup hide the real work. |
| Are actions read-only, reversible or destructive? | Tag a ticket, or refund $500? | **Approval, spend caps and audit.** Write actions make this a guardrail problem, not a UI problem. |
| What is the blast radius of a bad workflow? | If someone publishes a loop, can it refund every customer tonight? | **Default budgets, rollout gates, how aggressive default guardrails are.** A wrong Slack reply is embarrassing; a wrong refund is money. |
| Is multi-tenancy required from day one? | Can Acme's workflow accidentally run on Globex's tickets? | **A tenant ID on every event, spec, lock and policy.** Whether isolation is a retrofit or load-bearing from the start. |

### Then scope out loud

> **Spoken answer (source's version):** "I'll design for a multi-tenant platform where non-technical users configure declarative workflows, never code, that can take real, destructive actions under a guardrail service. I'm explicitly not designing the visual builder UI or a natural-language-to-spec compiler. Those are their own projects; I'll name what they need to produce and move on."

---

## 2. Anchor every answer on one $500 refund

### The tenant

- **Cascade Robotics** wants **Tier-1 support triage** across two channels:
  - A **Zendesk webhook** for new tickets.
  - An **`#support-escalations` Slack channel** for urgent messages.
- A **high-priority ticket** gets a drafted reply.
- A **billing complaint** also gets an automatic refund **up to $50**, a **hard cap**.
- A refund **above** it is **refused outright, even with approval**. Raising the cap is a **separate, authorised policy change**.
- A duplicate or retried step must **never issue a second refund**.

### Six guarantees hidden inside "just refund them"

- The lead's sentence ("under $50, just refund them") names **none of the machinery**.

| Guarantee | Component |
|---|---|
| Email, Slack DM and widget messages become **one internal shape** before any decision | **Channel adapters** |
| Only refund messages fire the workflow, and **exactly one workflow wins** | **Routing** |
| The workflow went draft → test → shadow → live and **someone with authority approved it** | **Staged rollout** |
| "Under $50" is a **spend-cap check at execution time**, not a sentence in a prompt | **Guardrails** |
| A retried refund call **refunds once** | **Idempotency** |
| A restart mid-run **resumes rather than restarting** | **Durable, checkpointed execution** |

### The demo question that drives the round

- *"Why didn't Cascade Robotics' $500 refund fire automatically?"*
- Three follow-ups test whether you can **separate the reasons**:

| Question | What actually happened |
|---|---|
| Wasn't the workflow autonomous? | Yes, but **autonomy never bypasses the cap**, which denies first under ordered deny. `issue_refund` was also **not allow-listed** for autonomous use on this tenant, so even after an authorised cap change it would **pause for a human**. |
| Wasn't there budget? | The tenant's spend cap is **$50**. A $500 refund is **refused outright** (`spend_cap_exceeded`), never silently clamped down to the cap. |
| What if it retries and refunds twice? | It can't. The **idempotency key** on that action exists after the first apply, so a retry is a **no-op**. |

### Why refusing beats clamping

- A $50 refund on a $500 complaint is **a decision nobody made**.
- The customer and the support lead both learn about it **only afterwards**.

> **Soundbite (source):** "Notice the refund cap isn't a nice-to-have. It's the difference between 'the agent can act autonomously' and 'the agent can act autonomously up to the point where a mistake actually costs real money, and then it stops and asks.'"

---

## 3. State requirements as testable constraints

- **A requirement that can't fail a test is a preference.**
- The source project proves every safety claim with a **deterministic test**, including the **negative cases**.
- **Functional** = what the system does. **Non-functional** = how well, under what constraints.

### The eight must-haves

1. Normalise every channel into **one canonical event with a tenant ID**.
2. Route each event to **exactly one live workflow**, or to none **with a named reason**.
3. Store workflows as **versioned, declarative specs**.
4. **Validate typed tool arguments** before execution.
5. **Checkpoint** execution so a crash resumes mid-run.
6. Make destructive side effects **idempotent**.
7. Run a **per-step guardrail** covering budget, spend cap, rollout stage and approval.
8. Promote through **staged rollout** (draft, testing, shadow, live, autonomous) under **separation of duties**.

### Four behaviours that make them concrete for Cascade

- A **$500 refund on a $50 cap is refused**, never clamped.
- **Autonomous status cannot bypass the cap.**
- `issue_refund` needs an **allow-list entry or human approval**.
- **A retry cannot refund twice.**

### Should-haves (after the safety core is trusted)

- A **template library** with `clone()`.
- **Natural-language authoring** compiled to a reviewable spec.
- A **plain-language run history**.
- **Automatic retries** around `resume()`.
- **Gradual migration** between live versions.

### Non-functional requirements

| Requirement | Example target or constraint |
|---|---|
| **Security** | Tenant isolation; no unauthorised destructive action; author ≠ approver |
| **Spend** | Actual-dollar caps; maximum steps and cost |
| **Reliability** | Crash recovery; idempotency under redelivery; one active run per target entity |
| **Audit** | Every allow and deny recorded |

### Constraints stated so a test can fail them

| Constraint | Stated so it can be tested |
|---|---|
| **Safety** | A destructive action **never** executes without explicit human approval or an explicit per-tenant allow-list entry, **even on a fully autonomous workflow** |
| **Money** | A **$500** refund against a **$50** cap is refused outright, never clamped; the cap uses the **real dollar amount** |
| **Idempotency** | A retried or redelivered action never applies twice; external call count stays at **1** |
| **Durability** | A crash mid-run **never re-runs** a completed step |
| **Runaway** | A **30-step** workflow halts at a **5-step cap** instead of looping |
| **Concurrency** | A second run on an in-flight ticket is refused with `entity_locked` |
| **Separation of duties** | Nobody promotes their own workflow, and **no stage can be skipped** |
| **Tenancy** | Every event, workflow and policy carries `tenant_id`; caps are per tenant; routing matches only a tenant's own workflows |
| **Auditability** | Every guardrail decision, allowed or denied, is on the run's event log with a **named rule and reason** |
| **Testability** | **21 tests**, deterministic, **no LLM**, well under a second |

- **Caveat:** the 21 tests show the **safety engine's** behaviour, not a future LLM planner's.

### Give every requirement an owner

- The traceability table lets an interviewer **point at any box** and ask which requirement it protects.

| Requirement | Primary component |
|---|---|
| One shape for every channel | **Channel adapters** |
| Exactly one workflow per event | **Routing:** priority plus entity lock |
| Declarative, versioned workflows | **Workflow store** |
| Typed arguments | **Tool registry** with `validate_args()` |
| Crash-safe execution | **Orchestrator checkpoint**, `next_step_index` |
| No double side effect | **Idempotency store** keyed `{tenant_id}:{run_id}:{step_name}:{args_hash}` |
| Budget, cap, stage, approval | **Guardrail engine**, `authorize_step()` |
| Rollout discipline | `promote()` with role checks |
| Replayable record | **Run trace** |

> **Spoken answer (source's short version):** "Functionally, one event, one versioned workflow, typed args, checkpointed steps. Non-functionally, tenant isolation, real spend caps that refuse not clamp, recover after crash, execute once."

---

## 4. Draw the architecture end to end

### Nouns before boxes

- The nouns are the **contract every box shares**: **Event, Channel, WorkflowSpec (versioned), Trigger, Step, Tool, Run, Guardrail, Principal**.

> **Principal** = whoever is acting: an author, an approver, an admin or the system itself.

### Narrate one event before drawing

1. A **ticket webhook** arrives; a **channel adapter** normalises it into a canonical event.
2. **Routing** finds the highest-priority live workflow that triggers on it, and checks **no other run is active** on that ticket.
3. The **orchestrator** executes steps one at a time and **checkpoints after each**.
4. A **non-destructive** step (drafting a reply) runs straight away **after the budget checks**.
5. A **destructive** step (issuing a refund) goes through the **full guardrail** first:
   - Is the workflow **live enough** to act?
   - Is this tool **allow-listed** for autonomous use?
   - Is a **human** needed?
   - Does it fit the **spend cap**?
6. If it passes, it executes with an **idempotency key**, so a retry can never double-refund.
7. **Every decision, allowed or denied, is logged.**

<!-- DIAGRAM:walkthrough START -->
```mermaid
flowchart LR
  A[Channel adapter] --> B[Canonical Event + tenant_id]
  B --> C{Priority match}
  C -- none --> X1[no_trigger_match]
  C --> D{Entity lock}
  D -- held --> X2[entity_locked]
  D --> E[Orchestrator at next_step_index]
  E --> F{validate_args}
  F -- bad type --> X3[HALTED: named reason]
  F --> G{Idempotency key applied?}
  G -- yes --> N[Replay no-op]
  G -- no --> H{authorize_step}
  H -- deny --> X4[Halted or paused for approval]
  H -- allow --> I[Scoped tool runs once]
  I --> K[Checkpoint + trace]
  K --> E
```
<!-- DIAGRAM:walkthrough END -->

### The source's figures, in words

| Figure | What it shows |
|---|---|
| **The anchor's whiteboard** | A straight pipeline: raw payload → adapter → canonical event → **priority match** → **entity lock check** → durable orchestrator → resolve step and validate arguments → guardrail → idempotent execution → checkpoint. Label the **two routing decisions**. Exactly **three exits: completed, paused for approval or halted.** |
| **The authoring plane** | Builder or NL-to-spec compiler (**both implementation gaps**) → draft WorkflowSpec → approver or admin **promotes one stage at a time** → versioned workflow store → live workflow selection |
| **The runtime plane** | Idempotency check splits **replays (no-op)** from **new steps (authorised against tenant policy)**. Inputs: tenant policy (spend cap, max steps, destructive-tool allow-list) and a **role-checked human approver**. After the side effect, the checkpoint lands in the **lock, idempotency, run and trace stores**. |
| **The detailed runtime** | Every named exit: `no_trigger_match`, `entity_locked`, `HALTED` when `validate_args` rejects the typed schema, then the replay question **"idempotency key already applied?"** before `authorize_step` checks budget, cap, shadow, live and allow-list or approval |

- **The authoring plane changes what may run. The runtime plane decides whether a given step runs now.**
- **The registry holds four tools:** `draft_reply`, `tag_ticket`, `issue_refund`, `close_ticket`. Refund and close-ticket are **destructive**.
- The **live workflow store** supplies runtime selection; **tenant policy and approval stay separate** execution checks.

### Components: job and what breaks without each

| Component | Job | What goes wrong without it |
|---|---|---|
| **Channel adapters** (`from_webhook`, `from_slack`, `from_email`) | Translate each payload **once** into Event | Every downstream component learns every channel, forever |
| **Canonical Event** | `channel`, `event_type`, `tenant_id`, `target_entity_id`, `payload`, `raw_ref` | No tenant scope, no lock key, no audit pointer |
| **Routing** (`matching_workflows`, `route`) | Highest-priority live workflow, or a **named non-selection** | Two workflows both claim the event, or a silent no-op |
| **Entity lock** (`acquire_lock`, `release_lock`) | **One active run per target entity** | A priority misconfiguration becomes a concurrent-mutation bug |
| **Workflow store** (`WorkflowStore`) | Every version kept; a run **pins** to its version | Editing a workflow changes runs already in flight |
| **Tool registry** (`REGISTRY`, `validate_args`) | Typed schema, required fields, destructive flag, scopes | A hallucinated or wrong-typed argument reaches a real system |
| **Orchestrator** (`run_workflow`, `resume`, `_continue`) | Walks the step list, **checkpoints after each step** | A crash re-runs completed steps |
| **Idempotency store** (`_apply_side_effect`) | **First apply of a key wins**; repeats are no-ops | A redelivered event refunds twice |
| **Guardrail engine** (`authorize_step`) | **Five ordered deny rules, two allows** | A destructive step runs without authority |
| **Tenant policy** (`GuardrailPolicy`) | Spend cap, max steps, autonomous allow-list | One tenant's risk appetite applies to another |
| **Promotion** (`promote`) | One stage at a time, **approver or admin only** | An author ships their own workflow straight to live |
| **Run trace** (`observability.py`) | Every decision with **rule and reason** | Nobody can say why a refund did or did not fire |

### 4.1 The same path, step by step

- In the demo the runtime is a **fixed, versioned step list**.
- A future LLM may propose a **typed value or a draft spec**; **code** controls routing, argument schema, policy, approval, execution and resumption.

1. **Adapter:** translates a payload **once** into an event with channel, event type, tenant, target entity, payload and raw reference.
2. **Routing:** matches **only that tenant's live workflows**, picks the highest priority, returns a **named reason** if none matches. An **entity lock** prevents concurrent mutations of the same ticket.
3. **Orchestrator:** **pins** the workflow version and resumes at `next_step_index`, using **the same loop** for fresh and restarted runs.
4. **Resolve and validate:** values resolved, the tool's **typed schema validated**. A model may supply proposed values but **cannot change the spec or the tool signature**.
5. **Idempotency:** after caller and tenant access checks, and **before authorisation**, the action-level key is checked. A replay is a **no-op and isn't charged again**.
6. **Guardrail:** the **tighter** of the workflow and tenant step and spend caps, shadow or live stage, destructive-tool allow-list or human approval. **Deny wins; approval pauses safely.**
7. **Execute:** only an allowed step calls the **scoped tool**. Record the outcome, checkpoint, log every decision, continue or finish.

---

## 5. Translate every channel once, at the edge

- **Normalise at the first layer and nowhere else.** If channel logic leaks past the adapter, every later component must know every channel forever.

### The six-field canonical `Event`

| Field | Why it's there |
|---|---|
| `channel` | Triggers match on it |
| `event_type` | Triggers match on it |
| `tenant_id` | **Scopes everything** downstream |
| `target_entity_id` | What the **entity lock keys on** |
| `raw_ref` | **Normalisation isn't destruction:** the original payload is always recoverable for audit |
| `payload` | The content step templates read |

- Five of the six fields carry the design; `payload` carries the content.
- Downstream of the three adapters (`from_webhook`, `from_slack`, `from_email`), nothing knows the channel **except by reading `event.channel`**.
- **Adding a sixth channel = one new adapter, zero changes anywhere else.**

### Adapters do more than map fields

- The **Slack adapter** classifies `urgent_message` vs plain `message` from the raw urgency flag.
- That's how Cascade's `wf_slack_escalation` triggers **only on urgent messages**.

---

## 6. Route twice: priority for configuration, a lock for safety

- **Priority** answers a **configuration** question: which workflow is supposed to win.
- **The entity lock** answers a **safety** question: can two workflows ever mutate the same ticket at once.

### Routing in three steps

1. **Match.** Every workflow whose **tenant, status and trigger** fit the event. A Trigger is `(channel, event_type, priority)`.
   - A **`DRAFT`** workflow **never matches** a real event. That one rule makes authoring safe.
   - A **`SHADOW`** workflow needs live traffic but **must not compete** for it. If exclusive selection included it, a higher-priority shadow workflow would take the event and nothing real would happen.
   - So give shadow workflows a **mirrored copy** of the event, **outside priority selection and the entity lock**.
2. **Prioritise.** The **highest priority wins**.
3. **Lock.** `acquire_lock(target_entity_id, run_id)` refuses if another run is active on the same entity.
   - In the demo the refused event **ends there**.
   - In production, **record it and replay it** after the lock is released, or a customer's follow-up on an in-flight ticket is **silently skipped**.

- `route()` returns the workflow or a **named reason**, `no_trigger_match` or `entity_locked`. **Never a silent no-op.**

### Cascade's conflict fixture

| Workflow | Priority | Trigger | Result |
|---|---|---|---|
| `wf_ticket_triage` | **10** | `webhook / ticket.created` | **Wins** |
| `wf_legacy_ticket_tagger` | **1** | `webhook / ticket.created` | Loses |

> **Soundbite (source):** "Priority answers which workflow SHOULD run. A lock answers whether two ever CAN run at once: two different questions, two different checks."

### Each check covers the other's blind spot

- **Only priority** → a configuration mistake becomes a **concurrent-mutation bug**.
- **Only the lock** → **no way to say which workflow should win**.
- The lock still holds when two workflows are **accidentally given the same priority**.
- **Production:** database uniqueness, or a distributed lease checked with a **fencing token**, not the demo's in-process dict (see the gaps deep dive).

---

## 7. Keep control flow in data, and let the model fill only typed values

- The prompt tests whether you split **deterministic control flow** from **probabilistic reasoning**.
- The model may decide **that** a refund is warranted. It **never decides the shape of the call** that moves money.

```text
Bad:   tool_call("issue a refund of about fifty dollars for this order")
Good:  issue_refund(order_id: str, amount_usd: float)   <- typed, validated BEFORE execution
```

### The `WorkflowSpec`

- A declarative document: `workflow_id`, `version`, `status`, `triggers`, `steps`, `max_steps`, `max_cost_usd`.
- Each Step names a **tool** and an **`args_template`**, such as `{"amount_usd": "{payload.refund_amount}"}`, resolved from the event **at execution time**.
- The orchestrator **doesn't execute the spec as code; it walks it.**
- **Nobody, human or model, changes the step list at runtime.**

### A spec a non-technical user can review

- "Refund anyone under $50" becomes a **form** showing the trigger, the `amount < $50` condition and the `issue_refund` action.
- The user **confirms it before anything runs**.
- A visual builder, or an eventual natural-language compiler, produces this **reviewable draft spec**. The runtime **never executes free text as code**.

### Five determinism controls (all built and tested in the source)

| Control | What it prevents | Where |
|---|---|---|
| **Constrained tool schemas** over free-text arguments | A hallucinated or wrong-typed argument reaching a real system | `validate_args()`, before execution |
| **Idempotency keys** on side-effecting calls | A retried step applying its side effect twice | Orchestrator (see the idempotency deep dive) |
| **Max-step and max-cost budgets**, halt and escalate | A runaway run | `authorize_step()`, tighter of workflow and tenant (step 8) |
| **Confirmation gates** on destructive actions, per tenant and tool | An irreversible action without authority | Guardrail approval plus per-tenant allow-list (step 8) |
| **Deterministic control flow** split from probabilistic reasoning | The model improvising what happens next | The fixed, declarative step list |

### The tool registry

- **Four tools:** two destructive (`issue_refund`, `close_ticket`), two not (`draft_reply`, `tag_ticket`).
- `destructive` is **declared once at registration**. The guardrail asks "is this one of the tagged ones?", never "does this call look risky?"
  - A guardrail **can't reason about risk it isn't told about** explicitly.
- `scopes` lists what the tool may touch: the start of **least privilege** for connector credentials.

### The non-technical product surface: what's built

| Constraint | In plain language | Built? |
|---|---|---|
| **Templates, not a blank canvas** | Clone "Auto-refund small orders" and change the numbers | **Not built:** `clone()` over pre-built specs is the low-effort fix |
| **Plain English compiles to a reviewable spec** | The sentence becomes a form you confirm | **Partial:** the spec is the form; the compiler isn't built |
| **A test mode where nothing happens** | Shadow mode fakes every write | **Built:** SHADOW blocks every destructive step **unconditionally, even for an admin**. A non-destructive write such as `tag_ticket` **still changes Zendesk** unless its adapter is also mocked, so **mock every write** in shadow |
| **Run history in human words** | "Refunded 12, escalated 2, denied 1 for exceeding the cap" | **Not built:** the trace is structured; a sentence per step is low effort |
| **Staged rollout, like a driving test with levels** | One stage at a time; the author can't grade their own test | **Built:** `promote()` |

### Versioning

- `WorkflowStore` keeps **every published version**.
- A Run **pins to the version it started on**, so editing a workflow never changes runs in progress.

### Where a model fits later

- The runnable project has **no LLM, on purpose**, so its tests prove deterministic behaviour.
- A future LLM might propose **values or a draft spec**; schema validation, policy and human promotion **stay deterministic**.
- An **open-ended planning loop** (a model picks the next tool) would be a separate change, bounded by the **same step, spend and authorisation controls**.

> **Soundbite (source):** "The model decides THAT something should happen. A typed, validated function signature decides HOW. That boundary is where determinism lives."

---

## 8. Deny in a fixed order, and let deny override

- Every step of every run goes through **one decision**: `authorize_step()` returns `Decision(allowed, rule, reason)`.
- **Deny overrides allow.** Fixed order → the same step always gets the same answer, and the trace can name **exactly which rule** stopped it.

| # | Rule | Denies when |
|---|---|---|
| **1** | `step_budget_exceeded` | The run has used its step allowance: the **tighter** of the workflow's `max_steps` and the tenant's |
| **2** | `spend_cap_exceeded` | Spend so far **plus this step's real cost** (the actual refund amount for a financial tool) would exceed the cap, again the tighter of workflow and tenant |
| **3** | `shadow_mode` | The workflow is in SHADOW; destructive steps **never execute here, regardless of role or approval** |
| **4** | `not_live` | The workflow hasn't been promoted to LIVE |
| **5** | `needs_human_approval` | Destructive, **not allow-listed** for autonomous use on this tenant, and **no approver present** |
| **Allow** | `autonomous_allowlisted` / `human_approved` | The **two ways** a destructive step is actually allowed to run |

- **Non-destructive steps** pass after the **two budget checks**.
- **Destructive steps** must clear **all five** rules, then match one of the **two allows**: seven rules in all.
- The whiteboard script draws the same logic as a **seven-line ladder** with "non-destructive? just run it" as its third rung. The **five-rule table is the cleaner version** to draw.

### Step budget ≠ spend cap

| Check | Counts | Catches | Example |
|---|---|---|---|
| **Step budget** | How many steps a run has taken | A **loop**, however cheap each step is | A **30-step** chain of cheap steps trips a **5-step** cap |
| **Spend cap** | **Dollars**, the run's total including the step about to execute | **One expensive action on step one** | A single **$500** refund trips a **$50** cap |

- They're **not two severities of one check**.
- The spend cap adds each step to a **running total**; bug 2 only makes sense because of that.
- **Both halt and escalate. Neither retries, and neither clamps** the amount down to fit.

### The spend cap must read the right number

- The source found a bug: a **$500** refund passed a **$5** cap because the cost function charged a **nominal per-call fee**.
- The fix reads `amount_usd` from the **validated financial arguments**. (Full story, with the second bug, in the idempotency deep dive.)

> **Soundbite (source):** "Autonomous status raises the ceiling on which actions can skip approval. It never removes the ceiling itself."

### Tenant policy

- `GuardrailPolicy(spend_cap_usd, max_steps, allowed_destructive_tools_autonomous)`.
- A workflow's own limits can be **tighter** than its tenant's, **never looser**.
- The **autonomous allow-list belongs to the tenant alone**.
- So Cascade's autonomous workflow still can't refund $500: autonomy changes the approval question at **rule 5**, but **rule 2 has already denied** the step.

### Build the negative control: seven denials

- The source's `scripts/demo_guardrail_failure.py` shows:

1. `wrong_role`: the author can't promote their own workflow.
2. `cannot_skip_stage`: a draft can't jump to autonomous.
3. `type_mismatch` or missing arguments: rejected **before execution**.
4. `not_live`: a draft workflow never fires a destructive step.
5. `spend_cap_exceeded`: a **500 USD** refund against a **50 USD** cap is refused, not clamped.
6. `step_budget_exceeded`: a **30-step** workflow halts at the **5-step** cap.
7. `entity_locked`: a second run on an in-flight ticket is refused.

- **A demo that shows things being stopped proves more** than one that shows things working.
- Each denial gives the author a **rule name and a plain reason** in the trace, which turns a refusal into something a support lead can understand.

---

## 9. Make autonomy something a workflow earns

- `DRAFT → TESTING → SHADOW → LIVE → AUTONOMOUS`, **one stage at a time**.
- Only an **approver or admin** may promote, **never its author**.
- Each stage removes exactly **one kind of "we don't actually know yet"**.

| Stage | The one question it answers | What breaks if skipped |
|---|---|---|
| **DRAFT** | Is this even wired correctly? | The first idea is tested against real customer messages |
| **TESTING** | Does it behave correctly on realistic input (sample or historical data)? | It's found wrong only once it's watching live traffic |
| **SHADOW** | Does it decide correctly on live traffic, with **every write mocked**? | Bad decisions surface only after a real refund |
| **LIVE** | Will a human still vouch for each individual action? | Straight from "looked fine in shadow" to acting alone |
| **AUTONOMOUS** | Has it earned the right to act without asking every time? | **The destination, not a gate**; the same guardrails still apply |

### Why four gates, not fewer or more

- **Fewer gates lose a distinct answer.**
  - Merge TESTING into SHADOW → cheap, repeatable replay disappears.
  - Merge SHADOW into LIVE → debugging moves into production.
- **More gates** add stages someone must remember to promote through, and the **guardrail policy already scales risk within a stage**.

### `promote(store, workflow_id, to_status, signer)` denies two things

- `wrong_role`: an author can't promote their own work; only an approver or admin can promote at all.
- `cannot_skip_stage`: no jump such as **DRAFT to LIVE**.
- The identity fixture includes `u_author_wrong_hat`: a **negative control** proving an author can't approve their own work **however the request is framed**.

### The two follow-ups the round always gets

| Follow-up | Answer |
|---|---|
| How does a user try a workflow before it's live? | **Shadow mode:** it sees live traffic with every write mocked |
| How is a bad one stopped mid-flight? | The **step and spend budgets** halt it; the **entity lock** stops a second run compounding the damage |

---

## 10. Ship one safe workflow first, and name the gaps

### Week one

- **One channel, one non-destructive workflow.**
- Prove the **negative guardrail cases** and **staged promotion** before enabling refunds.

> **Spoken answer (source's forward-deployed close):** "If I were shipping this, week one isn't the full agent runtime. It's: one channel, one non-destructive workflow, the guardrail engine, and the staged rollout. Prove that a non-technical user's workflow genuinely can't take an unapproved destructive action, before anyone argues about which LLM plans the steps."

### Name the gaps before the interviewer does

- **No LLM at all, on purpose**, so every property is proven with fast, reproducible tests. **Never imply the demo proves an LLM planner is safe.**
- **In-process locks and idempotency dicts** aren't shared across workers. Production needs:
  - A **distributed lock:** database uniqueness, or a **Redis lease checked with a fencing token**.
  - A **durable shared idempotency store**.
- **Also missing:**
  - [ ] Visual builder
  - [ ] Natural-language-to-spec compiler
  - [ ] Real LLM planner
  - [ ] Automatic retry wrapper
  - [ ] Secret vault integration
  - [ ] Output **PII** redaction
  - [ ] Gradual version migration
- A compiled natural-language spec lands in **`DRAFT` for review**, never straight in `LIVE`.

> **PII** = personally identifiable information.

- The gaps deep dive gives each gap a **status, an effort estimate and what to say**.

---

## Quick Recall: Lines to Say in the Interview

- "The hard part isn't tool selection; it's letting a non-programmer trust an automation that moves money."
- "A $500 refund on a $50 cap is refused, not clamped. Clamping is a decision nobody made."
- "Priority says which workflow should run. The lock says whether two can run at once."
- "The orchestrator walks a versioned spec. The model fills typed values, never the shape of the call."
- "Five ordered deny rules, two allows, and deny overrides."
- "The step budget catches a loop; the spend cap catches one expensive action."
- "Autonomy raises the ceiling on what skips approval. It never removes the ceiling."
- "Draft, testing, shadow, live, autonomous: one stage at a time, never by the author."
- "Week one is one channel, one non-destructive workflow, the guardrail engine and staged rollout."
