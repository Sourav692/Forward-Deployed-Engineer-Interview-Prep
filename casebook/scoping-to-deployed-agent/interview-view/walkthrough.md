# Scoping Doc to Deployed Agent in Two Weeks — Design Walkthrough (Interview Format)

> **The goal:** show a repeatable two-week delivery where speed comes from a reuse library and safety comes from hard, role-gated checkpoints, then show the small agent it ships.

## 30-Second Cheat Sheet

- **Frame it as an operating-model question**, not software architecture: are the seven boxes **enforced gates** or honest statuses?
- **Speed is a side effect of reuse and hard gates**, never a target chased by cutting corners.
- **Intake refuses** (`ScopingRefused`) without a measurable metric, a named SME and named sources. **No engagement, no clock.**
- **Two Northwind metrics:** first response **under 5 minutes** on the top 3 categories; **≥ 60%** zero-edit sends by **week 4**.
- **Fourteen days, seven stages, six gates**, each signed by an allowed role with evidence, in order. **Deny overrides.**
- **Deny rules:** `wrong_role`, `no_evidence`, `prior_gate_incomplete`. Seniority is not an override.
- **Shadow → limited production** is a trust ladder. Rollback is **tested**, not documented.
- **Reuse 5 of 6 (about 83%)**. Every demo number is **scripted**, and week-4 retention is `None`.

> **Opening line (source's spoken framing):** "This isn't really a software architecture question. It's an operating-model question. Anyone can draw a pipeline with seven boxes. The signal is whether each box is a real, enforced gate or just a status someone reports honestly. I designed it so the gates are code, not trust."

---

## 1. Frame the Round as an Operating-Model Question

- The prompt arrives in a **system design round**, but it asks: how should an organisation run deliveries so they are **repeatable and safe**?
- **Anyone can draw seven boxes.** The signal is whether each box is a **real, enforced gate** or only a status someone reports honestly.
- **Say the framing in the first two minutes**, before drawing anything.

### The trap

- **Naive answer:** "work faster" or "hire more people".
- Two weeks is only possible if **most of the work existed before the customer showed up**.
- Starting every engagement from a blank page makes two weeks **a wish, not a schedule**.
- So speed must be a **side effect of reuse and hard gates**, never a target chased by cutting corners.
- **Two weeks is fast enough** to lose the customer's trust by cutting a corner, and **slow enough** to prove the process never needed one.

### The two questions the round is really asking

| Question the round is really asking | What answers it |
|---|---|
| How do we know each stage is **safe to leave**, beyond the fact that time passed? | **Gates:** a named, checkable condition, signed by the right role, **never by the person closest to the work** |
| How do we make two weeks achievable for **a different customer every time**? | **A library of reusable assets** that most of each stage is assembled from, not written |

### Gate vs checklist

- **Weak answer:** seven boxes labelled scoping, data, build, test and launch, then stop. That's a **checklist**, and checklists get skipped under deadline pressure.
- **A gate is enforced by code and names who may pass it.**

> **One-breath restatement:** "We're designing a repeatable delivery pipeline, not a one-off project plan. Speed comes from a reusable accelerator library; safety comes from hard, role-gated checkpoints between stages. Two weeks is then an achievable outcome of the process, not a deadline we hope to hit by cutting corners."

- **The whole case in one sentence:** turn a customer request into a governed, two-week agent deployment with **measurable value, named approvers, evidence-backed gates, a working rollback and a clear owner**.

---

## 2. Ask the Questions That Change the Design

- A clarifying question earns its minute **only if a different answer changes a box** on the board.
- Make it specific with Northwind: are we cutting first response **from 40 minutes to 5**, or just "launching an agent"?

### Customer-facing questions

| Question to ask | What it's really asking | What you then decide |
|---|---|---|
| What customer outcome and baseline define success **by week four**? | Cutting first response **from 40 minutes to 5**, or just "launch an agent"? | Whether the build has a **measurable goal** |
| Who is the sponsor, SME and go/no-go owner? | If the Confluence owner is on vacation, who can still say ship or stop? | **Approvals and escalation** |
| Which data sources, credentials and policies are available now? | Do we already have Zendesk + Salesforce read access, or is that a **six-week ticket**? | Whether **two weeks is even possible** |
| Which accelerator parts can be reused, and what is bespoke? | Reuse the support template, or write a custom planner? | **Delivery time** and later maintenance |
| What happens when a gate fails or an SME misses a deadline? | If golden-set review slips **two days**, do we ship anyway? | **No-go, escalation** and schedule impact |
| Which agent actions need human review, and how is rollback tested? | If drafts go weird, can we **kill send in two minutes**? | **Production autonomy** and containment |

### Framework questions

| Question | What changes with the answer |
|---|---|
| Is "2 weeks" a **hard SLA or a target**? | Whether a gate failure means "slip the date" or "abort and re-scope" |
| Who owns go/no-go: the FDA, the account team or the customer? | Who the `success_metrics_met` gate's **allowed role** is |
| What is genuinely reusable versus inherently one-off? | Whether the library covers **day 1 of a new engagement type**, or only the **50th customer** of a proven one |
| What happens if a hard gate **fails outright**, not late but genuinely? | Whether the engagement **pauses or terminates** when a security review finds a real blocker |
| Is this for **one team or an org-wide standard**? | Whether the library is a **shared asset with ownership and versioning**, or tribal knowledge |

> **SLA** = service level agreement: a contractual promise with penalties.

### Worked through: the SLA question

- **Hard SLA:** a failed gate means **abort and re-scope**.
- **Target:** a failed gate means **the date slips while the gate holds**.
- **Either way the gate doesn't move.** Only the calendar consequence changes.

### Then scope out loud

- Design the pipeline as a **state machine** with named, role-gated checkpoints and a **reusable asset library** behind each stage.
- **Name the infrastructure-provisioning layer** under "configure, do not code" as a real system, say what it must do, and move on. It's out of scope, but pretending it doesn't exist would be a gap.
- **Don't start the clock** without measurable success metrics, a named SME and named sources. Step 4 turns these three into a **hard refusal**.

---

## 3. Write the Success Metrics and Requirements Before Day 1

- A two-week clock against something **nobody can measure is worse than no clock**: its "done" means only that time passed.
- So **the requirements are the contents of the scoping document**, and intake refuses the engagement if they're missing.

### Northwind's two success metrics (verbatim from the intake record)

| Metric | How it is measured |
|---|---|
| Tier-1 ticket first-response time drops **below 5 minutes for the top 3 ticket categories** | Ticket timestamps |
| Agent-drafted replies are sent with **no human edit on at least 60%** of eligible tickets **by week 4** | Edit history |

- Both are measurable from **data the customer already has**.
- Compare "the agent should be helpful", which **no system can measure**.
- **Say aloud:** if a metric can't be measured this cleanly, intake refuses rather than starting a clock.

### The timing problem

- The **week-4 zero-edit target can't be proved on day 14**.
- So intake also agrees a **limited-release acceptance rule** that the day-14 gate checks, and **names the owner** who measures the week-4 target later.
- **Keep them separate:** the sponsor decides on day 14 against the acceptance rule; a named owner reports the week-4 number afterwards.

> **Functional** requirements = what the system does. **Non-functional** = how well, and under what constraints. Here there are functional requirements for **two systems**.

### Functional requirements: the delivery framework

| Priority | Requirement |
|---|---|
| **Must** | Intake refuses a request with no measurable success metric, no named customer SME or no named data sources; **no engagement object is created** |
| **Must** | **Seven stages in fixed order**, each blocked by a gate; **no code path skips a stage** |
| **Must** | Every gate signed by an **allowed role, with evidence, in order**; deny overrides |
| **Must** | Every stage **pulls from the accelerator library before building custom**; every custom build is logged |
| **Must** | Data access still pending **on day 3** raises an escalation automatically |
| **Must** | Every sign-off attempt, stage move, escalation and pull goes to a **replayable event log**, allowed or denied |
| **Must** | **Day 14** hands over a runbook, dashboards and a named owner |
| **Should** | Scope changes after intake go through the **sponsor's authority** (named, not yet built) |
| **Should** | Gate evidence has a **required shape**, a checklist rather than a sentence (section 10 of the source; see the evidence-bar deep dive) |
| **Could** | A **portfolio view** across engagements per FDA |

### Functional requirements: the delivered agent

- **Classify** incoming tier-1 tickets and handle the **top three categories**.
- **Draft a grounded reply** from the Confluence knowledge base and the customer's Salesforce record.
- **Redact PII.**
- **Escalate** anything outside policy to a human.
- **Shadow mode:** drafts without sending. **Limited production:** sends **only after human approval**.
- People stay in control of sending **while autonomy is earned**.

### Non-functional requirements

| Attribute | Target | Why it is the bar |
|---|---|---|
| **Time to deploy** | Day 14, or a named gate explains why not | The promise is the **process, not the date** |
| **Agent latency** | First response **under 5 minutes** on the top 3 categories | The customer's own success metric |
| **Quality at handover** | Eval score clears the agreed baseline (the demo **scripts 0.83 against 0.75**; no real eval harness runs) | The number true when **responsibility transfers** |
| **Safety of rollout** | Rollback **tested, not documented** (the demo's sign-off text says **under 2 min**; scripted, not timed) | The first real action must not be the first unwatched one |
| **Auditability** | Every gate decision **replayable** with signer, role, evidence and reason | "Why did it stall at day 3?" has **one answer** |
| **Data access** | **Read-only** (Zendesk: OAuth with the `read` scope; its API tokens are all-or-nothing and being retired), scoped to the engagement, **revoked at handover** | The delivery process **holds live customer credentials** |
| **Repeatability** | Accelerator reuse rate tracked per engagement (**83%** on Northwind) | The measure of productised versus bespoke |

### The shorter requirement summary (interview guide)

| Requirement | Example target / constraint |
|---|---|
| **Schedule** | Two-week delivery target |
| **Governance** | Auditability, separation of duties; a failed gate stops advancement |
| **Reuse** | Accelerators over bespoke planners |
| **Security** | Tenant isolation, secure credentials |
| **Reliability** | Reliable escalations; demo rollback under two minutes |
| **Value** | Measurable first value. Northwind demo: first response **&lt;5 min**; **≥60%** zero-edit sends by week four |

### Why the data-access row matters more than it looks

- **Zendesk API tokens are all-or-nothing and being retired**, so read-only needs **OAuth with the read scope**.
- **Confluence supports scoped tokens.**
- Every **delivery-team** credential is scoped to the engagement and **revoked at handover**.
- The **running agent** still needs access after day 14, so its credentials **move to a customer-owned service identity** at handover rather than being revoked.

### Constraints

- **Two calendar weeks.**
- A customer **SME who has other work**.
- A **security review before any connection** is made.
- **Three of the six gates need a customer signature** (two from the SME, one from the sponsor), so **customer-side delay is the default risk**.

### Non-goals, said out loud

- Real **infrastructure provisioning** under "configure, do not code".
- A **running evaluation harness**, even though the Evaluate stage references one.
- **More than one engagement** at a time.
- A **versioned rollback mechanism**: the gate only attests that rollback was tested elsewhere.
- **Above all four:** some engagements **should not be two weeks**, and knowing which to reject is part of the framework.

> **Spoken answer ("What are the requirements?"):** "Functionally, gated two-week delivery plus a small triage agent that drafts rather than sends. Non-functionally, two weeks, tested rollback, and a number for first-response time rather than 'launch an agent'."

---

## 4. Refuse at Intake Rather Than Start a Clock

- Refusing an immeasurable metric is the **cheapest, highest-signal move**. Say it **before you draw a single box**.
- Missing metric, SME or sources → intake raises **`ScopingRefused`** and creates **no engagement object at all**.
- **No clock starts, so nothing can later be reported as late.**

### The RAG parallel

- **RAG** = retrieval-augmented generation. **ACL** = access control list.
- In the same course's RAG work, the **indexer refuses a document with no usable ACL**.
- **Both places refuse an input they can't govern** instead of accepting it and hoping.

### Why the SME is refused at intake

- **Two of the six gates need an SME signature:** `data_access_granted` and `golden_set_signed_off`. Every later gate waits on them.
- An engagement with no SME **can't finish**. Better to learn it on **day 0 than day 8**.

### The revisit condition

- A **strategic customer** may be accepted despite the risk.
- Then intake needs an **explicit override path with its own sign-off**, never a silent bypass.
- The override becomes a **recorded decision with a named authority**, just like a gate.

---

## 5. Draw Both Systems End to End

- **Two systems on the board; naming both is the move.**
  - The **delivery pipeline is the answer**.
  - The **triage agent is what it produces**: one diagram of it shows the gates protect something real.
- The delivery state machine is **deterministic: an LLM does not approve its own release**.
- Inside the agent, model calls may **classify tickets and draft replies, and nothing more**.
- The runtime half is a **design sketch** grounded in the source; the demo didn't implement every runtime component.

### The control plane, read top to bottom as one engagement

1. **Intake** records target outcome, baseline, sponsor, SME and data sources. Incomplete intake doesn't start the clock.
2. **Security and data-access reviewers** sign their own gates with evidence **before the agent touches customer data**.
3. The team **pulls** reusable connectors, prompts, evaluations and dashboards, then **builds only the customer-specific escalation policy**. The **SME signs the golden set**.
4. A **baseline evaluation** tests quality and safety.
5. **Shadow mode** compares agent behaviour with human behaviour without unrestricted sending, and the team **proves rollback**.
6. **Limited production** checks the agreed limited-release acceptance rule.
7. The **sponsor** makes the **day-14 go/no-go** on that rule. A named owner measures the week-4 target later. Handover: **runbook, dashboard, owner and credentials plan**.

### The agent runtime beside it

**Zendesk ticket → PII redaction → LLM classification (top 3 routes) → Confluence KB + Salesforce read-only retrieval → LLM grounded reply draft**

### Write the nouns first (they become the data model)

```text
Engagement · Stage · Gate · Principal (role) · Artifact · AcceleratorAsset · Escalation · Metric
```

### Narrate one engagement

1. A scoping request comes in.
2. Intake checks it's **measurable, has an SME and names its sources**, or refuses it outright.
3. Accepted → enters **day 1 at the Scoping stage**.
4. Each of the next **six stages** is blocked behind a named gate, signed only by the authorised role. **The FDA can't sign the security gate, however senior.**
5. Every stage **pulls from the library before building custom**.
6. **Day 14:** if the acceptance rule was met, the sponsor signs go/no-go, the engagement deploys, runbook and dashboards are handed over, and a named owner measures week 4 later.

### Label every gate with its signer

- The source draws the pipeline **vertically** with **who signs** on every gate. Keep that on the whiteboard: an unlabelled gate invites "who decides?".

**Scoping (days 1–2) → security reviewer passes `security_review_passed` → Data ready (days 3–4) → customer SME grants `data_access_granted` → Configure (days 5–7) → customer SME signs `golden_set_signed_off` → Evaluate (days 8–9) → FDA confirms `eval_baseline_met` → Shadow (days 10–11) → FDA confirms `rollback_tested` → Limited production (days 12–13) → sponsor confirms `success_metrics_met` → Go or no-go (day 14) → Deployed**

- **Signer order:** security reviewer, customer SME twice, FDA twice, then the sponsor.
- **Side branch from data readiness:** day 3 with access still pending → **auto-escalate**.

### The supporting pieces around the state machine

**Scoping request → intake check**
- **Fail** → refused, **no engagement and no clock**.
- **Pass** → **engagement state**, shared by:
  - The **7-stage machine and 6 role-gated sign-offs** → Deployed
  - The **accelerator library** (connectors, prompts, evaluation, policies, dashboards)
  - The **day-3 data-access check** (escalate **once** if pending)
  - A **replayable event log** of allowed and denied attempts
  - **Metrics:** time-to-value, eval, override, week-4 retention, reuse
- The framework **configures and gates** the agent. Each stage pulls a library asset when one exists; otherwise builds it and **logs the custom build**. Rollback is tested **before limited production**.
- **Seven stages vs six gates:** the seven stages run from Scoping to Go/no-go; the six gates sit between them.
- The source also compresses it into **one horizontal strip**, quicker to sketch: intake's three questions (measurable metric? SME? sources named?), the refusal branch, then each numbered stage (**1** Scoping through **6** Limited prod) with its gate and signer.

### Components, in dependency order

- The third column is the interview-useful one: **the failure each component exists to prevent**.

| Component | Job | What goes wrong without it |
|---|---|---|
| **Intake validation** | Refuses unmeasurable, SME-less or source-less requests | A clock starts against a goal nobody can prove |
| **Engagement state** | The one piece of mutable state, threaded through every stage | Status lives in five trackers and disagrees |
| **Stage state machine** (`advance_stage`) | Moves only to the immediate next stage | A stage is skipped under deadline pressure |
| **Gate engine** (`sign_off`) | Role, evidence and order checks, deny overrides | The FDA certifies their own security review |
| **Escalation check** | Raises data-access delay on day 3, once, logged | The delay is noticed on day 6 |
| **Accelerator library** (`pull_or_build`) | Pulls a named asset or logs a custom build | Week two turns into bespoke code |
| **Event log** | Every attempt, allowed or denied | "It's taking longer than expected" |
| **Metrics** | Computed on demand from the engagement's history | Success is argued, not read |
| **Connectors** (Zendesk, Confluence, Salesforce) | Read-only ingestion from the customer's systems | Data readiness slips; credentials sprawl |
| **PII redaction policy** | Strips personal data before the model sees it | Customer data leaks into prompts and logs |
| **Triage classifier** | Keeps the agent to the top 3 categories | The agent answers what it was never evaluated on |
| **Draft plus groundedness check** | Reply built from retrieved evidence, judged before a human sees it | A fluent, wrong reply reaches a customer |
| **Custom escalation policy** | Northwind's own rules for what goes to a human | The one custom asset is skipped because it's custom |
| **Human approval step** | The override signal in shadow and limited production | Trust is assumed rather than earned |
| **Handover bundle** | Runbook, dashboards, named owner | Day 15 has nobody to call |

- **First nine rows = delivery framework; the rest = the agent** (traced in the agent runtime deep dive).

### Two parallels with the RAG project

> **ABAC** = attribute-based access control: permission decided by rules over attributes of the user, resource and action.

- The **gate engine has the same decision shape** as that project's ABAC engine: a named rule, a role check, deny overrides, an explicit reason.
- **No code path jumps a stage**, just as the RAG project has no code path that queries the vector store **without the ACL filter**.

---

## 6. Walk the Fourteen Days in Order

- **The order isn't optional:**
  - Configuring against **unconnected data** fails.
  - Evaluating against an **unsigned golden set** proves nothing.
  - Limited production **without a tested undo** is a gamble.
- So transitions form a **state machine with hard gates**, not a checklist someone can reorder.

<!-- DIAGRAM:walkthrough START -->
```mermaid
flowchart LR
  I{Intake: metric, SME, sources?} -- no --> R[ScopingRefused, no clock]
  I -- yes --> S1[Scoping d1-2] --> G1{security_review_passed}
  G1 --> S2[Data readiness d3-4] --> G2{data_access_granted}
  S2 -. day 3 pending .-> E[Auto-escalate]
  G2 --> S3[Configure d5-7] --> G3{golden_set_signed_off}
  G3 --> S4[Evaluate d8-9] --> G4{eval_baseline_met}
  G4 --> S5[Shadow d10-11] --> G5{rollback_tested}
  G5 --> S6[Limited prod d12-13] --> G6{success_metrics_met}
  G6 -- go --> D[Deployed day 14]
  G6 -- no --> N[No-go, week-4 pending]
```
<!-- DIAGRAM:walkthrough END -->

### The fourteen days

*Evidence comes from the demo; notes mark which values were scripted.*

| Days | Stage | What has to be true to leave it | Northwind evidence in the demo | Signed by |
|---|---|---|---|---|
| **0** | Intake | Measurable metrics, a named SME, named sources; otherwise refused | Intake record accepted | (none) |
| **1–2** | Scoping and qualification | Metrics written and measurable; SME assigned; security review started | `scoping_questionnaire.pdf`, `success_metrics_signoff.pdf`; Zendesk and Confluence connectors pulled; "SEC-2026-0142 review report, no blocking findings" | Security reviewer |
| **3–4** | Data readiness | Sources connected; access **live and verified, not "requested"** | "Read-only Zendesk (OAuth read scope), Confluence (scoped token) and Salesforce (read-only integration user) access verified live"; escalation check runs on day 3 | Customer SME |
| **5–7** | Configure, do not code | Assembled from the library and configured for this customer | Triage prompt, golden-set harness, PII policy pulled; Northwind escalation policy **built custom**; `golden_set_v1.json` | Customer SME ("golden_set_v1.json reviewed, **40 cases** approved") |
| **8–9** | Evaluate and iterate | Golden set signed off as representative; baseline clears the bar | "eval_baseline_report.pdf - **0.83 vs 0.75** agreed baseline" (**scripted**, no eval harness run) | FDA |
| **10–11** | Shadow mode | Agent sees real traffic, decides, **takes no action**; humans compare | **5** shadow approvals, **2** overridden; "rollback_runbook.md - tested in staging, verified **&lt;2min**" (**scripted text, not timed**) | FDA |
| **12–13** | Limited production | Agent acts for real **with a human approving**, and a tested rollback | **6** approvals, **1** overridden; cumulative override rate **0.27** | (none) |
| **14** | Go/no-go and handover | Acceptance rule met; runbook, dashboards, owner handed over; week-4 target measured later by a named owner | "Week-2 metrics: first-response **4m12s**, **63%** zero-edit sends" (**scripted**, not measured, and an **interim reading**, not evidence for week 4); `handover_runbook.md`, `dashboards_live.url` | Sponsor |

- Evidence and figures come from the reference implementation's **`scripts/run_engagement_demo.py`**.

### Rows worth reading closely

- **Days 3–4:** the exit is access "live and verified, not requested". **An open access ticket doesn't pass.**
- **Days 5–7:** **three assets pulled**, **one built custom** (the escalation policy). The SME's evidence names the artefact and its size ("40 cases approved").
- **Days 10–11:** shadow records **5 approvals, 2 overridden**.
- **Days 12–13:** adds **6 approvals, 1 overridden** → cumulative override rate **0.27 (3 overrides in 11 approvals)**.

### The two-step trust ladder

- Same idea as the **SHADOW and LIVE stages in the course's Module 05**.
- **Shadow:** the agent decides but **takes no action**.
- **Limited production:** it acts for real, **a human approves each send**, and a **tested rollback** is ready.

> **Soundbite:** "Never let a system's first real action also be the first time nobody is watching."

---

## 7. Make Every Gate a Decision with a Named Authority

- **A checkbox is a status. A gate is a decision with a named authority behind it.**

```text
  Naive version:  "security review complete: [x]"     <- a checkbox anyone can tick
  This version:   sign_off(gate, signer, evidence)
                    signer.role must be in gate.allowed_roles   <- deny overrides
                    evidence must be non-empty                  <- "approved" is not evidence
                    every earlier gate must already be PASSED   <- no signing out of order
```

### The six gates

| Gate | Blocks entry to | Signed by |
|---|---|---|
| `security_review_passed` | Data readiness | **Security reviewer** |
| `data_access_granted` | Configure | **Customer SME** |
| `golden_set_signed_off` | Evaluate | **Customer SME** |
| `eval_baseline_met` | Shadow mode | **Forward Deployed Architect** |
| `rollback_tested` | Limited production | **Forward Deployed Architect** |
| `success_metrics_met` | Go/no-go, deploy | **Executive sponsor** |

### The same mapping by stage and day (interview guide)

| Stage | Source gate | Signer |
|---|---|---|
| Scoping, days **1–2** | `security_review_passed` | Security reviewer |
| Data readiness, days **3–4** | `data_access_granted` | Customer SME; **pending access escalates on day 3** |
| Configure, days **5–7** | `golden_set_signed_off` | Customer SME |
| Evaluate, days **8–9** | `eval_baseline_met` | FDA |
| Shadow, days **10–11** | `rollback_tested` | FDA |
| Limited production, days **12–13** | `success_metrics_met` | Sponsor |
| Day **14** | Go/no-go and handover | Named decision owner |

### The three deny rules (in order; every attempt logged)

| # | Rule | Denies when |
|---|---|---|
| 1 | `wrong_role` | The signer's role isn't in the gate's `allowed_roles`, **no exception for seniority** |
| 2 | `no_evidence` | An approval has **no artefact** behind it |
| 3 | `prior_gate_incomplete` | An **earlier-stage gate hasn't passed** |

> **Deny overrides** = a policy-combining rule: the checks are evaluated together, and **if any one denies, the attempt is denied** even when the others would permit it.

- A denied attempt **changes nothing**: it neither passes the gate nor revokes one that already passed. Reopening a passed gate needs **its own recorded event**.
- **Seniority isn't an override.** Same reason an LLM can't enforce its own access control: **the person closest to the work isn't automatically authorised to certify it's safe**.

### Two gate pairs interviewers like to probe

- **`security_review_passed` vs `data_access_granted`:**
  - The first asks whether it's **safe to touch this customer's systems at all**: a go-ahead.
  - The second asks whether the agreed sources **actually connected**: confirmation that the later work succeeded.
- **`golden_set_signed_off` vs `eval_baseline_met`:**
  - The first certifies **the exam is fair**, judged by the **SME** who knows the business.
  - The second certifies **the agent passed it**, judged by the **FDA**.
  - **A representative set with a failing score fails, and so does a rigorous score against a bad set.**

### The Northwind stall: gates enforcing themselves

| Who is asking | What actually happened |
|---|---|
| **The FDA**, wanting to sign the security gate themselves | **Denied, `wrong_role`.** Only a security reviewer can sign it, however senior the FDA is. |
| **The customer SME**, signing data access with "looks good" as evidence | **Denied, `no_evidence`.** An approval with no artefact isn't a sign-off. |
| **Anyone, on day 3**, with data access still not granted | **The system escalated automatically**; nobody had to notice and raise it |

### What the production gate API needs

- [ ] Rejects **wrong roles**, **missing evidence** and **skipped prior stages**
- [ ] **Logs every attempt**
- [ ] Requires **structured checklist items** and **links** to the evaluation or rollback proof (free text is weak; see the evidence-bar deep dive)
- [ ] Treats **no-go as a valid outcome**

---

## 8. Evaluate, Shadow, Roll Back and Hand Over

### The golden set

- Must cover:
  - The **top categories**
  - **Retrieval misses**
  - **PII**
  - **Policy escalations**
  - Cases where a draft **should not be sent at all**
- **Why:** a set of only easy, answerable tickets would pass an agent that **drafts confidently when it should escalate**.

### What to measure, and what each answers

| Measure | The question it answers |
|---|---|
| **Response time** | The customer's metric |
| **Zero-edit sends** and **human overrides** | Trust |
| **Groundedness** and **escalation correctness** | Safety |
| **Rollback time** | Containment |
| **Cost per resolved ticket** | Cost, agreed at intake (step 9) |
| **Week-four retention** | Whether it's still used (measured **once it exists**) |

### Shadow, then limited production

- **Shadow mode** collects evidence **without broad sending**.
- **Limited production** runs under a defined **approval policy** and a **rollback trigger**.
- **Rollback is proved before** limited production begins. Northwind demo's target: **kill sending within two minutes**.

### The send path is a write

- A **read-scoped Zendesk token can't post a reply.** Two options:
  1. The **approving human posts** the draft from their own Zendesk session.
  2. The rollback gate approves a **separate, narrowly scoped write grant** for the send path.
- **That write grant is what the kill switch disables.**
- **Refuse broad rollout** until sponsor-approved metrics and rollback evidence hold.

### The day-14 decision and handover

- The sponsor's go/no-go cites **measured metrics against the acceptance rule**, not only a checkbox.
- **Handover bundle:** runbook, dashboards, named owner, **credentials plan**.
- **The runbook names:**
  - The **ongoing owner**
  - How to **inspect the dashboards**
  - How to **stop sends**
  - **Which version to roll back to**
- Engagement-scoped credentials are **transferred or revoked** at handover.
- **Without the bundle, day 15 has nobody to call.**

---

## 9. State the Trade-Offs, Cost and Honest Limits

### Reuse as the proof of the schedule

- Northwind reuses **five of six** accelerator components, **about 83%**.
- The bespoke part is the **custom escalation (guardrail) policy**.
- **That ratio is the evidence** the two-week schedule comes from reuse, not heroics.

### What the demo does and doesn't prove

| Demo value | Status |
|---|---|
| **4m12s** first response | Hard-coded, not measured |
| **63%** zero-edit sends | Hard-coded, not measured |
| **0.83** eval score vs **0.75** baseline | Hard-coded, not measured |
| Rollback "**under two minutes**" | A note, **never timed** |
| Week-four retention | **Not observed; value `None`.** `None` does not mean zero. |

- The deterministic gate demo has **17 tests**.
- **Not implemented:** full agent provisioning, evaluation-harness wiring, scope-change approval, versioned rollback, multi-engagement operations.
- **State those gaps plainly** in the interview.

### Cost

- **Agree cost per resolved ticket at intake.**
- **Bound** model steps and tokens.
- **Reuse** common connectors.
- **Sample evaluation in proportion to risk.**
- Keep customer credentials in a **vault with scoped access**; revoke or transfer at handover.
- **Record** tenant boundaries and the override rate.
- **A low-cost pilot that fails its outcome metric is not a success.**

> **Spoken answer (two-minute version, source's example):** "I start with a measurable business result, a named SME and real data sources; without those, the two-week clock is fiction. I run seven gated stages from scoping and security through data access, configuration, evaluation, shadow, limited production and sponsor go/no-go. Each gate needs evidence from the right owner and cannot be skipped. For the support-triage agent, a ticket is redacted, classified, enriched from read-only knowledge and CRM, drafted by an LLM, checked for grounding and escalation, then human-approved as needed. I reuse standard components, measure first response and zero-edit sends, prove rollback, and hand over ownership. If a gate fails, I stop or escalate rather than calling an unverified demo deployed."

> **CRM** = customer relationship management (here, Salesforce).

---

## Quick Recall: Lines to Say in the Interview

- "This is an operating-model question. The signal is whether each box is an enforced gate."
- "Speed is a side effect of reuse and hard gates, never a target."
- "No measurable metric, no SME, no sources: intake raises ScopingRefused and no clock starts."
- "First response from 40 minutes to under 5 on the top 3 categories, and 60% zero-edit sends by week 4."
- "The sponsor decides on day 14 against the acceptance rule; a named owner reports week 4 later."
- "Wrong role, no evidence, prior gate incomplete: any one denies, and seniority is not an override."
- "Never let the first real action be the first time nobody is watching."
- "Five of six components reused, about 83%: that's where two weeks comes from."
- "Every demo number is scripted, and week-four retention is None, not zero."
