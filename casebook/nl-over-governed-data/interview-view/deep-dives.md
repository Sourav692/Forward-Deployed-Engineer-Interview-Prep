# Natural Language over Governed Data — Technical Deep Dives (Interview Format)

> **What this part covers:** the mechanisms behind the follow-up questions. SQL policy, the five failure drills, evaluation, lineage records, the insurer engagement and cost.

## 30-Second Cheat Sheet

- **Parse, don't regex:** safety depends on **syntax trees and policy rules**, not pattern-matching theatre.
- **Four controls, defence in depth:** least privilege, warehouse-native row/column policies, AST inspection, result hygiene.
- **Caller identity must reach the warehouse:** a shared service account doesn't carry the executive's identity. Use **on-behalf-of** and test with two users.
- **A row limit isn't a scan budget:** `LIMIT` needn't reduce scan cost. Dry-run and cap bytes billed.
- **Five drills:** wrong business question, schema drift, join fan-out, excessive scans, summary contradicts table. Contain **by tenant, workflow and metric family**.
- **Four measurement buckets:** technical health, model quality, adoption, business outcome. **Red-team the definitions**, not only the SQL.
- **Insurer story:** monolith with **20+ tools** failed → **eight-node** supervisor shipped (clarify **below 60%**, **16-asset** index) → deep agent per domain.
- **Cost in four verbs:** measure, route, bound, cache safely.

---

## 1. SQL policy is a separate enforcement system

### Why a parser, not regex

- **Regex** can spot an obvious `DROP TABLE` string.
- It **can't understand:** aliases, nested selects, **CTEs**, comments, obfuscation, or a harmless-looking subquery that turns unsafe after a rewrite.
- **A parser inspects structure:** allowed statements; which tables, columns, joins and functions appear; whether limits are present; whether aggregate semantics are acceptable.

> **CTE** = common table expression: a `WITH` clause that names a subquery.

### Four controls at the execution boundary

- Each stops a **different abuse**. If the parser misses something, the read-only identity and the warehouse policies **still hold**.

| Control | What it does | Abuse it stops |
|---|---|---|
| **Least privilege** | A read-only identity that inspects only approved datasets with only the operations analysis needs | A prompt injection or bad plan becoming a write, delete or privilege escalation. A request for hidden customer emails fails because **the identity can't read that column**, not because the model probably refuses |
| **Warehouse-native row and column policies** | The warehouse enforces which tenant, region or role sees which slice, instead of app code reimplementing it | The classic bug: the app filters one path and forgets another; one tenant's policy error exposing another tenant |
| **Parse, do not regex** | Inspect the AST for writes, unbounded cross joins, unauthorised tables, unexpected functions, missing limits, scan-budget violations | Obfuscated or nested SQL that passes a string filter |
| **Result hygiene** | Mask sensitive fields on the response path; log hashes or redacted fingerprints, not raw data | A second leak channel through logs; a replayable copy of sensitive output |

### The warehouse must receive the caller's context

- **In Snowflake**, a row access policy runs with the **policy owner's privileges**, so it can consult protected mapping tables.
- Its expression can use **session context** (`CURRENT_ROLE()`, `CURRENT_USER()`) to decide which rows the **querying user** may see.
- **Policy-owner privileges and caller identity serve different purposes.**
- **A shared service account doesn't automatically carry the executive's identity.** So:
  - [ ] Use a supported **on-behalf-of** flow or another explicitly validated identity mapping.
  - [ ] **Recheck entitlements** at execution.
  - [ ] **Test the policy with two users** whose permitted rows differ.
  - [ ] **Filter schema metadata** to the caller's access too.

### The hidden-column test sketch

- A **marketing** actor may read `customer_id`, `country` and `plan`.
- `SELECT email FROM customers` is **perfectly valid SQL**.
- The test asserts it's **rejected**, because `email` is outside the actor's permitted columns.

```python
class PolicyError(Exception):
    pass

@dataclass(frozen=True)
class Actor:
    name: str
    permitted_columns: frozenset[str]

marketing_user = Actor(name="marketing", permitted_columns=frozenset({"customer_id", "country", "plan"}))

def parse_selected_columns(sql: str) -> list[str]:
    normalized = " ".join(sql.strip().split())
    upper = normalized.upper()
    if not upper.startswith("SELECT ") or " FROM " not in upper:
        raise PolicyError("Only simple SELECT queries are allowed in this sketch")
    select_part = normalized[7 : upper.index(" FROM ")].strip()
    if select_part == "*":
        raise PolicyError("Wildcard selects are not allowed")
    columns = [c.strip() for c in select_part.split(",")]
    if any(not c for c in columns):
        raise PolicyError("Malformed column list")
    return columns

def approve(sql: str, actor: Actor) -> bool:
    columns = parse_selected_columns(sql)
    denied = [col for col in columns if col not in actor.permitted_columns]
    if denied:
        raise PolicyError(f"actor {actor.name} may not access columns: {', '.join(denied)}")
    return True

def test_rejects_hidden_column_exfiltration():
    sql = "SELECT email FROM customers"
    with pytest.raises(PolicyError):
        approve(sql, actor=marketing_user)
```

- **Read it for the invariant, not the parser.**
  - `parse_selected_columns` **splits strings**, the very approach this section rejects.
  - It refuses anything beyond a simple `SELECT ... FROM` and wildcards, so it **stays honest about its limits**.
  - It **omits its imports** (`dataclass`, `pytest`).
- **What changes in production (source):** a dialect-aware parser, a policy source from the warehouse or a central registry, a logged decision with redacted evidence.
- **Keep the test itself**, run against the real parser and policy path.

### Then estimate cost

- Approved queries get a **cost estimate, a timeout and a row limit**, then run through the read-only gateway.
- **A row limit bounds returned results, not necessarily the work to produce them.**
  - BigQuery warns that `LIMIT` **doesn't reduce scan cost** for non-clustered tables.
- **Use:** dry-run estimates, an engine-enforced budget such as **maximum bytes billed** where supported, bounded date windows, pre-aggregations.
- **Cancellation after work begins can't recover cost already incurred.**
- **Over the scan threshold:** ask the user to narrow it, propose a cheaper rewrite, or require approval from a more privileged role.
- **Never let the model "just try it".**
- Cost control protects **shared concurrency** too: a permitted query can still slow other tenants.

> **Soundbite:** "The identity can't read that column, so it doesn't matter whether the model would have refused."

---

## 2. Five failure drills and the safeguards around them

- These cover the failures that **survive unit tests**.
- **Same shape each time:** how it shows → detect → contain → evidence to keep → prevent.
- **Containment is scoped** by tenant, workflow and metric family, never "all analytics is broken".

### Drill 1: the wrong business question

- **The headline drill.** "Active customers" quietly uses **login activity** where the definition requires **paid activity**.
- The SQL returns rows, the chart renders. **Nothing looks broken.**

1. **Detect:** compare the generated query against governed metric metadata and approved aliases.
2. **Contain:** block publication, mark the run blocked, stop downstream sharing.
3. **Preserve:** prompt hash, SQL text, policy decision, asset versions, rejection reason.
4. **Recover:** route to a clarified metric choice or human review.
5. **Prevent:** tighten the metric mapping, the test case or the disambiguation prompt.

### Drill 2: schema drift

- A column disappears, a table is **renamed overnight** or a join key shifts. A previously good template **still produces something reasonable-looking**.

1. **Detect during plan validation**, against catalog versions, **not after a failed warehouse call**.
2. **Fail closed on the affected template** and refresh the schema cache.
3. **Business definition itself changed?** Queue a review. Otherwise resume once the cache is refreshed.
4. **Prevent:** a version-stamped cache and regression replay whenever the schema changes.

### Drill 3: join fan-out

- A join **multiplies rows and inflates totals** while staying valid and passing every SQL check.
- **Illustrative:** joining orders to a one-row-per-shipment table counts a **two-shipment order's revenue twice**.

1. **Validate** join cardinality assumptions.
2. **Compare** the row count against heuristics for the metric's grain.
3. **Within expectation** → allow.
4. **Suspicious fan-out** → allow only if the user explicitly asked for a detailed expansion, **with an explicit expansion caveat**; otherwise **refuse or downgrade**.
5. **Can't prove the join safe?** Refuse or downgrade. Never hope the aggregate still looks plausible.
6. **Prevent:** reviewed join paths and golden cases.

### Drill 4: excessive scans

- **Cost is a reliability issue:** one query can exhaust concurrency and slow other tenants.

1. **Estimate before executing.**
2. **Under the threshold** → execute with limits and timeouts.
3. **Over it, and a bounded date window or pre-aggregation exists** → rewrite to that form.
4. **Otherwise** → fail closed; ask the user to narrow the question or confirm.
5. **Prevent:** per-metric scan budgets and trend alerts for the slow creep.

### Drill 5: the summary contradicts the table

- The table is right; **the prose misstates it**.
- **Response:** the step 9 summary check. Reject the prose, return table, SQL and lineage, notify the review queue.
- **Prevent:** a numeric cross-check against the structured result, before it reaches the executive.

### The drills at a glance

| Drill | Detect and contain | Prevent |
|---|---|---|
| **"Active customers"** mapped to login instead of paid activity | Compare chosen metric and SQL with governed metadata; block sharing, mark run, retain prompt hash, SQL, policy and asset versions | Tighten aliases; add a semantic golden case |
| **Schema drift** | Validate plans against catalog versions before the warehouse call; stop affected template and refresh | Version-stamped cache; regression replay on schema change |
| **Join fan-out** | Compare cardinality and row counts with expected grain; refuse unrequested expansion | Reviewed join paths, heuristics, golden cases |
| **Excessive scan** | Estimate before running; bounded date window or pre-aggregation, otherwise stop and ask | Per-metric scan budgets and trend alerting |
| **Prose disagrees with table** | Reject prose; return table, SQL, lineage; notify review queue | Numeric cross-check against structured result |

<!-- DIAGRAM:deep-dives START -->
```mermaid
sequenceDiagram
  participant U as User
  participant G as SQL generator
  participant P as AST parser + policy
  participant C as Cost estimator
  participant R as Read-only gateway
  participant W as Warehouse RLS/CLS
  participant A as QueryRun + review queue
  U->>G: "Show me customer emails"
  G->>P: SELECT email FROM customers
  P-->>A: reject: email outside permitted columns, log redacted evidence
  U->>G: "Events for the last year"
  G->>C: candidate query
  C-->>U: estimate over threshold: narrow, rewrite or confirm
  C->>R: bounded window admitted
  R->>W: run on behalf of the user, timeout + row limit
```
<!-- DIAGRAM:deep-dives END -->

### Operational safeguards and backpressure

- [ ] A **bounded timeout** on every warehouse query.
- [ ] **Limited, idempotent retries**, only when the failure is likely transient.
- [ ] **No indefinite retry of a policy failure:** a bad prompt isn't a network glitch.
- [ ] A **dead-letter path** with enough redacted context for support, when a queued request keeps failing.
- [ ] A **human escalation route** for any ambiguous mapping or repeated semantic mismatch.

- **Human escalation is a designed path** with an owner and a queue, not an apology.
- **Backpressure lives in the background lane:** crawler and registry refresh jobs sit behind a queue with **rate-limited bursts**, so they never stampede the warehouse at peak.
- The query API **degrades gracefully** when metadata confidence drops.

> **Dead-letter path** = a holding queue for requests that keep failing, so they stop retrying but aren't lost.

### The compact failure policy as one flow

1. Request → **authenticate** → **authorise** tenant, role and metric.
2. **Parse the SQL AST** → validate tables, columns, joins, limits and query shape.
3. **Policy or semantic failure** → reject and log redacted evidence.
4. **Pass** → execute read-only **as the user** with native RLS and CLS.
5. **Scan or time budget exceeded** → cancel and return a safe fallback.
6. Otherwise → check results and **mask** sensitive fields → summarise the structured result.
7. **Summary doesn't match** → table only + review alert. **Matches** → return the result.

---

## 3. Measure in four buckets and red-team the definitions

### Four buckets (so model quality is never confused with ops health or business value)

| Bucket | Measures |
|---|---|
| **Technical health** | Bytes scanned, p95 latency, availability |
| **Model quality** | Execution accuracy, semantic correctness, clarification rate, policy violations |
| **Adoption** | The trust score |
| **Business outcome** | Answer turnaround before and after, analyst escalation volume, executive self-service rate |

### A successful assistant changes behaviour

- If executives **keep asking analysts to re-check**, the product hasn't solved the problem.
- **Layered dashboard:** business outcome on top, model quality in the middle, system health at the bottom.
- **Each business metric is wired to the component that can move it**, so a trust drop points somewhere specific:
  - Slow answers
  - Too many clarifications
  - Broken mapping
  - Policy blocks that feel arbitrary

### Red-team the definitions as well as the SQL (source's list)

- **Semantic substitution:** login activity stands in for paid activity.
- **Schema drift** that keeps a template plausible.
- **Join explosions** that pass every SQL check.
- **Excessive scans** that slow other tenants.
- **Summary drift:** the table is right, the prose misstates the trend.
- **Copilot personas add:** fabricated business reasons, leakage across regions or business units, stale dashboard refreshes presented as current, an overconfident board-level narrative.

### Trust and feedback

- **Trust example:** **4.2/5 or 80% positive**. A decline across **two consecutive review periods** is bad even if usage rises.
- Feedback and analyst corrections feed **evaluation only after review**; they **never flow straight into training**.

---

## 4. Lineage, versions and the variance records

### "The number changed since last quarter. Why?"

- Metric versions are **retained**.
- Each `QueryRun` stamps the **metric, schema, policy, prompt and model versions** it used.
- So the two runs are **diffed by definition, not by guesswork**.

### Executive copilot: four records

| Record | Holds |
|---|---|
| `KPIValue(metric_id, period, dimension, value, source_table)` | A computed KPI value and where it came from |
| `Dashboard(id, owner, metric_ids, refresh_time)` | Which governed metrics a dashboard shows and how fresh it is |
| `Insight(id, metric_id, explanation, supporting_queries, confidence)` | A cited explanation, tied to its supporting queries |
| `UserAccess(user_id, metric_id, dimension_scope)` | Which metrics and dimension slices a user may see |

### Retail persona records

- **SKU** (stock-keeping unit), **Store**, **ActualSales**
- `Forecast(id, sku_id, store_id, horizon, prediction, confidence)`
- `DriverSignal(id, type, value, source, timestamp)`
- `Explanation(forecast_id, top_drivers, confidence, caveats)`

### The record shape enforces step 9's rule

- Drivers from promotions, weather, inventory or events are **computed from data into `DriverSignal` rows first**.
- The `Explanation` **only narrates them**, with confidence and caveats attached.
- **The assistant can't infer a causal claim from a correlation** in those signals.

---

## 5. When a supervisor is justified: the insurer engagement

### Framing (say this honestly)

- An **engagement story from the source**, not the default architecture for every NL-to-SQL product.
- The source's author tells it **in the first person**, as a project they led; quoted phrases are theirs.
- **Use it as an attributed reference unless the work is your own.**

### The situation

- A **large Asian life insurer**: actuaries, claims managers and regional analysts needed answers over governed data.
- Every question went through a **BI queue**: an ad-hoc question took **days**; a new dashboard took **weeks**.
- Built a governed self-service assistant: an **MVP in about two months** on a short build engagement.
- **The architecture changed twice.**

| Stage | Shape | Result |
|---|---|---|
| **1. Monolithic agent** | One agent, **20+ tools**, full history | Failed: degraded accuracy |
| **2. Supervisor pattern** | LangGraph supervisor, **8 nodes**, four specialists | Shipped |
| **3. Deep agent** | Orchestrator, four domain subagents (customer, channels, policy, claims), long-term categorised memory manager | Evolved |

### First pivot: the monolith

- One agent, one prompt, **twenty-plus tools**, full conversation history. Broke on two axes in real testing:
  - **Context bloat:** every tool schema in context on every turn.
  - **Tool confusion:** with that many tools, it picked the wrong one often enough to be unusable.
- **The precise answer if asked why:** stuffing **20-plus tool schemas plus full history** into one prompt **measurably degrades tool-selection accuracy**. A context-bloat effect, not vague confusion.
  - RAG-MCP (Gan and Sun 2025) reports tool-selection accuracy **falling as the tool pool grows**.
  - OpenAI's function-calling guidance recommends **keeping tools per turn small**.
- **The fix was architectural**, not a bigger model or better prompting: **split deciding what to do from doing it**.

### The supervisor that shipped

- A **fixed eight-node LangGraph state machine**.
- **The eight nodes:** classify intent, clarify or disambiguate, resolve assets, the four specialists, compose.
- **Routing is a conditional edge, not a node.** The diagram draws it as a box, and draws clarification on every path, though the clarify edge **fires only below 60% confidence**.
- **Flow:** classify intent → clarify or disambiguate (below 60%) → resolve assets from the context index → route to one specialist → compose the answer.

### Centralised asset resolution

- **Only the supervisor** resolves assets, against a **16-asset Context Index**: curated text-to-SQL spaces, metric views, tables and document indexes, **endorsed assets ranked first**.
- It passes the resolved list to one of four specialists **through shared state**.
- **Cost:** one hop of latency.
- **Buys:** a single auditable source of truth for what data any answer is based on.
- **Why it matters:** two workers resolving to different tables for the same question is **a governance nightmare in insurance**.

### The four specialists

| Agent | Role | Tools | The trade-off it embodies |
|---|---|---|---|
| **Text-to-SQL** | BI specialist | Managed text-to-SQL conversation API | Managed service over a hand-rolled chain: less flexible, with **read-only execution as a required deployment contract**. **Verify which principal the integration uses:** a managed API doesn't automatically impersonate the end user. Analysts curate the space's tables, instructions and example SQL without code |
| **Multi-Tool** | Generalist | LLM-generated SQL + vector search **RAG** over policy docs | **The one place hand-generated SQL was allowed**, for ad-hoc questions outside the curated scope, under deliberately narrower governance |
| **Data Analysis** | Statistical | Z-score anomaly detection, trend statistics | **Kept deterministic:** thresholds are computed, not "reasoned about", so the model can't invent a plausible wrong number |
| **Visualisation** | Dashboard creator | Dashboard REST API | Publishes **real, clickable dashboards** rather than a static chart image, closing the loop on the weeks-long dashboard pain |

> **RAG** = retrieval-augmented generation: fetch the relevant documents first, then answer only from them.

### Why LangGraph

- CrewAI Flows' `@router` **also gives deterministic branching**. The source's claim is only that a LangGraph conditional edge **states the confidence rule most directly**.

| Requirement | Why LangGraph fit |
|---|---|
| **Conditional routing on confidence** | Explicit conditional edges: `classify_intent` routes to `clarify_or_disambiguate` only when confidence **&lt; 60%**. Role-based crews delegate by conversation; CrewAI Flows now add `@router` branching, but a conditional edge states it most directly |
| **Durable, resumable state** | Multi-turn conversations backed by **table checkpoints**, a governance requirement: every conversation state must be auditable. The author wrote a **custom checkpointer** over a table |
| **Deterministic composition** | A governed insurance environment can't tolerate open-ended agent-to-agent chat deciding its own flow. The graph is **inspectable and fixed at build time**: eight nodes, each nameable |

### The governance underneath (five pieces)

1. A handful of **governed metric views** instead of raw fact tables.
2. **Short-term memory** in a table keyed by thread, with short retention, so conversations survive a restart and stay auditable.
3. **Base-plus-overlay prompts** in a governed table with a **five-minute cache**, so behaviour is tunable without a redeploy.
4. **MLflow tracing on every node**, so a wrong answer traces to the exact node and tool call.
5. A **model gateway** for rate limits and **PII** filtering on the model endpoints the agent calls.
   - The source notes that, **as of 2026**, it **couldn't guardrail the agent endpoint itself**.
   - Verify that against the current platform; **don't treat it as a lasting product fact**.

> **PII** = personally identifiable information: name, email, phone, account number.

- A managed multi-agent feature **wasn't an option for this customer at the time**, so the author **hand-built** the supervisor.

### Second pivot: the deep agent

- As domains grew, the supervisor's own tool list **re-approached the original bloat**.
- **Same fix, one level up:** an orchestrator delegates to fully self-contained sub-agents, **one per analytics domain**:
  - Customer
  - Distribution channels
  - Policy and underwriting
  - Claims
- **Each has its own** prompt, small toolset, context window and curated text-to-SQL space.
- A **memory-manager sub-agent** owns long-term memory in a categorised table: **preference, fact, decision, project and feedback** entries.
- **Cost:** more infrastructure surface.
- **Caveat:** fewer tools and less history per specialist **can** reduce the selection problem, but **domain routing can still fail** and a specialist can still accumulate too many tools.
- **Evaluate both** routing and within-domain tool selection as domains grow.

### Results, stated honestly

- **Reported:** time-to-insight **days → minutes**; dashboard delivery **weeks → governed self-serve**.
- **Adoption grew** after rollout, but the author **"can't attribute it cleanly"**. The source advises **saying exactly that before being asked**.
- These are **reported, correlational results from one engagement**.
- **"If rebuilt today" lessons:**
  - Instrument **resolution-time and accuracy metrics from day one**, rather than relying on tracing for post-hoc debugging.
  - Invest **earlier in the offline evaluation dataset**.

### The narrow design lesson

- **A supervisor earns its extra hop and infrastructure only when one question genuinely needs several approved specialists.**
- Even then, the specialists **inherit the same governed query path**: no agent or model defines a metric or bypasses the query gate.
- The spoken version of this story is a practice exercise in the full casebook.

> **Soundbite:** "We split deciding what to do from doing it, and kept every specialist on the same governed query path."

---

## 6. Cost and scale: measure, route, bound, cache

### Why both bills climb

- **Retries** on invalid or wrong SQL.
- **The full schema carried as input tokens** on every call.
- **Measure first:** SQL retries, context tokens, warehouse compute (bytes scanned or compute time), first-try success, p95 latency, cost per answer. **Then** consider changing models.

### Two budgets, two units

| Bill | Unit | Levers and alert |
|---|---|---|
| **Model** | Tokens | Narrow context, token budgets, small models for routing |
| **Warehouse** | Bytes scanned (BigQuery on-demand), credit time (Snowflake and similar) | **Scan budgets and bounded date windows**; alert on a rising **seven-day average**, with the source's example threshold **more than 20%** above that baseline |

### Four verbs, in order

1. **Measure:** trace and attribute spend first, per stage and per answer.
2. **Route:** match the model and path to the risk; a small model for routing, reviewed operations or managed SQL for common questions.
3. **Bound:** limit steps, tokens, top-k, timeouts and budgets; cap scans and date windows.
4. **Cache safely:** put **tenant, permission and version** in the cache key.

### Applied here

- **Shrink context** to metric definitions and a few permitted tables.
- **Reviewed operations or managed SQL** for common paths.
- **Dry-run** cost.
- **Cache** versioned metric metadata and recurring executive questions.
- **Cap** scans and date windows.
- **A stronger-model retry loop can't repair a missing business definition.**
- Catalog crawling and evaluation replay run on **partitioned, rate-limited queues**.
- **Query-time authorisation and policy never move off the hot path to save money.**

> **Soundbite:** "Measure, route, bound, cache safely, and never move authorisation off the hot path to save money."

---

## 7. Sources and provenance

### What the November review changed

- **Corrected** the Snowflake policy description.
- **Separated result limits from scan budgets**, using the linked Snowflake and BigQuery documentation.
- The engagement's architecture, timings and reported outcomes **remain attributed source material**, not measurements reproduced by this reader.

### References (checked by the source on 27 September 2026)

| Reference | Supports |
|---|---|
| [Snowflake docs: Understanding row access policies](https://docs.snowflake.com/en/user-guide/security-row-intro) | Policy expressions run with owner privileges and can inspect querying-session context to decide visible rows (SQL policy) |
| [OpenAI API docs: Function calling](https://developers.openai.com/api/docs/guides/function-calling) | Keep the tool count per turn small (insurer engagement) |
| [Gan and Sun 2025, RAG-MCP: Mitigating Prompt Bloat in LLM Tool Selection](https://arxiv.org/abs/2505.03275) | Tool-selection accuracy falls as the tool pool grows (insurer engagement) |
| [CrewAI docs: Flows](https://docs.crewai.com/en/concepts/flows) | `@router` gives CrewAI deterministic branching |
| [BigQuery pricing](https://cloud.google.com/bigquery/pricing) | On-demand queries bill by bytes processed (cost) |

### The numbers are source examples, not defaults

- [ ] The **3 to 8 s** interactive target
- [ ] The **60%** clarification threshold
- [ ] The **16-asset** index
- [ ] The **20%** cost drift
- [ ] The **4.2/5** trust target
- [ ] The copilot percentages
- **Confirm each with the customer.** Check current warehouse docs for execution identity, policy coverage and cost estimation before implementing.

---

## Quick Recall: Lines to Say in the Interview

- "Safety depends on syntax trees and policy rules, not pattern-matching theatre."
- "A request for hidden emails fails because the identity can't read that column, not because the model probably refuses."
- "A shared service account doesn't carry the executive's identity. I'd test the policy with two users whose rows differ."
- "A row limit bounds the result, not the scan. I dry-run and cap bytes billed."
- "Contain by tenant, workflow and metric family, never 'all analytics is broken'."
- "Red-team the definitions, not only the SQL: login activity standing in for paid activity is the headline drill."
- "Twenty-plus tool schemas in one prompt degrade tool selection, so we split deciding from doing."
- "Adoption grew, but I can't attribute it cleanly."
- "Never move authorisation off the hot path to save money."
