# Customer Support Automation — Design Walkthrough (Interview Format)

> **The one-line goal:** Support that **answers**, **asks for approval** or **hands off with evidence**, while every account action stays controlled.

## 30-Second Cheat Sheet

- **Reframe first:** this isn't "a chatbot that answers everything". The product decides **when to act, when to ask and when to stop**.
- **Optimise for outcome:** cut handling time and cost **without** raising wrong or harmful resolutions.
- **Core rule:** the model only **suggests**. A **deterministic policy gateway** decides whether anything executes.
- **Identity before account access.** No verified identity means no account tools.
- **Source systems own the truth** (billing, orders, CRM). The automation layer owns only workflow state.
- **Failures degrade into a safe handoff** with full context. They never force an answer.
- **Measure net value**, not deflection.
- **Roll out slowly:** agent-assist → reversible intents → one tool class at a time, with a kill switch per intent.

> **Opening line to say out loud:** "I'll optimise for the outcome first: reduce handling time and cost without increasing incorrect or harmful resolutions. I'll clarify the highest-risk intents, estimate scale, sketch the control flow, then spend most of my time on escalation, safety and rollout."

---

## 1. Discover the Authority and Harm Boundaries

### The reframe

- The request sounds like "automate routine support".
- In the first minute, turn it into: **when do we act, when do we ask for approval, when do we stop?**
- A chatbot that answers everything fails that test.

### Naive vs real design

- **Naive:** send the message to a model → draft a reply → close the ticket.
- **Real:** start earlier.
  - Verify **who** the user is.
  - Check whether the request **touches money**.
  - Decide whether it is **safe to act** on the account.
  - Keep enough context for a **human to take over**.
  - If billing is down or a policy check fails, **hand off safely**. Don't force an answer.

### Three answer tiers (what interviewers grade)

| Tier | What it does | Why it falls short / wins |
|---|---|---|
| **Weak** | LLM drafts a reply and closes the ticket | Treats model output as truth. No identity check. No policy gate before a refund. |
| **Average** | Classify intent, retrieve context, draft, escalate on low confidence | Never says which actions need approval. Ignores "refund ran but response timed out". Treats confidence as permission. |
| **Strong** | Routed decision pipeline with a deterministic gate | Identity first, risk tags, grounded drafts, gateway decides execution, latency by risk, failures → handoff, staged launch with kill switches. |

### Six discovery areas (name them unprompted)

1. **Channel and volume**
2. **Action authority**
3. **Identity and data sensitivity**
4. **Freshness of knowledge**
5. **Escalation and human-in-the-loop**
6. **Multilingual handling**

### Questions that move the risk boundaries

| Ask this | In plain words | It decides |
|---|---|---|
| Which channels, what volume and peak concurrency? | Chat only, or email and voice too? How many at once on Monday morning? | Gateway envelope, capacity, whether voice joins the pipeline |
| Which intents can be automated, which need approval? | Can it answer "where's my order" alone? Who approves refunds? | Risk tags, gateway rules, first-release scope |
| How is the customer verified? Which fields are sensitive (PII)? | How do we know it's really them before showing card digits? | Assurance levels, identity boundary, which tools stay locked |
| What's the refund approval threshold, and who owns it? | At what amount must a manager click yes? | The one number the gateway checks. **Never invent it.** |
| How fresh must policy, order and account data be? | If billing is 10 minutes behind, can we promise a refund? | What's fetched live, what's cached, what to do when stale |
| What does a human get at handoff, and how fast? | Full story in seconds, or a transcript later? | Handoff record fields, route, handoff p95 |
| How many languages? What if detection is unsure? | Guess Portuguese or hand off? | Language-neutral intake and multilingual escalation |
| Which legal, financial or safety cases stay human? | Can a lawsuit threat ever get an auto-reply? | Risk tags, non-goals, human-only gates, launch order |

### Handling missing information

- Interviewers often answer only half the questions **on purpose**.
- **Say your assumption out loud** when numbers are missing.
- **Safe defaults:**
  - Chat and email, no phone → text-based model.
  - Unknown language mix → dominant language plus a fallback escalation path.
  - Unknown volume → scalable, not over-engineered.
- **Never assume silently:**
  - Identity is always verified.
  - Any request can be automated.
  - The model's answer is safe.
  - The CRM is always the source of truth.
- **When in doubt:** no unauthorised action, no confidently wrong answer on sensitive topics.
- **Never fill in an unknown refund threshold** with a convenient value.

### People and the failure each notices first

| Person | Notices first | System gives them | Approval role |
|---|---|---|---|
| **Customer** | A confident wrong answer or a broken promise | Fast grounded answers; clean handoff on risky cases | None |
| **Support agent** | A thin handoff that repeats work | Handoff with intent, evidence, attempted actions, reason codes | Sends every reply in phase one; approves gated actions |
| **Support ops lead** | Automation that pushes work into second contacts | Safe automation rate per intent, repeat-contact rate, kill switch | Owns go/no-go with product |
| **Security / legal / privacy** | An action taken before identity was verified | Immutable audit trail | Signs off each tool class |

### Scope fence (declare before drawing any box)

First release **excludes**:

- Open-ended negotiation
- Autonomous legal complaints
- Unsupervised refunds or cancellations
- Cross-system data repair without human review
- Proactive outreach on ambiguous policy violations

> **Why:** without a non-goals list, the design grows until risk takes over the interview.

---

## 2. Turn the Outcome into Testable Requirements

### Constraint vs preference

- **Constraint** = a boundary the design must obey.
  - Example: "Refunds above a threshold need human approval." It shapes trust, authorisation and audit.
- **Preference** = polish.
  - Example: "Show recent purchases on the right side of the console." It decides nothing about safety.
- **Rule:** write each requirement so a test can fail it. Give it an **owner** and an **observable failure**.

### Functional requirements (the pipeline, in order)

1. **Normalise intake:** chat, email, web and voice become one case envelope.
2. **Classify intent and risk** before choosing retrieval, drafting or action.
3. **Verify identity** before showing account data or using account tools.
4. **Retrieve evidence:** approved policy plus live CRM and order state. Draft from that evidence.
5. **Draft or send** based on confidence and risk.
6. **Execute tools** (refunds, address changes, subscriptions) only through a controlled layer that checks authorisation, validation, freshness, threshold and approval.
7. **Hand off** with conversation, evidence, attempted actions and the reason automation stopped.
8. **Record everything:** retrievals, decisions, tool calls, overrides and outcomes.

### Non-functional requirements (tiered by risk)

> **p95** = the time that 95% of requests finish within.

| Area | Testable target |
|---|---|
| **Latency** | Routine < 3 s (auto by default) · Ambiguous < 8 s (retrieval + second pass) · High-risk handoff bundle < 15 s (decision never automated) |
| **Availability** | 2M tickets/month, 100 QPS peak. Routing, retrieval and escalation run independently. Bursts shed enrichment and reply "we're processing your request", never collapse. |
| **Security** | Customer text goes in a message channel, never a control channel. Tools scoped per workflow. Identity verified before any account tool. |
| **Compliance** | Immutable trail: actor, model version, tool, fields validated, policy version, human override. |
| **Reliability** | Timeouts or missing context → safe handoff. Reconcile side effects before retry. **409** when a state change is no longer allowed, **422** when validation fails. |
| **Cost** | `NetValue = time saved − model cost − wrong-resolution cost − recontact cost`. Never deflection alone. |
| **First release** | The five scope-fence exclusions above. |

### Who owns each requirement

| Requirement | Owning component(s) |
|---|---|
| Classify and route | Intent router, policy classifier, escalation gate |
| Grounded context | Retrieval layer over CRM, order and policy sources |
| Draft or send by risk | Response policy engine with thresholds and approval paths |
| Controlled tool execution | Tool execution service (authorise, validate, log) |
| Handoff with history | Agent console and shared case timeline |
| No unauthorised action | Permission checks plus human approval |
| Low wrong-resolution rate | Conservative thresholds, grounding, human fallback |
| Fast human takeover | One-click escalation and context packaging |
| Full auditability | Append-only event trail (actor, time, reason) |

> **Spoken answer:** "Functionally, I verify the customer, pull live facts, draft from evidence and gate any account action. Non-functionally: latency by risk tier, fail-closed money moves, audit, and net value rather than deflection."

---

## 3. Keep Business Truth in Its Source System

### The rule

- The automation layer owns **workflow state** and **decision evidence** only.
- It **never** owns the customer's truth.
- If the source system says the account is locked, **no cache can say otherwise**.

### Source of truth table

| Source | Holds | Before an action | Safe to cache? | Risk if broken |
|---|---|---|---|---|
| **CRM** | Profile, entitlements, case history | Live lookup before any account change | References or summaries only | Stale plan → wrong commitment |
| **Order management** | Orders, shipments, tracking | Live before refund, replacement or status promise | Summaries only (guide search, never override) | Stale shipment → confident wrong reply |
| **Billing / payments** | Charges, refunds, ledger | Live before every money move; reconcile after timeouts | **Never** | Duplicate refund; refund on wrong order |
| **Policy KB** | Versioned refund, warranty, cancellation policy | Policy version stamped on every answer and action | Yes, by version | Old policy quoted as current |
| **Ticketing** | Prior cases, tags, resolutions | Context only, never instructions | Scoped summaries | Prompt injection via old tickets |
| **Identity provider** | Authentication, assurance level | Every session and again at the action boundary | **Never** | "Sounds right" mistaken for verified |

### Two kinds of staleness

- **Stale shipping data** → the **answer** is wrong.
- **Stale ledger or identity** → the **action** is harmful.
- For the double charge: fetch billing **live**, stamp the **policy version** on the proposal and the reply.
- Old tickets are **evidence with provenance**, never commands.

---

## 4. Trace One Request Through the Controls (Architecture)

### The seven steps (whiteboard version)

1. **Receive:** the channel gateway turns any channel into one conversation envelope.
2. **Verify:** identity assigns an assurance level. Failure → generic help or handoff only.
3. **Route:** tag as informational, account-sensitive, money-moving, legal or safety.
   - Single lookup (order status) → **direct read-only path**.
   - Multi-system case → **bounded planner**.
4. **Gather facts:** retrieve policy plus live account facts. The LLM drafts a reply or proposes a typed tool action. **It's still only a recommendation.**
5. **Gate:** the deterministic gateway checks assurance, allowlist, account and tenant scope, freshness, value threshold and need for human review.
6. **Choose the outcome:** the calibrator picks auto-resolve, request approval or escalate with reason codes. **High confidence can't override a failed rule.**
7. **Execute and record:** scoped execution with typed arguments and an **idempotency key**. Audit the decision. The quality store records solved, reopened, corrected and overridden outcomes.

> **Idempotency key** = a unique operation ID, so a repeated request refers to the same operation instead of creating a new one.

### Double-charge example

- Steps 1–4 → a refund proposal grounded in the **live ledger** and a **versioned policy**.
- Step 5 → checks assurance, that refunds are allowed in this workflow, and whether the amount crosses the threshold.
- Over the threshold → step 6 **pauses for approval** instead of executing.

<!-- DIAGRAM:walkthrough START -->
```mermaid
flowchart LR
  A[Channel gateway] --> B{Identity verified?}
  B -- No --> X[Generic help / handoff]
  B -- Yes --> C[Intent & risk router]
  C -- Single lookup --> D[Direct read-only tool]
  C -- Multi-system --> E[Retrieval + bounded planner]
  E --> F[LLM draft / proposed action]
  F --> G{Deterministic policy gateway}
  G -- Pass, high confidence --> H[Auto-resolve / execute]
  G -- Needs approval --> I[Manager approval queue]
  G -- Risky / missing facts --> J[Human queue with context]
  I -- Approved --> H
  H --> K[Audit + quality store]
```
<!-- DIAGRAM:walkthrough END -->

### Three boundaries to point at on the diagram

- **Identity boundary:** sits **before** the router.
  - Unverified traffic gets generic FAQ only.
  - Account reads and tools need verified assurance.
- **Authorisation boundary:** the **tool policy gateway**.
  - Everything to its left may **suggest**. Nothing to its left may **act**.
  - Confidence never grants permission.
- **Sync / async boundary:** at the **action layer**.
  - Accept and route fast.
  - Refunds and investigations run in the background. The customer hears "your request has been submitted" right away.

### Components (in dependency order)

| Component | Job | Owns | When it fails |
|---|---|---|---|
| **Omnichannel gateway** | Normalise all channels into one envelope | No business state | Sheds enrichment, keeps the conversation |
| **Identity verification** | Confirm customer, assign assurance | Identity session | **Fails closed:** account tools off |
| **Intent & risk router** | Classify and tag risk | Routing decision | Narrower safe mode; low confidence escalates |
| **Knowledge retrieval** | Policy, account facts, prior cases | Nothing (reads sources) | Draft may continue; **action blocked** |
| **Response generator** | Draft reply or proposed tool call | Nothing; never final authority | Circuit-breaks; risky cases → humans |
| **Tool policy gateway** | Deterministic checks | Approval rules (the authorisation boundary) | **Fails closed** |
| **Confidence calibrator** | Auto-resolve, approve or escalate | Decision support | Escalates |
| **Tool execution service** | Run allowed actions safely | Action record | Queues for reconciliation; **never blind retry** |
| **Human-agent queue** | Escalations with full context | Handoff lifecycle | Prioritises by **risk**, not arrival order |
| **Quality evaluation store** | Outcomes for calibration | Analytics only | Answer still served; gap logged |

### Two planes

- **Data plane** (the fast path): conversation, facts, draft and action results.
  - Ingress → identity → routing → retrieval → draft → gateway → outcome → execution or handoff → trace events.
- **Control plane** (decides if the path may continue): versions everything.
  - Risk tags, refund thresholds, tool allowlists, confidence thresholds.
  - Prompts, models, policies, routing weights.
  - Low-risk intent list, kill switches per intent and per tool.
- **Every policy change has a version**, so behaviour never changes unexplained.
- **Author's view:** most escalation failures are control decisions made too late or in the wrong place, not generation failures.

### Partitioning and caching

- **Partition queues** by conversation, customer or account ID. Without it, you get duplicate replies and out-of-order handoffs under load.
- **Cache:** policy articles, language detection, non-authoritative summaries.
- **Never cache:** identity assertions, money movements, account status, authorisation decisions.

---

## 5. Decide What Can Happen and Who Decides

### The gateway's five questions

1. Is identity assurance **sufficient**?
2. Is the action **allowed**?
3. Does the refund **exceed the threshold**?
4. Does the case **require human review**?
5. Can **this agent tier** access the data?

### Three possible outcomes

- **High confidence + policy pass** → auto-resolve.
- **Plausible, but the action needs approval** → pause for a human.
- **Risky, ambiguous, missing context or a failed check** → human queue with trail and reason codes.

### Request type → default path

| Request | Path |
|---|---|
| **Public FAQ** | Approved policy or versioned cache. Answer, or queue if evidence is weak. |
| **Order status** | Verify if account-specific. Fetch live status. Answer only from returned facts. |
| **Refund, cancellation, address or payment change** | Live facts + assurance check. Gateway applies allowlist and threshold. Approval where policy says. |
| **Legal, safety, unclear language, conflicting evidence** | Escalate with reason codes and context. |
| **Tool timeout after a possible side effect** | Mark pending, check the action record or ledger, then confirm, wait or escalate. **Never retry blind.** |

### Human approval at the risky tool

- Validate the proposal **first**, then pause at the risky tool. Read-only work can continue.
- **Bind the approval** to: tenant, customer, order, amount, arguments, case version and policy version shown to the reviewer.
- **Recheck live eligibility** on resume.
- **Amount or order changed?** → new proposal, fresh approval.
- Measure approval-queue **volume and wait time**. Don't assume it's small.
- **Goes to the manager queue:**
  - Refunds above the threshold
  - VIP escalations
  - Account deletion
  - Legal or compliance requests
  - Payment information changes

### Direct paths, planners and capabilities

- **"Track my order"** → one authorised tool call. **No planner.**
- **"Laptop arrived damaged. Refund, cancel warranty, notify shipping, open a priority ticket."** → one **bounded planner** coordinating several systems.
- A planner must **earn its latency and cost**.
- Every side effect it proposes **still passes the gateway**.

### Capabilities, not a fixed pipeline

- **RAG**, **tool calling** and **memory** sit side by side. The orchestrator uses what it needs.
- "What's your refund policy?" → **RAG** over the knowledge base.
- "Refund my order" → **tool call** to a business system.
- The LLM does neither on its own.

### Three memory layers

| Layer | Holds | Example | Guard against |
|---|---|---|---|
| **Session** (short-term) | Current conversation, references like "it" | "Where's my package?" → "Refund it" = same order | Losing the order or thread |
| **Customer history** (long-term) | Preferences, past interactions | Language, channel, past purchases | Treating stale or private history as current entitlement |
| **Enterprise knowledge** | Approved policies, docs, FAQs (RAG) | Refund policy, troubleshooting | Using an outdated policy version |

> **Why separate them:** a stale preference and an outdated policy fail differently, so each must be fixable on its own.

### Route models by risk

- **Deterministic rules** wherever a rule can do the job.
- **Small model** for classification and routine FAQs.
- **Large reasoning model** only for ambiguous or high-risk work, after retrieval and policy filtering.
- **Don't** downgrade globally (it hurts the cases that matter) or inflate context globally (it wastes budget).
- **Levers:** tiered routing, caching, shorter context, better retrieval.
- **Quality drops?** Inspect failed examples, then fix the route, evidence or model.

---

## 6. Make Uncertain Execution and Handoff Visible

### The handoff

- A thin handoff is **operational leakage**, not a UX issue.
  - The agent repeats questions, and the customer loses trust.
  - A transcript alone hides **which control failed**.
- **The handoff record carries:**
  - Original message
  - Identity status
  - Parsed intent and risk
  - Retrieved evidence
  - Policy checks
  - Tool outputs and error codes
  - Attempted or pending actions
  - The **specific reason** automation stopped
- **Explainability lives at the workflow level**, not the model level.

### Where the human queue sits

- On the boundary between **automation and operations**, not deep in the model path.
- Routine traffic never competes with slow manual work.

### Backpressure in three places

- **Ingress:** shed non-essential enrichment, keep the conversation.
- **Retrieval:** degrade to a narrower safe mode, don't wait forever.
- **Escalation:** prioritise by **risk and customer impact**, not arrival order.

### The six-row decision table

The source says this is the artefact interviewers ask for most.

| Situation | Default | Why |
|---|---|---|
| FAQ, no account access | Degrade or queue | Low risk; protect the experience |
| Order status lookup | Fail closed on bad input; degrade if tool is down | No irreversible action, but must be accurate |
| Refund or address change | Human above threshold | Irreversible or customer-impacting |
| Identity verification fails | **Fail closed** | No account tools without identity |
| Language detection fails | Degrade and escalate | A routing error beats a guessed conversation |
| Timeout after possible side effect | Queue for reconciliation | Avoid duplicate actions |

### Recovery evidence needed

| Failure | Decision | Evidence to keep |
|---|---|---|
| Weak FAQ evidence | Queue, or answer with a clear limitation | Article version, confidence signals |
| Malformed order lookup | Fail closed | Validation error, original request |
| Order tool down | Degrade or hand off; never invent status | Timeout, last snapshot labelled stale |
| Refund over threshold | Human approval first | Gateway rule, approver, action record |
| Identity unavailable | No account tools | Assurance check, outage reason |
| Language uncertain | Language-neutral intake, escalate | Detection scores, chosen fallback |
| Timeout after side effect | Pending reconciliation | Idempotency key, action record, ledger result |

### Replay the billing timeout

1. Customer sends the double-charge message.
2. Gateway checks whether identity is needed. Verification returns an assurance level.
3. Router asks retrieval for policy and account context.
4. **Billing lookup times out.**
5. Generator still drafts, but the **gateway blocks the action** because the facts are incomplete.
6. Case goes to the **human queue** with the failure reason and history.
7. Quality store logs the outage and fallback for learning.

> **What it shows:** who can decide, who can only suggest, which state is authoritative, and which failure needs a human rather than a retry.

### The timed-out refund

- Execution status is **unknown**. Treat it as **possibly successful**.
- **Never retry blind.**
- Query the **ledger or action record**, then return success, keep waiting or escalate.
- **Argument hash** (`ProposedAction.args_hash`) spots duplicates locally, but **can't stop a second payment** if the backend ignores idempotency.
- **Idempotency keys work only if the backend honours them.** Otherwise, reconcile before resubmitting.

### Incident shape: detect → contain → recover → prevent

Example: a wrong policy answer.

- **Detect:** policy-answer check or retrieval mismatch.
- **Contain:** stop automated delivery so it never becomes a promise. Keep the record.
- **Recover:** hand off to a human with the exact output and evidence.
- **Prevent:** grounding, policy versioning, answer validation, a regression test for the same failure.

> **What security wants to hear:** "We will bound it, record it, stop it and learn from it", not "we'll fine-tune it more".

### Dependency outages have fixed behaviours

- **Identity provider down:** account tools fully off. Generic help or escalate.
- **Policy retrieval down or stale:** never present an old rule as current. Withhold the commitment and hand off.
- **Model endpoint flaky:** circuit-break, queue eligible tickets, send risky ones to humans.
- **Language detection fails:** never guess. Language-neutral intake, short multilingual prompt, escalate if unsure.
- **Stale account state:** mark as possibly outdated, ask the customer to refresh, or route to an agent with the snapshot.
  - **Danger case:** the model using old state to make a **new** commitment.

### Timeouts and retries

- Short timeouts.
- Bounded, jittered retries.
- Dead-letter queues keep failed jobs for inspection.
- **A timeout never turns a blocked action into an allowed one.**

---

## 7. Size Calls, Queues and Cost by Workflow

### Practice numbers

- **2M tickets/month** ≈ **67,000/day** on average.
- **100 QPS at peak** → the control plane can't be single-threaded.
- **20 languages** → English-only assumptions are unsafe.
- Size for **the spike that breaks the system** (incident or billing change), not the average.
- Don't mix this with the separate 1M-conversations-a-day case. Keep the units apart.

### Tickets → model calls

| Ticket mix | Tickets | Calls each | Model calls |
|---|---|---|---|
| Routine (70%) | 1.4M | 2 | 2.8M |
| Ambiguous (20%) | 0.4M | 3 | 1.2M |
| Escalated (10%) | 0.2M | 1 | 0.2M |
| **Total** | **2.0M** | | **≈ 4.2M / month** |

- That's **before** retries, moderation and tools.
- **Retrieval calls:** 1.4M + 0.8M + up to 0.2M = **2.2M–2.4M / month**.
- Estimate retrieval **separately**. It drives freshness, caching and failure isolation.
- These are **interview assumptions**, not measured demand.

### Staffing angle

- Fully manual: **well over 1,000 agents** (at ~1,500 tickets per agent per month).
- Deflecting **30–50%** (conservative) means delayed hiring, less overtime and agents moved to complex work.
- It does **not** mean cutting half the team.

### Pressure → design response

| Pressure | Response |
|---|---|
| **Peak QPS / burst** | Stateless gateway and router, ordered queues per customer or case, rate limits per user, tenant and tool, circuit breakers, shed enrichment |
| **Latency** | Budget by risk tier, direct lookups, bounded context, selective reasoning, streaming, background actions |
| **Freshness** | Cache policy by version and safe FAQs by tenant, permission and version. Fetch identity, money, account status and authorisation live. |
| **Cost** | Trace spend by intent. Rules or a small model for routine work, a strong model for hard cases, a planner only for multi-system work. |
| **Growth to 10M/day** | Partition retrieval by product, region, language and business unit. Isolate escalation and offline work. Regionalise for residency. |

### At 10× growth

- Rethink **partitioning**, not server count.
- Split **online answering** from **offline summarisation**.
- Isolate **escalation** from **routine classification**.
- Move long enrichment **off the critical path**.
- **Peak concurrency and escalation rate** shape the architecture more than monthly totals.

### The NetValue equation (most reusable move)

`NetValue = value of time saved − model cost − wrong-resolution cost − recontact cost`

- Include **retrieval and operating cost** too.
- A confidently wrong resolution usually costs **more than the model bill**.
- Saving 10 seconds per ticket while raising recontact is **not a win**.
- Measure **cost per resolved case** by intent, language and customer group.

---

## 8. Earn Each Expansion with Evidence

### Deflection is not resolution

- **Deflection** = work moved somewhere else.
- **Safe automation rate** = automated cases resolved **without correction, complaint or harmful escalation** ÷ all automated cases.
  - Fix the follow-up window. Count unique cases consistently.
- **Also report automation coverage** (automated ÷ all eligible). A high safe rate on a tiny easy subset is misleading.
- Read it **alongside** incorrect resolutions, repeat contact and first-contact resolution.

### Outcome metrics

| Metric | How it's calculated | Owner | Alert when |
|---|---|---|---|
| **Safe automation rate** | Clean automated resolutions ÷ automated cases | Support ops + engineering | Drops for an intent or segment → roll back that intent |
| **Incorrect-resolution rate** | Cases marked wrong, reopened or corrected ÷ cohort with full window | Support QA | Above the intent's baseline |
| **First-contact resolution** | Resolved without a repeat contact | Support ops | Weakens after an expansion |
| **Average handling time** | Agent or assisted time per case | Operations | Improves only because work moved to follow-ups |
| **Repeat-contact rate** | Cases with another contact on the same issue | Support analytics | Rises after an automation change |
| **CSAT** | Post-contact survey | Product / support leadership | Throughput up, sentiment down |
| **Cost per resolved case** | Operational cost ÷ resolved cases | Finance-ops | Savings eaten by rework or escalation |

### Four monitoring layers

| Layer | Question | Signals |
|---|---|---|
| **Technical health** | Is it alive and safe? | p95 by tier and stage, tool errors, queue depth, breaker trips, fallback rate, error budget |
| **Model & decision quality** | Does the AI decide well? | Answer accuracy, retrieval precision, unsupported answers, correct escalation, missed escalations |
| **Adoption** | Do people use it? | Agent-assist usage, accepted drafts, overrides, workflow share |
| **Business outcome** | Did the customer get value? | Safe automation, incorrect resolutions, FCR, repeat contact, CSAT, handling time, cost per case |

- Segment every view by **intent, language and customer group**.

### Read across the layers

- Cost per case **↓** + repeat contact **↑** → work shifted to a second contact.
- Safe automation **↑** + CSAT **↓** → the wrong intents were automated.
- Handling time **↓** + FCR flat → typing time saved, not better resolution.
- Handle time **↓** + repeat contact **↑** → rework, not improvement.
- Rising incorrect resolutions, rising recontact or falling CSAT can **veto** a better deflection number.

### The go/no-go gate

It's a checklist, not "the demo looked good".

- [ ] Retrieval accuracy on target intents is stable
- [ ] Human reviewers approve a representative sample
- [ ] Fallback behaviour is correct
- [ ] Logging is complete
- [ ] The rollback path has been exercised

> **Any missing item delays launch**, however fluent the model sounds.

### Ownership

- **Product:** the gate and the scorecard.
- **Support ops lead:** adoption and escalation policy.
- **Engineering:** reliability and guardrails.
- **Security and legal:** data access and tool permissions.
- **Frontline manager:** training and daily quality review.

### Staged rollout (by intent and tool class)

| Week | Gate |
|---|---|
| **0–1** | Fix the scope fence (no negotiation, no autonomous legal, no unsupervised refunds or cancellations) |
| **1–2** | **Agent-assist only:** model drafts and suggests, a human sends every reply |
| **2–3** | Prove retrieval, escalation and handoff quality on real and historical tickets |
| **3–4** | Automate low-risk, reversible intents: order status, subscription FAQ, password-reset guidance, shipping ETA |
| **5** | Enable tools **one class at a time**: tagging → order lookup → refund initiation → address change |
| **6–8** | Human review samples automated cases. Kill switch per intent and per tool. |
| **After** | Expand only where the safe automation rate holds. Roll back **one drifting intent**, not the whole system. |

- Each tool **expands the blast radius**, so each gets its own gate.
- Example: warranty eligibility gets overconfident → roll back **that intent** or drop it to agent-assist. FAQs keep running.
- Canaries are **tiny, visible and reversible**, because one bad answer repeats across every similar ticket.

### Risk register

| Risk | Owner | Mitigation | Trigger |
|---|---|---|---|
| Hallucinated policy answer | Support QA | Grounding, mandatory escalation on low-confidence policy intents | Spike in incorrect resolutions |
| Stale account lookup | Engineering | Freshness checks, timeout handling | Tool output vs CRM mismatches |
| Segment with unusual wording | Operations | Intent-specific tuning, agent-assist fallback | Rising override rates |

### Deliver something the team can operate

- Training for agents.
- A triage playbook for support managers.
- Documentation of the intent catalogue, escalation triggers, approved tool actions and review process.
- **If it needs a developer in the room to run, it isn't delivered.**

### Product vs customer wiring

- Rewriting approval logic per customer = **a consulting script, not a product**.
- **Configuration:** intent thresholds, escalation rules, routing weights, languages, retention windows, low-risk intent list.
- **Adapters:** CRM, ticketing, identity provider, knowledge base, survey platform, channels.
- **Shared services:** retrieval, policy evaluation, audit logging, prompt assembly, response classification, observability.
- **Core product:** trust boundary, escalation framework, safe tool execution, metrics pipeline.

### MVP vs later

- **MVP:** gateway, identity, routing, retrieval, generation, deterministic gating, human escalation, outcome logging.
- **Later:** calibration models, smarter prioritisation, replay pipelines, proactive deflection, multilingual optimisation, automated policy regression tests.
- **None of the later items replaces the control structure.**

---

## Quick Recall: Lines to Say in the Interview

- "The model suggests. The gateway decides."
- "Identity comes before any account tool, and it fails closed."
- "Billing is never cached. Policy is cached by version."
- "A timeout after a possible side effect means reconcile, never retry blind."
- "A thin handoff is operational leakage."
- "Latency is budgeted by risk tier: 3, 8 and 15 seconds."
- "I measure net value and safe automation rate, not deflection."
- "Roll out by intent and by tool class, with a kill switch for each."
