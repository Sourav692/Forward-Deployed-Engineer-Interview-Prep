# Build When Customer Data Is Poor — Case Brief (Interview Format)

> **The case in one line:** measure what is wrong with the data first, then build what it can already support.

## 30-Second Cheat Sheet

- **The prompt:** the customer wants AI, but its data is **incomplete, inconsistent and poorly documented**, and it still wants **value this quarter**.
- **Two tempting answers, both wrong:** pick a model and hope, or refuse until someone cleans the data.
- **The constraint:** **the data can only prove what it contains.**
- **Poor data changes what gets built first.** It isn't a reason to refuse the work.
- **Four moves:** split "poor" into **eight failure types**, score readiness in **one week**, build a **data-repair pipeline** with a small decision layer, ship each data fix as **a phase of value**.
- **Worked example:** a pump manufacturer, about **12,000 warranty claims a month**, about **11 minutes** each.
- **"Not yet"** is right only when a **measured defect blocks every route** to value.

---

## 1. A Customer Wants AI This Quarter, and Its Data Is Poor

### The prompt (verbatim, from the source's question bank)

> "The customer wants an AI solution, but its data is incomplete, inconsistent, and poorly documented."

- **In practice:** missing fields, labels that disagree with each other, duplicate records and gaps in history.
- The customer **still wants value this quarter**.

### Two tempting answers, both wrong

| Tempting answer | Why it fails |
|---|---|
| **Pick a model anyway** and hope it copes | A model **can't be more reliable than the evidence it reads** |
| **Refuse until somebody cleans the data** | The customer gets **nothing**, and the data stays as it is |

- **The constraint that rules out both:** the data can only prove what it contains.
- **"Not yet"** is the right answer only when **a measured defect blocks every route to value**.

### The answer in four moves

1. **Split "poor" into eight failure types**, each with its own measurement and remedy.
2. **Score readiness in one week.**
3. **Build a data-repair pipeline** with a small decision layer on top.
4. **Ship each data fix as a phase of value.**

### The core idea as a flow

**customer data → measure eight failure types → one-week readiness score →**
- **Build or narrow** → ingestion quality gates → small decision layer → review queue that grows labels (and feeds corrections **back into the gates**).
- **Not yet** → fix the data at its source.

### How to read the flow

- **Measurement comes before any design choice.** The readiness score is the fork.
- **Only "build or narrow" reaches a model**, and even there the model is **one small box** between quality gates and a review queue.
- **"Not yet" isn't a dead end.** It becomes a data project that fixes the data at source, the same repair that stops defects **arriving again next month**.

### The terms that carry the whole case

| Term | Meaning |
|---|---|
| **Label** | The recorded right answer for a record, such as the correct failure code for a warranty claim |
| **SME** | Subject-matter expert: the person at the customer who knows the domain well enough to say whether an answer is right |
| **Quarantine** | Setting a bad record aside **with the reason it failed**, still queryable, instead of deleting it or filling in a guess |
| **Cohen's kappa (κ)** | How often two people agree **beyond what chance alone would produce** (worked through in walkthrough step 4) |

---

## 2. Follow One Warranty Claim Through the Problem

### The running example

- A **manufacturer of industrial pumps**, about **12,000 warranty claims a month**.
- An adjuster reads each claim and decides: **approve, reject or request more information**. Suspected design defects go to **engineering**.
- Each claim takes about **11 minutes**.
- **Every number here is a source assumption**, not a measured customer result.

### One illustrative claim (built from the defects the source reports)

- Arrives in the **ERP** (enterprise resource planning) system of a company the manufacturer **acquired**.
- Failure code: **"OTHER"**.
- Serial number field: **empty**.
- Invoice and photos are **scans**; the serial number is **only visible on the scanned invoice**.
- The same claim was **also entered in the parent company's ERP**, under a different claim number and a different failure-code list.

### What a model does with it as-is

- It sees a **placeholder code, no serial number and two apparently separate claims**.
- It produces a **fluent recommendation from broken inputs**.

### What this design does instead

1. **Quality gate** flags the empty serial number as **missing**, rather than guessing one.
2. **Extraction** reads the serial number from the scan, **with a confidence score**.
3. **Normalisation** maps both ERPs' codes to **one agreed list** and **links the duplicate**.
4. **Low confidence on any field** → an adjuster checks that field, and the correction is saved as a **trusted label**.
5. **Only then** does the system draft a recommendation that **cites the fields it used**.
6. **In the first release, a person still makes every decision.**

---

## 3. What You Need to Design

### The task

- Decide whether this customer's data can support **a measurable improvement in one specific decision**.
- Then design **the first build it can support**.
- **Show how you would:**
  - Measure the data
  - Decide what to build anyway
  - Evaluate when the **labels themselves are suspect**
  - Tell the customer
  - Ship the work in phases

### Who it's for

- Engineers preparing for **Forward Deployed, solutions or applied-AI engineering** interviews.
- Especially a **customer-scenario or problem-decomposition round** where the data is messy, sparse or untrusted.

### What it assumes

- Comfort with **data pipelines, labelling and model evaluation**.
- It builds on two other cases and links to them rather than repeating them:
  - **Scoping to Deployed Agent:** delivery gates and intake refusal.
  - **Evaluation and Release Gating:** the release gate.

### By the end you should be able to

- Explain the approach **end to end at interview depth**, from measuring data defects to a phased build.
- Answer follow-ups on:
  - Readiness scoring
  - What to build anyway
  - Ingestion gates
  - Growing labels
  - Building an eval set early
  - Telling the customer their data is poor
  - The cost pivot

### How to use the casebook

- **Before walkthrough step 3:** list the ways the warranty data could be poor and how you would measure each.
- **Rehearse** the **45-minute** plan (Practice, in the full casebook) aloud with a timer.
- **The night before:** the level calibration (Practice, full casebook) and the **Quick review**.

### The source's own limits

- Its question bank gives this prompt **one statement, eleven talking points and one closing line**.
- Unlike most questions in the bank, it has **no block of likely follow-ups**. The follow-ups in Practice were **written for this case**.
- The original page was **one mandatory Interview Guide in three parts**; the full casebook spreads it across **five** sections.

---

## Quick Recall: Lines to Say in the Interview

- "The data can only prove what it contains."
- "Poor data changes what gets built first. It isn't a reason to refuse the work."
- "I'll measure what's wrong with the data first, then build what it can already support."
- "Not yet is right only when a measured defect blocks every route to value."
- "The model is one small box between quality gates and a review queue."
- "The gate flags a missing serial number. It never guesses one."
- "In the first release, a person still makes every decision."
