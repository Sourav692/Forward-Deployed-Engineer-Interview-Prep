# Enterprise Knowledge Assistant — Design Walkthrough (Interview Format)

> **The goal:** a permission-aware RAG assistant where every passage the model sees is one the user may read, every citation supports its claim, and weak evidence leads to abstention or escalation.

## 30-Second Cheat Sheet

- **Discover the permission contract first:** which source is authoritative, how access changes arrive, and what the user gets when evidence is missing.
- **Requirements are tests:** incremental ingest, version and ACL metadata, **filter before the model**, passage citations, **abstain on weak evidence**.
- **Size it with four assumptions:** **100,000 employees**, **50 million chunks**, **20 average QPS**, **100 peak QPS** → about **300 generations in flight** (100 × 3).
- **Two paths:** background **ingestion** (connectors, ACL normaliser, queue, reconciliation) and the live **request path** (gateway, filtered hybrid search, policy post-check, rerank, generate, verify).
- **Two permission checks:** an **indexed predicate inside search**, then an **authoritative policy recheck**, both **before reranking or generation**.
- **Retrieval:** dense plus **BM25**, fused, then reranked (**20 → 6** as the source's example), with citations verified at the promised granularity.
- **Release gate:** **zero permission leaks**; example bars of **≥ 90%** groundedness, **≥ 95%** citation correctness, **≥ 95%** high-risk escalation, **≥ 80%** task completion.
- **Rollout:** **one low-risk corpus, three personas**, shadow mode in weeks 3-4, pilot around week 5, expand in weeks 6-8 only after gates hold.

---

## 1. Discover the permission contract

### Decide which source to trust

- An **old Drive slide** and the **approved wiki policy** may describe **different SLAs**.
- **A higher search score can't establish which policy governs.**
- Ask the **source owner**:
  - How to resolve that conflict.
  - Whether an answer may **combine sources**.
  - Whether a citation must identify a **supporting passage** or only a **document**.
- Agree what the employee gets when **evidence is missing**: an explanation, a source link or an escalation.

### Establish how access changes arrive

> **ACL** (access-control list) = the record of who may read a resource.

- A document can:
  - **inherit** access from a folder,
  - **override** part of that inheritance,
  - rely on a **group** whose membership changes independently.
- Agree **separate limits** for how long each may remain visible:
  - a **revoked permission**,
  - a **deleted document**,
  - **stale content**.
- An **SLO** makes those limits testable.
- **Identity updates arrive asynchronously**, so you can't credibly promise **instant revocation everywhere**.

> **SLO** (service-level objective) = the internal target you commit to, for example "95% of answers in under 3 seconds".

### Discovery questions and what they decide

| Question to ask | What the answer decides |
|---|---|
| Which source is authoritative for each content type, and what happens when Drive, SharePoint, Slack, the wiki and tickets disagree? | **Conflict policy:** prefer approved current sources, surface the conflict, never silently pick one |
| Must permissions be inherited live, or is periodic sync acceptable? | **Where ACL checks live.** Live = query-time enforcement; periodic = a bounded, stated stale window |
| Synthesise across sources, or answer only from retrieved passages? Citations to the passage or the document? | **Context-budget design** and the **citation builder's granularity** |
| How fresh must policies, tickets and project updates be, and how fast must a deletion or revoked permission leave retrieval? | **Freshness SLO per content class**; event-plus-backfill ingestion; reconciliation cadence |
| Who is the primary user, who diagnoses a wrong answer, who owns the risk if it over-shares? | The **trace store's audience** and the **escalation path** |
| p95 latency target, residency, retention, cost limits? | **Stage-by-stage latency budget**; region pinning; what the trace may store |
| Who may view audit logs and answer traces, and what must they contain to reconstruct an answer? | **Trace schema:** source event IDs, index and ACL version stamps, request ID, exact citation set |
| Fallback when retrieval fails or sources conflict: refuse, label staleness, or escalate? | The **output policy engine's three modes** |

### Name each owner before choosing a database

- An **employee** notices a wrong answer.
- An **operator** needs the source event, versions and replay path.
- **Security** needs adversarial tests and **authority to block an unsafe source**.
- A **sponsor** needs task completion and cost evidence.

| User | Workflow | Failure they notice first | What the assistant gives them | Approval needed |
|---|---|---|---|---|
| **End user (employee)** | Asks a work question in chat, expects a cited answer and a next step | Wrong or missing answer | Grounded answer with passage citations, abstention on weak evidence, a "missing source" button | None for read-only Q&A; any write-back is out of MVP scope |
| **Operator / support** | Triages "the assistant was wrong" reports, tunes connectors and retrieval | No trace of why the system failed | Replayable structured traces, a freshness dashboard per source, the reconciliation drill | Decides when to widen sources after gates pass |
| **Security owner** | Approves sources, reviews leakage results, reads audit logs | An answer exposes content the user shouldn't see | Leakage suite as a release gate, the ACL normaliser, immutable audit of retrieval set and citations | Any exposure blocks release; signs off each new source |
| **Executive sponsor** | Tracks adoption and cost-to-value | A tool that looks impressive but doesn't reduce work | Grounded-answer rate, task completion, cost per answer, source-by-source expansion | Approves rollout stages and budget |

> **MVP** (minimum viable product) = the smallest version real users actually use to prove the idea.

> **Soundbite:** "A higher search score can't tell me which policy governs. The source owner can, so I ask before I design retrieval."

---

## 2. Turn requirements into tests

### What the acceptance tests say

- When a document changes, update **only the affected chunks** (the passages indexed for search), **without rebuilding the whole corpus**.
- Each chunk needs a **stable document ID**, **content version**, **source reference** and **permission metadata**.
- For every request, test that **each passage passed to another component is permitted** for the verified user.
- If the remaining evidence can't support an answer, the system must **abstain or escalate**.

### First release versus later

- **Hybrid retrieval** combines semantic and keyword search. **Reranking** reorders candidates for the question.
  - Both need **evidence that they improve the pilot**.
- **Uncertainty messages** and **governed feedback** also help.
  - **Collecting a correction doesn't authorise training on it.**
- **Operators need:** connector health, freshness, policy versions, blocked actions and audit export.
- **After the pilot identifies the need:** OCR for scanned pages, more sources, richer analytics, organisation-specific ranking.

> **OCR** (optical character recognition) = turning scanned pages or images into text. Often where document pipelines quietly lose accuracy.

### Functional scope and acceptance criteria

| Priority | Functional requirement | Accepted when |
|---|---|---|
| **Must** | Incremental ingest of Drive, SharePoint, Slack, wikis, tickets | A source change never requires a full reindex |
| **Must** | Preserve versions and ACL metadata | Retrieval can answer "what was visible to this user at this time?" |
| **Must** | Resolve effective permissions at query time; filter before the model | Unauthorised chunks never enter the context window |
| **Must** | Grounded answers with passage-level citations | Every citation is in the permitted retrieval set |
| **Must** | Abstain on weak evidence | A correct refusal beats a confident hallucination |
| **Should** | Hybrid retrieval and reranking | Policy IDs, error codes and ticket numbers match lexically |
| **Should** | Show confidence, missing evidence and escalation reason | Uncertain or high-risk answers are labelled, not guessed |
| **Should** | Safe feedback for evaluation | No raw-prompt dump; no training on customer data without governance |
| **Should** | Admin controls: sources, freshness, policy, blocked actions, audit export | An operator can change those without a code release |
| **Could** | Richer analytics, more sources, tenant ranking, OCR, human-review workflows | Out of MVP; must not distort the first architecture |

### Non-functional constraints as testable behaviour

| Constraint | Testable form |
|---|---|
| **Latency** | p95, never "fast enough". Target **p95 of 3-8 s** in this design; **under 3 s** if it must feel like chat; longer work goes async. Slice identity → ACL → retrieval → rerank → generate; each stage **times out and degrades, never fails open** |
| **Availability** | Connector, index or model down: partial coverage, labelled staleness, or refuse; **never a silent guess** |
| **Cost** | Embedding, index and tokens estimated separately. **Cost per answer.** Cache stable docs; prune retrieval; small models for classification; expensive reasoning only where risk justifies it |
| **Security** | SSO via the IdP; ABAC over source ACLs; **filter before the model**; revocations fan out to indexes and caches; secrets never in prompts; no training on customer data unless the contract allows it |
| **Audit** | Immutable: source event IDs, index/ACL versions, request ID, retrieved docs, policy decision, model/prompt version, exact citation set shown |
| **Reliability** | **Fail closed** on permissions, stale permission data and the citation check. Label stale content, including a suspected missed deletion, and suppress it once the deletion is confirmed. **Degrade** on retrieval quality. Queue background reindex |

> **SSO** (single sign-on) = one company login for every app, and where you get the user's identity to enforce permissions. **IdP** = the identity provider behind it.

### Each requirement needs an implementing component

| Requirement | Component |
|---|---|
| Incremental ingest | Connectors, change-event processor, ingestion queue with backfill |
| Version and ACL preservation | Metadata store, ACL normaliser, permission-aware index, audit log |
| Hybrid retrieval and reranking | Keyword index, vector index, fusion, reranker |
| Grounded answers with citations | LLM gateway, evidence selector, citation builder and verifier |
| No cross-user disclosure | Identity mapping, authorisation filter, policy enforcement point, output policy |
| p95 latency | Query service, caches, rerank budget, model timeout |
| Deletion freshness SLO | Connector sync, tombstones, reconciliation job, reindex |
| Graceful degradation | Circuit breakers, fallbacks, partial-answer policy |

> **Soundbite:** "Fail closed on permissions and citations; degrade on retrieval quality."

---

## 3. Size the work before tuning it

### Four interview assumptions, each sizing a different part

- **100,000 employees** → number of identities and **permission combinations**.
- **50 million chunks** → index storage and **refresh work**.
- **20 average QPS** → normal load.
- **100 peak QPS** → simultaneous serving work the system must sustain.
- **None of these figures is a measured result** from this prototype.

> **QPS** = queries per second.

### Concurrency at peak

- Sustained **100 QPS** × mean generation **3 s** → **100 × 3 = 300** requests in flight on average in the generation stage.
- It's a **steady-state estimate, not a capacity guarantee**.
- **Use the mean, not p95:** a p95 duration of three seconds can't replace the mean in this calculation.
- **Bursts, retries and queueing** need headroom and a **load test**.

### Latency budget

- Budget separately: **identity lookup → permission filtering → retrieval → reranking → generation → citation verification**.
- p95 stays within the agreed target:
  - **under 3 s** for a chat-like experience,
  - **under 8 s** for the source's relaxed variant.
- Work that can't meet the interactive budget needs an **explicit asynchronous path and queue limit**.

> **p95** = 95% of requests finish faster than that figure.

### Sizing assumptions and their consequences

| Quantity | Figure | What it forces |
|---|---|---|
| **Employees** | 100k | Identity and ACL cardinality, **not 100k concurrent**. Post-filter doesn't scale when almost every query has a different permission set |
| **Corpus** | 50M chunks | The first embed job is doable. **Refresh is the hard part:** a permission change or deletion must update indexes and caches without a 50M rebuild |
| **Average load** | 20 QPS | Untuned sync retrieve → rerank → generate looks fine |
| **Peak load** | 100 QPS | **5× the work** on the same path. Rerank and generate dominate. They queue, p95 blows the 3 s budget, or you drop |

> **Soundbite:** "A hundred QPS at a three-second mean is about three hundred generations in flight, before burst and retry headroom."

---

## 4. Separate ingestion from the request path

### Ingestion runs in the background

1. **Connectors** fetch authoritative content **and its permissions**.
2. The pipeline **converts source-specific access rules** into a common representation.
3. It **splits text into chunks**.
4. It **creates embeddings only for changed chunks**.
5. It **updates the indexes**.

- A **durable queue** holds change events until processed.
- **Backfills** recover older data.
- **Reconciliation** compares the source with its indexed copy to find **missed changes**.
- **The source stays authoritative** for both content and access.

### Trace Priya's request

1. **Gateway** verifies her **session and tenant** (the organisation boundary used to isolate data).
2. Loads her **identity attributes**.
3. Interprets the question.
4. Applies the **permission filter inside hybrid search**.
5. **Combines the ranked lists.**
6. **Checks each candidate against the authoritative policy.**
7. **Only permitted candidates** reach **reranking and generation**.
8. **Citation and output checks** run before the answer is returned.

- A **query planner** may split a complex question into searches.
  - It **can't change Priya's identity, grant access or approve a write**.

<!-- DIAGRAM:walkthrough START -->
```mermaid
flowchart LR
  A{Identity + gateway} -- no identity --> R[Refuse]
  A --> B[Query planner]
  B --> C{Tenant partition + indexed permission filter}
  C --> D[Hybrid search: dense + BM25]
  D --> E[RRF fusion]
  E --> F{Policy post-check: ABAC on fresh attributes}
  F -- policy engine down --> R
  F --> G[Rerank 20 to 6]
  G --> H{Evidence enough?}
  H -- weak or conflicting --> X[Abstain or escalate]
  H --> I[LLM gateway: generate]
  I --> J{Citation verifier + output policy}
  J -- citation outside permitted set --> W[Reject or rewrite]
  J --> K[Cited answer]
```
<!-- DIAGRAM:walkthrough END -->

### Control plane and data plane

- **Control plane** versions: connector schedules and credentials, identity mappings, policies, model and prompt versions, retrieval settings, budgets and evaluation gates.
- **Data plane** executes those versions.
- **Trace the selected configuration** so a later replay doesn't silently use **today's policy**.
- The source draws this as **ingestion**, **request-path zooms** and the **complete control-plane architecture**.

### Components, responsibilities and failure behaviour

| Component | Responsibility | Fails how |
|---|---|---|
| **Identity and gateway** | Authenticate via the IdP, load role, tenant and region, classify the request as read-only or action-taking | **Closed:** no identity, no answer |
| **Connectors and queue** | Pull change events, run backfill, reconcile missed events | **Degrades:** stale source is labelled, not hidden |
| **ACL normaliser** | Translate each source's permission model into one attribute model | **Closed:** no usable ACL, nothing indexed |
| **Indexes and metadata store** | Keyword and vector per tenant; versions, tombstones, event IDs | **Degrades:** vector down, keyword serves a labelled answer |
| **Authorise and pre-filter** | Resolve groups, compile attributes into the search filter | **Closed** |
| **Retriever and fusion** | Hybrid search inside the filter, RRF | **Degrades:** fusion order without rerank |
| **Policy post-check** | Re-run the full ABAC policy on fresh attributes; redact as an obligation | **Closed:** policy engine down, refuse |
| **Reranker and grader** | 20 to 6, then decide if the evidence is enough | **Degrades or refuses** |
| **LLM gateway and verifier** | One place for prompts, model choice, guardrails; reject any citation outside the permitted set | **Closed** on citation failure |
| **Trace store, eval, dashboards** | Replayable runs, golden set, leak suite, freshness and cost signals | **Degrades:** answer still served, gap logged |

> **RRF** (reciprocal rank fusion) = merging ranked lists by how high each result sits in each list. **ABAC** = attribute-based access control (see deep dives).

> **Soundbite:** "The planner can split a question. It can't change who's asking, grant access or approve a write."

---

## 5. Enforce before ranking and writing

### Two checks, because the index is a copy of policy state

1. **Inside search:** partition by **tenant** and apply an **indexed permission predicate** (a condition that decides which records search may consider).
   - Forbidden passages **never occupy the candidate list**.
2. **After fusion:** check surviving candidates against the **policy authority**.
   - Catches **stale ACLs, revocations, embargoes and obligations** the index can't represent.
- **Complete both checks before reranking or generation.**

### Why post-filtering alone fails

- Unrestricted **top-six** retrieval finds **four forbidden** and **two permitted** passages.
- Dropping the four afterward leaves a **weak two-passage answer**, even when **better permitted material** exists farther down the corpus.
- It can also **expose restricted result counts**.
- **Filtering inside search** avoids that competition.
- The **second check still matters** because the indexed permission copy may **lag** behind the policy authority.

### Fail closed

- **Policy service unavailable** or **permissions missing** → **stop the protected query**.
- **Availability targets don't authorise disclosure.**
- **Log** cases where layer 2 **denies something layer 1 accepted**. They reveal:
  - stale identity caches,
  - broken predicates,
  - propagation lag.

> **Soundbite:** "Availability targets don't authorise disclosure. If the policy engine is down, the protected query stops."

---

## 6. Retrieve evidence that supports the claim

### Match retrieval to how employees ask

- **Dense retrieval** uses embeddings to find **similar meaning**.
- **BM25** scores **lexical matches**: rare terms and exact identifiers.
- The source's contrast:
  - an **identifier**: "MRD-4290",
  - a **paraphrase**: "Telemetry disappears before it is saved".
- **Pipeline:** combine ranked results → **recheck permissions** → rerank permitted candidates → select passages that **cover the question** without exhausting the **token budget**.

### Evidence selection

- **20 candidates reranked to six** is the source's **example, not a universal setting**.
- **Six repetitive chunks from the wrong policy version** are worse than a small set that **covers each claim**.
- **Surface contradictions** and apply **declared source authority**.
- **Compression must keep the supporting text and citations.**

### Citations must support the actual claim

- Support it **at the promised granularity**.
- **An authorised document link alone doesn't prove a sentence.**
- Verify that the cited passage:
  - was **available to this user**,
  - belongs to the **right version**,
  - **supports what the response says**.
- Weak or conflicting evidence → **qualified answer, abstention or escalation**, per the content policy.
- **Never hint that a forbidden document contains the missing answer.**

> **Soundbite:** "An authorised link doesn't prove a sentence. The cited passage has to be visible to this user, the right version and actually support the claim."

---

## 7. Release against failures and owned metrics

### Build the evaluation set before the model answers

- Write the **expected behaviour first**.
- Cover:
  - paraphrases,
  - exact IDs,
  - multi-hop questions,
  - stale and deleted documents,
  - missing evidence,
  - conflicting sources,
  - **prompt injection** (document text that tries to redirect the system).
- Label **supporting passages** and the **expected permission decision** **independently of the generated response**.
- Replay the same question for **different personas**, including an **identity with no groups** and one with **broad clearance**.

### The bars

- **Permission leakage has a zero-tolerance release gate** in this design.
- The source's other example bars:
  - groundedness **at least 90%**,
  - citation correctness **at least 95%**,
  - high-risk escalation **at least 95%**,
  - task completion **at least 80%**.
- **These are case assumptions to negotiate, not external standards.**
- Test **recall by query type**, and track drops from the agreed baseline **even if an aggregate score stays high**.

| Metric | Good threshold | Bad threshold | Test dataset | Owner |
|---|---|---|---|---|
| **Permission leakage** | 0 | > 0, any case triggers rollback review | ACL red-team suite across roles, tenants, regions, stale groups, mid-session changes | Security |
| **Grounded answer rate** | ≥ 90% supported claims, no sustained drop over 5 pts | > 5 pts below baseline | Silent-mode labelled set plus sampled traffic, SME review | ML / eval |
| **Citation precision and recall** | ≥ 95% correct citations, ≥ agreed bar | > 5 pts decline | Source-span audit of a sampled set | Evaluation |
| **Freshness lag** | Within the SLO per content class | Exceeds SLO | Connector telemetry vs index timestamps | Ingestion |
| **Retrieval recall** | Measured per query type, used to tune α | Regression on any query type | Representative query set segmented by type | ML / eval |
| **Escalation quality** | ≥ 95% correct escalation on high-risk cases | Missed high-risk case | Risk-labelled scenarios | Product / support |
| **Task completion** | ≥ 80% of target workflows completed with less manual effort | Below baseline | Workflow replay tests | Product |
| **p95 latency and cost per answer** | p95 within target at 100 QPS peak; cost per workflow below budget | Breach at peak | Load test plus production telemetry | Platform |

> **SME** (subject-matter expert) = the person who can tell you whether an answer is right.

### Three different questions, three labels, three gates

| Check | Asks |
|---|---|
| **Groundedness** | Do the claims follow the evidence? |
| **Citation correctness** | Does the link support them? |
| **Permission tests** | May the user see that evidence? |

- **A true answer from a forbidden source still fails.**

> **Soundbite:** "Leakage is zero-tolerance. A true answer from a forbidden source still fails."

---

## 8. Expand one corpus after the evidence holds

### The plan

- Start with **one low-risk corpus** and **three personas**.
- **Week 0-1:** workflow, risk boundaries, owners, exclusions.
- **Weeks 1-2:** ingest that corpus, check offline.
- **Weeks 2-3:** golden questions with reviewed answers, adversarial cases.
- **Weeks 3-4:** **shadow mode** on real queries while the existing workflow still answers the user.
- **Around week 5:** **read-only pilot**.
- **Weeks 6-8:** expand sources **only after freshness, security, quality and cost gates hold**.

### Staged rollout and gates

| Week | Gate |
|---|---|
| **0-1** | Name the workflow, the dangerous constraint, success metrics, source owners, approval rules and explicit non-goals |
| **1-2** | One low-risk corpus, no write-back: validate ingestion, ACL normalisation, retrieval and citation formatting offline |
| **2-3** | Golden dataset from historical questions and SME-approved answers; the access-leakage suite across roles, indirect phrasing, stale ACLs and deleted documents. **Any exposure blocks release** |
| **3-4** | Silent evaluation on real employee questions while users still get the legacy workflow; compare against human answers without showing output |
| **5** | Read-only pilot for one segment with citations, confidence, abstention, feedback capture and an escalation path |
| **6-8** | Expand source by source, each with its own freshness dashboard, reconciliation rules, owner and rollback trigger. Draft-only actions, if any, behind human approval |
| **After** | Widen only while leakage stays at zero and groundedness, freshness, latency and cost hold; rehearse the reconciliation drill; keep the rollback plan |

### Decisions and what would make you revisit them

| Decision | Chose | Would revisit if |
|---|---|---|
| **Pre-filter over post-filter** | Pre-filter + tenant partitioning | ACLs so dynamic the index can't keep up, then a per-request authorisation service |
| **LLM reranker** | LLM (explainable, no model hosting) | Latency or cost at scale, then a cross-encoder behind the same interface |
| **Hybrid retrieval; evaluate multi-query separately** | Start with dense and lexical retrieval. Add multi-query only if evaluation shows a useful gain | Extra retrieval and query-generation latency or cost outweigh the quality gain on this corpus |
| **Real-time sync vs scheduled indexing** | Mixed: event-driven for high-churn sources, scheduled for stable ones, reconciliation for missed events | The customer's freshness tolerance turns out to be same-day, then scheduled everywhere |

### Rollback

- Roll back a **model, embedding, chunker, index or prompt** release when **its agreed gate fails**.
- An operator needs **both the previous configuration and a compatible index**.
- A customer may accept a **scheduled connector for stable material** while requiring **event-driven updates for high-churn tickets**.
- **The discovery contract decides that tradeoff.**

> **Soundbite:** "One corpus, three personas, shadow first. A new source widens only while leakage stays at zero."

---

## Quick Recall: Lines to Say in the Interview

- "A higher search score can't tell me which policy governs; the source owner can."
- "Identity updates arrive asynchronously, so I state a revocation window instead of promising instant revocation."
- "A hundred QPS at a three-second mean is about three hundred generations in flight."
- "Two checks: a permission predicate inside search, then the policy authority, both before reranking or generation."
- "Post-filtering turns a top six into two weak passages and leaks result counts."
- "Fail closed on permissions and citations; degrade on retrieval quality."
- "An authorised link doesn't prove a sentence."
- "Zero leaks is the gate; 90, 95, 95 and 80 are bars to negotiate."
- "One low-risk corpus and three personas, shadow mode before the pilot."
