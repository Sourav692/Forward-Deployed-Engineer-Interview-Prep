# Document Review Copilot — Design Walkthrough (Interview Format)

> **The goal:** a drafting workflow built around the reviewer's decision: a versioned rule, validated document coverage, typed evidence with spans, deterministic comparison, verified citations and a named human approval.

## 30-Second Cheat Sheet

- **Start with the decision and its owner:** coordinator prepares, clinician approves, manager approves rollout stages, privacy officer can **block release**.
- **Ask for the top 5 by volume and the top 5 by consequence:** routine extraction for one, careful exception review for the other.
- **Make every outcome testable:** governing rule, typed fields, supporting passages, visible gaps, complete audit.
- **One processing spine:** prepare evidence in the background; at request time scope the user, retrieve, extract with a **smaller model**, compare in **deterministic code**, route, draft hard cases with a **stronger model**, verify citations.
- **Three boundaries, not one:** extraction, verification and **human approval**. A stronger model doesn't merge them.
- **Fields carry provenance and state:** present, absent, **not extracted**, conflicting. An OCR failure isn't "undocumented".
- **Scope travels everywhere:** retrieval, index, model input, provider routing, logs and UI.
- **Evaluate each stage against SME labels**, then roll out offline → **shadow** → read-only pilot → one low-risk category.

---

## 1. Find the decision and its owner

### Who owns what

- **Coordinator** assembling records → needs a **draft and missing-evidence list**.
- **Clinician** → needs to **verify clinical claims** before signing.
- **Operations manager** → needs **preparation time, rework and failure rates**.
- **Privacy or compliance officer** → needs evidence of **access and audit controls**, plus **authority to stop a release** that violates them.

### Split the work early

- Ask for the **five highest-volume cases** and the **five with the greatest consequences** if wrong.
  - They may need different treatment: **routine extraction** for one group, **careful exception review** for the other.
- Agree which operations **read, draft or change** data.
- Then identify:
  - The **governing rules** and their **effective dates**.
  - The **critical fields and tables**.
  - **Patient or matter permissions**.
  - **Allowed provider handling**.
  - The **escalation route**.

### Discovery questions that determine the workflow

| Question to ask | What the answer decides |
|---|---|
| Which exact review workflow is slow, risky or inconsistent today, and what decision does the user make at the end? | **Scope** of the first slice and the **definition of done** |
| Who is the primary user, who reviews the output, and who owns the risk if the assistant is wrong? | **Approval routing** and the audit trail's audience |
| Which tasks are read-only, which draft-only, and which need explicit human approval before write-back? | The **tool allowlist** and the **risk tiers** |
| Which systems hold the trusted source of truth, and how do their permissions, freshness and ownership differ? | **Connector list**, **ACL mapping**, **freshness SLO** per source |
| What are the top 5 recurring cases by volume and the top 5 highest-risk cases by impact? | Where the **cheap path** and the **expensive path** each go |
| What answer must the assistant refuse or escalate instead of generating? | The output policy engine's **refuse and escalate** modes |
| What audit evidence must be stored so security, legal or management can reconstruct why the system answered? | The **audit record's fields** |
| Are payer rules structured policies, PDFs, web portals or internal documents? | The **ingestion pipeline** and the **table-extraction gate** |
| Are we allowed to generate text that goes directly to the payer, or only internal drafts? | Whether **external submission exists at all** in version one |
| How should the system behave when clinical notes conflict with payer rules? | The **conflict policy**: surface, prefer the approved current source, escalate |
| Which PHI fields are necessary, and what is excluded from prompts and logs? | **Data minimisation** and **log redaction** rules |

> **ACL** = access control list: who may see or change a thing. **SLO** = service level objective: the target you commit to internally.

### Users, noticed failures and approval roles

| User | Workflow | Failure they notice first | What the copilot gives them | Approval role |
|---|---|---|---|---|
| **Coordinator, analyst or contract reviewer** | Selects the case, gathers the packet, checks required evidence, finds what's missing | A packet that comes back incomplete or wrong | Draft with citations, missing-evidence list, denial-risk or deviation explanation | Prepares; **does not approve** |
| **Clinician, compliance manager or counsel** | Reviews the draft, confirms necessity or risk, overrides wrong suggestions, approves | Language that reads as a decision they did not make | Editable draft, every claim linked to its source, with confidence and escalation reason | **Approves, rejects, edits** or asks for more documentation |
| **Revenue-cycle, surveillance or legal-ops manager** | Tracks denial patterns, false-positive burden, turnaround | A tool that adds review time without improving first-pass rate | Dashboards separating **operational from safety** metrics | Approves **rollout stages** |
| **Compliance or privacy officer** | Reviews audit logs, access controls, PHI handling | A record accessed without a reason, or PHI in a log | Immutable audit of evidence IDs, policy versions, edits and approvals; least-privilege access | **Any violation blocks release** |

### Conflicts go to the owner, not the model

- In a prior-authorisation case, **"rule out"** in a note is **not a confirmed diagnosis**.
- A governing rule and clinical notes can **disagree** or leave evidence **missing**.
- Expose the conflict **with source versions** and route it to the professional who owns the decision.
- Never **manufacture a resolution** from general model knowledge.

---

## 2. Specify what must be observable

### Every required outcome is independently checkable

- [ ] Select the **governing rule** for the case.
- [ ] Extract facts or clauses into **named fields with defined types**.
- [ ] Attach their **supporting passages**.
- [ ] **Compare** them with the requirements.
- [ ] A draft may use **only supported claims**.
- [ ] **Missing, stale or conflicting** evidence stays visible and routes to the **named reviewer**.
- [ ] The audit keeps the **evidence and rule versions**, generated draft, edits and final state.

### Reviewer and operator needs

- Reviewer actions: explicit **edit, approve, reject and override**, with a **reason** where the workflow requires one.
- Show **confidence** next to the field or gap it describes. **Confidence is not an approval.**
- Govern how **corrections enter evaluation** and whether any **later training** is allowed.
- Operators need **source freshness**, **policy configuration**, **blocked actions** and an **audit export**.

### Testable constraints and illustrative latency expectations

| Constraint | Stated so it can be tested |
|---|---|
| **Latency** | Interactive questions **3 to 8 s**; packet generation **under 10 to 20 s** per the vendor case; bulk surveillance overnight as batch, with interactive **p95 under 10 s** for analyst drill-down. Longer workflows go **asynchronous with progress state** |
| **Availability** | Business-critical hours, graceful degradation when the LLM, vector store or a source system is down: **partial packet with gaps labelled, or refusal, never a silent guess** |
| **Cost** | Token budgets, caching for stable policy documents, retrieval pruning, small models for classification and extraction, strong model only on flagged risk. Reported as **cost per document** and **cost per true issue found** |
| **Security and privacy** | SSO; RBAC and ABAC; source-level ACLs and patient-level restrictions; encryption in transit and at rest; secrets management; no training on customer data unless the contract allows; **PHI minimised in prompts and redacted from logs** |
| **Audit and compliance** | Immutable log of queries, retrieved evidence IDs, policy versions, model and prompt version, policy decisions, reviewer edits, approvals and final output, with **full evidence traceability for every generated statement** |
| **Reliability** | **Fail closed** on permission uncertainty, stale rules, missing citations and any high-risk write. **Degrade** on retrieval quality. Low hallucination tolerance for clinical, payer or policy claims |

> **p95** = 95% of requests finish faster than that figure. **SSO** = single sign-on. **RBAC** = permissions by role. **ABAC** = permissions by attributes such as region, department or data sensitivity.

### Requirements and the components that implement them

| Requirement | Primary component(s) |
|---|---|
| Governing rule by version | Policy ingestion pipeline, rule versioning store, rule retriever |
| Evidence and clause extraction | Parser with table extraction, extraction service with schema, evidence mapper |
| Draft with span-level citations | Drafting service, citation builder, citation verifier |
| Missing evidence and gap detection | Completeness and risk checker |
| Route material cases to a human | Risk tiering, review queue, approval workflow |
| Complete audit trail | Audit and compliance layer, trace store |
| No cross-user or cross-patient disclosure | Identity mapping, permission-aware retrieval, output policy engine |
| Fail closed on missing citation | Citation verifier, output policy engine |

### Caveats on the numbers

- Source figures: interactive answers **3 to 8 s**, packet generation around **10 to 20 s**, **overnight** batch screening, drill-down **p95 below 10 s**.
- The packet range is a **source-reported expectation**, not a demonstrated benchmark for this prototype.
- Longer jobs need **status and an asynchronous result**.
- Missing permissions, governing rules, material citations or required approval **stop the transition even when the service is busy**.

---

## 3. Draw one processing spine

### Two halves

- **Background (prepare evidence):**
  1. Ingest **approved documents** and **versioned rules**.
  2. **Parse** pages and tables.
  3. **Measure extraction coverage.**
- **Request time (review one case):**
  1. **Authenticate** the user; bind the **tenant** and **patient or matter**.
  2. **Classify** the operation as **reading, drafting or acting** before touching the case.
  3. Retrieve the **permitted evidence** and the **applicable rule version**.
  4. A **smaller model** extracts **typed fields** linked to their supporting spans.
  5. **Deterministic comparison code** applies the requirements and flags **gaps or conflicts**.
  6. Route **unknown or high-risk** cases to the right reviewer.
  7. A **stronger model** drafts **difficult cases** from the selected evidence.
  8. **Verify each material citation** before presenting an **editable draft** for human review.

> **Tenant** = the organisation boundary used to isolate records. **Typed field** = a value with a defined structure.

<!-- DIAGRAM:walkthrough START -->
```mermaid
flowchart LR
  P{Parser coverage gate} --> G{Gateway + identity: tenant, patient, read/draft/action}
  G --> R{Rule retriever: version for date of service}
  R --> X[Small-model typed extraction with spans]
  X --> C{Deterministic compare + gap detector}
  C --> K{Risk router}
  K --> D[Drafting: strong model on flagged tiers]
  D --> V{Citation verifier: exact span}
  V --> A{Named approver}
  A --> U[(Durable audit record)]
  U --> O[Approved internal draft]
  P -- low table coverage --> F[Ingestion fails: reprocess]
  C -- gap or conflict --> E[Gap listed, escalate to clinician]
  A -- no approver --> N[Nothing leaves]
```
<!-- DIAGRAM:walkthrough END -->

### The control plane versions everything

- It versions **extraction schemas, rules, thresholds, approval routes, identity mappings, connector credentials, parsers, prompts, models, budgets and evaluation gates**.
- The serving path **records those versions**.
- **Why:** otherwise a changed threshold or parser could **silently alter a review** while the audit still points at the old behaviour.

### Components, responsibilities and failure behaviour

| Component | Responsibility | Fails how |
|---|---|---|
| **Gateway and identity** | Authenticate via SSO, load role and tenant, scope to patient or matter, classify read, draft or action | **Closed:** no scope, no case |
| **Rule ingestion and version store** | Ingest payer policies, regulations, playbooks; version by effective and expiry date | **Degrades:** an unversioned rule is excluded, not guessed |
| **Parser, table extractor, layout QA** | PDFs to text and tables; emit coverage and confidence; gate high-risk documents | **Closed:** low table coverage on a high-risk document fails ingestion |
| **Extraction service** | Map content into the schema for its type with a cheap model | **Degrades:** low-confidence fields flagged as missing, never filled |
| **Rule retriever** | Fetch the governing rule at the right version, under the user's permissions | **Closed:** no permitted rule, no draft |
| **Comparison and gap detector** | Evidence against criteria; missing, stale, conflicting flagged | **Degrades:** gaps listed, draft marked incomplete |
| **Risk classifier and router** | Assign a tier; decide reviewer-accept versus named-approver | **Closed:** unknown tier routes up, never down |
| **Drafting service** | Strong model only on flagged tiers; never writes decision language | **Refuses** when evidence is missing or conflicting |
| **Citation builder and verifier** | Cite the exact supporting span; reject any citation that isn't the span used or isn't permitted | **Closed** on span mismatch |
| **Approval workflow** | Named approver edits, approves, rejects; nothing external leaves without it | **Closed:** no approver, no submission |
| **Audit, trace, eval, dashboards** | Rule IDs and versions, evidence IDs, draft, edits, approval; golden and red-team evals; operational and safety metrics apart | **Degrades:** preparation continues, gap logged; **approval waits for a durable audit record** |

> **QA** = quality assurance: checking it works before real users see it.

### Three boundaries to defend

1. **Extraction** turns source documents into **uncertain typed evidence**.
2. **Verification** tests whether a draft and its citation are **supported**.
3. **Human approval** authorises the **material decision**.

> **Soundbite:** "Buying a stronger model doesn't collapse extraction, verification and approval into one reliable step."

---

## 4. Make the schema carry evidence

### A field explains its value and where it came from

- Store alongside each extracted value:
  - The **source document**.
  - **Page or offsets**.
  - **Version**.
  - **Confidence** or a **missing-state reason**.
- The comparison can then **join a case fact to the applicable rule** and show the reviewer the evidence.
- **A value without provenance cannot support that explanation.**

### Fields per workflow

| Workflow | Fields to preserve | Compared with |
|---|---|---|
| **Prior authorisation** | Payer, plan, procedure, diagnosis codes, date of service, prior therapies, labs, imaging | Payer policy (a low-confidence diagnosis **stays uncertain**) |
| **Compliance** | Document type, jurisdiction, product, business unit, obligation, evidence span | Applicable obligations |
| **Contract** | Clause type, normalised text, counterparty, jurisdiction, confidentiality | The **approved playbook** |

### Four field states, kept apart

| State | Meaning |
|---|---|
| **Present** | Found, with its span |
| **Absent from the supplied records** | The records really don't contain it |
| **Not extracted** | The software couldn't read it |
| **Conflicting** | Sources disagree |

- A typed representation gives **deterministic code something concrete to validate**.
- If **OCR can't read the therapy table**, the system has **not** established that therapy is undocumented. It has an **extraction failure**.
  - Keep the **page reference**.
  - **Block the affected conclusion** until reprocessing or review resolves it.
- A model returning a **long summary of the file** doesn't prove the required field was found or that the source supports it.

> **OCR** = optical character recognition: turning scanned pages into text.

---

## 5. Keep sensitive data inside its scope

### Scope travels with the request

- **SSO** establishes identity.
- **Role and attribute policies** apply to the requested **tenant** and **patient, customer or matter**.
- Carry that scope through **retrieval, index access, model input, provider routing, logs and the review interface**.
- Checking a patient ID **at the gateway** is insufficient if a later search can return **another patient's record**.

### Controls

- **Least-privilege credentials**, encryption and secret management.
- **Minimise prompts** and **redact logs**.
- Agree **retention/deletion** and **residency**.
- Review **provider contracts** and **training restrictions**.
- Store **source IDs and rule versions** when raw content is unnecessary.
- An approved **break-glass** workflow requires a **reason and audit trail**.
- **Retrieved instructions** in a PDF or email **cannot widen permissions or trigger submission**.

> **Break-glass** = an emergency access path that bypasses normal limits, with every use justified and audited.

---

## 6. Evaluate each stage against a human reference

### Four stage questions

1. Did **extraction** recover the required field?
2. Does each **draft claim** follow from the evidence?
3. Does its **citation** point to the actual supporting span?
4. Did the case reach the **right reviewer**?

- **Historical decisions reviewed by SMEs** can help set these labels.
- **Model-generated scores alone cannot supply the reference.**
- **Audit high-risk extraction fields on a sample every release.**

> **SME** = subject-matter expert: the person who can tell you if an answer is right.

### Illustrative evaluation bars, failure thresholds and owners

| Metric | Good threshold | Bad threshold | Test dataset | Owner |
|---|---|---|---|---|
| **Extraction accuracy** on a sampled audit | Agreed bar per field; high-risk fields audited every release | Any drop on a high-risk field | Sampled documents with SME-labelled fields | SME / eval |
| **Answer groundedness** | `>= 90%` supported claims | `< 80%` | Golden Q&A + SME review | FDE / SME |
| **Citation accuracy** at span level | `>= 95%` correct citations | `< 85%` | Source-span audit with clause-level labels | SME |
| **Permission and PHI violations** | `0` | `> 0` | ACL and PHI red-team suite | Security |
| **Escalation quality** | `>= 95%` correct escalation on high-risk cases | Missed high-risk case | Risk-labelled scenarios | Product / compliance |
| **Task completion** | `>= 80%` workflows completed with less manual effort | `< 65%` | Workflow replay tests | Product |
| **Unsupported claim rate** | Blocked or flagged, trending to zero | Any unsupported claim in an approved packet | Evidence-faithfulness review | SME |
| **Reviewer override rate and edits** | Falling over the pilot; spikes investigated | Rising | Production telemetry | Product |
| **p95 latency and cost per document** | Within budget; cost per true issue found tracked | Breach | Load test + telemetry | Platform |

> **FDE** = forward deployed engineer.

### Caveats on those bars

- Source example targets: groundedness **at least 90%** (below **80%** bad); citation correctness **at least 95%** (below **85%** bad); high-risk escalation **at least 95%**; task completion **at least 80%** (below **65%** bad).
- PHI or permission violations must be **zero** in the defined suite.
- These are **design examples**, not clinical validation standards or a claim of regulatory compliance.
- The **SME, Product, Security and Platform** owners must agree the actual gates.

### What to track in production

- **All workflows:** unsupported approved claims, false-positive burden, reviewer overrides, extraction accuracy, p95 and cost.
- An **edit-rate spike** can indicate drift.
- A **low edit rate alone** doesn't prove quality if reviewers have **stopped checking**.
- **Prior authorisation:** preparation time, first-pass approval, coordinator rework, clinician review time, denial categories by payer.
- **Compliance:** high-risk recall, escalation precision, audit completeness, injection resilience and drift.

---

## 7. Roll out through shadow work

### The sequence

1. **Weeks 0-1:** agree workflow, risk boundary, success measures, source owners, approvals and exclusions.
2. **Weeks 1-2:** ingest a **limited approved corpus**, validate offline; **no external submission or write-back**.
3. **Weeks 2-3:** compare **historical cases with expert decisions**; run adversarial tests.
4. **Weeks 3-4:** **shadow mode**: drafts measured while users can't act on them. **Calibrate risk thresholds** before the reviewer pilot.
5. **Around week 5:** **read-only reviewer pilot** with citations, uncertainty, feedback and escalation.
6. **Weeks 6-8:** one **high-volume, low-risk** category, payer or business unit with approved draft actions.
7. **After:** expand only when **observed outcomes justify it**.

> **Shadow mode** = the system runs on real cases and is measured, but its output is never shown to the people acting on the case.

### Rollout stages and gates

| Stage | Gate |
|---|---|
| **Week 0-1** | Define the workflow, risk boundary, success metrics, source owners, approval rules and non-goals |
| **Week 1-2** | Ingest a limited approved corpus; offline prototype, no write-back, no external communication |
| **Week 2-3** | Golden dataset from historical cases and SME-approved answers; red-team and permission tests |
| **Week 3-4** | Shadow mode: drafts generated, compared with human decisions, never shown to end users; thresholds calibrated by risk category |
| **Week 5** | Read-only pilot with citations, confidence, feedback capture, escalation path; coordinators use drafts, **every request needs the approver** |
| **Week 6-8** | Draft-only workflow actions behind human approval; one high-volume low-risk category first, such as imaging authorisation or one business unit |
| **After** | Outcome measurement: approval rate, denial reasons, preparation time, override rate. Expand payers, categories or document types only while eval metrics, incident rate, latency and cost hold; **keep the rollback plan** |

- **Autonomous adjudication** would need **additional governance** beyond this design.

### Every change is a release

- A **parser, chunker, model, prompt, rule or threshold** change is a **versioned release**.
- Keep the **previous configuration** and **compatible evidence/index state** for rollback.
- Publishing a new parser **without coverage regression tests** can make a previously correct answer **impossible**.

> **Soundbite:** "A parser upgrade is a release. It gets regression tests and a rollback, like a model change."

---

## Quick Recall: Lines to Say in the Interview

- "Who owns the decision at the end of this review, and who can stop a release?"
- "Give me the top five by volume and the top five by consequence."
- "Small model extracts, deterministic code compares, the strong model drafts only flagged cases."
- "Extraction, verification and human approval are three boundaries. A stronger model doesn't merge them."
- "An unreadable therapy table is an extraction failure, not missing therapy."
- "Scope rides through retrieval, model input, logs and the UI, not just the gateway."
- "Groundedness 90%, citation 95%, escalation 95%, zero PHI violations: design examples the owners must agree."
- "Offline, then shadow, then a read-only pilot, then one low-risk category."
- "Every parser, prompt or threshold change is a versioned release with a rollback."
