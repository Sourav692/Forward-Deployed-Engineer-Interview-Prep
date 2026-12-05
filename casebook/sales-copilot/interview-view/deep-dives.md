# Sales Copilot — Technical Deep Dives (Interview Format)

> **The goal:** the mechanisms behind the follow-ups: permission fidelity, provenance records, failure policy, the unsupported-claim regression and the latency pivot.

## 30-Second Cheat Sheet

- **Identity first:** validate the customer's **IdP token**, map their groups by **configuration**, alert on group drift, provision new users **just in time** with minimal rights.
- **Mirror CRM sharing** into record attributes (`owner_id`, `territory_ids`, `role_visible_from`, field mask). **Post-check before generation**, not after.
- **A leaky count is a leak:** counts over a peer's territory face the same **zero-violation gate**.
- **Secrets by vault reference**, per connection; **per-tenant keys** limit a leak to one tenant.
- **Six records**; `Playbook.approved_claims` and `Draft.approval_status` carry the safety story.
- **Failure rule:** authorisation and approval **fail closed**; everything else **degrades visibly** with a label.
- **The incident:** **96.7%** on **120** cases hid **83.3%** on six regulated-claim cases; online unsupported claims hit **8.6%** vs **1.2%**; the verifier **warned instead of blocking**.
- **Latency pivot (30 to 45 s):** likely **agent steps and serial tool calls** (confirm in traces). Replace the open loop with a **bounded execution graph**.

---

## 1. Identity, sharing rules, field masks and secrets

- The answer key says "apply user, role, tenant, region and sensitivity permissions before retrieval" **and stops there**.
- This deep dive comes from the source's **full design**, which adds the mechanism from its identity, connector and structured-data concept material.

### Establish identity before any permission logic

- **Authorisation assumes identity is already established**, so start in front of it.
- Authenticate through the **customer's own identity provider (IdP)**.
- Validate the token's **signature, issuer, audience and expiry**.
- Map the customer's groups into the platform's role vocabulary **through configuration**, not locally invented roles.
- **Group mapping can drift:** a group renamed on the customer's side must **raise an alert**, never silently orphan a rep or widen their access.
- A user from a newly connected customer is **provisioned just in time** from the token's claims, scoped to their own company, with **minimal rights by default**.

### Mirror CRM sharing into record attributes

**How Salesforce decides visibility**

1. **Org-wide defaults:** the baseline access everyone gets.
2. Widened by **record owner, role hierarchy, sharing rules, teams and territories**.
3. **Field-level security (FLS)** separately decides which fields of a visible record show.

**What the mirror writes onto each record**

| Attribute | Carries |
|---|---|
| `owner_id` | Record ownership |
| `territory_ids` | Territory assignment |
| `role_visible_from` | Role-hierarchy visibility |
| **Field mask** | Computed from the current user's effective object and field permissions, including profile and permission-set grants |

- A sales role or territory **alone doesn't establish field access**.
- **Pre-filter** (compiled into retrieval): tenant, territory and role.
- **Post-check** (after retrieval, before generation or serving a snapshot): re-verify effective **object, record and field** access.
- **Masking after generation is insufficient:** a generated summary may already blend restricted facts into prose.
  - **Invalidate and rebuild** it from currently permitted evidence, or
  - **omit every affected claim** using retained field-level provenance.

**Counts, transcripts and derived state**

- A **count of open opportunities that includes a peer's territory** is as serious as a forbidden document, even with no row shown. Same **zero-violation gate**.
- **Transcripts** add participant and manager access, plus **regional recording consent**.
- **Embeddings and snapshots are derived state** and never grant access.

### Keep credentials and keys per connection

- Credentials for the CRM, call recorder and mailbox are **vault references, never values**.
  - Resolved **at the moment of use**.
  - **Never logged**, never in a model prompt or trace.
  - Scoped **per connection**, not per connector type: one customer's Salesforce credential can never reach another customer's Salesforce.
- **Per-tenant encryption keys:** one leaked key exposes **one tenant**, not all.
  - A tenant's data can be **crypto-shredded** (made unreadable) by destroying its key.
- **Editorial caution beyond the source:** key deletion doesn't prove every cache, export or plaintext copy is gone, so **offboarding still has to govern those paths**.

> **Spoken answer:** "Authorisation logic assumes identity is already established. In front of it I validate the customer's own token and map their groups. Underneath it, credentials come from a vault by reference and never appear in a trace."

---

## 2. Records that preserve approval and provenance

The source defines **six core records**. Most carry context; **two carry the safety story**.

| Record | Fields | Role in the design |
|---|---|---|
| **Account** | `id`, `segment`, `industry`, `region`, `owner`, `entitlements` | Account context; **segment selects the playbook** |
| **Opportunity** | `id`, `stage`, `amount`, `close_date`, `competitors`, `next_step` | Structured sales state; source of **stage-age and slipped-date risks** |
| **Interaction** | `id`, `account_id`, `type`, `transcript`, `participants`, `timestamp` | Calls and email; **participants drive transcript access** |
| **Playbook** | `id`, `segment`, `approved_claims`, `objections` | **`approved_claims` is the only place an outbound claim may come from** |
| **Draft** | `id`, `account_id`, `user_id`, `content`, `approval_status` | **`approval_status` is the gate every write passes through** |
| **AuditLog** | `user_id`, `account_id`, `source_ids`, `output_type` | Connects each output to its evidence |

### The audit record needs more than the base schema

To reconstruct a decision, trace:

- source IDs;
- retrieval and policy versions;
- field masks applied;
- citations;
- model and prompt versions;
- the claim verdict;
- the approval;
- the write receipt.

- **A generated draft and an executed CRM change are different events** and get separate entries.

---

## 3. Fail visibly while preserving authorisation

### The one rule

- **Authorisation and approval fail closed:** refuse to answer or act.
- **Everything else degrades visibly with a label:** serve something narrower and say so.

### Each dependency

- **Missing context field** → an explicit list of what couldn't be checked; **never a value from model memory**.
- **CRM outage** → last **authorised** snapshot, labelled stale, only within allowed staleness; **all writes blocked**.
- **Vector-store outage** → authorised **keyword or structured** route with a limitation label.
- **Model outage** → approved **secondary route**, or queue drafts and long work with progress shown.

| Fails | Behaviour |
|---|---|
| **Bad retrieval or missing context** | Say what couldn't be checked; list the missing evidence; never fill from model memory |
| **Hallucinated policy or procedure** | Claim verifier blocks; pricing language only from the versioned policy |
| **Cross-tenant or role-based data leakage** | Pre-filter on tenant, territory and role; post-check on fresh attributes; zero-violation gate |
| **Unsafe tool call or write-back action** | Allowlist, preview, approval, idempotency key; nothing above the threshold executes |
| **Stale documents or bad sync** | Staleness label on the snapshot; nightly reconciliation; connector health alert |
| **Cost or latency spike** | Step caps, snapshot cache, deterministic routes; see the latency section |
| **CRM down** | Serve the last snapshot, labelled; no writes |
| **Model provider down** | Fail over to a secondary route; drafts queue with progress state |
| **Prompt injection in a transcript or inbound email** | Retrieved content is untrusted evidence; it may still sway the model, so write tools stay gated outside it and text can't unlock them |
| **Policy engine or approval service down** | **Fail closed. Refuse.** Never fail open on authorisation or approval |

### The fail-closed rows

- **Policy engine, ACL mapping, approval service.** If any is down, the system refuses.
- **Why:** an answer built on uncertain access is a **possible leak**.

### Prompt injection, precisely

- Text in a transcript or inbound email is **untrusted evidence**.
- Marking it as data **lowers the risk but doesn't stop it** from swaying the model.
- So the defence is **structural**: write tools and claim policy are gated **outside the model**, and **no text can unlock them**.

### Scale follows the same logic

- At **ten times** the accounts: **shard snapshot jobs by territory**.
- Make the **connector registry config-driven**: one schedule and one health signal per source, so one rate-limited connector doesn't stall all preparation.
- The interactive path scales with the **snapshot cache hit rate**, not the CRM's API limits.
- A latency complaint is a **separate drill** (section 5).

> **Soundbite:** "Authorisation and approval fail closed; everything else degrades with a label."

---

## 4. Diagnose the unsupported-claim model regression

### Context

- The failure the **claim verifier** exists to prevent.
- The source's incident sheet files it under its separate **Evaluation and Release Gating** case (the lesson is release control), and walks it here because the system is a sales copilot drafting outreach from CRM notes, product docs and approved messaging.
- **Everything below is a scenario**, not a statement about any real company's certification or results.

### Detect

- **8 July 2026, 09:00:** sales email drafting moves from `llm_standard_v2` to `llm_premium_v3` after offline evals showed better **fluency and personalisation**.
- Sales leaders see persuasive drafts claiming:
  - "SOC 2 Type II renewal completed in June 2026" (**not yet approved** for external use);
  - "average 34% support cost reduction" (from an **internal pilot**).
- **Offline evaluations had passed.** About three hours later:

```text
2026-07-08T12:16:44.921Z level=warn service=online-eval-monitor
  workflow=sales_email_draft model_route=llm_premium_v3 previous_model_route=llm_standard_v2
  unsupported_claim_rate=8.6% baseline=1.2% sample_size=430
  external_claim_policy_failures=37 severity=high

2026-07-08T12:17:03.108Z level=info service=eval-runner
  eval_suite=sales_copilot_release_gate version=eval_v14
  total_cases=120 pass_rate=96.7% release_gate=pass
  regulated_claim_cases=6 regulated_claim_pass_rate=83.3%
  missing_cases=[security_cert_pending,roi_internal_only,customer_logo_permission]

2026-07-08T12:17:11.339Z level=error service=claim-verifier
  trace_id=trc_eval_4402 request_id=req_sales_91902 tenant_id=acme
  generated_claim="SOC 2 Type II renewal completed in June 2026"
  claim_status=pending_approval approved_for_external_use=false
  retrieved_claim_doc_id=doc_security_roadmap_internal visibility=internal_only
  policy_action=should_block actual_action=warn_only
```

**Read the three lines in order:**

| Log line | What it shows |
|---|---|
| **Online monitor** | Unsupported-claim rate **8.6%** vs **1.2%** baseline; sample of **430** drafts; **37** external-policy failures |
| **Release gate** | Why nobody was stopped: **96.7%** of **120** cases passed, but only **six** covered regulated claims, at **83.3%** (five of six). **No cases at all** for pending security certifications, internal-only ROI or customer-logo permission |
| **Claim verifier** | The last guard **knew** the claim was pending and internal-only; policy said **block**; it only **warned** |

- **Detection** = compare online failures with **offline slices** and with the **policy action actually taken**.

### Contain

1. **Roll back** to `llm_standard_v2`.
2. **Restore block mode** for external claims.
3. **Add review banners** to every draft produced during the experiment.

### Root cause (three changes lined up)

- **A suite blind to the slice that mattered:** it over-measured writing quality and under-measured unsupported business claims.
- **A stronger model:** the upgrade increased **persuasive extrapolation**.
- **A weaker gate:** the policy evaluator was switched from **block to warn-only** during the experiment to reduce false positives.
- The failure is in **evaluation and release control**, not prose style. Editing one draft or tightening the prompt **leaves it in place**.

### Prevent

- [ ] **Claim-level evaluation suite** with labelled approval status
- [ ] **Slice-based release gates** requiring **zero critical failures** on regulated claims
- [ ] **Online unsupported-claim monitoring** against baseline
- [ ] **Negative examples** where the model must refuse internal-only claims
- [ ] **Never run warn-only** for external drafts, whatever the false-positive rate
- [ ] **Principal level:** run the approved-claims playbook, pricing policy and model routes as **control-plane releases** with an owner, a canary and a rollback, so nobody quietly flips the verifier again

> **Spoken answer:** "The failure is an eval and launch-gate problem. The suite passed at 96.7%, but it had only six regulated-claim cases and the online unsupported-claim rate jumped to 8.6%. I would roll back the model route, restore blocking for external claims, add claim-level evals for security, ROI and customer-logo claims, and require critical slices to pass independently before release."

- **The weak answer:** "the model is too creative, make the prompt stricter and ask reps to review."

### Incident scorecard

| Criterion | Strong Signal | Weak Signal |
|---|---|---|
| **Problem framing** | Identifies eval coverage regression | Says model is "too creative" only |
| **Telemetry interpretation** | Reads slice pass rates, unsupported claim rate, policy action | Cites aggregate pass rate only |
| **Root-cause reasoning** | Connects model route, weak evals, warn-only policy | Blames prompt alone |
| **Production debugging** | Compares offline/online failures by slice | Manually edits one draft |
| **Security/privacy awareness** | Notes legal/commercial risk of unsupported claims | Treats as style issue |
| **Mitigation quality** | Rollback, block mode, claim-level gates | Adds generic human review only |
| **Communication clarity** | Explains why evals missed critical slice | Says "evals passed" defensively |

<!-- DIAGRAM:deep-dives START -->
```mermaid
sequenceDiagram
  participant M as Model route
  participant V as Claim verifier
  participant E as Eval gate
  participant O as Online monitor
  participant R as Rep
  M->>V: draft with "SOC 2 renewal completed"
  V-->>R: policy=should_block, actual=warn_only
  E->>E: 96.7% of 120 pass; regulated 83.3% of six
  O->>O: unsupported 8.6% vs 1.2% baseline
  O->>M: roll back to llm_standard_v2
  V->>V: restore block mode
```
<!-- DIAGRAM:deep-dives END -->

---

## 5. Replace a slow open loop with bounded account preparation

### The pivot

- "Sales users complain account prep takes **30 to 45 seconds**."
- Answer it in the same sitting with the **same architecture**.
- **Likely driver:** serial tool calls and agent steps, **not necessarily** model inference. A **hypothesis to confirm in traces**:
  - which tools are called;
  - serially or in parallel;
  - how many agent steps run;
  - which data is needed synchronously.
- **Weak move:** switch to a faster model **without reading the traces**.

### The strong move

1. **Precompute** the account snapshot on the calendar trigger.
2. **Route** common questions deterministically.
3. **Parallelise** the independent read-only calls that remain.
4. **Cache** permission-scoped state.
5. **Cap** steps, **top-k** and timeouts.

> **Top-k** = how many candidates retrieval returns.

- The agent then handles **only the ambiguous next step**, not every CRM operation.
- **Prove it before and after:** agent step count, tool latency, snapshot hit rate, timeout rate, p95, cost per workflow.

### The original ten-minute drill

| Drill field | Worked answer |
|---|---|
| **Ask** | Which tools are called? Serial or parallel? How many agent steps? Which data is required synchronously? Can account snapshots be precomputed? |
| **Likely driver (confirm in traces)** | Agent steps and serial tool calls |
| **Weak move** | Switch to a faster model without inspecting agent traces |
| **Strong move** | Trace the agent, cap steps, cache account data, parallelise read-only calls, precompute account summaries, route common requests to deterministic workflows |
| **Path** | user → deterministic intent route → account cache → parallel CRM/tool calls → summarisation → optional agent for ambiguous next steps |
| **Trade-offs** | Agent flexibility is useful, but common CRM operations should be deterministic and cache-backed |
| **Metrics that prove it** | Agent step count, tool latency, cache hit rate, timeout rate, cost per request |
| **Recommendation** | Replace the open-ended agent loop with a bounded execution graph |

> **Spoken answer (sixty seconds):** "Replace the open-ended agent loop with a bounded execution graph. Common CRM operations are deterministic and cache-backed; the agent handles only the ambiguous next step."

- The **snapshot lane** is that graph's first node, so the design already holds the drill answer.

### Four verbs for any cost or latency answer

1. **Measure:** trace and attribute time first.
2. **Route:** match model and path to risk.
3. **Bound:** limit steps, tokens, top-k, timeouts and budgets.
4. **Cache safely:** put tenant, permission and version in the key.

**Deliver it in six moves:** frame the business impact → decompose the path → name the largest measured driver → fix it safely → prove it with before and after → prevent recurrence.

### The sibling drill

- A **real-time sales assistant** with a **sub-3-second** target during live calls.
- A **different system with a different clock**, covered in the Real-Time Call Assistant case.
- Its answer: precompute **before** the call, stream small suggestions **during** it, enrich asynchronously **afterwards**.

---

## 6. References and source limits

### How the case was assembled

- Built from a **group of prompts**, not one bespoke worked design.
- The group had only a **templated practice worksheet**.
- So the CRM-permission and account-data detail (step 3, the permissions deep dive and step 6) was **added for the full design** from cross-cutting concept material, and is **marked as added** where it appears.
- The worksheet alone **doesn't make those claims**.

| Case in the group | What it contributes here |
|---|---|
| **Sales Copilot for Account Executives (anchor)** | The worksheet, answer key, requirements, evaluation, rollout and spoken answer |
| **OpenAI-style practice prompt: AI-Powered Sales or Account-Research Assistant** | The explore list and success metrics in step 1 and step 8, and the fabricated-fact follow-up |
| **Reduce latency for an agentic CRM assistant** | The latency pivot |
| **Incident 7, model regression missed by a weak eval suite** (filed under Evaluation and Release Gating) | The claim-level release gate and the regression incident |
| **Concept tutorials on identity, connectors and the structured-data router** | The permission and CRM-connector detail |

### External references

- Salesforce's [sharing and field-security guidance](https://developer.salesforce.com/docs/platform/apex-dev/references/apex-dev/apex-security-sharing-rules.html) and [conditional REST requests](https://developer.salesforce.com/docs/platform/api-rest/guide/intro-rest-conditional-requests.html) support the permission and concurrent-update distinctions.
- The other references were **checked on 27 September 2026**. They support the explanation; they **don't make this prototype a live integration** or state current provider guarantees.

| Reference | What it supports |
|---|---|
| FDE problem-decomposition question bank (no public link in the source) | Reusable practice cases for ambiguous enterprise problems |
| [Control Who Sees What (Salesforce Help)](https://help.salesforce.com/s/articleView?id=platform.security_data_access.htm&type=5) | Record access starts from org-wide defaults; FLS controls fields |
| [Field-Level Security (Salesforce Help)](https://help.salesforce.com/s/articleView?id=sf.admin_fls.htm&language=en_US&type=5) | Hiding fields such as amount by profile or permission set |
| [AWS KMS cryptography essentials (envelope encryption)](https://docs.aws.amazon.com/kms/latest/developerguide/kms-cryptography.html) | What per-tenant data keys do and don't protect |
| [Stripe API reference: Idempotent requests](https://docs.stripe.com/api/idempotent_requests) | Idempotency keys stop a retried write from running twice |
| [OWASP GenAI LLM01:2025 Prompt Injection](https://genai.owasp.org/llmrisk/llm01-prompt-injection/) | Treating content as data lowers but doesn't stop injection |
| [OWASP GenAI LLM06:2025 Excessive Agency](https://genai.owasp.org/llmrisk/llm062025-excessive-agency/) | Gate write tools outside the model |
| Deep Dive, latency pivot (the full casebook) | Agent steps and serial tool calls are the likely driver, to confirm in traces |

---

## Quick Recall: Lines to Say in the Interview

- "Authorisation assumes identity is already established."
- "Masking a column after generation is too late; rebuild from permitted evidence or omit the claim."
- "A count over a peer's territory is a leak, even with no row shown."
- "Credentials are vault references, scoped per connection, never in a trace."
- "Authorisation and approval fail closed; everything else degrades with a label."
- "Injected text can sway the model, so write tools are gated outside it."
- "96.7% on 120 hid 83.3% on six; the verifier warned where it should have blocked."
- "Replace the open-ended agent loop with a bounded execution graph."
