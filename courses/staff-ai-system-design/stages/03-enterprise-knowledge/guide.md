# Stage 3: Enterprise Knowledge

Alice in Tenant A asks, "What confirmation do we need before promising a supplier delivery date?" Stage 1 could draft from supplied text. Stage 2 could prepare a document asynchronously. Neither could find a current policy Alice is allowed to read. This stage adds the path from a changing source document to authorised, versioned context before an answer is generated.

The procurement customer remains hypothetical, and all corpus sizes, timings and capacity figures are illustrative. The executable uses text fixtures, current local metadata and SQLite FTS5, SQLite's built-in full-text search. It calls none of these:

- a hosted model
- an embedding API, a service that turns text into number vectors called embeddings
- a real document connector, the component that reads a source system
- a PDF parser.

Estimated study time: six to eight hours.

## 1. Understand the Problem

**In this part:**

- Recall what Stages 1 and 2 built.
- Explain three ways a naive search index gives the model untrustworthy context.
- Match five concrete changes to their formal names.
- List the modules this stage teaches and their depths.

### Inherit the Real System

**What you need from earlier stages.** [Stage 1](../01-mvp/guide.html) gave the platform trusted tenant and user scope, the short draft API and saved history. [Stage 2](../02-distributed-execution/guide.html) added durable acceptance, leased worker ownership, guarded completion, bounded tools and explicit unknown external outcomes. [Its snapshot](../02-distributed-execution/architecture-after.md) and [ADR-002](../../architecture/decisions/ADR-002-durable-execution.md) are the starting architecture, including the Queue, Workers, model adapter and proposed metadata-only Telemetry.

```mermaid
flowchart TD
 C[Client: Alice] --> A[AI App Service]
 A --> Q[Queue: durable preparation job]
 Q --> W[Workers: approved tools]
 W --> D[Metadata DB: saved result]
```

Before diagram. Work survives safe worker failure, but no connector, index or current-document retrieval exists. Identity/Policy and model roles remain, though not drawn.

### The Failure Is an Untrustworthy Context

Try the obvious shortcut: index every supplier document and feed the top results to the model. Three things can fail:

1. A newer policy replaces the indexed paragraph.
2. A deleted document stays searchable.
3. A highly relevant restricted pricing note outranks Alice's readable policy.

Asking the model to hide a restricted paragraph after it receives it is already too late. Alice needs a cited answer from the current supplier policy, or an honest refusal when no authorised evidence exists. Trusted retrieval code decides which text may cross the hosted-model boundary. Neither a relevant keyword nor a model instruction can grant access.

| Concrete change | Formal term | Consequence |
| --- | --- | --- |
| Keep the exact bytes from each observed source version | Immutable object and version | Reproduce what was indexed. Old bytes need retention and deletion policy |
| Split a policy into passages with source references | Chunking | Retrieval can choose passages. Boundaries can lose surrounding meaning |
| Build a lookup structure rather than scan every document | Search index | Faster candidate discovery. Publication and freshness become an operational boundary |
| Record that a document was deleted, including its newer version | Tombstone | A late older event cannot silently bring it back |
| Attach source, version, and passage to returned text | Provenance and citation | A reader can inspect the evidence. A citation alone does not prove the generated claim follows it |

### Coverage and Outcomes

| Module | Treatment | Assigned depth and stage evidence |
| --- | --- | --- |
| 6.3 Object storage and data lifecycle | Taught at mapped depth | D1: immutable versions, publication pointers, retention and orphan trade-off |
| 8.1 Document ingestion and indexing | Taught at mapped depth | D3: versioned events, extraction and chunks, replay, update and delete, and partial failure tests |
| 8.2 Search architecture | Taught at mapped depth | D3: lexical, semantic and hybrid choice, permission-filtered ranking, relevance fixture and context construction |
| 4.2 Messaging and event streams | Revisited from Stage 2 | D3: apply redelivery to idempotent version publication and out-of-order source events |
| 8.3 Enterprise retrieval governance | Context only | Stage 6, D3: baseline trusted filtering now, enterprise policy lifecycle later |
| 14.1 Evaluation architecture | Deferred | Stage 8, D3: a local relevance fixture is not a versioned production evaluation or release platform |

Terms in this table are explained in Part 2.

After this stage you can:

- trace a connector event to published chunks
- choose a search strategy
- prove duplicate and old events do not corrupt the visible version
- block restricted or revoked context
- return current citation identifiers

D1 object storage stays at the level of purpose and trade-offs, not storage internals.

## 2. Learn and Design

**In this part:**

- Separate preserving a source version from publishing it.
- Reject duplicate, conflicting and late source events.
- Choose lexical, semantic or hybrid search for this corpus.
- Filter by tenant, version and permission before the model sees any text.

### Ingestion Has Two Different Promises

A **connector** reads an approved source system and emits an event envelope such as `(tenant A, supplier-policy, version 2, operation upsert, source cursor)`. The **cursor** marks how far the connector has read. Trust the source only through a connector identity and approved scope, and treat user-supplied text as untrusted content. Validate type, size and parser limits before extraction, and isolate the parser. The fixture accepts already extracted text up to 20,000 characters, not uploaded files.

The two promises come in order:

1. **Preserve.** Store immutable source bytes under a tenant, document and version identity.
2. **Publish.** Prepare passages and make one consistent version visible.

In production, an object store and a search service are separate systems. A failure between the two steps can leave an **orphan object**: stored but not yet published. It must never expose a half-built visible document. The exercise keeps objects in a blob table, then updates current metadata and FTS passages atomically in a second transaction.

**Revisit: messaging and redelivery (4.2).** [Stage 2](../02-distributed-execution/guide.html) taught at-least-once delivery: events can repeat, so consumers make repeats harmless. Source events can also arrive out of order. Source events now use that job path. What is new is a version rule for each repeat:

- A repeated version with the same body is a no-op.
- Reusing an immutable identity for different text is a conflict.
- An older event cannot replace a newer published version or tombstone.

The exercise uses increasing integer versions. Real connectors may give opaque revision IDs or cursors, so define a source-specific ordering rule. Never compare arbitrary revision strings alphabetically.

**Permissions are separate from content.** A permission change can revoke Alice without changing document bytes. The local `policy_epoch`, a separate counter from Stage 2's job epoch, rises whenever the reader list changes. A trusted live read checks that Alice is still allowed before context assembly. If the connector has not seen an upstream revocation, this store cannot know. So state a freshness contract, and fail closed when policy information is missing or expired. Immediate global revocation is not demonstrated.

**Go deeper:** [Permission-Aware Ingestion](https://forwarddeployedprep.com/learn/production-ai/enterprise-rag-in-production/permission-aware-ingestion) feeds content and permissions separately and handles two kinds of revocation. [Duplicates in Both Directions](https://forwarddeployedprep.com/learn/engineering-foundations/distributed-systems-essentials/duplicates-in-both-directions) shows inbound deduplication by event ID.

### Passages, Parsing, and Publication

**Chunk boundaries.** In production, extract text with page and section offsets, parser version, source version and chunk IDs. Choose boundaries that keep a supplier rule with its qualifier. Too-small chunks can split "confirmation required" from its exception. Too-large chunks waste context and blur ranking. The fixture splits on blank paragraphs and uses `(document, version, paragraph index)` as provenance, offsets that may not survive parser changes.

**Publication design.** Publishing each passage as soon as it is ready is fresher, but readers may see a half-built document. Publishing the whole version at once, chosen here, keeps visibility consistent but delays freshness. A new parser or chunking configuration needs a new index **generation** (a separately keyed set of chunks) or an equivalent key, so old and new chunk identities never mix silently.

**Failed extraction is a failed job**, never an indexed empty document. Retry safe extraction with Stage 2's job protocol. A later embedding call would add an external dependency with its own ambiguity and cost, which durable job state does not remove.

**Deletion.** A delete event publishes a newer tombstone and removes visible search passages. Retain enough version metadata to reject a late upsert. Object lifecycle governance is introduced at D1 here, not implemented as a production erasure service. Old object bytes, backups and search-service replicas need their own deletion and retention policy. Removing a search hit is not a verified physical erase.

**Go deeper:** [Splitter Fundamentals](https://forwarddeployedprep.com/learn/llm-and-retrieval/chunking-and-indexing/splitter-fundamentals-character-recursive-token-and-structure-aware) compares chunk sizes, overlap and structure-aware splitting. [Incremental Indexing](https://forwarddeployedprep.com/learn/llm-and-retrieval/vector-stores-and-index-operations/incremental-indexing-indexing-api-and-record-manager) shows idempotent re-indexing and what each cleanup mode may delete.

### Choose Search for This Corpus

**Lexical** search matches query words, and **BM25** ranks those matches by term frequency (with saturation), term rarity and document length. **Semantic** search compares embeddings, which place similar meanings close together.

| Choice | Strength | Cost or failure | Decision |
| --- | --- | --- | --- |
| Lexical full-text search with BM25-style ranking | Exact supplier names, identifiers, and explicit policy language | Misses paraphrases. Corpus and tokenisation affect ranking | Choose SQLite FTS5 for this local baseline |
| Dense-vector semantic retrieval | Related meanings can match different wording | Embedding cost, model and index version, approximate search and permission design | Compare conceptually. No fake embeddings in executable |
| Hybrid lexical plus semantic candidates | Combine identifier and paraphrase recall | Fusion tuning, two failure paths, larger evaluation burden | Revisit when measured relevance requires it |
| Scan all source text per question | Very small disposable corpus | Repeated work grows with corpus. Policy and version joins still needed | Reject for repeated enterprise retrieval |

**Relevance is not permission.** Search finds candidates. An authoritative policy and version check decides which are usable. Restrict tenant, current version, deleted state and allowed readers before choosing the final top-k contexts, the k best passages. Recheck current metadata before building model context, and load stored text rather than trusting a hit body the caller supplied. Prompts cannot replace these trusted request and resource checks ([OWASP's authorisation guidance](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)).

**How the fixture searches.** SQLite FTS5 provides full-text query syntax and a BM25 ranking function (see its [primary documentation](https://www.sqlite.org/fts5.html)). Lower FTS5 BM25 scores sort first here. The code builds quoted word terms itself and never accepts raw search-operator syntax. It applies scope, current-version and reader predicates in SQL before the result limit, so restricted high-scoring hits cannot fill the final context list.

**Semantic is not truth**, just a different representation. [Elastic's semantic text documentation](https://www.elastic.co/docs/reference/elasticsearch/mapping-reference/semantic-text) shows its embedding and chunking version concerns, with no Elasticsearch installed here. Adopt it only after an authorised relevance set shows which lexical misses matter.

```mermaid
flowchart TD
 S[Source connector: version and permissions] --> Q[Queue and ingestion Workers]
 Q --> O[Immutable object versions]
 O --> I[Chunk publication and Search Index]
 I --> G[Current version and trusted policy gate]
 G --> M[Model adapter: authorised context only]
 M --> H[Saved answer with citations]
```

After diagram. Connector, worker and metadata roles stay under application control. Documents are untrusted content. Only permitted current context crosses the hosted-model boundary. The fixture keeps objects, metadata and FTS in one SQLite file.

**Go deeper:** [Dense and Sparse Hybrid Retrieval](https://forwarddeployedprep.com/learn/retrieval-quality-engineering/retrieval-hybrid-rerank/dense-sparse-hybrid-retrieval-with-bm25-and-ensembleretriever) explains BM25 and when hybrid retrieval pays off. [Why Access Control Shapes Enterprise RAG](https://forwarddeployedprep.com/learn/production-ai/enterprise-rag-in-production/why-access-control-shapes-enterprise-rag) shows why a pre-filter inside the tenant plus a post-check beats filtering after retrieval.

### Checkpoint 1: Filter Before the Model

The most relevant passage is a restricted supplier discount. Can we send it to the model with an instruction not to reveal it?

<details><summary>Reveal after answering</summary><p>No. The text has already crossed the access boundary if the model receives it. Exclude unauthorised material in trusted retrieval and context code before generation. Relevance and permission are different decisions, and a prompt is not an access-control mechanism.</p></details>

## 3. Observe and Experiment

**In this part:**

- Trace a source event through to cited context, including deletion and revocation.
- Follow version 1, version 2 and a tombstone through a worked example.
- Size an index and an ingestion pipeline without invented benchmarks.
- Predict which evidence may leave the application, then run the tests.

### Request Walkthrough

The [offline walkthrough](guide.html#request-walkthrough) follows ingestion through cited context. Choose current authorised text, a source deletion or a permission revocation. The static path below needs no scripting.

```mermaid
sequenceDiagram
 participant S as Connector
 participant W as Ingestion worker
 participant D as Metadata and Index
 participant A as AI App Service
 participant M as Model adapter
 S->>W: Durable versioned event via Queue
 W->>D: Preserve immutable source version
 W->>D: Publish chunks plus current pointer
 A->>D: Query with trusted tenant/user
 D-->>A: Ranked permitted current candidates
 A->>D: Recheck version, tombstone and policy
 alt Evidence remains authorised
 A->>M: Construct permitted context with citations
 else Deleted, revoked or stale
 A-->>A: Remove evidence; refuse if none remains
 end
```

Sequence diagram. The final gate is a local current-policy read. An upstream permission change the connector has not yet seen is outside the fixture's guarantee.

| Step | Responsible input | Output and possible failure |
| --- | --- | --- |
| Observe | Connector has source identity, cursor, version and operation | Valid event enters durable job path. Missed source changes require reconciliation |
| Preserve | Ingestion worker receives immutable source bytes | Blob version stored. Identity conflict rejects changed bytes |
| Publish | Worker supplies parsed passages and metadata | One visible generation commits. Partial preparation stays invisible |
| Retrieve | API supplies trusted scope and bounded query | Ranked authorised current candidates. Raw caller operators are not executed |
| Recheck | Context builder reads current version, deletion and readers | Revoked, deleted or stale evidence is removed before context leaves trusted code |
| Cite | Model adapter receives only allowed context | Source, version and chunk references accompany evidence. No evidence means no grounded answer |

### A Worked Supplier-Policy Example

1. **Version 1** says "Supplier delivery date requires written confirmation." A second paragraph covers overdue deliveries. A separate restricted document mentions secret discounts and is readable only by `manager`. Tenant B has its own agreement. Querying "delivery confirmation" as Alice returns the allowed policy passage, cited as `supplier-policy:v1:c0`.
2. **Version 2** replaces the policy with a portal-confirmation rule. Publication deletes the old passages and moves the current pointer atomically in the local store. A stale version-1 hit is rejected during context assembly.
3. **A tombstone at version 3** arrives. A late version-2 upsert can no longer restore search visibility.
4. **Alice loses access** between search and context assembly. The current recheck removes the hit, though it was relevant a moment ago.

**What the test proves:** retrieval and citation construction, not a hosted answer's factual correctness. The application should separate quoted evidence from instructions, cap context, keep citation IDs and refuse unsupported policy claims. Document text may contain hostile instructions. Being readable does not make it trusted control input. Tool allowlists and ownership checks still run outside the model.

**Go deeper:** [Answers With Sources and Per-Claim Citations](https://forwarddeployedprep.com/learn/retrieval-quality-engineering/end-to-end-rag-systems/answers-with-sources-and-per-claim-citations) shows what a citation schema does and does not guarantee. [Prompt Injection and Egress Control](https://forwarddeployedprep.com/learn/production-ai/security-tenancy-prompt-injection/prompt-injection-and-egress-control) covers hostile instructions hidden in documents.

### Size and Throughput Without Invented Benchmarks

**Index size.** Assume 1,000 documents, 10 chunks/document and 500 tokens/chunk. That is 10,000 chunks and five million chunk tokens before overlap. If a hypothetical embedding had 768 float32 dimensions (four bytes each), raw vectors alone would use `10,000 × 768 × 4 = 30,720,000 bytes`, about 29.3 MiB. Index overhead, text, metadata, replicas and old generations add more. This is not a real service footprint or a recommended dimension.

**Embedding throughput.** At 200 changed documents/hour and 10 chunks/document, 2,000 chunks change each hour. At an assumed 0.5 seconds of embedding work per chunk, that needs 1,000 worker-seconds/hour. One always-available worker has 3,600 seconds/hour in this idealised arithmetic. Quotas, parsing, bursts, retries and batching change real capacity. The lexical fixture makes no embedding calls and proves no embedding throughput.

**Extraction throughput.** Stage 2's serial extraction takes 20 seconds/document, so 200 changes/hour need 4,000 worker-seconds/hour before indexing. That exceeds one worker's hour. Three independent workers have nominal headroom only if external and storage limits allow it. Find the bottleneck at each pipeline stage, not just the final model call.

### Lab: Which Evidence May Leave the Application?

Open the [policy and version experiment](guide.html#lab). Two controls vary identity and evidence condition for one candidate, version 2 of the supplier policy. It models a trusted gate, not search latency.

| Case | Identity and event | Context chunks | Citation and decision |
| --- | --- | --- | --- |
| Allowed | Alice, current document | 1 | `supplier-policy:v2:c0`. Context allowed |
| Revoked | Unauthorised identity, current document | 0 | No citation. Trusted policy blocks |
| Deleted | Alice, tombstone | 0 | No citation. Deleted evidence blocked |
| Stale | Alice, old indexed version | 0 | No citation. Current-version gate blocks |

A blocked case means no model call is made on this grounded-answer path, because no evidence remains. The separate drafting API still works. Real mixed results may keep other permitted passages. The model is deterministic, uses one candidate, and has no network or hidden relevance score.

Run the Python tests from the workspace's parent directory:

```bash
python3 courses/staff-ai-system-design/stages/03-enterprise-knowledge/labs/test_knowledge.py
```

[knowledge.py](labs/knowledge.py) uses a real SQLite FTS5 index with immutable and current metadata tables. The tests cover scoped relevant results, duplicate publication, content replacement, tombstone ordering, revocation between search and context, forged and stale hits, orphan publication failure, immutable-version conflict and query syntax. A pipeline test also claims and completes an ingestion event through Stage 2's durable job store. Python must include SQLite FTS5 and JSON functions. A missing extension is a prerequisite failure, never permission to substitute an untested search engine.

**Practice tasks.** For D3, add an allowed policy paraphrase and an exact supplier code, then measure retrieval hits against a small labelled set before changing ranking. **Recall@k** is the relevant passages retrieved in the top k divided by all labelled relevant passages for the query. **Precision@k** is the share of the top k that is relevant. The local test has a tiny relevance expectation and is not a production quality benchmark. For D1 object lifecycle, explain which blob can be orphaned and why pointer rollback must keep the previous readable version.

**Go deeper:** [Component and Trajectory Metrics](https://forwarddeployedprep.com/learn/production-ai/evaluation-and-release-gates/component-and-trajectory-metrics) places retrieval recall@k among the other evaluation metrics.

### Checkpoint 2: Delete Versus Late Update

A deletion at version 3 commits, then a delayed version-2 content event arrives. Which state should be visible?

<details><summary>Reveal after answering</summary><p>The newer tombstone remains authoritative. The old content event may leave an orphan immutable blob, but it cannot replace the visible pointer or recreate searchable passages. Replaying an old event is different from an authorised new version that deliberately restores a document.</p></details>

## 4. Think Like a Staff Engineer

**In this part:**

- Choose the signals that separate "not ingested", "not relevant" and "not allowed".
- Diagnose an old-policy answer before blaming the model.
- Defend lexical-first search, coherent publication, late permission checks and citations in four interview questions.

### Production Signals and Failure Diagnosis

**Signals to track:** source-cursor lag, oldest ingestion-job age, parser failures, index publication lag, version mismatches, deletion lag, policy freshness, rejected context, empty authorised results and per-query relevance. Internally, separate "not ingested", "not relevant" and "not allowed". Externally, never let an error reveal that a restricted document exists. Join source version, job ID and request ID in protected metadata traces.

**Diagnosis:**

- Alice gets an old policy: inspect the connector cursor, the published version and the final context citation before blaming generation.
- An object exists but is unpublished: inspect the failed ingestion attempt. Never point readers to it by hand.
- New access rules are unavailable: apply the stated freshness and fail-closed policy. A stale search copy is never the sole authority for immediate revocation.

**Limits.** A real API adapter caps file size, parse time, context tokens and query length. The fixture bounds only source characters and final result count. It has no production upload security, distributed storage, source authentication or tokeniser. A real search-service migration needs versioned indexes, alias or pointer cutover, deletion and access-list reconciliation, and a rollback that cannot revive restricted data. Stage 6 extends governance on top of this retrieval baseline.

**Go deeper:** [Pushing Policy Into the Index](https://forwarddeployedprep.com/learn/production-ai/enterprise-rag-in-production/pushing-policy-into-the-index) splits a permission policy between what the index can filter and what trusted code must recheck.

### Interview 1: Why Not Start With Vector Search?

**Prompt:** The corpus contains supplier IDs and explicit policy wording. Defend lexical retrieval first.

**Spoken answer:** "Exact identifiers and rule terms are valuable signals here. A lexical index gives us a simple, inspectable baseline with no embedding dependency. I would build an authorised relevance set and inspect paraphrase misses before adding semantic candidates. Hybrid retrieval can help recall, but it adds representation versions, fusion tuning, cost, and another operational path. None of those choices removes tenant or current-policy checks."

**Trade-off:** Simplicity may miss reworded queries. **Changed constraint:** How would multilingual paraphrases change the evaluation and rollout plan?

### Interview 2: What Is an Ingestion Success?

**Prompt:** Object storage succeeded but chunk publication failed.

**Spoken answer:** "Preserving bytes is not publishing a usable document. I keep the prior visible generation and fail or retry the durable job for safe processing. The orphan object is evidence and can be cleaned under policy later. Publication must establish a coherent chunk set and current pointer. A distributed object and search system needs explicit cutover and reconciliation. The local fixture's database transaction is not proof of cross-service atomicity."

**Trade-off:** Consistent visibility delays freshness. **Changed constraint:** When would partial per-page publication be acceptable, and how would the API identify it?

### Interview 3: Where Do Permissions Apply?

**Prompt:** A result was permitted when retrieved but revoked before generation.

**Spoken answer:** "I recheck current trusted policy and version before constructing provider context, loading stored text rather than trusting a supplied hit body. Revoked material is removed. That protects the observed local policy boundary. It cannot guarantee awareness of an upstream revocation the connector has not delivered. I need a source freshness contract and a fail-closed policy for unavailable authority."

**Trade-off:** Live policy checks add latency and availability dependence. **Changed constraint:** Explain how you would bound revocation delay if the source only supports hourly polling.

### Interview 4: Can Citations Prove Correctness?

**Prompt:** Every generated sentence has a source ID. Is the answer trustworthy?

**Spoken answer:** "Source IDs provide traceability, not entailment. The chosen passage may be irrelevant, stale, incomplete, or misrepresented. I verify version and access before context leaves the app, evaluate retrieval separately from grounded answer quality, and preserve citations that resolve to the exact source generation. A missing authorised passage should produce a refusal rather than a fabricated policy answer."

**Trade-off:** Conservative refusals reduce coverage. **Changed constraint:** If several readable policies disagree, what metadata and response behaviour would you require?

## 5. Validate and Carry Forward

**In this part:** recall questions, exit gates, and what the next stage inherits.

### Self-Test and Memory Card

1. **What is immutable?** Each tenant, document and version object identity and its content, not the current publication pointer.
2. **What does a tombstone prevent?** Older observed events from reviving visible deleted content.
3. **When is a relevant hit unusable?** Wrong tenant, unreadable policy, deleted or mismatched current version.
4. **Why re-fetch trusted text?** A caller can forge a search-hit body even when it names an existing allowed document.
5. **What does the local fixture not prove?** Real connector freshness, distributed publication, model faithfulness, or physical erasure.

The 60-second card:

1. Durable source event.
2. Immutable version.
3. Coherent publication.
4. Rank within trusted scope.
5. Recheck before context.
6. Cite the exact passage.
7. Refuse without evidence.

Review after about one, seven, and 21 days.

- [ ] Explain ingestion, publication, and answer grounding in two minutes without notes.
- [ ] Draw the durable Queue and Worker path and the trusted context gate.
- [ ] Defend lexical versus semantic or hybrid retrieval under this corpus.
- [ ] Diagnose stale, deleted, revoked, and partially published evidence with a concrete signal.
- [ ] Run and modify the version, relevance, and negative-access tests.

### Record the Change and Its Limits

[ADR-003](../../architecture/decisions/ADR-003-versioned-retrieval.md) records the versioned retrieval choice, and the [stage snapshot](architecture-after.md) records the after-state.

Stage 4 may add stateless app replicas and caching when this path meets broader enterprise traffic. It must keep authoritative version and permission checks and citeable source identities. A cache hit cannot grant access. No advanced governance, embedding deployment or evaluation platform is added here.

### Primary References

- [SQLite FTS5](https://www.sqlite.org/fts5.html): full-text matching and ranking used by the runnable index.
- [OWASP authorisation guidance](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html): trusted per-resource checks, not prompt-based access.
- [Elastic semantic text](https://www.elastic.co/docs/reference/elasticsearch/mapping-reference/semantic-text): an implementation example of embedding and chunking concerns for the alternative, not an installed dependency.

Sources checked 2 November 2026. Numbers and fixture text are authored examples.
