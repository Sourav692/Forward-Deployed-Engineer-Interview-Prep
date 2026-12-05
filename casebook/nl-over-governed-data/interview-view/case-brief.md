# Natural Language over Governed Data — Case Brief (Interview Format)

> **The case in one line:** pin every business question to an owner-approved metric first, so valid SQL can never answer the wrong question.

## 30-Second Cheat Sheet

- **The product:** executives and analysts ask a business question in plain words ("What's Q3 revenue?") and get a **number they can put on a slide**.
- **The easy part:** generating SQL. **The hard part:** meaning.
- **The trap:** "revenue" can be **booked, recognised or collected**. Valid SQL can answer the wrong one, and the number still looks plausible.
- **The anchor:** a versioned, owner-approved metric in the **metric registry**, before any physical schema is exposed.
- **Ambiguous term?** **Ask the user or route to an analyst.** The model never picks the definition.
- **SQL is a proposal:** parsed against policy and a **scan budget**, then run by a **read-only gateway** under row and column security.
- **The answer carries** SQL, lineage and freshness; prose is checked against the numbers; every run is **audited and replayable**.
- **Scope:** one slice (question → approved metric → read-only query with a paper trail), **not "chat with every table"**.

---

## 1. Answer the business question the user means

### The situation today

- Executives and analysts want a **slide-ready number** from a plain-words question.
- Today an **analyst hand-translates** each question into SQL, runs it and sanity-checks the result.
- Often it's the **same handful of questions every week**.

> **SQL** = Structured Query Language, the language used to query warehouse tables.

### Why meaning is the hard part

- "Revenue" can mean **booked, recognised or collected** revenue.
- A model can write **perfectly valid SQL that answers the wrong one**.
- That failure is **more dangerous than an error message**: the query ran, the chart rendered and the number looks plausible.
- **The model can't choose that definition on the business's behalf.**

### The terms that carry the whole case

| Term | Meaning |
|---|---|
| **Semantic layer / metric registry** | The store of business definitions. Each metric has an approved definition, allowed dimensions and **grain**, a named owner and a version. |
| **Grain** | The level of detail, such as daily or per customer |
| **KPI** | Key performance indicator: one of the numbers the business watches to judge success |
| **AST** | Abstract syntax tree: a query parsed into its structure, so a checker sees which tables, columns and joins it really touches |
| **RLS / CLS** | Row-level and column-level security: warehouse rules deciding which rows and columns a given user may see |
| **Golden case** | A reviewed test pairing a question with its approved SQL and expected result shape |
| **LLM** | Large language model |
| **Lineage** | Where each number came from |

### The design in brief

- **Anchor** every question to a versioned, owner-approved metric **before exposing any physical schema**.
- A term with **more than one approved meaning** → ask the user or send it to an analyst.
- The **LLM proposes SQL**.
- A **parser** checks the query tree against policy and a scan budget.
- A **read-only gateway** runs it under the warehouse's row and column security.
- The answer carries **SQL, lineage and freshness**.
- The **prose is checked against the numbers**.
- **Every run is audited** so it can be replayed later.

> **The core idea:** the metric registry defines the business answer, and the LLM only translates the question and explains a validated, read-only result.

**business question → pin a governed metric → one approved meaning?**
- **No** → clarify with the user, or analyst review.
- **Yes** → check the SQL and scan cost → read-only answer with lineage.

---

## 2. Follow "What's Q3 revenue?" through the system

- The source traces one executive question end to end.
- **Each step is a separate check, and each can stop the request.**

1. **Identity first.** Resolve who the executive is and which rows they may see, **before looking at any schema or data**.
2. **Pin the metric.** "Revenue" → **Finance's versioned metric**, not a guess about which column looks right.
3. **Unclear? Don't pick.** Is an "active customer" **30-day or 90-day** activity? Ask, or send it to an analyst.
4. **Generate, parse, cap, run.** Generate SQL, parse it, cap the scan, then run it **read-only**.
5. **Return with evidence.** The number plus SQL, lineage and freshness. Any prose summary is **checked against the numbers** in the result.
6. **Replay next quarter.** Who asked, which **metric version** answered and which **SQL hash** ran.

- **The path:** metric first → permitted SQL → a bounded run → an explanation built from the result.
- **Out of it:** writes and invented KPIs.
- **The human boundary sits in two places:**
  - **Metric owners** decide what a word means.
  - **Analysts** take questions the system can't resolve, and explanations that are **board-facing or would trigger an action**.

---

## 3. What you need to design

### The task

- Design a **governed natural-language interface to business data**.
- **The dangerous constraint comes first:** valid SQL must never answer the wrong business question.
- **This slice:** map the question to an approved metric and run a read-only query with a paper trail.
- **Not covered:** "chat with every table".

### One query path, four cases

- The same governed query path anchors **three related cases**.
- **Learn it once.** Each variant changes the **final explanation and the review workflow**, not the query path.

| Case | Shared foundation | What changes |
|---|---|---|
| **NL-to-SQL analytics assistant** | Governed metric → permitted schema → validated read-only query | General business questions and SQL safety |
| **Executive Dashboard Assistant** | Same metric registry and query evidence | KPI variance narrative, dashboard freshness, analyst escalation |
| **Retail Demand Forecast Explainer** | Same governed evidence and result checks | Deterministic driver statistics from sales, promotions, inventory, weather and events; human review of planning actions |
| **Insurer governed data assistant** | Governed metric views and auditable asset resolution | A supervisor routes to a managed text-to-SQL service, a narrow SQL/RAG worker, deterministic analysis or visualisation; later, specialised domain agents |

### What each source contributes

| Source | Contributes |
|---|---|
| **Anchor case** | Design, requirements, validation, failure drills, evaluation, rollout and delivery |
| **Executive Dashboard Assistant** | Executive persona, variance explanation, the escalate-to-analyst rule |
| **Retail Demand Forecast Explanation Assistant** | Planner persona, driver attribution, the **correlation-versus-causation** risk |
| **Insurer engagement ("From Supervisor to Deep Agent")** | Governed metric views, the managed text-to-SQL vs multi-tool worker split, the **clarify-below-60%** gate and the project story (in the deep dives) |
| **A self-drill** | The cost pivot (in the full casebook's Practice) |

### Who it's for

- Engineers preparing for **Forward Deployed, solutions or applied-AI** interviews.
- Especially a round asking for a **natural-language-to-SQL or analytics assistant**.

### What it assumes you know

- SQL and data warehouses
- Row and column access control
- LLM prompting and evaluation

### By the end you should be able to

- Explain the system **end to end at interview depth**, starting from the **wrong-answer risk**.
- Answer follow-ups on:
  - Metric ownership
  - Ambiguity handling
  - SQL validation
  - Read-only execution
  - Evaluation
  - Cost and rollout

### How the sections divide the work

- **Design walkthrough:** the spoken answer; it stands on its own. Read it first.
- **Technical deep dives:** SQL validation, the failure drills, evaluation detail, the insurer engagement and cost.
- **Practice** (full casebook): practise without the page open.
- **Quick review:** the card for the night before.
- The source also links a separate **"Natural-Language-to-SQL Analytics Assistant" worksheet**. It isn't imported here; the full casebook's practice prompt covers the same task.

---

## Quick Recall: Lines to Say in the Interview

- "Generating SQL is the easy part; meaning is the hard part."
- "Valid SQL that answers the wrong question is worse than an error, because the number looks plausible."
- "The metric registry defines the answer. The LLM only translates the question and explains a validated result."
- "If a term has two approved meanings, I ask or route to an analyst. The model never picks."
- "Identity and row permissions resolve before any schema or data."
- "Every answer ships with its SQL, lineage and freshness, and every run can be replayed."
- "Metric owners decide what a word means; analysts take what the system can't resolve."
