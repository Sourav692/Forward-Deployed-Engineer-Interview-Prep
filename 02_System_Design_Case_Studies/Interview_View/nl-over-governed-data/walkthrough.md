# Natural Language over Governed Data — Design Walkthrough (Interview Format)

> **The goal:** a governed, read-only analytics assistant where the metric registry defines the answer and the LLM only translates the question and explains a validated result.

## 30-Second Cheat Sheet

- **Open with the risk:** valid SQL for **booked** revenue when Finance expects **recognised** revenue. The query succeeds and nobody gets an error.
- **Three controls from release one:** a **semantic layer**, a **read-only, cost-bounded** warehouse boundary, and an explicit **"I don't know which definition you mean"**.
- **Correctness dominates:** a fast, confidently wrong answer is the worst outcome. Ask, narrow or refuse beats guessing.
- **Registry before schema:** resolve a named, versioned metric before touching any physical table.
- **Ambiguity gate with a number:** the insurer's clarify node fires **below 60%** (an example, not universal).
- **SQL is an untrusted proposal:** AST policy check, scan budget, read-only gateway, **on-behalf-of** execution, entitlements rechecked.
- **Fail closed on policy, degrade on everything else.** Never swap in an unrestricted service account.
- **Release gate = semantic correctness**, not execution success. Roll out **ten metrics** at a time.

> **Short answer to "What are the requirements?" (source's version):** "Functionally, pin the metric, generate checked read-only SQL, and explain from the result. Non-functionally, warehouse ACLs, scan budgets, 3 to 8 second interactive asks, and a replayable query-run record."

---

## 1. Name the wrong-answer risk before drawing anything

### The risk

- A model generates valid SQL for **booked revenue** when Finance expects **recognised revenue**.
- The query succeeds. The executive gets **the wrong number with no error** to warn them.
- So the design needs a **governed definition** and a **check that the query implements it**, as well as SQL generation.

### The reframe: governed decision support

- The assistant translates questions into **business definitions that named owners have approved**.
- **Three controls from the first release:**
  1. A **semantic layer** of governed metric definitions.
  2. A **safety boundary** around the warehouse that is **read-only and cost-bounded**.
  3. An explicit way to say **"I don't know which definition you mean"** instead of guessing.

### Three graded answers

| Answer | What it does | What it misses, or proves |
|---|---|---|
| **Weak** | LLM writes SQL against the schema and runs it | Who owns metric definitions; allows an unapproved reading of revenue; no AST validation, no cost bound, no way to notice a confident wrong answer |
| **Average** | Adds a semantic layer, validates before running, executes read-only with row limits, logs every query | Never says what happens when the question is **ambiguous**, the **schema drifts**, or the **prose disagrees with the table** |
| **Strong** | Consults the metric registry **before any physical table**; turns ambiguity into a clarifying question; parses SQL into a tree and checks policy and a scan budget before a read-only gateway sees it; **re-checks entitlements at execution** | Proves the design on **ten governed metrics with golden cases** before any executive sees output |

### Non-goals (the scope fence)

- Users **can't author write queries** or modify data.
- It answers a **governed set** of business questions. It's **not a general exploration tool** for every warehouse table.
- It **doesn't define what "revenue" means.** The business decides; the semantic layer records it; the assistant never decides it on the fly.

---

## 2. Ask the questions that change the design

- Ask **before sketching a box**. Each answer decides a component.

### The interview-guide version

| Question to ask | What it's really asking | What you then decide |
|---|---|---|
| Who owns "revenue", "active customer" and the other first ten metrics? Is a semantic layer already approved? | If Finance means recognised and Sales means booked, who wins? Or does that dictionary exist? | Registry scope, owners, wire to an existing layer or build one |
| Which warehouse, dialect and approved datasets are in scope? | Snowflake over approved finance views, or every table in the lake? | SQL generator, catalog adapter, parser and policy rules |
| Where are row and column permissions enforced today? | If a regional manager asks for all salaries, does the warehouse already hide those rows? | Reuse warehouse **ACLs**, or build the missing layer |
| When a term maps to two metrics or grains: clarify, refuse, or send to an analyst? | "Active customer" as 30-day or 90-day: ask, refuse, or hand it over? | Ambiguity gate and review queue |
| What are the latency and scan-cost limits? May large requests run async? | A question scanning a year of events: block, queue, or blow the warehouse bill? | Query budget, timeouts, cache and async queue |
| Must users see SQL, lineage, freshness, and a reconstruction of past answers? | Next quarter, can we prove which SQL and metric version produced last month's board number? | Response format and the append-only `QueryRun` record |
| Which explanations are board-facing or action-triggering? | FYI chart, or will someone change prices from this answer? | Extra checks and the human-review line |

> **ACL** = access control list: who may see or change a thing.

### The full design's version

- Two of its questions are worth adding: **how often definitions change and who approves a change**, and **which ten metrics matter most**.

| Question to ask | What the answer decides |
|---|---|
| Who owns each metric definition, how often do definitions change, who approves a change? | Whether a metric registry exists as a product; the named owner per domain |
| Is there already a semantic layer or metrics catalog, or must we build one? | **The largest single scope decision** in the project |
| Which SQL dialects and warehouses are in scope? | Generation and validation breadth; one dialect or many |
| Tolerance for latency vs cost? Sync, or async and cached? | Where the sync/async boundary sits |
| Is row- and column-level security already enforced by the warehouse, or would the assistant reimplement it? | Reuse or rebuild authorisation; **rebuilding is the classic bug** |
| When unsure: ask, refuse, or escalate to an analyst? | The ambiguity gate's three modes |
| Which ten metrics matter most, and what does "revenue" mean: booked, recognised or collected? | The **MVP** scope and the first golden cases |
| What audit evidence must exist to reconstruct why a number was produced? | The query-run record's schema |

> **MVP** = minimum viable product: the smallest version real users actually use.

### Map the people

- Four groups want different things, and the architecture must satisfy **all of them at once**.
- That tension is why the **semantic layer** and the **policy and cost validator** are first-class components, not afterthoughts on a chat UI.

| User | Wants | Failure they notice first | What the assistant gives them |
|---|---|---|---|
| **Executive** | Fast, correct answers, never "let me check with analytics" | A plausible number with the wrong definition | Governed answers with the definition shown, variance explained, uncertain cases escalated |
| **Analyst** | Repetitive definitional lookups off their plate, no invented interpretations | The assistant redefines a metric they maintain | Golden cases they review; escalation queue; analyst stays source of truth during shadowing |
| **Data / platform engineer** | Bounded blast radius: no whole-warehouse scans, no restricted-column leaks, no budget blowups | One ambiguous question exhausting concurrency | Read-only gateway, scan budgets, warehouse-native policies reused |
| **Metric owner** | One versioned definition every consumer shares | Two answers to one question | The registry as the single artefact, with approval on change |

### Two more personas (from the practice worksheets)

- **Executive Dashboard Assistant user:** asks KPI questions; the assistant maps to governed metrics, retrieves dashboard and data context, explains variance, cites definitions, escalates uncertain answers to analysts.
- **Retail Demand Forecast Explanation Assistant user:** a planner reviewing forecast variance who asks why demand changed. The assistant explains drivers from sales history, promotions, weather, inventory and events, and recommends planning actions **a person reviews**.
- **Neither changes the architecture.** Both add a **variance-explanation step** after the query (step 9).

---

## 3. State requirements as testable constraints

### Correctness dominates

- A **fast, confidently wrong answer** is the single worst outcome: the executive can't tell it's wrong.
- So the system **trades latency for safety every time**.
- Asking, narrowing scope or refusing **all beat guessing**.
- **Depth on ten metrics** beats shallow coverage of the whole warehouse.

### Functional must-haves (one pipeline, in order)

1. **Resolve to a governed metric first**, before any physical schema.
2. **Retrieve only** the permitted tables, joins and freshness context needed, never the whole schema.
3. **Detect ambiguity and ask**, never silently pick between two approved meanings.
4. **Produce dialect-specific SQL** from the narrowed context only.
5. **Parse into an AST** and enforce policy against **the tree, not the text**: tables, columns, joins, query shape, estimated scan.
6. **Estimate cost and execute read-only**, with limits, through a gateway.
7. **Return** the result with the exact SQL, metric lineage and caveats such as snapshot staleness.
8. **Generate prose from the structured result** and check it against the numbers.
9. **Audit each run:** actor, decision, SQL hash, bytes scanned, and the metric, schema and policy versions used.

- **The source's must-have pipeline figure:** question → resolve governed definition → retrieve schema + freshness → ambiguous? (yes → clarifying question) → generate SQL → parse to AST + enforce policy → estimate cost + apply limits → execute read-only → answer with SQL, lineage, caveats.

### Should-haves (from the copilot personas)

- Show **confidence, missing evidence and the escalation reason** when uncertain.
- Collect feedback and reviewer corrections **for evaluation, never for ungoverned training**.
- Admin controls: source inclusion, freshness thresholds, policy rules, blocked actions, audit export.
- **Can wait:** richer query planning, human approval for ambiguous cases, learned query ranking, federated sources, semantic search over data dictionaries.

### "Good" for the MVP

- **Reliably answers ten governed metrics with full lineage and explainability.**
- If it can't, it isn't ready to become a general interface to the warehouse.

### Non-functional targets (interview guide)

| Requirement | Example target / constraint |
|---|---|
| **Correctness** | Outranks speed; valid SQL for the wrong metric still fails |
| **Security** | Warehouse-native row/column policies and entitlements on every execution |
| **Fail-closed** | A policy failure or suspicious scan doesn't run |
| **Latency** | Interactive **3 to 8 s**; longer work async and visible |
| **Cost guards** | Row limits, timeouts, date windows, scan budgets |
| **Operability** | Versioned metric/schema cache with **TTLs**; narrow credentials; redacted logs |

> **TTL** = time to live: how long a cached item stays valid.

### Constraints stated so a test can fail them (full design)

- The **3 to 8 second** figure comes from the copilot personas: **an example to confirm with the customer**.

| Constraint | Stated so it can be tested |
|---|---|
| **Correctness** | A fast, confidently wrong answer is the worst outcome; trade latency for safety every time |
| **Latency** | User-facing path synchronous; anything that only improves future answers → background queues. Interactive 3 to 8 s for copilot personas; longer workflows async with progress state |
| **Security** | Read-only identity reaching only approved datasets; warehouse-native row/column policies **reused, not reimplemented**. **SSO**, encryption in transit and at rest, secrets management, no training on customer data unless the contract allows |
| **Compliance** | Append-only query runs: actor, SQL hash, policy decision, bytes scanned, schema and metric versions |
| **Reliability** | **Fail closed** on policy evaluation, planner timeouts and suspicious scan volume. **Degrade** on formatting or explanation failures |
| **Cost** | Scan budgets, row limits, timeouts, bounded date windows: an unbounded query is a reliability problem as well as a bill. Token budgets and small models for routing |

> **SSO** = single sign-on: one company login, and the source of the user's identity for permissions.

### Give every requirement an owner

- A requirement with no component **won't happen**.

| Requirement | Primary component(s) |
|---|---|
| Anchor on a governed definition | Semantic metric registry, consulted first |
| Retrieve only what's needed | Schema retriever with catalog cache, TTLs and version stamps |
| Ask rather than guess | Ambiguity check with a confidence threshold |
| Dialect-specific generation from narrowed context | SQL generator, stateless |
| Policy against the tree | AST parser, policy and cost validator |
| Bounded, read-only execution | Read-only execution gateway with the narrowest credentials |
| Answer with SQL, lineage, caveats | Result summariser with cross-check against the table |
| Reconstruct any number | Append-only query-run store, versioned metrics, schema snapshots and policy bundles |

### The first release

- **Deliberately small:** ten owner-approved metrics, golden question/SQL/result cases, and **analyst shadow review** before a small executive audience.
- **Out of scope:** a general interface to every table, a write-query tool, a machine that defines business metrics.

> **Spoken answer:** "Functionally, pin the metric, generate checked read-only SQL, and explain from the result. Non-functionally, warehouse ACLs, scan budgets, 3 to 8 second interactive asks, and a replayable query-run record."

---

## 4. Give every kind of state one owner

### Three kinds of authoritative state

| Truth | Owner |
|---|---|
| **Physical schema** | Warehouse catalog |
| **Business definitions** | Semantic metric registry, maintained by metric owners |
| **Authentication** | Identity provider |
| **Access decisions** | Policy store |

- **Caches** (schema snippets, metric lookups, recent plans) are only a performance layer, with **TTLs and version stamps** so the system can explain what it used.
- **A cache owns none of this truth.**

### The fourth kind: per-request workflow state

- Question interpretation, candidate SQL, its AST, the validation result, the execution trace.
- **Short-lived.** It must not quietly become hidden durable state.

### Every source the assistant may touch

| Data source | Owner | Freshness | Permission model | Risk |
|---|---|---|---|---|
| **Warehouse** (fact and dimension tables, gold layer) | Data owner | Minutes to daily by table | Warehouse-native row and column security | Join fan-out, unbounded scans, renamed tables |
| **Semantic layer / metrics store** | Metric owners per domain | Changes on approval | Definition-level ownership, versioned | Two definitions of one word; silent overwrite by another team |
| **Warehouse catalog and lineage** | Data platform | Crawled on a schedule | Filtered to what the caller may see | Stale join paths after an overnight rename |
| **BI dashboards** | Dashboard owners | Refresh time per dashboard | Dashboard sharing | Stale refresh presented as current |
| **Financial planning, CRM, ERP** | Finance and sales system owners | Daily to weekly | Source-system roles | Numbers that disagree with the warehouse |
| **Forecasting, POS sales, inventory, promotions, pricing, weather, events** (retail persona) | Planning and merchandising | Daily; feeds hourly | Region and store scope | Stale promotions data; **correlation read as causation** |

> **BI** = business intelligence dashboards. **CRM** = customer relationship management. **ERP** = enterprise resource planning (finance, orders, inventory).

### Three core records

| Record | Fields | Role |
|---|---|---|
| `Metric` | `id, name, definition, dimensions, owner, version` | The governed definition |
| `SchemaAsset` | `id, engine, object, columns, sensitivity` | A physical object and how sensitive it is |
| `QueryRun` | `id, actor, sql_hash, policy_decision, bytes_scanned, result_ref` | The audit record; also stamps **metric, schema, policy, prompt and model versions** so a changed number can be reconstructed |

- Persona-specific records are in the lineage and variance deep dive.

### Versioning rules (say them aloud: they answer "why did this number change?")

- **Retain metric versions** long enough to reconstruct why last quarter's dashboard differs from today's.
  - Also record the **source-data snapshot or as-of time**, and keep the result or an approved reproducible reference.
  - A metric version and SQL hash explain the requested computation, but **can't reproduce the old value** after the underlying rows change.
- **`QueryRun` is write-once and append-only:** incident review and adoption analysis both start from query history.
- **Version every behaviour-shaping artefact:** metric definitions, schema snapshots, policy bundles, generated plans. Without that, the happy path works and **rollout fails**.
- **Idempotency keys** on question submission and feedback, so a retried submit doesn't duplicate.
- **Optimistic concurrency** on metric edits, so one team can't silently overwrite another's definition.

> **Idempotency key** = an ID on a request so a retry is recognised and not processed twice. **Optimistic concurrency** = an edit succeeds only if the version hasn't changed since it was read.

---

## 5. Draw the architecture end to end

- Explain it as a **chain of trust boundaries in dependency order**, not a flat list of boxes.
- **The organising idea:** the LLM interprets and explains; the **registry, policy, warehouse and analysts keep authority**.

### The interview-size view

- **Governed control plane:** versioned metric registry, entitlements and query policy, versioned catalog and lineage.
- **Question path:** user question → identity + entitlements → LLM-assisted metric resolver → **one approved meaning?** (no → clarify or analyst review) → permitted schema + freshness → LLM SQL generator on narrow context → parse SQL AST → **policy + cost check** (fail → deny or narrow) → read-only gateway → warehouse with native RLS/CLS → LLM result summary → **numbers match table?** (no → table only + review alert; yes → answer with SQL, lineage, caveats) → append-only query run.

<!-- DIAGRAM:walkthrough START -->
```mermaid
flowchart LR
  A[Identity + entitlements] --> B[Metric resolver: versioned registry]
  B --> C{One approved meaning?}
  C -- no --> X[Clarify or analyst review]
  C -- yes --> D[Permitted schema + freshness]
  D --> E[SQL generator: narrow context]
  E --> F{AST parse + policy and cost check}
  F -- fail --> Y[Deny or narrow with reason]
  F -- pass --> G[Read-only gateway]
  G --> H[Warehouse RLS / CLS]
  H --> I[LLM result summary]
  I --> J{Numbers match table?}
  J -- no --> Z[Table only + review alert]
  J -- yes --> K[Answer + SQL, lineage, freshness]
  K --> L[(Append-only QueryRun)]
```
<!-- DIAGRAM:walkthrough END -->

### One question in eight steps

1. **Authenticate** and resolve entitlements **before any schema or data lookup**.
2. **LLM-assisted resolver** against the versioned registry. Several supported meanings of "revenue" → clarify or escalate; **don't guess**.
3. **Retrieve only** the allowed schema, join path, lineage and freshness facts for the selected metric.
4. **Generate dialect-specific SQL** from that narrow context. The model **proposes** a query; it doesn't approve one.
5. **Parse into an AST**; enforce table, column, join and read-only rules; **recheck entitlements**; estimate scan cost. Reject or narrow anything unsafe or over budget.
6. **Execute through a bounded read-only gateway**, running **as the user (on-behalf-of)** so native row/column security applies to them, with timeout and row limits.
7. **Summarise** the structured result and **verify every number** against the table. Mismatch → table alone + reviewer alert.
8. **Return** definition, SQL, lineage, freshness caveats and answer; **record** versions, decision and bytes scanned for replay.

### Control plane vs data plane

- **Control plane:** definitions, policies, schedules, evaluation rules. Changes **through releases**.
- **Data plane:** handles each question as a request.
- **The full design's data-plane path:** user → query API (authenticate, identify intent) → authorise entitlements → resolve versioned owner-approved metric → retrieve needed schema behind a **freshness gate** → ambiguous below threshold? (ask) → generate SQL → parse AST → validate policy + scan budget (reject → deny with reason) → read-only gateway → warehouse enforces **RLS and CLS** → results **masked** and summarised → summary cross-checked.

### The background lane (never blocks a question)

- **Catalog crawler** → rate-limited refresh queue → catalog cache with TTL and version.
- **Evaluation replay queue** → golden-set replay on every change → regression report.

### Four operating rules

- **Version** metric definitions, table/column/join policy, scan budgets, native RLS/CLS, crawl schedules, prompts, models, golden cases and dashboards.
- **Recheck entitlement at execution.** Narrow credentials, timeouts, row limits, cost estimates; cancel on a budget overrun and return a safe fallback.
- **Partition background work** by tenant, warehouse and dataset family.
- **Append** actor, SQL hash, policy decision, scanned bytes, metric version and schema version to every query run. **Alert** on escaped policy, scan drift and declining trust.

### The component view

- Query API, AuthZ and entitlements, semantic metric registry, schema retriever and catalog cache, ambiguity check (asks a clarifying question), SQL generator, AST parser, policy and cost validator (denies with a reason), read-only execution gateway, result summariser.
- **Systems of record:** identity provider, warehouse catalog, policy store, warehouse, metric registry.
- **Async lane:** rate-limited metadata refresh queue and evaluation replay queue.
- Every box must answer **who owns its state, how fresh it is and why it exists**. A box without those answers was premature.

| Component | Responsibility | State owner | Boundary | MVP or later |
|---|---|---|---|---|
| **Catalog crawler** | Ingest schema, comments, freshness, lineage | Warehouse metadata source | Async background | MVP if warehouse is small; later if manually seeded first |
| **Semantic metric registry** | Governed metric definitions and allowed grains | Product/data governance | Sync read, async update | MVP |
| **Schema retriever** | Fetch relevant tables, joins, freshness, permissions | Cache with source-of-record fallback | Mostly sync | MVP |
| **SQL generator** | Produce dialect-specific candidate SQL | Stateless service | Sync | MVP |
| **AST parser** | Normalise and inspect candidate SQL | Stateless service | Sync | MVP |
| **Policy and cost validator** | Enforce entitlement, query shape, scan limits, execution rules | Policy store | Sync | MVP |
| **Read-only execution gateway** | Submit approved queries with limits and audit | Warehouse credentials / gateway | Sync | MVP |
| **Result summariser** | Rows → explanation, SQL, lineage, caveats | Stateless service | Sync | MVP |
| **Evaluation harness** | Replay prompts, compare outputs, detect regressions | Test corpus / telemetry store | Async | Later evolution, but useful early |

### Three boundaries to point at

- **Sync/async.** Must be correct before this answer returns → **sync**. Improves future answers → **async**.
- **Trust.** Sits at the **read-only gateway**: narrowest credentials, no write path. Nothing the model generates reaches the warehouse except through it.
- **Consistency.** Entitlement and policy checked **at planning and again at execution**, so a user who loses access in between is refused. A material registry version change **never silently reuses an old interpretation**.
- **Plus one rule:** queue partitioning follows the natural isolation boundary (tenant, warehouse, region or dataset family), so one noisy customer or big catalog refresh can't starve unrelated work.

### Is this an agent?

- **Default:** a governed LLM query **workflow**, a fixed sequence of checks.
- A **supervisor agent** is useful only when one question needs **several approved specialists**, as in the insurer variant: managed text-to-SQL service, restricted SQL/RAG worker, deterministic analysis, visualisation.
- **Neither that agent nor its LLMs may define metrics or bypass the query gate.**
- The insurer deep dive explains when the extra hop paid for itself.

---

## 6. Anchor every question on a governed metric

### The semantic layer is the product

- **The model is a translator into it.**
- "Revenue last week" anchors on the **governed definition** before any table search: a model can't infer a definition the business hasn't written down.
- **Raw schema access is an escape hatch** for approved exploratory workflows, never the default.

### The insurer made the same choice

- A **handful of governed metric views** instead of raw fact tables.
- If the agent and an analyst compute "claims by region" differently (date logic, exclusions), **trust collapses** the first time someone notices.
- A **metric view** makes the KPI definition one versioned artefact every consumer shares.

### Three decisions to defend

| Decision | Default and reason | Failure to avoid |
|---|---|---|
| **Semantic layer before schema** | Resolve a named, versioned business metric before searching physical tables | Valid SQL with the wrong grain, exclusions or definition |
| **Clarify before query** | Show supported meanings; a numeric confidence gate can trigger clarification (the insurer supervisor used **&lt;60%** for its own intent clarification) | A plausible answer to an unstated business interpretation |
| **Fixed operations or managed SQL before open SQL** | Reviewed operations or curated text-to-SQL views for common questions; hand-generated SQL only in a narrower approved path | Invented columns, excessive scans, permission drift |

### Put a router in front of retrieval

- Real deployments **mix structured and semantic questions freely**.
- **Semantic search answers "which things are like this".** It never answers "how many", "which is most recent" or "sum this field".
- **Route each subtask:** semantic search for related prose, structured queries for counts and sums, direct lookup for IDs.

| Question | Route | Reason |
|---|---|---|
| "Revenue last week" | Versioned metric view + structured query | A financial definition and grain must be selected |
| "How many high-priority tickets?" | Structured count/filter | Semantic search doesn't count a complete set |
| "Status of ticket #4821?" | Exact ID lookup | Approximate retrieval is unnecessary |
| "Pattern in billing tickets this quarter?" | Structured filter, then summarise scoped prose | Filters establish the set; the LLM summarises it |

### When semantic search is the right tool (full design)

| Question shape | Right tool | Why plain search fails |
|---|---|---|
| "Why did this customer's system break in March?" | Semantic search over documents and post-mortems | **It doesn't fail here:** this is what semantic search is for |
| "How many high-priority tickets did they file last week?" | Structured query (count/filter) | Search returns similar records, not a count |
| "What's the status of ticket #4821?" | Direct lookup by ID | Treating an ID as text is wasteful and imprecise |
| "Summarise the pattern across all high-priority billing tickets this quarter" | Both: filter first, then summarise | A filter can't summarise prose; search can't reliably scope to "this quarter's high-priority billing tickets" |

### Two structured mechanisms

| Mechanism | Strength | Risk |
|---|---|---|
| **NL → query on a small, fixed, documented view** | Fast and flexible | Model can **invent fields**, so validate the query or sanity-check the result |
| **A small set of fixed operations** ("metric by period and region") | Safer: a **reviewed set of operations**, not an open-ended language | Less flexible |

- **Fixed operations are usually the better enterprise default.**
- **The insurer decided per specialist:** managed text-to-SQL over curated tables as the safe default, and **one deliberately narrower place** for hand-generated SQL on ad-hoc questions outside curated scope.

### Two rehearsed answers

- **"Revenue has three definitions. What do you do?"**
  - Name the ambiguity and **ask a clarifying question**. Show the supported definitions.
  - **Default only** where the business has an approved canonical meaning for that context.
  - If users ask it often, put it in the semantic layer with **explicit aliases**.
- **"What's your riskiest assumption?"** (that the model can infer the business meaning from the prompt):

> **Spoken answer:** "I would not rely on the model to infer business definitions from raw text. I would anchor every answer to a governed semantic layer, and treat any question that falls outside that layer as an explicit ambiguity to resolve, not a guess to make."

---

## 7. Ask when ambiguous, never guess

### The rule

- Several governed metrics or grain levels fit → **stop and ask**.
- A valid query answering the wrong business question is **still a failure**.
- **Lopsided costs:** a clarifying question costs **one round trip**; a guess costs **an executive decision**.
- **Three modes**, agreed in discovery: **ask**, **refuse**, or **escalate to an analyst**.
- A **default** is allowed only when a context-specific canonical definition has been approved.

### Give the gate a number

- The insurer supervisor classifies each question with a confidence score into:
  - `simple_kpi`
  - `deep_analysis`
  - `document_lookup`
  - `visualization`
  - `conversational`
- Its **clarify node fires only below 60%**. "Show me the numbers" → a clarifying question, not a guess.
- **A threshold is testable and tunable.** "The model will ask when unsure" isn't.

### Caveats on the 60%

- It's **an example from that engagement, not a universal value**.
- A model-reported **0.60 isn't automatically a calibrated 60%** probability of correctness.
- **Calibrate first:** compare scores with reviewed intent labels; measure **wrong-route** and **unnecessary-clarification** rates; choose the threshold with the customer.
- **Even a high score must not override two conflicting approved metric definitions.**

### Ambiguity is also a freshness signal

- Catalog **stale beyond a threshold** → the retriever either:
  1. Refreshes through the async queue before allowing generation, or
  2. Falls back to a **narrower supported question set**, or
  3. Asks.
- **Never** silently generates against an unknown schema.
- A **stale schema** and an **ambiguous definition** are different reasons to stop; both mean **don't pretend precision**.
- For a **business-definition conflict**, the failure policy is **human intervention**: a wrong answer is worse than a slower one.

---

## 8. Treat SQL as an untrusted proposal, then execute read-only

### Valid SQL isn't safe SQL

- The LLM proposes SQL from a **narrow, authorised** metric and schema context. Treat it as **untrusted input**.
- A query can parse, run and still **touch a hidden column**, **scan a year of events** or **multiply rows through a bad join**.

### Check the tree, then the cost

- A **dialect-aware parser** builds the AST. Policy checks the tree, not the text:
  - Statement type, physical tables, columns, functions
  - Joins, aggregate semantics, limits, date filters
  - Cross-join or fan-out risk
- **A hidden-column request must fail** even if the SQL is syntactically valid.
- A **cost estimator** checks bytes, time and row limits **before admission**; a **live timeout** cancels any overrun.

### Authorisation is several independent controls

- So **one failing doesn't expose data**:
  - [ ] Least-privileged, **read-only credentials**
  - [ ] Warehouse-native row and column policies evaluated **for the end user (on-behalf-of)**, not a shared service account
  - [ ] Entitlements **rechecked at execution**
  - [ ] Schema metadata **filtered** to what the user may see
  - [ ] **Redacted** handling of results and logs
- **The model can't rewrite access predicates** (the filters restricting which rows a user sees).

### Risk-based execution

- **Auto-run only when all four hold:** confidence is high, the query fits an approved pattern, the user has permission, estimated cost is below the threshold.
- **Otherwise:** show the draft SQL and ask for confirmation, or request analyst or privileged review.
- **Full auto-execution feels magical** and is dangerous when a query may touch sensitive rows, incur high cost or answer an ambiguous request.
- **Never retry a policy denial with a stronger model.** A denial means the request isn't allowed, not that the model was too weak.
- The SQL policy deep dive has the four controls side by side, the hidden-column test sketch and the cost-admission rules.

---

## 9. Explain variance from the data, not from memory

### The summary check

- **The executive reads the prose, not the rows.**
- Generate the summary **from the structured result**; cross-check its key values against the table.
- **Numbers don't match** → reject the summary, return the **table alone** and alert the review queue.
- **Summary generator down or untrusted** → degrade to the table rather than fabricate confidence.

**structured result table → generate summary → cross-check numbers vs table**
- **Match** → table + summary.
- **Mismatch** → reject summary, table only, alert review queue.
- **Generator down or untrusted** → table only.

### Illustrative case

1. The table says Q3 **recognised revenue is 41.2 million**.
2. The draft summary says "revenue rose to **42 million**".
3. The cross-check finds 42 **nowhere in the result**.
4. The executive sees **table, SQL and lineage without the sentence**; a reviewer sees the rejected draft.

### The copilot personas extend it into explanation

- **Rule:** every driver named must **trace to a query**.
- **Executive copilot:** explains variance against the governed definition, cites the metric definition used, escalates uncertain answers to analysts.
- **Retail explainer:** attributes forecast variance to drivers (sales history, promotions, weather, inventory, events), then recommends planning actions **a person reviews before any order changes**.
- **Its red-team list:**
  - Confusing correlation with causation
  - Hallucinated drivers
  - Stale promotions data
  - Recommendations biased against stores or regions
  - Over-ordering because an explanation **sounded confident**

### Keep the statistics deterministic

- The insurer's analysis agent **computes Z-score anomalies and trend statistics** rather than reasoning about them, so the model can't invent a plausible wrong number.
- The explanation layer **narrates computed drivers; it never produces them**.
- **Correlation isn't proof of causation**, and the assistant may not turn one into the other.
- Weak drivers → show **confidence, missing evidence and the escalation reason**.
- **Board-level narratives** go through an analyst before leaving the system.

> **Z-score** = how many standard deviations a value sits from the mean; a simple deterministic anomaly flag.

---

## 10. Fail closed on policy, degrade on everything else

- Say exactly what **fails open, fails closed, degrades, queues and escalates** to a person.
- A **policy engine outage** isn't a visualisation glitch. A **cost-exploding scan** isn't a benign cache miss.
- **Memorise by category:** authorisation → closed; connectivity → degrade or queue; ambiguity → human; suspicious scan → closed and alert.

### Failure policies

| Situation | Preferred policy | Why |
|---|---|---|
| Authorisation or policy evaluation fails | **Fail closed** | Better to deny than expose data accidentally |
| Warehouse connection briefly unavailable | **Degrade or queue**, by freshness needs | Preserve request intent if the use case tolerates delay |
| Query planner exceeds a safe timeout | **Fail closed** with a retry suggestion | Prevent runaway cost and long-tail blocking |
| Low-risk formatting or explanation service fails | **Degrade** | User still gets a safe, reduced answer path |
| Ambiguous metric mapping or business-definition conflict | **Human intervention** | A wrong answer is worse than a slower one |
| Suspicious row count or scan volume | **Fail closed and alert** | Unexpected scale is a probable correctness or cost issue |

### The playbook: symptom → response

| Symptom | Response |
|---|---|
| Correct-looking number uses the wrong metric | Block publication, preserve the query run and versions, clarify or send to an analyst, then **add a golden case** |
| Schema drift or a dropped join key | Stop the affected template, refresh the catalog, review any changed definition before resuming |
| Join fan-out inflates totals | Check cardinality and expected row count before execution; refuse or show the expansion explicitly |
| Scan estimate or live scan exceeds budget | Narrow the date range or use an approved pre-aggregation; **cancel and explain rather than "try it"** |
| Policy engine or entitlement check unavailable | **Fail closed. Don't substitute an unrestricted service account.** |
| Warehouse or summary service unavailable | Queue if freshness permits; safe table-only result when only the explanation fails |
| Summary contradicts the table | Reject the prose, serve the table and lineage, alert the review queue |

### Two rows to point at

- **Policy engine down:** the tempting shortcut is a broad service account "so the user still gets an answer". **That shortcut is exactly the leak the design exists to prevent.**
- **Suspicious row count or scan volume** is more than billing: treat it as a sign **the query may be wrong**.
- The five failure drills (deep dives) walk each from detection to prevention.

---

## 11. Keep the answer path synchronous and scale the rest

### Sync vs async

- **Synchronous:** metric resolution, authorisation, validation, execution. Together they decide **the one answer** the user gets.
- **Asynchronous:** catalog crawls, cache refreshes, evaluation replays, **partitioned by tenant or warehouse** so background jobs don't stampede query traffic.
- **Cache keys** include tenant, **permission signature**, metric and schema version, and freshness.
- **A cached answer computed for one user's permissions must never be served to another.**

### Measure before changing anything

- First-try **semantic correctness**
- **SQL retry rate**
- **Warehouse compute per answer** (bytes scanned on BigQuery, credit time on Snowflake and similar)
- **Token spend**
- **p95 latency by stage**
- **Cost warning:** warehouse compute **more than 20% above the seven-day baseline**.

> **p95** = the latency 95% of requests finish within.

### Cheapest levers

- Narrower metric context, approved templates, **dry-run cost checks**, bounded windows, safe caching.
- **Anti-pattern:** repeatedly asking a stronger model to repair invalid SQL. It **raises both bills** and can still answer the wrong question.
- The cost deep dive and the full casebook's cost pivot develop this.

---

## 12. Gate the release on semantic correctness, not execution success

### Two measures, two gates

| Measure | Question | Proven by | Role |
|---|---|---|---|
| **Execution accuracy** | Does the SQL run and match the expected result? | Golden-set replay | Regression check |
| **Semantic correctness** | Does the query answer the **governed business question**? | **Analyst review** against the governed definition | **The release gate** |
| **Escaped policy violations** | Did any get through? | Query-run audit | **Separate gate: zero, owned by Security** |

### Golden cases

- Pair the **NL question**, the **approved SQL** and the **expected result shape**.
- **Include:**
  - Easy examples and **ambiguous paraphrases**
  - Edge cases with filters, grain and date windows
  - Unauthorised columns, large scans, join fan-out
  - **Known traps** where a valid query answers the wrong question, including a summary that misstates a correct table
- **Analysts judge the subtle wrong answers in shadow mode.**

### Metrics, thresholds and owners

- The **4.2/5 trust target** and the **copilot percentages** are **source examples to agree with the customer**, not product standards.

| Metric | Good threshold | Bad threshold | Dataset / method | Owner |
|---|---|---|---|---|
| **Semantic correctness** | Matches analyst review on scope | Any silent mismatch | Golden question/SQL/result cases | Analytics lead |
| **Execution accuracy** | No unexplained regression on the golden set | Any unexplained regression | Golden-set replay on every change | Application owner |
| **Policy violations** | **0 escaped** | &gt; 0 escaped; investigate repeated blocks (**more than five** identical blocked attempts in a day) | Policy decisions in the query-run audit | Security |
| **Warehouse compute per answer** (bytes or credit time) | Within the **7-day** baseline | **&gt; 20%** above baseline | Warehouse telemetry | Data platform |
| **User trust score** | ≥ launch target (**4.2/5 or 80% positive**) | **Two consecutive** review periods of decline, even if usage rises | In-product feedback and periodic survey | Product |
| **p95 latency and escalation volume** | Within target; escalations trending down | Breach or rising escalations | Request traces + analyst ticket counts | Platform / SRE |
| **Groundedness and citation accuracy** (copilot personas) | **≥ 90%** supported claims; **≥ 95%** correct citations | Below | Golden Q&A with SME review; source-span audit | ML / eval |
| **Escalation quality** (copilot personas) | **≥ 95%** correct escalation on high-risk cases | Missed high-risk case | Risk-labelled scenarios | Product / support |

> **SRE** = site reliability engineering. **SME** = subject-matter expert. **ML** = machine learning.

- **Falling trust matters even while usage rises.** An answer users still ask analysts to recheck hasn't solved the workflow.
- The evaluation deep dive covers the four buckets, the layered dashboard and the red-team list.

---

## 13. Roll out ten metrics at a time

### What the rollout must prove, in order

1. It answers a **narrow set of governed questions correctly**.
2. It does so **safely under policy**.
3. Real users **adopt it** because it improves their workflow, not because it impressed them in a demo.

### Five stages

**ten governed metrics with owners → golden replay on every change → shadow analysts on live questions → small executive release → domain-by-domain expansion with a named metric owner**

- Each stage **widens the blast radius**; advance only when the previous stage's exit criteria are met.
- **The source's four-phase diagram** (rollback gate at every stage; it folds the executive release into the shadowing → expansion step):

| Phase | Exit when |
|---|---|
| **1. Ten governed metrics** | Definitions documented and policy checks pass |
| **2. Golden question/SQL/result cases** | Regressions detectable, every failure explainable |
| **3. Shadow analysts** | Matches analyst review, escalation path works |
| **4. Expand domain by domain** | Each domain has a named metric owner |

### Week by week

| Week | Gate |
|---|---|
| **0 to 1** | Ten governed metrics with stable definitions, known owners, visible impact (revenue, active customers, pipeline, churn, support backlog); non-goals documented |
| **1 to 2** | Definitions documented, query templates reviewed; the assistant can **explain which metric it used and why** |
| **2 to 3** | Golden cases built, including ambiguous paraphrases and known traps |
| **3 to 4** | Golden set replayed on every change; execution accuracy vs semantic correctness compared; every failure explained |
| **5** | Shadow analysts on real questions; users still see the analyst's answer as truth; analysts mark **correct, merely plausible, or wrong for subtle reasons** (wrong grain, definition or segment filter) |
| **6 to 8** | Executive release once it **consistently matches analyst-reviewed answers** and escalation works |
| **After** | Expand domain by domain, each with a named metric owner who approves definitions, reviews golden cases and owns semantic-layer changes |

### Name the owners

| Owner | Owns |
|---|---|
| **Metric owner** | Approves definitions and golden cases |
| **Application owner** | Runtime, prompt assembly, generation, API contracts |
| **Data owner** | Warehouse tables, the semantic layer, policy mappings |
| **Security owner** | Access control, audit logging, blocked-query handling |
| **Support owner** | Receives escalations, coordinates rollback |

### Roll back on

- [ ] A spike in **policy violations**
- [ ] A drop in **semantic correctness**
- [ ] A jump in **bytes scanned**
- [ ] Users **routing around** the assistant because they stopped trusting it
- **Rollback keeps a partial success from becoming an incident.**

### What the next customer inherits (FDE reuse split)

- A **Forward Deployed Engineer (FDE)** system pays off only when the next customer inherits the stable core and swaps the edges.

| Layer | Contents |
|---|---|
| **Configuration** | Metric definitions, allowed domains, rollout thresholds |
| **Adapters** | Warehouse and identity integrations |
| **Shared services** | Query validation, policy enforcement, tracing, audit logging |
| **Core product** | Question understanding, explanation behaviour, safe query orchestration |

### Five delivery items

1. A **canary** on a small user group or metric set.
2. **Staged migration** of governed questions from analyst workflows.
3. **User training** on what it can and can't answer and how it signals uncertainty.
4. **Documented escalation paths.**
5. A **maintained metric catalog** with known limitations.

### Three standing risks

| Risk | Owner | Mitigation | Trigger |
|---|---|---|---|
| Correct SQL answers the wrong business question | Analytics lead | Golden cases, semantic review, approved metric catalog | A valid query passes execution but fails analyst review |
| Policy block frustrates users | Security + product | Better clarifying prompts and explanation text | Repeated blocked attempts on the same workflow |
| Warehouse cost spikes | Platform owner | Query limits, result caching, scan monitoring | Warehouse compute per answer drifts upward |

---

## Quick Recall: Lines to Say in the Interview

- "Valid SQL for booked revenue when Finance means recognised revenue succeeds, and nobody gets an error. That's the risk I design for."
- "The semantic layer is the product; the model is a translator into it."
- "A clarifying question costs one round trip; a guess costs an executive decision."
- "The insurer's clarify node fired below 60%, and I'd calibrate that against reviewed labels before adopting it."
- "Valid SQL isn't safe SQL: policy checks the tree, not the text, and the query runs on behalf of the user."
- "Never retry a policy denial with a stronger model."
- "If the policy engine is down, fail closed. Never swap in an unrestricted service account."
- "Execution accuracy is a regression check; semantic correctness against analyst review is the release gate."
- "Ten governed metrics, golden replay, shadow analysts, a small executive release, then domain by domain."
