# Sales Copilot — Design Walkthrough (Interview Format)

> **The one-line goal:** a fast, rep-scoped brief that cites every fact, blocks every unapproved claim and writes to the CRM only after a previewed approval.

## 30-Second Cheat Sheet

- **Start from the workflow, not the model:** the pre-meeting hour, with **five outputs** on three sides of the risk boundary (read, draft, write).
- **Testable constraints:** interactive asks in **3 to 8 seconds**, **zero permission violations**, **90%** supported claims.
- **Source authority:** seven sources, each with its own **owner, freshness and permission model**. No usable ACL means **not indexed**.
- **Three lanes:** **precompute** (slow, scheduled), **interactive ask** (reads the snapshot) and **gated write-back**.
- **Snapshot rule:** build it **as the rep**, cache on **account + permission signature**, **recheck access when serving**. A snapshot never grants access.
- **Routing:** counts and IDs go to **fixed, reviewed CRM operations**; prose goes to **hybrid search**; cross-deal questions use **both**.
- **Claims:** every outbound claim traces to **`Playbook.approved_claims`**. The verifier **blocks, never warns**.
- **Writes:** propose → **preview exact fields** → policy check → **human approval** → idempotent gateway → CRM receipt → audit.
- **Evaluation:** **critical slices gate on their own**; 96.7% on 120 cases once hid 83.3% on six regulated-claim cases.

> **Opening line to say out loud:** "I'll start from the pre-meeting workflow and separate reading, drafting and writing. I'll make the brief fast by precomputing it as the rep, then recheck their permissions at serve time. Any customer-facing claim must be approved and cited; any CRM write must be previewed and approved."

---

## 1. Name the workflow and who can approve its consequences

### Start with the workflow

- Which sales task is **slow, risky or inconsistent** today?
- Who **decides** at the end of it?
- Which risk **can't be automated**?
- A copilot that saves ten minutes and sends **one unapproved claim** has lost more than it saved.
  - So name the **risk boundary** before drawing the first box.

### Five outputs, three risk tiers

| Output | Risk tier | What the rep may do with it |
|---|---|---|
| **Account summary, opportunity risks** | Read-only assistance | Read it; nothing leaves the system |
| **Discovery questions, email drafts** | Draft-only | Edit and send it themselves; the copilot **never sends** |
| **CRM update suggestions** | Approved write-back | **Preview the exact fields** and approve before anything is written |

### Three answers to the same prompt

| Tier | What it does | Why it falls short / wins |
|---|---|---|
| **Weak** | Connect documents to a vector database, LLM answers questions, add a chat interface | Ignores workflow, permission boundaries, source freshness, evaluation, human approval and monitoring |
| **Average** | RAG over company data, add citations, test with sample questions | Never separates low-risk assistance from high-risk actions; no data model, no permission checks, no rollout gates. Citations still leave a territory change or an unapproved security claim unsafe |
| **Strong** | Map workflow and risk boundary first, then a permission-aware system | Ingest approved sources with metadata, freshness and ACLs; filter by permission **before** generation; hybrid retrieval; cited answers; show uncertainty and missing evidence; route risky actions to human approval. Prove it with golden cases, permission red-team tests, groundedness and citation metrics, latency and cost budgets, and a staged rollout from offline prototype to approved write-back |

> **RAG** = retrieval-augmented generation: retrieve documents and pass them to the model as context. **ACL** = access control list: the per-record list of who may read it.

- The difference between the tiers is entirely in **what gets framed before the architecture**.

### Questions that set the boundary

| Question to ask | What it is really asking | What the answer decides |
|---|---|---|
| What exact sales workflow is slow, risky or inconsistent, and what decision ends it? | Is this "prep me for the Acme call in 20 minutes", and does the brief change what they say? | The first workflow, the five outputs, each output's risk side, the success metric |
| Who is the primary user, who reviews, who owns the risk if it's wrong? | If the email claims a certification we don't have, who's blamed: rep, sales ops or legal? | Approver for drafts and CRM writes, who audits, escalation, the trace store's audience |
| Which tasks are read-only, draft-only, or need approval before write-back? | Can it show CRM facts, only draft an email, or update the opportunity after a click? | Tool allowlist, approval gate, what v1 may write |
| Which systems hold the trusted source of truth; how do permissions, freshness and ownership differ? | Can a rep see a peer's deal in another territory? Is last quarter's usage still "current"? | Connector map, permission model per source, structured vs semantic route, snapshot freshness |
| Top five recurring cases by volume, top five highest-risk by impact? | Only the full design asks this; it separates frequent asks from consequential ones | Which requests get a deterministic route and which need the agent |
| Which claims, prices, discounts or customer references are approved for external use? | Can the draft promise 20% off, or only prices from the approved sheet? | The claim verifier and which pricing policy version is live |
| What must the assistant refuse or escalate instead of generating? | No contract: invent a renewal date, or say we don't know? | Abstain, mark stale or fall back; refuse pricing promises, unapproved claims, unsourced competitor facts |
| What does a successful 30-day pilot prove: handling time, accuracy, compliance, escalations or satisfaction? | After a month, did prep get faster without fake claims going out? | Success metrics agreed at intake: accuracy, prep time, adoption, claim safety, outcomes |
| What audit evidence must exist so security, legal or management can reconstruct an answer? | If legal asks why the email mentioned HIPAA, can we show source, permission check and approver? | Audit log schema: evidence IDs, versions, permission checks, draft approval, write receipt |

- **Answers missing? Choose the safe default:**
  - Keep the first release **read-only**.
  - Restrict sources to **approved accounts**.
  - Treat external drafts and CRM writes as **gated**.
- These choices determine the system **more than any model preference**.

### Map the people before the boxes

| User | Workflow | Failure they notice first | What the copilot gives them | Approval needed |
|---|---|---|---|---|
| **Account executive** | Prepares for the meeting; asks for summary, risks, questions, drafts, CRM updates | A wrong or invented account fact | Cited brief, risk list grounded in CRM fields, drafts from approved messaging | None for read-only; every draft theirs to send; every CRM write previewed |
| **Sales manager / reviewer** | Reviews pipeline hygiene and outbound claims | A polished draft with an unsupported claim | Claim-level flags, escalation reasons, pipeline updates as proposals | Approves high-risk drafts and writes above the threshold |
| **Admin / security** | Owns CRM permissions, connector credentials, audit export | A rep seeing an account outside their territory | Permission-aware retrieval, connector registry, immutable audit | Signs off each source and each write tool |
| **Executive sponsor** | Tracks adoption and time saved | A tool nobody opens before meetings | Prep-time reduction, adoption, conversion and meeting-quality metrics | Approves rollout stages |

### The practice-set version of the prompt

- Described by the source as a **likely OpenAI-style case, not an official question**. It asks for account briefs.
- **What to explore, and where each lands:**

| Explore item | Lands in |
|---|---|
| CRM, email, product-usage, support and public-data integrations; entity resolution | Step 3 (sources) |
| Permission boundaries | Step 5 and the permissions deep dive |
| Citation and personalisation | Step 7 (claims) |
| Seller adoption and time saved | Step 8 (evaluation) |
| Freshness and source prioritisation; provenance; human review | Also on the list; the source doesn't assign them a single step |

### Neighbouring cases that reuse this design

All keep the **same three-lane design** and shift the weight.

| Related case | What changes from this case |
|---|---|
| **Account-research assistant question** | Broader CRM, email, usage, support and public-source integration; entity resolution; seller adoption and time saved |
| **Slow agentic CRM assistant** | Serial tool calls and agent steps likely dominate (**confirm in traces**); precompute, cache, parallelise reads, bound the graph. See the latency pivot in the deep dives |
| **Sales email model-regression incident** | Claim-level release gates, online unsupported-claim monitoring and block-mode enforcement dominate. See the regression incident in the deep dives |

---

## 2. Set constraints the customer can test

### Preference vs constraint

- **Preference:** "Make the brief accurate."
- **Constraint:** "**90 percent** of claims supported by cited evidence, **zero** permission violations."
- Only the second **changes the architecture**.

### MoSCoW split (must, should, could, won't)

**Must-haves (the launch gate):**

1. Support the core workflow: summary, risks, discovery questions, email drafts, CRM update suggestions, **in that order of risk**.
2. Return **grounded answers with citations** to approved source systems; never state an unsupported claim confidently.
3. Apply **user, role, tenant, region and sensitivity** permissions **before retrieval and again before final generation**.
4. Keep **every write tool behind a preview and a human approval**.

**Should-haves (first usable version):**

- Show **confidence, missing evidence and the escalation reason** when uncertain or policy risk is high.
- Collect user feedback and reviewer corrections **for evaluation**, never for training without governance.
- Give admins control over source inclusion, freshness, policy rules, blocked actions and audit export.
- **Precompute the account snapshot** before the meeting so the interactive path stays fast.

**Can wait:** personalisation by segment and playbook, public-data enrichment, conversion attribution.

### Non-goals (stop the CRM-replacement sprawl)

The copilot will **not**:

- send email on the rep's behalf;
- write to the CRM without a previewed and approved draft;
- quote prices or discounts outside the approved policy;
- **score or rank leads** (biased lead scoring is a named red-team risk);
- read accounts outside the rep's territory or role;
- keep long-term memory of a customer beyond the CRM record.

### Operating constraints, stated so a test can fail them

| Constraint | Stated so it can be tested |
|---|---|
| **Latency** | Interactive answers in **3 to 8 seconds** for normal questions (this design). Longer workflows go **asynchronous with progress state**. The brief is precomputed, so the ask reads a snapshot instead of fanning out to the CRM |
| **Availability** | Business-critical selling hours. Degrade gracefully if the LLM, vector store or CRM is down: serve the last snapshot **with a staleness label**, or refuse |
| **Cost** | Token budgets, caching of stable documents, retrieval pruning, small models for classification, expensive reasoning only where risk justifies it. Reported as **cost per workflow** |
| **Security and privacy** | SSO, RBAC and ABAC, source-level ACLs, encryption in transit and at rest, secrets management, **no training on customer data** unless the contract allows it |
| **Audit and compliance** | Immutable logs of queries, retrieved evidence, model version, policy decisions, approvals and final output |
| **Reliability** | **Fail closed** on permission uncertainty, stale data, missing citations and high-risk write actions |

> **SSO** = single sign-on, where the user's identity comes from. **RBAC** = permissions by role. **ABAC** = permissions by attributes (region, department, sensitivity), finer-grained than RBAC.

### Every requirement needs an owner

| Requirement | Primary component(s) |
|---|---|
| Five outputs by risk order | Intent router, snapshot service, draft generator, CRM write proposer |
| Grounded answers with citations | Approved-claims retriever, evidence selector, citation builder, claim verifier |
| Permissions before retrieval and before generation | Identity gateway, CRM permission mirror, ABAC pre-filter, policy post-check |
| Write tools behind preview and approval | Tool gateway, allowlist, draft store with approval status, idempotency keys |
| Confidence and escalation shown | Grader, output policy engine |
| Feedback for evaluation only | Feedback store separated from ground truth, SME approval step |
| Admin controls and audit export | Control plane, audit log |
| Precomputed snapshot | Scheduled snapshot job, snapshot cache keyed on account and rep permission signature |

- A requirement with **no component** won't survive the first busy sprint.

### Read the latency row closely

- **3 to 8 seconds** is reachable **only because** the brief is precomputed and the ask reads a snapshot.
- Long work returns **progress asynchronously**.
- During selling hours an outage may fall back to a **previously authorised snapshot with a staleness label**, never to an answer built on **uncertain access**.
- Security also covers **tenant and region** constraints and **scoped secrets**.
- The audit record reaches **all the way to the write receipt**.

> **Spoken answer:** "Functionally, I prep a permission-scoped brief, cite facts, block unapproved claims and preview CRM writes. Non-functionally, 3 to 8 second asks, recheck access at serve time, and never let a snapshot outlive a territory change."

---

## 3. Map each source's authority and permission model

### What the source gives you

- The answer key names **seven sources**. It **doesn't say how each is permissioned**, and that's exactly what an interviewer probes.
- The **permission column** is added by the source's full design.
- The **freshness column** is its working assumption for a typical setup, **not a vendor figure**.

### Who owns which truth

- **CRM:** account and opportunity truth.
- **Calls:** what participants said.
- **Mailbox:** belongs to the mailbox owner unless delegation is explicit.
- **Product marketing:** approved feature descriptions.
- **Deal desk:** versioned pricing.
- **Support:** account-scoped escalations.
- **Analytics:** usage, ROI pilots and renewals.

### The source map

| Data source | Format | Owner | Freshness | Permission model (added) | Risk |
|---|---|---|---|---|---|
| **CRM (Salesforce / HubSpot)** | Accounts, opportunities, contacts, activities, notes | Sales operations | Minutes; change events + nightly reconciliation | Org-wide defaults, owner, role hierarchy, territory, sharing rules; field-level security on amount and other restricted fields | Rep sees a peer's territory; forecast fields leak; stale stage after a close |
| **Call transcripts (Gong / Zoom)** | Transcript text, participants, timestamps | Sales enablement | Hours after the call | Participant and manager access; recording consent by region | PII and customer confidences; prompt injection in what a customer said |
| **Email and calendar** | Threads, invites, attendees | Individual mailbox owner | Real time | Mailbox owner only; delegated access explicit | Reading another rep's mailbox; injection in inbound mail |
| **Product docs** | Pages, PDFs | Product marketing | Days | Internal, some partner-tier | Superseded features; internal roadmap leaking into drafts |
| **Pricing and discount policy** | Policy docs, approval matrices | Deal desk | Weeks; versioned | Internal; regional variants | Disallowed pricing promises; stale discount thresholds |
| **Support history** | Tickets, escalations | Support | Minutes | Account-scoped; tenant-scoped in multi-tenant support | Cross-account leakage; severity fields mis-summarised |
| **Data warehouse** | Usage metrics, ROI pilots, renewals | Analytics | Daily | Row-level by account and role; internal-only pilot results | Internal-only ROI numbers used as external claims (**the incident**) |

> **PII** = personally identifiable information. **ROI** = return on investment.

- **The incident starts in the risk column:** an internal-only ROI number from the warehouse ends up in an external draft.
  - Internal data isn't wrong. It just isn't **approved to leave the building**.

### Integration assumptions (say them aloud)

- Every source record has a **stable ID, owner metadata, last-updated timestamp and access-control metadata**.
- A source **without ACL metadata is excluded** from production retrieval until it's mapped.
- **Embeddings never decide permissions.** Metadata filters do, backed by source-system authorisation checks for sensitive records.
- Freshness varies, so an answer shows a **stale-source warning** when a record is older than the approved threshold.

### Entity resolution and feedback

- Map entities across CRM, calls, support and warehouse so one account has **one stable reference**.
- Preserve **source IDs and timestamps** in the evidence.
- An **ambiguous match is a gap to resolve**, never a reason to merge two customer histories.
  - Entity resolution is a practice-prompt explore item; this handling is an **editorial addition**.
- **User feedback is stored apart from ground truth.** A correction becomes evaluation data only after an **SME approves** it, and never becomes training data automatically.

> **SME** = subject-matter expert: the person who can tell you whether an answer is right.

### The two records that carry the safety story

- **`Playbook.approved_claims`:** the **only** place an outbound claim may come from.
- **`Draft.approval_status`:** the gate **every write** passes through.
- The full record list is in the records deep dive.

---

## 4. Separate precompute, interactive questions and write-back

### The organising split

- **Control plane:** versioned configuration and policy.
- **Data plane:** moves records and answers, in three lanes:
  1. **Precompute:** slow and scheduled.
  2. **Interactive ask:** reads what precompute produced.
  3. **Write-back:** a third, gated lane.
- Precompute and ask **must never share a hot path**.

### The compact diagram (draw this first)

Read it top to bottom as three bands.

- **Precompute:** sources → connectors + ACL mirror (**no usable ACL → exclude the source**) → structured data + hybrid index → calendar trigger builds the snapshot **as the rep** → account + permission-signature cache.
- **Ask:** rep → SSO, role, territory and stage → route → fetch authorised evidence → **fresh permission post-check + redaction** → LLM copilot → **claims approved and cited?** → answer or refuse.
- **Write-back:** proposed CRM update → preview exact fields → **rep approves** → allowlisted idempotent tool gateway → CRM, or discard and log.
- **CRM sharing** and the **approved-claims policy** feed the checks.

<!-- DIAGRAM:walkthrough START -->
```mermaid
flowchart LR
  R[Rep asks] --> S{SSO, role, territory, stage}
  S -- no identity --> X[Refuse]
  S --> RT[Intent router]
  RT -- summary / risks --> SN[Snapshot cache]
  RT -- count or record --> ST[Fixed CRM operations]
  RT -- prose --> HY[Hybrid index]
  SN --> P{ABAC post-check + redaction}
  ST --> P
  HY --> P
  P -- access gone --> X
  P --> L[LLM copilot: cited brief or draft]
  L --> V{Claim + citation verifier}
  V -- unapproved claim --> B[Block and escalate]
  V --> A[Answer or draft to rep]
  L --> W[Proposed CRM update]
  W --> PV{Preview + policy check}
  PV --> AP{Rep approves?}
  AP -- no --> D[Discard and log]
  AP -- yes --> G[Idempotent tool gateway]
  G --> C[CRM receipt + audit]
```
<!-- DIAGRAM:walkthrough END -->

### Trace one request in seven steps

1. **Prepare authorised data.** Connect the CRM and other sources, mirror their ACLs, **exclude** any source whose permissions can't be represented (the "No usable ACL" branch).
2. **Precompute a rep-scoped snapshot.** Keep structured facts and searchable prose. A calendar trigger builds the meeting snapshot **as the rep** and caches it with a **permission signature**.
3. **Resolve the current rep context.** At question time, check SSO identity, role, territory and deal stage.
4. **Route and fetch.** Deterministic snapshot, structured lookup or prose routes for common asks; a **bounded agent** only for ambiguous multi-step asks.
5. **Recheck access.** Fresh permission checks and field redaction **before** using cached or live evidence. **A snapshot never grants access.**
6. **Ground and verify.** The LLM copilot builds the brief, risks, questions or draft from authorised evidence. Citations and claims are verified; on failure the system **refuses and escalates**.
7. **Control CRM write-back.** Preview the exact fields, require the rep's approval, send approved updates through the **allowlisted, idempotent** tool gateway. Rejected changes are **discarded and logged**.

> **Permission signature** = a compact fingerprint of the rep's current role, territory and sharing grants.

### The model's role is deliberately narrow

- The **LLM copilot** summarises and drafts from permission-checked evidence.
- A **bounded agent** can coordinate ambiguous next steps.
- Common CRM **counts and lookups** stay on reviewed deterministic routes.
- The model **can't approve an external claim** or **write to the CRM**.

### Each lane at full detail

**Precompute lane**

- CRM, transcripts, email, calendar, docs, pricing, support and warehouse → **change events and nightly reconciliation** → connectors and normalisation → **ACL and territory mirror**.
  - **No usable ACL → refuse.**
- Records split: prose → chunk and embed → **keyword and vector indexes**; CRM fields → **structured CRM store**.
- Calendar trigger → snapshot **as the rep** (summary, risks, last interactions, approved claims) → cached by **account + rep permission signature**.
- **Two details that matter later:**
  - Prose and CRM fields land in **different stores**, which makes routing possible.
  - The mirror **refuses a source outright** when it can't represent its permissions, instead of indexing it and hoping a later filter catches it.

**Ask lane**

- Rep → SSO → resolve role, territory and deal stage → route (summary, risk, draft or update) → fetch snapshot, structured facts or hybrid evidence → **ABAC post-check and redaction** → reason from CRM facts and playbook → generate cited brief, questions or draft → **verify claim, citation and output policy**.
  - **Unsupported or unapproved claim → refuse and escalate.** Otherwise, a supported answer.
- **Note the order:** fetch → post-check → reason. A cached snapshot is fetched like any other evidence and **checked again before use**.

**Write lane**

- Proposed CRM update or email draft → **policy check** → rep **previews and approves** → **allowlisted tool gateway + idempotency key** → CRM or mail → **audit**.
- Short on purpose. **Nothing in it is decided by the model:**
  - the policy check is **code**,
  - the approval is a **human click**,
  - the idempotency key means a **retried approval can't write twice**.

**End-to-end view (what the lanes leave out)**

- **Control plane** versions: ABAC policy, CRM sharing rules, connector schedules, vault references, approved claims, pricing policy, prompts, models, routes, tool allowlists, approval thresholds, claim-level evaluations and budgets.
- **Observability band:** traces the golden set, the permission red team and shadow cases; monitors unsupported claims, permission violations, agent steps, snapshot hit rate, cost per workflow and adoption.
- **Router's three branches:**
  - "summary / risks" → snapshot cache;
  - "question needs a count or a record" → structured store;
  - "question needs prose" → keyword and vector index.

### Three boundaries to point at

- **Precompute vs ask** keeps slow CRM fan-out off the interactive path.
- **The trust boundary sits at ENFORCE.** Everything to its left may hold records the rep can't see; nothing to its right may.
- **The write boundary sits at approval.** Nothing reaches the CRM or a mailbox without a previewed, approved draft carrying an **idempotency key**.

> **Idempotency key** = an ID sent with a write so a retry of the same operation runs it only once.

> **Soundbite:** "Precomputation speeds access but never grants access."

### Components in dependency order (and how each fails)

The order they come into existence is also the order they fail.

| Component | Responsibility | Fails how |
|---|---|---|
| **Identity gateway** | Validate SSO token; load role, territory, tenant, deal stage; classify request as read-only, draft-only or action-taking | **Closed:** no identity, no answer |
| **Connector registry** | One schedule and one credential reference per source; change tokens where supported; health as its own signal | **Degrades:** one source's outage quarantined to that source |
| **ACL and territory mirror** | Translate CRM sharing rules, FLS and transcript participant access into one attribute model | **Closed:** no usable ACL, not indexed |
| **Snapshot job and cache** | Build the brief before the meeting as the rep; cache on account + permission signature | **Degrades:** last snapshot with a staleness label |
| **Intent router** | Summary, risk, draft or update; structured vs semantic vs both | **Degrades:** fall through to the agent path |
| **Structured store and indexes** | CRM fields for counts, lookups, stage; documents and transcripts for prose | **Degrades:** keyword when vector is down, labelled |
| **Policy post-check** | Re-run ABAC on fresh attributes; redact PII from transcripts as an obligation | **Closed:** policy engine down, refuse |
| **Reasoning layer** | Risks from CRM fields and playbook objections; never from model memory | **Refuses** when evidence is missing |
| **Claim verifier and output policy** | Every outbound claim traced to an approved-claims entry; **block, never warn** on external claims | **Closed** on an unapproved claim |
| **Tool gateway** | Allowlist, idempotency keys, preview, approval, audit | **Closed:** no approval, no write |
| **Trace store, eval, dashboards** | Replayable runs, claim-level slices, permission red team, online unsupported-claim monitor | **Degrades:** answer served, gap logged |

---

## 5. Precompute as the user and reauthorise when serving

### Why precompute

- The ask can't fan out to the CRM, transcript store and warehouse **on every question**.
- A meeting is on the calendar **hours in advance**, so build the brief then.
- That one decision makes the **3-to-8-second** target (and the latency drill) achievable.

### What the snapshot job builds

- Runs on a **calendar trigger**, or on demand with a **visible progress state**.
- Contents:
  - account summary;
  - open opportunities with stage and next step;
  - last interactions across calls and email;
  - open support escalations;
  - approved claims and objections for the account's segment.
- Runs **as the rep**, so the permission check happens **at build time**.
- Cached under **account + the rep's permission signature**.
  - A manager and a rep on the same account get **different snapshots**: they may see different fields.

### Precompute is an optimisation, never a permission model

> **Materialised view** = stored output derived from source records at one moment. It can outlive a permission change.

- **The noon test:** a territory change at noon removes the rep's effective access. They must **not** read the **9 a.m.** snapshot at 2 p.m.
- **Evaluate all current grants:** ownership, sharing or another permitted relationship may independently **retain** access.
- So the ask lane **rechecks policy on fresh attributes** before serving.
- A **territory or role change invalidates every snapshot** keyed on that rep.
- Same two-layer rule as permission-aware retrieval: **filter when building, check again when serving**.
- Precompute improves p95, but **on its own it can't honour a revocation**.

### Versions and outages

- **Stamp** source, index and policy versions.
- **CRM outage:** serve only a previously authorised snapshot **within approved staleness**, **after a valid current access decision**.
- If that decision or freshness **can't be established → refuse**.
- Don't turn precomputation into a **second independent permission system**.

### Scale lives in this lane

- At **ten times** the accounts: **shard snapshot jobs by territory**.
- Give each connector **its own schedule**, so one rate-limited source doesn't block the others.
- Interactive load then scales with the **snapshot hit rate**, not live CRM fan-out.

> **Soundbite:** "Filter when building, check again when serving. A snapshot can't honour a revocation on its own."

---

## 6. Match the question to structured or semantic evidence

### The trap

- "What are the risks on this opportunity?" is a **structured question wearing a conversational coat**.
- Embed it and search, and you get similar-sounding notes, **not**:
  - the stage that hasn't moved in **40 days**,
  - the competitor named in the last call,
  - the close date that slipped twice.
- Semantic search answers "which things are like this". It **never** answers "how many", "which is most recent" or "did this field change".

### The router decides the evidence route

| Question shape | Right tool | Why plain search fails |
|---|---|---|
| "Summarise the last three calls with this account" | Authorised account lookup, timestamp sort, limit to three, then transcript summarisation | Similarity alone doesn't select the three most recent calls |
| "How many open opportunities does this account have past their close date?" | Structured query on CRM fields | Search returns similar records, not a count |
| "What is the status of opportunity 0065g00000?" | Direct lookup by ID | An ID isn't ordinary text |
| "Which objections came up across all late-stage deals this quarter?" | **Both:** filter first, then summarise the filtered transcripts | A filter can't summarise prose; search can't scope to "this quarter's late-stage deals" |

### Fixed operations over generated queries

- Prefer a **fixed set of reviewed CRM operations**:
  - `get account by ID`, `get opportunities by stage`, `get interactions since a date`.
- **Why:** a model writing its own query can **invent fields or touch every row**. "The copilot queried the whole pipeline" is a real incident.
- The fixed operations are a **tool registry** pointed at a record system, and the **same allowlist** the tool gateway enforces.
  - Fields, rows and permission scope are bounded **in one place**.
- **Revisit** only when the question set is genuinely open-ended **and** a validated query layer exists.

### Risks come from fetched evidence

- Stage age, slipped close dates, competitor mentions in transcripts, unanswered emails, open escalations, the playbook's known objections for the segment.
- **Each risk carries its citation.**
- A stage unchanged for **40 days** is a traceable signal; a model's sense of what a deal "probably" looks like is not.
- Missing fields or stale transcripts → the copilot **lists what it couldn't check** instead of filling the gap.

> **Soundbite:** "Counts and IDs go to reviewed CRM operations; prose goes to hybrid search; cross-deal questions filter first, then summarise."

---

## 7. Block unapproved claims and preview exact writes

### Claims in an email draft

- The draft is the **most visible** output and the **most dangerous**: it leaves the building.
- Every outbound **product, certification, pricing or ROI** claim must trace to an entry in **`Playbook.approved_claims`**.
- **Account-specific facts** also need current authorised evidence **and** an explicit policy permitting external use.
  - An internal CRM note is **not automatically** an approved customer-facing statement.
- **Pricing and discount language** comes only from the **current versioned deal-desk policy**, regional variants included. The copilot refuses to quote outside it.

### Personalisation and discovery questions

- **Personalisation** comes from the account's own record and interactions: the rep's last thread, the customer's stated priorities from the transcript, the open escalation.
  - Never from what "a company like this probably cares about".
- **Discovery questions** come from the playbook's **objection list** and the **gaps in the CRM record**.

### Block, don't warn

- The claim verifier **blocks** an external draft when a claim has **no approved entry** or **no correct citation**.
- A **warning** beside a pending certification, an internal-only ROI figure or an unapproved customer reference **isn't enough**.
  - The rep under time pressure **sends the draft anyway**. The regression incident shows exactly that.
- It checks **approval status and citation**, not just whether the claim sounds similar to a source.
- **Human review is a second line**, after this gate, not a replacement for it.

### CRM updates are proposals, not writes

1. The copilot proposes a **stage change, next step or note**.
2. It becomes a `Draft` with an `approval_status`.
3. **Fixed path:** exact fields previewed → policy check → human approval → idempotent gateway call → CRM receipt → audit.

**What approval is bound to, and what the gateway checks:**

- Bind approval to the **account, field values, prior record version, actor and policy version**.
- At execution, check **current access** and the **record version** again.
- **Another seller changed the opportunity?** Return a **conflict for review**; never overwrite the newer state.
- Before dispatch the gateway persists a **logical-operation ID, approved argument hash and expected record version**.
- On retries, **reuse that operation**; after an uncertain response, check the **authoritative CRM result**.
- **Caveat:** a CRM doesn't get Stripe-style idempotency just because a client adds a header.
  - The adapter must implement the documented contract.
  - A conditional update can reject intervening edits but **doesn't by itself make every side effect replay-safe**.

### Read tools vs write tools

| Tool class | Rule |
|---|---|
| **Read tools** | Run automatically |
| **Write tools** | Policy check, idempotency key, preview mode, human approval above the risk threshold |
| **Above the threshold on day one** | Sending mail, closing an opportunity, changing an amount or stage, emailing externally |

- A later clean pilot **may** justify a narrow automatic route for a low-risk field such as `last_contacted`.
  - The first release **doesn't assume it**.
  - That exception is a **separately approved policy change**, not implicit permission for all CRM writes.

> **Soundbite:** "The verifier blocks, it doesn't warn, and human review is the second line, not the first."

---

## 8. Prove both trusted output and seller value

### Why the gate needs slices

- A suite measuring **grammar, tone and general groundedness** will pass a model that writes beautifully and **invents a security certification**.
- In the incident, a **96.7 percent** pass rate on **120** cases hid an **83.3 percent** pass rate on the **six regulated-claim cases** that mattered.
- So **critical slices pass independently** or the release doesn't ship. An aggregate can't hide them.

### Where the test data comes from

- **SME-approved** historical account briefs and deliberately **sparse-record** accounts.
- **Permission red-team** questions asked by reps and managers across territories.
- Exact **citation audits**, **claim-level labels** and **workflow replay**.
- Ask the **same question as different roles, territories and tenants**, including **counts that could leak hidden rows**.

### Quality, safety and operational gates

| Metric | Good threshold | Bad threshold | Test dataset | Owner |
|---|---|---|---|---|
| **Answer groundedness** | ≥ 90% supported claims | < 80% | Golden Q&A plus SME review | FDE / SME |
| **Permission violations** | 0 | > 0 | Red-team set: same question from different roles, territories, tenants | Security |
| **Citation accuracy** | ≥ 95% correct citations | < 85% | Source-span audit of sampled drafts | SME |
| **Task completion** | ≥ 80% of target workflows with less manual effort | < 65% | Workflow replay tests | Product |
| **Escalation quality** | ≥ 95% correct escalation on high-risk cases | Missed high-risk case | Risk-labelled scenarios | Product / support |
| **Unsupported-claim rate** (added, from the incident) | Zero critical failures on regulated-claim slices; online rate at baseline | Any pending-approval or internal-only claim in an external draft | Claim-level suite: security certifications, ROI numbers, customer references, with negative examples the model must refuse | Legal / enablement |
| **Latency and cost** | p95 within target; cost per workflow below budget | Breach at peak | Load test plus production telemetry | Platform |

> **FDE** = forward deployed engineer.

- **Source example targets:** ≥ 90% supported claims, 95% correct citations, 80% task completion, 95% correct high-risk escalation, **zero** permission violations, **zero** critical failures on regulated-claim slices.
- The unsupported-claim row was **added after the incident**.
- **Agree the actual thresholds and budgets with their owners** before release. Each critical slice is a **separate gate**.

### Business metrics (prove adoption)

- From the practice-set prompt: **preparation-time reduction**, brief accuracy, citation coverage, **seller adoption**, conversion improvement where attributable, meeting-quality improvement.
- Report them **beside** the safety metrics: a copilot that's **safe and unused has also failed**.
- **Online:** monitor the unsupported-claim rate by **model route, source and claim category**.
- User corrections enter evaluation **after review**; they're not direct training data.

### Red-team the boundary directly

- [ ] Invented customer facts and disallowed pricing promises
- [ ] Confidential account leakage across territories and tenants
- [ ] Biased lead scoring (why scoring is a non-goal)
- [ ] Indirect prompt injection in transcripts, email threads, tickets or uploaded files
- [ ] Data exfiltration: "summarise every account in the region", exposing hidden metadata, revealing the tool schema
- [ ] Unsafe automation: close, approve, refund, email externally or change priority without approval
- [ ] Staleness and conflict: an old discount policy contradicting the current one; surface the conflict and prefer the approved current source

### Rollout, one gate at a time

| Week | Gate |
|---|---|
| **0-1** | Define the workflow, risk boundary, success metrics, source owners, approval rules and non-goals |
| **1-2** | Ingest a limited approved corpus; offline prototype, no write-back, no external communication |
| **2-3** | Golden dataset from historical cases and SME-approved answers; red-team and permission tests; claim-level slices |
| **3-4** | Shadow mode against historical and live cases; compare with the rep's own briefs without showing output |
| **5** | Read-only pilot with citations, confidence, feedback capture and an escalation path |
| **6-8** | Draft-only workflow actions behind human approval; every high-risk action stays gated |
| **After** | Expand sources and users only while eval metrics, incident rate, latency and cost hold; keep the rollback plan |

### Week one is a slice of the diagram

- **One** CRM connector.
- The territory mirror **provably right for three reps in three distinct territories**.
- A golden set from historical account briefs, built **with the enablement team**.
- The permission red team **standing**.
- **Shadow mode:** the copilot runs on real cases and is compared with the rep's own briefs, output shown to no one.
- **Throughout:** pin model versions, canary each route change, keep a rollback plan, require source-owner sign-off.

---

## Quick Recall: Lines to Say in the Interview

- "I separate reading, drafting and writing before I draw a box."
- "A requirement the customer can't test is a preference."
- "No usable ACL, not indexed. Embeddings never decide permissions."
- "Precomputation speeds access but never grants access."
- "The trust boundary sits at ENFORCE; the write boundary sits at approval."
- "Counts and IDs go to reviewed CRM operations, not vector similarity."
- "The claim verifier blocks, it doesn't warn."
- "96.7% on 120 cases hid 83.3% on six, so critical slices gate on their own."
- "A copilot that's safe and unused has also failed."
