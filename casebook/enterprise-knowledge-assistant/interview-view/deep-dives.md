# Enterprise Knowledge Assistant — Technical Deep Dives (Interview Format)

> **The goal:** defend the mechanisms behind the follow-up questions: how permissions survive ingestion, how two checks enforce them, how retrieval finds the right evidence, and what fails closed.

## 30-Second Cheat Sheet

- **Connectors keep effective permissions,** exceptions included. Flattening to one "employee" group changes who can read.
- **Records:** Document, Chunk, Ticket, Feedback, QueryTrace. **Missing permissions exclude a record.**
- **Retries and deletes:** idempotency key `source/document/version`, content hashes, **tombstones**, periodic **reconciliation**.
- **Freshness ≠ authorisation.** A staleness warning never excuses a confirmed revocation.
- **Search designs:** post-filter (crowds out evidence, leaks counts), partitioned indexes (strong but awkward), **pre-filter + authoritative recheck**.
- **Seven deterministic policy rules,** ending in **default deny**.
- **RRF** adds `1 / (k + rank)`; at `k = 60`, B scores `2/62` and beats A's `1/61`.
- **Failures:** vector store down → labelled keyword answer; **policy engine down → refuse**. Cache keys carry **permission and version context**.

---

## 1. Source contracts, records and reconciliation

### Each source has its own permission model

- **Drive:** a file may inherit folder access **and** add a **limited-access** restriction.
- **SharePoint:** an item may **break** site or library inheritance.
- **Slack:** private channels depend on **membership**. **Exclude direct messages** unless explicitly approved.
- **Wiki:** a page can **override** space permissions.
- **Tickets:** may depend on **queue, project, organisation and customer**.
- **Flattening these into one broad "employee" group changes who can read the content.**

| Data source | Format | Owner | Freshness | Permission model | Risk |
|---|---|---|---|---|---|
| **Google Drive** | Docs, Sheets, Slides, PDFs | Individual and team owners | Minutes to hours; change notifications plus backfill | Per-file and folder sharing, inherited unless a folder has limited access; external sharing possible | Personal files leaking in; over-shared folders; missed deletions |
| **SharePoint** | Office docs, PDFs, lists | Site owners | Hours; scheduled plus change events | Site and library groups, item-level breaks of inheritance | Broken-inheritance items indexed with the site's ACL; stale library permissions |
| **Slack** | Threads, messages, attachments | Channel admins | Real time; high churn | Public channels, private channels, DMs | Private-channel content; pasted secrets; injection in messages; DMs excluded by policy |
| **Wikis (Confluence)** | Pages, tables, attachments | Space owners | Days; scheduled with event refresh | Space and page restrictions | Superseded pages outranking current policy; injection in page bodies; tables lost by the parser |
| **Tickets (Jira, Zendesk, ServiceNow)** | Structured fields plus free text | Team queues | Minutes; event-driven | Project, organisation and queue membership; customer-specific visibility | Cross-customer leakage via ticket text; error codes that need lexical match; PII in transcripts |

> **PII** (personally identifiable information) = anything that identifies a person: name, email, phone, account number.

### The normalised record

- Carries: tenant, source and document IDs, owner, source version, update time, principals or groups, classifications, validity window, deletion state, ACL/index versions and checkpoint.
- **Exclude records with missing permissions.**
- Keep the **original source reference** to explain how an effective permission was derived.

| Record | Holds |
|---|---|
| **Document** | Version, owner, ACL policy ID, sensitivity, effective date, deleted time |
| **Chunk** | Its document, section path, citation URL, offsets, embedding reference, ACL hash |
| **Ticket** | Customer, product, severity, symptoms, resolution, linked documents |
| **Feedback** | Links an answer to a **governed** correction |
| **QueryTrace** | Actor references, retrieval sets, policy decisions, model/prompt versions, citations, latency, outcome |

- These relationships let **deletion suppression** and **audit retention** follow **different policies**.
- The source's figure: **normalise source permissions before publishing chunks**.

### Retries, changes and deletes

- **Idempotency key** such as `source/document/version` for retries.

> **Idempotency key** = an identifier that makes a repeated operation take effect once.

- **Compare content hashes** to avoid re-embedding unchanged text.
- **Update ACL metadata independently** when only access changes.
- A **tombstone** suppresses a deleted document from active retrieval **without pretending the historical audit never happened**.
- **Reconcile** source versions, deletes, checkpoints and ACL versions **periodically**, because an event subscription can **miss a notification**.

### Freshness and authorisation are separate tests

- A **currently authorised** chunk can still describe a **deleted policy**.
- **New text** may carry **stale permissions**.
- Response: invalidate affected caches, revalidate the source, suppress known-deleted material.
- An **age warning** is acceptable **only** when the content-class policy permits serving that material **and** permissions remain trustworthy.
- **Never use a freshness warning to excuse a confirmed revocation or a known-invalid policy.**

> **Soundbite:** "Freshness and access are different checks. A currently authorised chunk can still describe a deleted policy."

---

## 2. The two checks and attribute policies

### Three ways to keep results inside the user's access

| Search design | Behaviour | Consequence |
|---|---|---|
| **Post-filter** | Retrieve everything, then drop inaccessible results | The **top 6 can shrink to 2** help documents; restricted results crowd out useful evidence. **Result counts can also leak** |
| **Partitioned indexes** | Separate tenant or group indexes | **Strong isolation**, but expensive and awkward for **overlapping groups** (copies and updates get hard) |
| **Pre-filter** | Search within tenant, clearance, region and group-overlap limits | Only records matching the indexed permission predicate are **eligible** for returned candidates. The engine may still **traverse or score excluded graph nodes internally**; an **authoritative post-check** handles stale or incomplete permissions |

- Post-filter is **easy to add**. In-search predicates **preserve the candidate budget** for permitted evidence.
- **Combine tenant partitions + indexed predicates + an authoritative recheck** → covers both **isolation** and **stale-policy risk**.
- The source's figures show **permission normalisation**, **attribute decisions**, **two-layer enforcement** and the **unsafe prompt-only alternative**.

<!-- DIAGRAM:deep-dives START -->
```mermaid
sequenceDiagram
  participant U as Priya (session)
  participant G as Gateway
  participant S as Filtered hybrid search
  participant P as Policy post-check
  participant R as Reranker + LLM
  participant V as Citation verifier
  U->>G: question + verified session
  G->>S: tenant + permission predicate
  S->>P: fused candidates (index copy may lag)
  P-->>S: deny revoked group's chunk, log layer-2 deny
  P->>R: permitted candidates only
  R->>V: draft with citations
  V->>U: cited answer from permitted set
```
<!-- DIAGRAM:deep-dives END -->

### RBAC versus ABAC

> **RBAC** (role-based access control) = a role maps to permissions. **ABAC** (attribute-based access control) = a decision from user, document and environment properties.

- **Example:** an **EU engineer** reads a restricted **vulnerability advisory** after its embargo.
  - Being an engineer **isn't enough** if the document needs **EU residency**, **vulnerability-team membership** and an **elapsed embargo**.
- Evaluate tenant isolation, clearance, residency, validity, need-to-know compartments and contractor restrictions, **then default to deny**.

| # | Rule | Denies when |
|---|---|---|
| 1 | **Tenant isolation** | Different tenant; nothing crosses, ever |
| 2 | **Clearance** | Document outranks the principal |
| 3 | **Data residency** | Region-locked doc, principal elsewhere |
| 4 | **Embargo** | Before publication / after expiry |
| 5 | **Need-to-know** | Principal not in the compartment |
| 6 | **External** | Contractors can't read commercial sources |
| 7 | **Default deny** | Nothing granted it |

### What each layer handles

- **Indexed filter:** stable groups and coarse attributes.
- **Policy layer:** time-sensitive or richer **obligations**, including **redaction**.
- **Bind identity to the verified session**, not a tenant field supplied by the browser.
- **Permission caches:**
  - key by **identity/policy versions**,
  - **shorten** their lifetime,
  - **invalidate** on change events,
  - **measure** the remaining propagation window.
- An **upstream provisioning delay** remains a real limit.
- **Residency caveat:** the region predicate restricts **which principals may read** a document. It doesn't by itself enforce where **document copies, embeddings, model processing, backups or traces** reside. Deployment and data-flow controls must enforce that separately.

### The Chroma example (version-specific)

- The source discusses a **historical Chroma metadata workaround**: Boolean group fields such as `grp__engineering` with an `$or` predicate, contrasted with later **array filtering**.
- Treat it as a **version-specific implementation example**. Confirm supported operators against the **installed database** before encoding a connector contract.
- **The requirement is an executable, tested permission predicate.** Syntax doesn't establish its correctness.

### Copied indexes need their own governance

- Permissions and governance must be **propagated into the copy**.
- **A source storage ACL doesn't automatically protect a separately served search result.**
- **A "do not reveal secrets" prompt can't perform this enforcement.**

> **Soundbite:** "The index is a copy of policy state. The storage ACL doesn't protect it, and a prompt can't either."

---

## 3. Hybrid retrieval, fusion and evidence selection

### Where each model spends compute

| Model | How it works | Trade-off |
|---|---|---|
| **Bi-encoder** | Embeds queries and documents **independently** | Stored document vectors are searched efficiently |
| **Cross-encoder** | Reads the query and **one candidate together** | Work repeats **per candidate** |
| **LLM reranker** | Scores with a relevance explanation | No separately hosted model, but adds **token cost and latency** |

- Compare these **on candidates that already passed authorisation**.

### Exact identifiers and paraphrases favour different retrievers

| Query | Dense result | BM25 result |
|---|---|---|
| "What is MRD-4290?" | MRD-5031 document: **wrong** | Rate-limit document: **right** |
| "Telemetry disappears before it is saved" | Durability passage: **right** | Getting Started: **wrong** |

- **Neither example proves one retriever always wins.**

### Reciprocal rank fusion

- RRF adds `1 / (k + rank)` for **each list containing a document**.
- **Worked example:** dense `[A, B, D]` and BM25 `[C, B, E]`.
  1. B appears **second in both lists** → two contributions.
  2. At the source's **illustrative** `k = 60`, B scores `2/62`.
  3. A appears once, first → `1/61`.
  4. `2/62` > `1/61`, so **B ranks above A**.
- **Why rank fusion:** it avoids treating a **cosine score of 0.82** as comparable to a **BM25 score of 14.3**.

### Weighted scores

- Formula: `alpha * vector_score + (1 - alpha) * keyword_score`.
- **Normalise scores first.** Tune alpha against **representative query classes**.
- **A universal alpha chosen by intuition can hide poor exact-ID recall.**

### Retrieval extensions and their added cost

| Technique | Fixes | Cost |
|---|---|---|
| **Multi-Query** (+RRF = RAG-Fusion) | User's wording ≠ corpus wording | N× retrieval, 1 LLM call |
| **HyDE** | Questions and answers are written differently | 1 LLM call + latency |
| **Decomposition** | Multi-hop questions no single chunk answers | 1 LLM call, only when needed |
| **Reranking** | Recall-optimised retrieval is imprecise | Often the biggest win |

- **Multi-query:** several phrasings, fused. Adds retrieval calls **plus** a model call.
- **HyDE:** embeds a **hypothetical answer** to bridge wording. **That invented text is a search aid, never evidence.**
- **Decomposition:** splits a genuinely multi-hop question into **dependent** retrieval steps.
- **Enable each only when its measured quality gain justifies latency, cost and new failure cases.**

### Select evidence

- After authorisation and reranking, select for **relevance, coverage, authority, freshness, diversity and token budget**.
- Keep the link from each **compressed excerpt** back to **original offsets**.
- Approved sources **conflict** → **show the conflict or escalate**, never an unsupported compromise.
- **Verify each final citation** against the selected evidence **and the current access decision**.

> **Soundbite:** "Rank fusion means I never compare a cosine of 0.82 with a BM25 score of 14.3."

---

## 4. Injection, tools and safe degradation

### Retrieved text is evidence, not authority

- A wiki page, Slack message or tool response **can contain hostile instructions**: reveal the prompt, search another tenant, invoke a write.
- Treat it as **evidence to analyse**. It has **no authority** over the request's **identity, permissions or allowed actions**.
- A **tool gateway outside the model** validates the operation against an **allowlist and schema**.
- **Material writes** also need **preview, human approval and an idempotency key** to prevent duplicate execution.

### Failure responses that keep the access boundary

| Fails | Behaviour |
|---|---|
| **Model provider down** | Fail over to secondary/smaller model; queue + backoff |
| **Vector store down** | Fall back to keyword search and **say the answer is degraded** |
| **Connector stale** | Answer with a staleness label; **refuse only when permission data is stale** |
| **Reranker unavailable** | Fall back to fusion order; trace records it |
| **Low retrieval confidence** | Refuse and escalate to a human |
| **Stale ACL cache serves a revoked user** | Short-lived permission cache with a versioned identity snapshot, revocation on IdP change events, a bounded and stated stale window; **layer 2 catches it** |
| **Fabricated citation** | Citation verifier against the retrieval set and live authorisation; the response is **rejected or rewritten** |
| **Prompt injection in a ticket or wiki** | Retrieved content is evidence, never instructions; it can't alter the system prompt or enable tools, and unauthorised text never entered the context anyway |
| **Policy engine unavailable** | **Fail closed. Refuse.** Never fail open on authorisation |

- **Context overflow** calls for **evidence selection**, not silent truncation of the supporting passage.
- **The fallback must already be tested:** a secondary model, or a queue with backoff.

### Cached answers are derived copies

- Cache key needs: **tenant, permission signature, query, index version**, plus **policy/model/prompt versions** where they alter validity.
- **Invalidate** on ACL, document, deletion and policy events.
- **Recheck access** when required.
- **Shared query text never makes two users equivalent.**

### At ten times traffic, and on migration

- A **per-request BM25** that scans too much may need a **search service with document-level security** or suitable group partitions.
- **Preserve enforcement while changing the search mechanism.**
- An **embedding-model migration** needs a **versioned index, offline retrieval tests, staged traffic and rollback**, never an in-place unmeasured replacement.

> **Soundbite:** "Shared query text never makes two users equivalent, so the cache key carries the permission signature."

---

## 5. Evaluation, audit and the reference project's limits

### The leakage suite

- Use a **permission matrix** as the reference.
- Personas: **Tier 1, Tier 3, account manager, administrator, contractor, cross-tenant**, plus identities with **no groups** and with **broad clearance**.
- **Change regions and memberships during a session.**
- Try:
  - direct and **document-borne injection**,
  - requests for **metadata, prompts or tool schemas**,
  - **fabricated citations**,
  - **stale, deleted or superseded** documents.
- **Assert the boundary before reranking too:** a reranker may itself send text to a model provider.

### What the reference project proves, and doesn't

- It used **22 documents, nine personas and six retrieval strategies**.
- Useful demonstration of **visibility and policy tests**.
- **A corpus that small can't establish production retrieval quality or scale.**
- **A plausible dense baseline and a passing finite suite don't prove universal zero leakage.**
- Visibility differs by persona:

| Persona | Sees |
|---|---|
| **Account manager** | Contract terms, without root-cause details |
| **Engineer** | Root cause and credit eligibility, without the contract |
| **Contractor** | Neither |

### Label bugs and masked rules

- One evaluation bug **labelled an allowed contract a leak**.
- Separate two lists:
  - `forbidden_docs`: presence **violates policy**.
  - `distractor_docs`: presence **hurts relevance**.
- **Test policy rules in isolation:** one broad deny can **mask** a broken embargo or region rule.
- Keep **deterministic security assertions** apart from **nondeterministic model answer scoring**.

### The reference project's commands

These describe **that project**, not executable features of this reader:

```sh
python scripts/demo_access_control.py --matrix
python scripts/evaluate.py --kinds security
```

- The source reports the visibility-matrix command ran **without model cost in roughly two seconds**.
  - That's a **historical observation** about the reference project, not a runtime measured here.
- The second command runs the **security gate**.
- **Reproduce those behaviours in the real implementation with explicit expected permissions.**

### What the trace records

- Request and tenant IDs, **privacy-preserving identity references**, source event/content versions, ACL/index/policy versions, candidates, selected evidence, citations, model/prompt versions, tool calls, stage latency, tokens, cost and final outcome.
- **Govern access to traces** and keep only what diagnosis needs.
- **A raw prompt dump isn't a privacy policy.**
- Operators must be able to tell apart:
  1. retrieval failure,
  2. policy rejection,
  3. absent source data,
  4. generation error,
  5. citation mismatch.

> **Soundbite:** "Twenty-two documents and nine personas prove the mechanism, not production scale, and a finite suite never proves universal zero leakage."

---

## 6. Latency, cost and changed constraints

### Cost

- **Measure each cost driver** before choosing a cheaper design:
  - ingestion embeddings,
  - search,
  - reranking,
  - input/output tokens,
  - storage.
- Attribute the total to a **tenant and completed workflow**.
- Levers: reduce repeated work and unnecessary context, tune candidate counts, **rerank selectively** where the measured gain warrants it.
- **Route simple lookups and difficult synthesis separately.**
- **Both routes pass their evidence and permission tests; the cheaper route doesn't get weaker access controls.**

### The legal-documents pivot

1. Identify the users: **lawyers, sales, procurement or executives**.
2. Identify approved sources, acceptable risk, permission representation and human escalation.
3. The source permits a response **under eight seconds** in this variant.
4. **Mandatory citations and escalation** make a slower supported answer preferable to a fast unsupported legal conclusion.
5. Start with **a few approved documents**, cheaper lookup, and stronger synthesis only where justified.

### The 100 ms pivot

- A **100 ms complete-answer** requirement **changes the architecture**.
- The source contrasts **ordinary RAG around 1.5 seconds** with:
  - cached embeddings,
  - fast authorised retrieval,
  - verified answer caches,
  - precomputed head questions.
- **Keep live generation off that hot path** unless measurements show it fits.
- **Time to first token isn't time to a complete verified answer.**
- The source's **roughly 0.4-second** provider example is a **historical comparison, not a current service guarantee**.
- **A verified semantic cache still needs permission and source-version validity checks.**

> **Soundbite:** "At 100 milliseconds the answer is precomputed or a verified cache, still checked against current permissions."

---

## 7. References and source context

### What the references qualify

- **Concurrency estimate:** use **mean arrival rate and mean duration**, as in AWS's concurrency calculation.
- **Filtered approximate search:** Elastic's filtered kNN documentation separates **result eligibility** from **graph exploration**.
- These references **qualify the mechanisms**; they **don't certify** this case's illustrative targets.

### Boundaries on the claims

- Tables and diagrams keep the **source case data**.
- **Numerical targets are illustrative** unless explicitly identified otherwise.
- This adaptation consolidates the source's interview, deep-dive, cheat-sheet and full-pack versions.
- The source reports a **27 September 2026 fact-check** and a **4 November 2026 update**. Its dated implementation examples and illustrative thresholds keep that context.
- **Consult current product documentation** before selecting APIs or promising a performance target.

### Reference list

- [AWS Lambda: concurrency calculation](https://docs.aws.amazon.com/lambda/latest/dg/configuration-concurrency.html)
- [Elastic: filtered kNN search](https://www.elastic.co/docs/solutions/search/vector/knn/filtered-knn-search)
- [OWASP Top 10 for LLM Apps 2025 - LLM08 Vector and Embedding Weaknesses](https://genai.owasp.org/llmrisk/llm082025-vector-and-embedding-weaknesses/)
- [Pinecone: The Missing WHERE Clause in Vector Search](https://www.pinecone.io/learn/vector-search-filtering/)
- [Qdrant: Pre-Filtering vs Post-Filtering](https://qdrant.tech/blog/pre-filtering-vs-post-filtering/)
- [Chroma Docs - Metadata Filtering](https://docs.trychroma.com/docs/querying-collections/metadata-filtering)
- [Cormack, Clarke & Buettcher 2009, Reciprocal Rank Fusion (SIGIR)](https://cormack.uwaterloo.ca/cormacksigir09-rrf.pdf)
- [Anthropic, Introducing Contextual Retrieval](https://www.anthropic.com/news/contextual-retrieval)
- [OpenSearch document-level security](https://docs.opensearch.org/latest/security/access-control/document-level-security/)
- [Microsoft 365 Copilot federated connectors overview](https://learn.microsoft.com/en-us/microsoft-365/copilot/connectors/federated-connectors-overview)
- [Microsoft Entra: How application provisioning works](https://learn.microsoft.com/en-us/entra/identity/app-provisioning/how-provisioning-works)
- [Artificial Analysis LLM leaderboard (TTFT)](https://artificialanalysis.ai/leaderboards/models)
- [Google Drive Help: Learn about folders with limited access](https://support.google.com/drive/answer/14254362?hl=en-GB)

---

## Quick Recall: Lines to Say in the Interview

- "Flattening every source into one employee group changes who can read the content."
- "Missing permissions exclude the record; nothing is indexed without a usable ACL."
- "A tombstone suppresses retrieval without erasing the audit."
- "Pre-filter keeps the candidate budget for permitted evidence; the post-check catches what the index copy missed."
- "Seven rules, and the last one is default deny."
- "B scores 2 over 62 and beats A's 1 over 61: rank fusion, not raw scores."
- "HyDE text is a search aid, never evidence."
- "Vector store down, I serve a labelled keyword answer. Policy engine down, I refuse."
- "The cheaper route doesn't get weaker access controls."
