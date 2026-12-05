# Scoping Doc to Deployed Agent in Two Weeks — Technical Deep Dives (Interview Format)

> **The goal:** defend each mechanism under follow-up: where the model acts, how gates deny, how reuse becomes a number, and what the Northwind numbers can and can't prove.

## 30-Second Cheat Sheet

- **Two systems:** a deterministic state machine decides on **recorded facts**; the LLM only **classifies and drafts**. Only the **gate engine** was built (**17 tests**, no LLM).
- **Entry contract:** target and baseline, named SME, named sources. A missing one is an **intake failure**, not a day-6 surprise.
- **Reuse rate = reused pulls / total pulls.** Northwind **5 / 6 = 0.833**; with a Salesforce pull it'd be **6 / 7, about 86%**.
- **Agent runtime:** redact → classify (top 3) → read-only retrieve → draft → groundedness + escalation → human → telemetry.
- **Three of four risk mitigations are built.** Scope-change control isn't.
- **A real gate still needs an evidence bar:** a checklist (adversarial testing, permission boundaries, data agreements), not a sentence.
- **Scale = one FDA running six engagements**, not data volume. Gates queue behind a person's calendar.
- **Read the numbers honestly:** one engagement run once, scripted values, `None` for week 4. The 0.27 override rate's 95% interval is **about 10% to 57%**.

---

## 1. Two Distinct Systems and Where the Model Acts

| System | What decides | The model's role |
|---|---|---|
| **Deterministic delivery state machine** (primary) | Recorded facts only: **who signed, with what role, what evidence, in which order**. Same history → same state. | **None** |
| **Support-triage agent** (delivered) | Model calls plus checks and a human | **Classifies tickets and drafts replies** |

- The LLM **does not adjudicate** its own security review, evaluation baseline or production approval.
- Those belong to **people with named roles**, recorded by the first system.

### The evidence boundary

- The source's **agent runtime diagrams are design constructions**.
- **Only the gate demo is exercised**, by **17 deterministic tests** with **no LLM anywhere**.

> **Spoken answer ("What was actually built?"):** "The gate engine, not the agent."

---

## 2. Entry Contract, Stage Rules and Audit

### The entry contract

- What intake requires **before an engagement exists:**
  - A **measurable target and baseline**
  - A **named SME**
  - **Named sources**
- A missing SME or data source is an **intake failure**, not a hidden implementation task to discover **on day 6**.

### Intake questions that change staffing, access and schedule

1. Is the **two-week SLA** a target or a commitment?
2. **Who owns go/no-go?**
3. What is **reused**, and what is **bespoke**?
4. What does a **failed gate** mean: pause, re-scope or terminate?
5. Will this scale **per team or across an organisation**?

### Stage rules

| Stage | Days |
|---|---|
| Security review | **1–2** |
| Data access | **3–4** (still pending on **day 3** → automatic escalation) |
| Configuration with the golden set | **5–7** |
| Baseline evaluation | **8–9** |
| Shadow with rollback | **10–11** |
| Limited production against the limited-release acceptance rule | **12–13** |
| Go/no-go | Day **14** |

- Each gate records **the signer's role and the evidence**.
- The engagement moves on **only when the previous gate is complete**.
- If **any deny rule fires**, the attempt is denied, whatever the other checks say.

### Audit

- **Audit every attempt**, including rejected sign-offs, in a **replayable event log**.

> **Replayable** = you can rebuild the engagement's state from the log alone, so "why did it stall at day 3?" has **one answer**.

### Two controls that keep gates honest

- **Structured evidence.** Free text can rubber-stamp a gate. The production form should require:
  - [ ] Structured security controls
  - [ ] Dataset lineage
  - [ ] A signed golden set
  - [ ] A baseline report
  - [ ] Rollback evidence
- **Separation of duties.** The people who build are not the people who approve risk: **the FDA who built the agent doesn't sign the security gate**.
- **Sponsor approval cites measured metrics**, not only a ticked box.

---

## 3. Accelerator Reuse as a Number

- **"Productised process, not bespoke heroics"** is the thesis of this problem type, and a thesis on a slide proves nothing.
- The design makes it **measurable**: every asset is **pulled from the library or built custom and logged. No third option.**

```text
  Every stage needs an asset (a connector, a prompt template, a guardrail policy...)
  Pull it from the library?  -> reused = true
  Not there yet?             -> build it custom, reused = false, LOGGED

  accelerator_reuse_rate = reused pulls / total pulls
```

- **`pull_or_build`** records the choice per component, so teams **see where bespoke work accumulates**.

### The library, by name

| Kind | Assets |
|---|---|
| **Connectors** | `zendesk_connector`, `confluence_connector`, `salesforce_connector` |
| **Prompt templates** | `support_triage_prompt`, `groundedness_prompt` |
| **Evaluation harness** | `golden_set_harness` (a "recall@k / MRR / groundedness / leak-rate harness") |
| **Guardrail policies** | `pii_redaction_policy`, `destructive_action_gate` |
| **Dashboard templates** | `eval_baseline_dashboard`, `cost_attribution_dashboard` |

> **MRR** = mean reciprocal rank: how high the first correct result sits in a ranked list, averaged over queries.

### Northwind's number, worked

1. **5 reused pulls ÷ 6 total pulls = 0.833** → **83%**. The one custom build: the **escalation (guardrail) policy**.
2. **The catch:** the demo log records Zendesk and Confluence connector pulls but **no `salesforce_connector` pull**, though Salesforce is one of the **three** sources.
3. Had it been pulled: **6 of 7, about 86%**. **Treat 83% as the demo's own count.**

- **A rising custom-build count is the early signal that two weeks is about to slip.**
- Tracked across engagements, the ratio says whether the framework works or is **quietly turning bespoke again**.

### Reuse still has to be adapted

- A pulled connector must respect the **tenant's identity model**.
- A pulled guardrail must reflect the **customer's own policy**.
- **Pulling an asset saves writing it, not configuring it.**

### What the library is not

- Its entries are **named assets**, not the connector code or the evaluation harness itself.
- The **real harness exists one project over**, in the RAG platform; wiring Evaluate to call it is **on the punch list**.
- **The gate mechanism is real; the number behind one piece of its evidence is not yet.**

---

## 4. The Delivered Agent Runtime

### The path

**Zendesk ticket → webhook → PII redaction → top 3 supported categories?**
- **No** → human queue.
- **Yes** → read-only Confluence + Salesforce retrieval → draft reply (`support_triage_prompt`) → groundedness check → **custom** escalation policy → **scoped rollout:**
  - **Shadow (days 10–11):** store draft, compare with the human reply.
  - **Limited production (days 12–13):** human approves or edits, then **send via Zendesk**.
- → **Telemetry:** first response, zero-edit sends, overrides, cost.

### Trace one ticket

1. **Zendesk calls a webhook.**
2. **PII redaction** strips personal data **before any model sees the text**.
   - Redaction applies to **the free text sent to the model**.
   - So the **Salesforce lookup uses the structured requester or organisation ID**, not a name parsed from the message.
   - Retrieval returns **only the fields the reply needs** (plan, entitlement). Any personal detail the reply must contain is **filled in from those records after drafting**.
3. **Classifier:** one of the top three supported categories? If not → **human queue**, because the agent was **never evaluated on anything else**.
4. **Read-only retrieval** from Confluence and Salesforce; the agent drafts a reply.
5. The **groundedness check and escalation policy judge the draft before any human sees it**.
6. **Rollout stage decides what happens next:**
   - **Shadow (days 10–11):** the draft is stored and compared with what a human actually sent.
   - **Limited production (days 12–13):** a human approves or edits, then it's sent.
7. **Telemetry** records first response, zero-edit sends, overrides and cost.

### Pulled vs built

| Component | Source |
|---|---|
| PII redaction policy | Library |
| Draft (`support_triage_prompt`) | Library |
| Groundedness check | Library |
| **Escalation policy** | **Custom**: the one Northwind-specific asset, and the one **most likely to be skipped because it's custom** |

### Three runtime rules

1. **Scoped credentials, secrets in a vault, customer data segregated.**
2. **A retrieval miss triggers abstention or escalation**, not a fluent guess.
3. The source doesn't demonstrate an autonomous action loop, so **don't call the LLM draft an independent release authority**.

- **The human approval step is both a safety control and the source of the override signal** the sponsor uses later.

---

## 5. Risk Mitigations as Checks, Not Reminders

- **A reminder fires only if someone is watching. A check fires anyway**, and lands in the permanent event log.

| Risk | Mitigation | How it is enforced | Built? |
|---|---|---|---|
| **Data access delays** | "Start day 1, escalate day 3" | `check_escalation_triggers()` raises it **once** if `data_access_granted` is pending on day 3 | **Yes** |
| **Scope creep** | Change-control on the signed scope | A `request_scope_change()` requiring the **sponsor role**, reusing `sign_off()`'s pattern | **No**, sized as low effort |
| **Unmeasurable success criteria** | Refuse to start | `intake()` raises `ScopingRefused` | **Yes** |
| **No customer SME** | Contractual prerequisite | Also enforced at `intake()` | **Yes** |

- **Three of four built:** the day-3 escalation, and the two intake refusals.
- **Scope-change control isn't built.** It would reuse the `sign_off()` pattern with the sponsor role; the source sizes it as **low effort**.

> **Soundbite (source's line):** "I'd rather show you three of four real and name the honest gap on the fourth than claim all four and get caught on it under a follow-up."

---

## 6. Raise the Evidence Bar Behind Each Signature

- A gate can be **structurally real and still a rubber stamp**.
- **Two separate questions:** "does the gate exist?" and "what counts as sufficient evidence?".
- The **security gate** shows the difference most clearly.

| What a thorough security review should include | Does a generic "security review passed" checkbox prove it? |
|---|---|
| **Basic output validation** | No; a **runtime control**, for quality and security, not proof a review happened |
| **Retrieval and tool-selection accuracy** | No |
| **Task success on real test cases** | No, that's the **evaluation gate** |
| **Adversarial testing:** prompt injection, permission-boundary probes | **This is what a security review should mean**, and free-text evidence **can't prove it happened** |
| **Ongoing production monitoring** | No; **continuous, not a gate** |

- **Adversarial testing** is the part most specific to an LLM agent.
- A security review also covers **credential scope, PII flows and the data agreements**.

### The fix: a checklist, not a sentence

- [ ] Adversarial testing done
- [ ] Permission boundaries tested
- [ ] Data agreements signed

- All must be present **before the gate passes**: intake's discipline applied to **what a signature attests to**.

### Three gaps in the delivery process itself

*Easy to miss because attention is on what gets deployed.*

| Gap | What it needs |
|---|---|
| **Credentials** | Live customer credentials are held in **two windows**: first connection to sources, and the agent's first run against the real environment. They need a **vault, engagement scope and revocation at handover**. |
| **Golden-set sensitivity** | The golden set often contains **real customer data**, so it follows **that customer's sensitivity tier**, not one default |
| **Tenancy** | Many engagements at once is a **tenancy decision**, not only capacity: are two customers' evidence and test sets separated **by a tag, or physically**? |

> **Source quote (the credential gap):** "A gate proving access was granted proves a human attested it's live. It doesn't prove the credentials enabling that access were ever handled safely during the engagement: stored in a vault, scoped only to what this engagement needs, revoked cleanly at handover."

- **The delivery process has to meet the same security bar as the product.**

---

## 7. Stalled Engagements and Portfolio Scale

- The framework **doesn't guarantee** every engagement deploys **in 14 days**.
- It guarantees that when one doesn't, **everyone knows which gate stopped it and why**.

| Fails | Behaviour |
|---|---|
| A hard gate **genuinely fails** (denied, not late) | Stays at its current stage; the failure is a **first-class event**, not a silent stall |
| The **wrong person** attempts a sign-off | **Denied, logged, state unchanged**; no partial progress |
| The golden set **never gets customer sign-off** | **Evaluate is blocked**; a customer-side failure the framework **surfaces rather than routes around** |
| The acceptance rule **isn't met by day 14** | Go/no-go doesn't pass; **"no-go" is legitimate**, and the week-4 target stays pending with its named owner |

- If data access, security or golden-set agreement fails, **a no-go is safer than silently compressing later stages** to protect the date.
- Compressing evaluation or shadow would **remove exactly the evidence the sponsor needs**.

<!-- DIAGRAM:deep-dives START -->
```mermaid
sequenceDiagram
  participant S as Signer
  participant G as Gate engine (sign_off)
  participant E as Engagement state
  participant L as Event log
  S->>G: sign_off(gate, signer, evidence)
  G->>G: role in allowed_roles? evidence non-empty? prior gates PASSED?
  alt any check denies
    G->>L: denied (wrong_role / no_evidence / prior_gate_incomplete)
    Note over E: state unchanged
  else all pass
    G->>E: gate PASSED, advance to next stage
    G->>L: allowed
  end
```
<!-- DIAGRAM:deep-dives END -->

### Scale means FDA capacity, not data volume

- Scale here = **one FDA running six engagements at once**, not ten million document chunks.
- **The state machine doesn't change with portfolio size; capacity does.**
- Gates start **queueing behind a person's calendar** rather than the customer's.
- Sizing it needs **real engagement-duration data first**, as tuning an embedding cache needs real query logs before predicting its hit rate.

---

## 8. Read the Northwind Numbers Honestly

- **Five metrics, computed on demand from the engagement's own history**, never tracked separately. No second tracker can disagree with the event log.

| Metric | What it tells | Northwind demo |
|---|---|---|
| **Time-to-first-value** | How long until the customer saw anything real | **1 day** |
| **Eval score at handover** | The number true when responsibility transferred | **0.83** |
| **Human-approval override rate** | Falling = trust earned; flat = not ready for less supervision | **0.27** |
| **Week-4 retention** | Whether the deployed thing is still used a month later | **`None` until recorded**, never a fake 0.0 |
| **Accelerator reuse rate** | Productised process versus bespoke heroics | **0.83** |

### The override rate, explained

- **Falling:** the agent is earning trust. **Flat:** not ready for less supervision.
- **High is diagnostic:** measure the **override reasons**. They can reveal weak retrieval, an overly conservative policy or poor classification.
- **Sample size limits it:** 3 overrides in 11 approvals → **95% Wilson interval of roughly 10% to 57%**. A trend needs many more approvals before "falling" means anything.

> **Wilson interval** = a confidence interval for a proportion that stays sensible at small sample sizes.

### The full demo output

- **6 of 6** gates passed; deployed `True` on **day 14**.
- **One escalation**, auto-raised on **day 3**, resolved when the gate passed.
- **4m12s** first response, **63%** zero-edit sends, **0.83** eval vs **0.75** baseline, rollback note "under two minutes" (**never timed**), **0.27** override rate, first value in **one day**.

### How to read them

- **One engagement, run once.** Eval score and time-to-value are **demo-scripted**, not measured.
- **Even a measured score needs care:**
  - If 0.83 were a pass rate on the **40-case** golden set (about **33 of 40**), its 95% interval would run **roughly 0.68 to 0.91** and **overlap the 0.75 bar**.
  - **A small golden set can certify coverage of the categories, but not a narrow margin over the baseline.**
- **Week-four retention has no value**, so it can't support a retention claim. **A fake 0.0 would be worse than `None`.**
- **The 17 tests show gate enforcement, not agent quality** in live production.
- **The run proves only that the pipeline enforces its own gates.** Say so before the interviewer asks; that's the signal.

### Missing before you could promise the same calendar broadly

- Scope-change sponsor approval
- Real provisioning
- Evaluation-harness integration
- Versioned rollback
- Concurrent-engagement scaling
- **A production plan adds these first.**

### The most persuasive artefact: the negative-control demo (`demo_gate_failure.py`)

1. **Intake refuses** an unmeasurable request.
2. **Three denials:** `wrong_role`, `no_evidence`, `prior_gate_incomplete`.
3. A **stage skip** is attempted, and **there is no code path** for it.
4. The **day-3 escalation fires by itself**.

> **Soundbite:** "A demo of things being stopped proves more than a demo of things working."

---

## 9. Evaluation, Cost and Operations

### Build the golden set to catch specific failures

- **Include:** top ticket classes, ambiguous cases, PII, retrieval gaps, escalation triggers and policy exceptions.
- **Each category catches a different failure**, for example:

| Category | What it tests |
|---|---|
| **Ambiguous ticket** | Classification |
| **Retrieval gap** | Abstention |
| **Policy exception** | The **custom escalation policy** |

- **Test:** classification, grounded replies, refusal and escalation behaviour, response latency and the human-edit rate.

### Rollout and cost tracking

- **Shadow** collects evidence without broad sending. **Limited production** uses a defined approval policy and a rollback trigger.
- **Track separately from demo results:**
  - Cost per resolved ticket
  - The token and step budget
  - The human review load
  - Post-handover retention
- **Why separately:** so **scripted values never mix with measured ones**.

### Operations after handover

- Credentials scoped during the engagement are **transferred or revoked** at handover.
- **The runbook names:** the ongoing owner, how to inspect the dashboards, how to stop sends, which version to roll back to.
- **Override reasons remain the main diagnostic signal** once the delivery team has left.

---

## 10. References and Source Boundaries

### Primary references (rechecked November 2026)

- [XACML 3.0 core specification](https://docs.oasis-open.org/xacml/3.0/xacml-3.0-core-spec-os-en.html): the **deny-overrides** combining algorithm.
- [OWASP LLM05:2025 Improper Output Handling](https://genai.owasp.org/llmrisk/llm052025-improper-output-handling/).
- Zendesk's [announcement of more granular OAuth scopes](https://support.zendesk.com/hc/en-us/articles/11093380955674-Announcing-more-granular-OAuth-client-scopes) and its [API token removal notice](https://support.zendesk.com/hc/en-us/articles/10851263566234-Announcing-the-removal-of-API-tokens-as-an-authentication-method-for-API-requests).

### What the source fact-checked on 27 September 2026

| Reference | What it confirms |
|---|---|
| [Demo script `run_engagement_demo.py`](https://github.com/Sourav692/ai-engineering-demystified-14-projects/blob/db71e98600bf98c145b6172968da489e05220352/projects/03_enterprise_realtime_capstones/04_fde_delivery_framework/scripts/run_engagement_demo.py) | The **0.83** eval score, "verified &lt;2min" rollback and week-2 metrics are **hard-coded evidence strings**, not measurements |
| [Gate definitions `gates.py`](https://github.com/Sourav692/ai-engineering-demystified-14-projects/blob/db71e98600bf98c145b6172968da489e05220352/projects/03_enterprise_realtime_capstones/04_fde_delivery_framework/src/delivery_framework/gates.py) | The **customer SME signs two gates**; the **FDA signs the evaluation and rollback** gates |
| [Zendesk: Announcing the removal of API tokens](https://support.zendesk.com/hc/en-us/articles/10851263566234-Announcing-the-removal-of-API-tokens-as-an-authentication-method-for-API-requests) | API tokens are **all-or-nothing**; **no new tokens from 27 October 2026**, all switched off on **30 April 2027** |
| [Zendesk: Creating and using OAuth tokens with the API](https://developer.zendesk.com/documentation/authentication/creating-and-using-oauth-tokens-with-the-api/) | Read-only uses the OAuth `read` scope, or a narrower resource scope such as `tickets:read` |
| [Atlassian: Scoped API tokens in Confluence Cloud](https://support.atlassian.com/confluence/kb/scoped-api-tokens-in-confluence-cloud/) | **Confluence supports scoped tokens** |

### Related cases and what each contributed

| Case in the group | What it contributes here |
|---|---|
| **Scoping Doc to Deployed Agent in Two Weeks**, 60-minute whiteboard script (anchor) | Sections **1 to 11 and 14**: framing, clarifying questions, gates, the library, risks, failure modes, scale, the close |
| **Northwind Logistics tier-1 support triage**, Module 10 running case and the AI_Engineer interview script and code project | The fourteen-day table, the five metrics, the evidence-bar critique and the verified numbers; the delta is in section **13** |
| **Self-drill**, Drill Add-ons tab | Section **15** |
| **Module 10 doc 4** and the project's docs/05 | Sections **6, 9 and 10** |

### The Northwind sources and what each adds beyond the anchor script

| Source in the Northwind case | What it adds beyond the anchor script |
|---|---|
| **Module 10 doc 3**, Scoping to Production in Two Weeks | The fourteen-day table with exit conditions, the trust-ladder link to **Module 05**, the one-breath restatement |
| **FDE delivery framework reference implementation**, case-study data | The two success metrics verbatim, the three connectors, the SME id |
| **AI_Engineer INTERVIEW_SCRIPT.md** | Identical to the anchor; the anchor was lifted from it, so reading one covers both |
| **The code project** (`run_engagement_demo.py`, `demo_gate_failure.py`, **17** tests) | The evidence strings and figures in section **5**, and the negative-control demo |
| **Module 10 doc 4** and docs/05 | The five metrics, the two gate pairs, the evidence-bar critique, credentials, residency and tenancy |

- **The Northwind triage case is not a second design.** It's the anchor's running case written **three ways**: a course document, an interview script, and a code project with verified output.
- The code project supplies the **evidence strings and figures** in the fourteen-day table and the **negative-control demo**.

---

## Quick Recall: Lines to Say in the Interview

- "The state machine decides on recorded facts; the model only classifies and drafts."
- "What was actually built is the gate engine, with 17 tests and no LLM, not the agent."
- "Reuse is a number: 5 of 6 pulls, 83%. A rising custom-build count is the early warning."
- "Redaction runs before any model sees the text, so the Salesforce lookup uses the structured ID."
- "Three of four mitigations are built; scope-change control is the honest gap."
- "A gate can be real and still a rubber stamp. The fix is a checklist, not a sentence."
- "Scale here is one FDA running six engagements. Gates queue behind a person's calendar."
- "3 overrides in 11 gives roughly 10% to 57%. That's not a trend yet."
- "A demo of things being stopped proves more than a demo of things working."
