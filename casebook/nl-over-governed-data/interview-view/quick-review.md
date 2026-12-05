# Natural Language over Governed Data — Quick Review (Interview Format)

> **One sentence:** the metric registry defines the business answer; the LLM translates the question and explains a validated, read-only result.

## 30-Second Cheat Sheet

- **Memory line:** "The semantic layer defines the answer; the LLM translates and explains it."
- **Default is a workflow**, not an agent. A supervisor only for a real multi-specialist task.
- **Semantic correctness is the release gate**, because valid SQL can answer the wrong question.
- **Ask** about "revenue" when more than one approved definition fits.
- **Parse the AST.** Regex and prompt rules don't stop unsafe SQL.
- **Read-only, rechecked, native, budgeted:** credentials, entitlements at execution, row/column security, scan budget.
- **Summary contradicts the table?** Return the table alone.
- **Close:** ten governed metrics, a clarifying gate, AST and cost checks, read-only execution, analyst-reviewed correctness.

---

## 1. The one sentence and the flow

### The one sentence

- **The metric registry defines the business answer; the LLM translates the question and explains a validated, read-only result.**
- **Memory line:** "The semantic layer defines the answer; the LLM translates and explains it."

### The whiteboard flow

**identity → governed metric → ambiguity gate → permitted schema → LLM SQL proposal → AST policy + scan-cost check → read-only warehouse with native security → numeric cross-check → answer with SQL, lineage and caveats**

### Agent role

- **Default:** a governed query workflow.
- **Supervisor** only for a real multi-specialist task. It **routes**; policy and warehouse controls **remain authoritative**.

### Ask first

1. Who owns the **first ten metrics**?
2. Does a **semantic layer** exist?
3. Which **warehouse and dialect**?
4. Is row and column security **native**?
5. Which **ambiguity** needs clarification?
6. What are the **scan and latency budgets**?
7. Where is the **analyst review threshold**?
8. What **audit evidence** is required?

---

## 2. Rules and numbers to recall

### Five rules

1. **Valid SQL can answer the wrong business question**; semantic correctness is the release gate.
2. **Ask about "revenue"** when more than one approved definition fits.
3. **Parse the AST**; don't rely on regex or prompt rules to stop unsafe SQL.
4. **Read-only credentials**, an **execution-time entitlement check**, **warehouse-native** row and column security, and a **scan budget**.
5. **Reject a summary that contradicts the table**; return the table alone.

### Case numbers, with context

- **These are source examples to confirm with the customer.**

| Item | Value | Context |
|---|---|---|
| **MVP** | Ten governed metrics, golden question/SQL/result cases, analyst shadowing | The definition of "good" |
| **Interactive latency** | **3 to 8 s** | Copilot example |
| **Clarify threshold** | Intent **below 60%** | Asian life insurer example |
| **Metric views** | A handful of governed views | Asian life insurer example |
| **Supervisor** | **Eight** nodes | Asian life insurer example |
| **Context Index** | **16** assets | Asian life insurer example |
| **Cost signal** | Warehouse compute per answer (bytes or credit time) **more than 20%** above the **seven-day** baseline | Source's alert |
| **Trust** | **4.2/5 or 80% positive** | Trust example |
| **Copilot evaluation** | **≥ 90%** supported claims, **95%** correct citations, **95%** correct high-risk escalation | Copilot evaluation examples |

---

## 3. Failures, cost and the closing answer

### Failure triggers and responses

| Trigger | Response |
|---|---|
| **Wrong metric or grain** | Block and clarify/analyst review; add golden case |
| **Schema drift or join fan-out** | Stop affected query/template; refresh and validate cardinality |
| **Hidden column or policy failure** | Fail closed |
| **Excessive scan** | Narrow window or pre-aggregate; cancel if unsafe |
| **Summary mismatch** | Table only, alert review queue |

### The cost answer

- **Measure** retries, tokens and warehouse compute (bytes scanned or compute time).
- **Send metric definitions**, not the full schema.
- **Prefer** approved operations; **dry-run** SQL; **cap** scans.
- **Cache only within** tenant, permission and version scope.
- **Don't retry a wrong definition with a stronger model.**

### The fourteen takeaways (in walkthrough order)

1. **The failure to design against:** valid SQL that confidently answers the wrong business question, **named in the first two minutes**.
2. **Requirements a test can fail:** correctness over speed, ten governed metrics as the definition of good, an owner for every constraint.
3. **One owner per state:** the catalog owns schema truth, the registry owns definitions, caches are performance only, every behaviour-changing artefact is versioned.
4. **One diagram:** control plane split from data plane; the trust boundary is the **read-only gateway**, with entitlements re-checked at execution.
5. **Anchor on a governed metric** before touching a table; a router decides structured, semantic or both; **fixed operations over open generation**.
6. **Ambiguity → clarifying question**, with a numeric confidence threshold, never a guess.
7. **SQL validated as a tree** against policy and a scan budget, executed read-only under warehouse-native row and column security.
8. **Explanations** from the structured result, cross-checked against the table, built on **deterministic statistics**.
9. **Authorisation fails closed**, everything else degrades, with **five rehearsed drills** from wrong definition to summary drift.
10. **Release gate:** semantic correctness judged by analysts, not execution success.
11. **Rollout:** ten metrics, golden cases, shadow analysts, a small executive release, then domain by domain with named owners.
12. **The fifty minutes** spent in proportion to risk, with the **90-second** summary, the **2-minute** answer and **nine** carrying lines ready.
13. **As a story:** a two-pivot engagement. A monolith that failed on context bloat, a supervisor that shipped, a deep agent that scaled, with results stated as **correlational**.
14. **The cost pivot** is answered by the design itself: the semantic layer and validation **remove retries and the schema from every prompt**.

> **Interview close (source's version):** "Ten governed metrics, a clarifying gate, AST and cost checks, read-only execution, and analyst-reviewed semantic correctness before executive rollout."

---

## Flashcard Drill

<!-- DIAGRAM:quick-review START -->
The HTML version has an interactive flashcard deck built from this page. Every card marked "page" has its answer in the sections above; cards marked "added" come from the full casebook's follow-up probes.
<!-- DIAGRAM:quick-review END -->

---

## Quick Recall: Lines to Say in the Interview

- "The semantic layer defines the answer; the LLM translates and explains it."
- "The default is a governed query workflow. A supervisor only routes; policy and the warehouse stay authoritative."
- "Valid SQL can answer the wrong business question, so semantic correctness is the release gate."
- "Parse the AST; regex and prompt rules don't stop unsafe SQL."
- "Hidden column or policy failure: fail closed."
- "If the summary contradicts the table, the executive gets the table alone and the review queue gets an alert."
- "Send metric definitions, not the full schema, and never retry a wrong definition with a stronger model."
- "Ten governed metrics, a clarifying gate, AST and cost checks, read-only execution, and analyst-reviewed semantic correctness before executive rollout."
