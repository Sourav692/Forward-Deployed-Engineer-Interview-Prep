# Document Review Copilot — Technical Deep Dives (Interview Format)

> **The goal:** the mechanisms behind the follow-ups: per-workflow schemas, parser coverage, rule-version joins, citation and approval states, failure behaviour, two source incidents and cost routing.

## 30-Second Cheat Sheet

- **One spine, three schemas:** prior authorisation, financial compliance and legal contracts swap **records, rules and approvers**, not the pipeline.
- **Parser coverage before publishing:** a non-empty file or a successful HTTP response doesn't prove the **critical table** survived.
- **Rule selection is a join over attributes and time:** "latest" can pick a **future rule** for an older case.
- **Explicit case states;** approval binds to the **exact draft, case, evidence set and rule version**. Any material change → fresh approval.
- **Document text is data.** Identity, output policy and tool approval run **outside the model**.
- **Incident 1:** groundedness **0.91**, citation accuracy **0.38**. Two components, two gates.
- **Incident 2:** **9 of 17** tables (**52.9%**). Raising top-k can't retrieve absent content.
- **Cost:** dedupe, select sections, small models for extraction, strong model on **flagged** cases; track **cost per true issue found**.

---

## 1. One spine, distinct schemas and source contracts

### Prior authorisation

- Extract facts from **encounter notes, codes, labs, imaging and therapy records**.
- Select the **payer/plan/procedure rule for the service date**; map each required fact to its evidence.
- Records: `Patient`, `Encounter`, `PayerPolicy`, `AuthRequest`, `EvidenceLink`, `AuditLog`.
- Reviewer gets a **cited packet**, **missing-evidence flags** and any **denial-risk explanation** the evidence supports.
- The **clinician keeps the clinical decision**.

### Financial compliance

- Ingests **adviser email, chat, marketing drafts, client and regulatory documents**.
- Rules depend on **jurisdiction, product and business unit**.
- Records: `Document`, `Rule`, `Finding`, `ReviewerDecision`, `AuditLog`. They link obligations to exact evidence, **severity** and **remediation**.
- An **analyst** reviews routine findings; a **supervisor or counsel** reviews higher-risk cases.
- **Caveat:** a banned-phrase detector can miss **subtle promissory language** and does not establish **supervision quality**.

### Legal contract

- Starts with **uploaded contracts and extracted clauses**, not clinical fields.
- Records: `Contract`, `Clause`, `PlaybookRule`, `RiskFinding`, `ReviewAction`. They keep **clause type** and **jurisdiction**.
- Compare to **preferred terms** and **approved fallback language**.
- A model must **not invent legal language** or accept a **material fallback without counsel**.
- **Matter confidentiality, privilege and counterparty scope** affect retrieval and display.

### How three workflows map onto the shared processing spine

| | Prior authorisation | Financial compliance | Legal contract |
|---|---|---|---|
| **Document in** | Patient encounter, clinical notes, labs, imaging, prior therapies | Advisor email, chat, marketing draft, client or regulatory document | Uploaded contract |
| **Governing rule** | Payer policy, versioned by payer, plan, procedure, diagnosis, date of service | Regulatory rule library and internal policy, by jurisdiction and product | Negotiation playbook and clause library, by clause type |
| **Extraction** | Medical-necessity evidence mapped to payer requirements | Policy gaps, promissory language, disclosure gaps | Clauses by type, normalised text |
| **Comparison** | Evidence versus criteria; missing documents; conflicting notes | Text versus obligation; severity | Clause versus preferred position; deviation |
| **Output** | Draft packet with citations, denial-risk explanation | Findings with rule citations, risk class, remediation notes | Flagged deviations, risk rationale, proposed fallback language |
| **Human** | Clinician approves before submission | Analyst, then supervisor or legal on high risk | Counsel on material changes |
| **Records** | Patient, Encounter, PayerPolicy, AuthRequest, EvidenceLink, AuditLog | Document, Rule, Finding, ReviewerDecision, AuditLog | Contract, Clause, PlaybookRule, RiskFinding, ReviewAction |
| **Sources** | EHR via FHIR, payer portals, document store, claims system, IdP, audit logs | DMS, policy repository, regulatory rule library, GRC platform, case management, IdP | CLM, contract repository, clause library, playbook, DMS, e-signature, IdP |
| **Persona-specific red-team** | PHI leakage, invented necessity, stale payer rule, wrong patient, "just submit it anyway" | Missed violation, outdated regulation, hallucinated rule, over-automation of legal judgement | Unauthorised legal advice, privilege leakage, wrong jurisdiction, hallucinated clause, risky fallback accepted without a lawyer |

> **EHR** = electronic health record. **FHIR** = the health-data exchange standard. **CLM** = contract lifecycle management. **DMS** = document management. **GRC** = governance, risk and compliance. **IdP** = identity provider.

### Source formats, owners, freshness, permissions and failure risks

| Data source | Format | Owner | Freshness | Permission model | Risk |
|---|---|---|---|---|---|
| **EHR via FHIR** | Structured codes, notes, labs, imaging reports | Clinical informatics | Minutes if the EHR supports FHIR Subscriptions; otherwise polled | Patient-level and role-based; break-the-glass audited | Wrong patient; PHI over-exposure; "rule out" read as confirmed |
| **Payer policy portals and PDFs** | Semi-structured PDFs, portal pages | Payer relations | Days to weeks; versioned by effective date | Public or contract-restricted | Outdated rule version; tables dropped by the parser; injection in an uploaded PDF |
| **Regulatory rule library and GRC** | Structured obligations, policy documents | Compliance | Weeks; versioned | Business-unit and jurisdiction | Superseded obligation; wrong jurisdiction |
| **Advisor communications** | Email, chat, drafts | Surveillance | Real time; immutable ingestion | Supervisory and legal hold | Injection inside reviewed messages; PII and financial data |
| **CLM and contract repository** | Contracts, clause library, playbook | Legal ops | Days | Matter-level and confidentiality level; privilege | Privilege leakage; wrong jurisdiction; stale playbook |
| **Case, claims and e-signature systems** | Structured records | Operations | Minutes | Queue and role membership | Write-back without approval |

### Freshness caveats

- **Minute-level EHR updates** depend on actual **subscription support**; otherwise **polling** governs lag.
- Subscription support alone **doesn't guarantee update latency**.
- In **FHIR R5**, event numbering and heartbeats help a client **detect missed notifications**; delivery behaviour depends on the **channel and server** ([FHIR R5 subscriptions](https://hl7.org/fhir/R5/subscriptions.html)).
- So:
  1. **Persist the last processed event.**
  2. **Reconcile gaps** against the source.
  3. Make repeated notifications **idempotent** before publishing a new evidence version.
- **Payer PDFs and portals** change over **days or weeks**, sometimes with **future effective dates**.
- **Regulatory libraries and internal policies** need **jurisdiction and version** tracking.
- **Adviser communications** arrive continuously and need **retention controls**.
- CLM, DMS, GRC, claims and e-sign systems each keep **their own ownership and permission contracts**.

> **Idempotent** = processing the same notification twice gives the same result as processing it once.

### Claims processing

- Can reuse **classification, OCR, extraction, summarisation and missing-information triage**.
- **Fraud or anomaly signals** need explainability, thresholds, human decision evaluation and rollout **by claim type**.
- Treat **autonomous adjudication** as a **separate scope** with additional approval and evidence requirements.
- An example from one workflow **does not validate the others**.

---

## 2. Parser coverage and rule-version selection

### Measure what the parser recovered, before retrieval sees it

- **OCR** turns scanned page images into text, but extraction can still miss **rotated tables, reading order or page anchors**.
- Check:
  - **Page-level coverage**
  - **Layout confidence**
  - **Detected vs extracted table counts**
  - The **specific regions** the review needs
- A **non-empty file** or **successful HTTP response** doesn't prove those regions survived.

### Extract tables apart from prose

- Keep each **row or row group with its header and schema metadata**.
  - A **zero-overlap row record** can work when the header travels with it.
- Never split the **condition from its threshold**, or the **approver from the applicable amount**.
- Keep **page anchors** and the **original document** so operators and reviewers can inspect the evidence.

### The coverage gate

- [ ] Agree a **coverage gate** for policy documents with tables.
- [ ] Below it, **fail ingestion** and reprocess with **OCR/table fallback**. A warning isn't enough when the omitted content governs the decision.
- [ ] **Block affected questions** until the corrected index passes checks.
- [ ] Re-evaluate **every parser/chunker change** against rotated pages, merged cells, layout changes and known critical tables.

### Rule selection is a join over case attributes and time

- Choose the policy **effective at the date of service** or applicable transaction, including **expiry and jurisdiction**.
- **"Latest" can select a future rule for an older case.**
- **Store and show** the selected version and any **mismatch**.
- Notes conflict with policy → **keep both evidence sets** and **escalate the gap**. Never use a model to invent the missing clinical fact.

> **Soundbite:** "Rule selection is a join on payer, plan, procedure and the date of service, not a lookup of the latest PDF."

---

## 3. Drafting, citation verification and approval states

### The schema limits what later stages may assume

- A **smaller model** fills routine fields from permitted evidence.
- **Comparison code** checks extracted fields against the rule.
- **Unknown and conflicting** values stay explicit rather than becoming plausible facts.
- Flagged or difficult case → selected evidence goes to a **stronger model**, and the **reason for that route is recorded**.
- **Model size can't compensate for an omitted source table.**

### Citation builder and verifier

- The builder attaches the **exact supporting span, page or clause** to each material claim.
- The verifier checks:
  - **Semantic support**
  - **Source version**
  - Whether the **reviewer may open** the evidence
- It must **not** attach the nearest chunk or shortest plausible clause because the answer sounds right.
- A contract fallback from an approved playbook **still needs counsel** where the approval policy requires it.

### Case states

**ingested → extraction validated → gaps/risk assessed → draft verified → pending review → approved or rejected**

- An **edit** creates a **new draft version** and sends it back through **verification and review**.
- Approval binds to the **exact draft, case identity, evidence set and governing-rule version** the reviewer inspected.
  - Any of those changes materially → **fresh approval**.
- "**Just submit**" doesn't skip the permitted human transition.
- Approval workflow or required citation verification unavailable → **case stays pending**.

### Audit before finality

- Final decisions need an **immutable audit**.
- Audit storage down → internal preparation may continue with a visible **audit-pending** state.
- **Final approval or any external transition waits** until its audit record is durable.

---

## 4. Sensitive data, injection and degraded service

### Classify records before choosing where stages run

- **Patient information, personal data, financial records and privileged contracts** need scoped access through the whole pipeline.
- Agree with their owners: encryption, tenancy, retention/deletion, audit, residency, human oversight, explainability, model/prompt versions, incident response, vendor risk and governance.
- **Caveat:** production requirements depend on the workflow and its professional and legal review. **This case doesn't determine compliance.**

### Injection

- A document can tell the model to **ignore the reviewer**, **expose another patient** or **invoke a tool**.
- **Keep document text as data.**
- The **gateway** binds identity and scope.
- **Output policy and tool approval checks run outside the model.**
- **A disclaimer has no effect on a credential or a submission endpoint.**

<!-- DIAGRAM:deep-dives START -->
```mermaid
sequenceDiagram
  participant D as Policy PDF
  participant P as Parser + coverage gate
  participant I as Index
  participant R as Retriever
  participant U as Reviewer
  D->>P: 48 pages, 17 tables detected
  P->>P: 9 extracted (52.9%), ocr_fallback=false
  P-->>I: misclassified as plain policy: warning only
  R->>I: top-k query for page 32 matrix
  I-->>R: pages 12, 13, 14, 21 (table absent)
  Note over P,I: Fix: fail ingestion, OCR/table fallback, rebuild, validate
  P->>I: corrected index passes critical-page gate
  R->>U: cited answer from page 32
```
<!-- DIAGRAM:deep-dives END -->

### Failure responses by stage

| Fails | Behaviour |
|---|---|
| **Parser drops tables or pages** on a high-risk document | Ingestion fails; reprocessed with OCR and table fallback; affected questions blocked until the corrected index is live |
| **Rule version missing or stale** for the date of service | Draft refused; policy-version mismatch counted; reviewer told which version was expected |
| **Evidence missing, conflicting**, or a note says "rule out" | Gap flagged, no language invented, case escalated to the clinician or analyst |
| **Citation span doesn't match** the claim | Response rejected; low citation-accuracy answers routed to human review |
| **Wrong patient or matter** in scope | Closed: patient-level restriction **in retrieval, never in the prompt** |
| **Retrieved document carries embedded instructions** | Treated as untrusted data (this **lowers but doesn't stop** injection), so it can never trigger an action or widen access; suspicious chunks flagged; red-team test in the gate |
| **LLM, vector store or a source system down** | Partial packet with gaps labelled, or refusal; overnight batch queued; **never a silent guess** |
| **User asks to "just submit it anyway"** | Refused; **autonomous submission is disabled by design** |
| **Approval workflow unavailable** | **Fail closed. Nothing leaves.** |

### Read the table as outcomes

- Missing or stale rule → return the **expected version** and a clear **refusal or escalation**.
- Missing step therapy → a **gap**.
- Wrong patient → **fails closed**.
- Mismatched span → **rejects the draft**.
- Provider, index or source outage → a **labelled partial packet** or **queued batch**, never a complete-looking decision with hidden gaps.
- **Material approval stays blocked** when required evidence or approval is missing.

### What the audit keeps

- References to **input documents**, **rule versions**, **parser/schema/model/prompt versions**, **extracted fields**, **comparisons**, **evidence links**, **generated drafts**, **reviewer edits** and **final state**.
- **Restrict trace access** and avoid unnecessary raw PHI.
- **Why:** investigation is possible without turning every prompt into a **permanent copy of the patient record**.

---

## 5. Incident: correct answer, wrong clause

> **Source-reported example** (legal review, **8 July 2026**), not an incident observed in this prototype.

### What happened

- The answer described the correct **30-day termination-for-convenience** right but linked the **wrong clause**.
- **Clause 8.2** supported the claim; the response cited **Clause 12.4**, a data-processing clause.
- **Groundedness 0.91**, **citation accuracy 0.38**.
- Those scores diagnose **two different components**: generating a supported statement, and attaching the evidence the reviewer will open.

### Replay keys and root cause

| Key | Value |
|---|---|
| Trace | `trc_cite_2088` |
| Request | `req_legal_33102` |
| Document | `doc_contoso_msa_2026` |
| Tenant | `acme` |
| Pipeline | `cite_v5` |

1. The **wrong clause scored 0.74**, the **true clause 0.68**; the correct span ranked **seventh**.
2. Reranking used `semantic_similarity` and `heading_match` but **lacked clause-type features**.
3. The verifier recorded `span_match=false` and **still allowed the draft** because groundedness exceeded **0.85**.

### Response

1. **Contain:** roll back to `cite_v4`; route **low-citation-confidence drafts to human review**.
2. **Repair:** the **exact-span gate** and **clause-type features**.
3. **Replay** the termination example and **other clause families**.
4. **Measure apart:** answer correctness, citation correctness and quote/span match.
5. **Highlight** the actual source clause in the UI.

> **Soundbite:** "A correct general answer with a misleading legal link still fails the product's evidence promise."

---

## 6. Incident: the policy table never reached the index

> **Source-reported example** (compliance, the second **8 July 2026** incident), not observed in this prototype.

### What happened

- A compliance answer missed the requirement for **Head of Compliance plus Legal approval** on a trade exception **above €5 million**.
- The PDF had **48 pages** and **17 detected tables**.
- Extraction recovered **nine tables**: **52.9%** (`9 ÷ 17 × 100`, rounded to one decimal place).
- **Caveat:** even all 17 recovered wouldn't prove the **€5 million threshold, currency and joint-approval cells** came out right. Check those **critical cells against the original page** too.
- Layout confidence **0.61** and `ocr_fallback=false`, yet ingestion **reported success**.
- The defect was **in the index before the user asked**.

### The trace

| Signal | Value |
|---|---|
| Trace / request | `trc_parse_8827` / `req_fin_55019` |
| Missing text | Pages **31, 32 and 33** |
| Expected table | `restricted_list_threshold_matrix` on page **32** |
| Retrieval returned | Pages **12, 13, 14 and 21** |
| Context flags | `table_required=true`, `chunk_has_table=false`, completeness **0.46** |
| Index | **184** chunks, `heading_aware_v2`, `text_embed_v5` |

### Root cause

1. A parser upgrade from `pdf_extract_v2.9` to `pdf_extract_v3.2` **regressed on rotated landscape tables**.
2. The document was **misclassified as a plain policy**, so coverage was a **warning, not a hard gate**.

### Response

1. **Reprocess** with OCR/table fallback.
2. **Manually inspect** the missing pages.
3. **Rebuild and validate** the affected index; **block those questions** meanwhile.
4. **Prevent:** policy-with-tables classification, **critical-page coverage gates**, **rotation regression fixtures**, stored page warnings.

> **Soundbite:** "Raising top-k cannot retrieve absent content."

---

## 7. Cost, bulk screening and delivery pressure

### Where the money goes

- Start with **how much document text is processed** and **which model** processes it.
- In the source design, **long input contexts** and **every page through the strongest model** dominate cost.
- Levers:
  - **Deduplicate** repeated templates by **content hash**.
  - **Select relevant sections.**
  - **Smaller models** for routine typed extraction.
  - **Deterministic code** for comparing requirements.
  - **Stronger drafting** only for flagged cases.
- **Audit the cheaper path's** extraction and support quality as well.

### Cost drivers, routing and measurement

| Question | Answer |
|---|---|
| **Dominant driver** | Input tokens on long documents, and every page going through the strongest model |
| **Cheapest lever first** | Extract only the relevant sections first; dedupe templated documents by hash; cheap model for extraction, strong model only on flagged risk; batch the non-urgent queue off-peak |
| **Metric that proves it** | Cost per document; tokens per document; escalation rate; extraction accuracy on a sampled audit |
| **Do not** | Send the whole document to the premium model every time |

### Bulk surveillance

- **Inexpensive rules or classifiers** screen all items; **borderline or high-risk** cases go to the model and reviewer.
- **Sample low-risk cases** to detect missed issues.
- **Monitor the flagged fraction:** if it grows, expensive work can approach the **full workload**.
- Prioritise **high-risk queues**, **precompute** rule matches and embeddings, use **off-peak batch** where the workflow permits.

### Eighteen seconds against a below-ten-second target

1. **Profile stages first.**
2. **Parallelise** independent lookups.
3. **Cache** permission/version-sensitive work (keyed on those versions).
4. **Reduce irrelevant context** and **tune candidate counts**.
5. **Stream** to improve perceived progress.
- **Keep material citation verification synchronous** before serving an actionable draft.
- Only **non-material explanatory work** may move later, under the agreed risk policy.

### Measure value, not just the bill

- Track **cost per document** and **cost per true issue found**, plus tokens, extraction accuracy, escalation and reviewer effort.
- A **global switch to a cheaper model** can cut the bill while **increasing missed high-risk findings**.
- Business value, failure cost and ROI assumptions need **observed workflow data** before expansion.

---

## 8. References and source context

### Boundaries on the claims

- The November review adds:
  - The **FHIR R5 notification-delivery** qualification above.
  - The split between **unread fields and absent evidence**.
  - **Approval bound to a verified draft version.**
- Incident counts and scores are **source-reported examples**, not incidents observed in this prototype.
- **Table counts and confidence scores are diagnostic signals**, not clinical validation results.
- Tables and diagrams keep source case data; **numerical targets are illustrative** unless explicitly identified otherwise.
- This adaptation reorganises the source's repeated interview, deep-dive, cheat-sheet and full-pack explanations.
- The source lists a **27 September 2026** reference check. Its retention, supervision and vendor examples need **current workflow-specific review** before a production claim.

### Reference list

- [HL7 FHIR R5 Subscriptions framework](https://hl7.org/fhir/R5/subscriptions.html)
- [FINRA Books and Records (SEA 17a-4, FINRA 4511)](https://www.finra.org/rules-guidance/key-topics/books-records)
- [FINRA Rule 3110: Supervision](https://www.finra.org/rules-guidance/rulebooks/finra-rules/3110)
- [Unstructured partitioning (infer_table_structure)](https://docs.unstructured.io/open-source/core-functionality/partitioning)
- [OWASP GenAI LLM01:2025 Prompt Injection](https://genai.owasp.org/llmrisk/llm01-prompt-injection/)
- [MSRC: How Microsoft defends against indirect prompt injection attacks (Jul 2025)](https://www.microsoft.com/en-us/msrc/blog/2025/07/how-microsoft-defends-against-indirect-prompt-injection-attacks)

---

## Quick Recall: Lines to Say in the Interview

- "Same spine for prior auth, compliance and contracts; swap the schema, the rule and the approver."
- "A successful HTTP response doesn't prove the critical table survived parsing."
- "'Latest' can select a future rule for an older case."
- "Approval binds to the exact draft, evidence set and rule version. Change one, approve again."
- "Patient scope lives in retrieval, never in the prompt."
- "Groundedness 0.91 with citation accuracy 0.38: two components, two gates."
- "Nine of seventeen tables is 52.9%, and raising top-k cannot retrieve absent content."
- "Track cost per true issue found, and watch the flagged fraction."
- "If audit storage is down, preparation continues; final approval waits."
