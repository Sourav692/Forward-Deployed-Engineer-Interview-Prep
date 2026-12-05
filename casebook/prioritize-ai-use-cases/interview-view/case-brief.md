# Prioritize AI Use Cases — Case Brief (Interview Format)

> **The case in one line:** cut a list of thirty AI ideas with gates before you score it, and fund the shared platform with the first wave.

## 30-Second Cheat Sheet

- **The prompt:** an executive hands you **thirty AI use cases** and asks which to build first.
- **The trap:** the executive's favourite is usually the **most impressive demo**, and the item **least likely to survive** the data, the regulator and the users.
- **The hard constraint:** **nothing gets drawn until the list has been cut.** It's a portfolio question, not a system.
- **A good answer is a repeatable method**, not a pick.
- **Two properties the ranking needs:** it holds up when its **weights change**, and a fatal flaw **can't be bought back** with a high value score.
- **Worked example:** idea #7, call wrap-up notes, ≈ **$1.9M** a year and a score of **4.10**. It ships first.
- **The favourite (#29)** becomes the **destination**, not the first stop.

---

## 1. Thirty Ideas and One Question: What Do We Build First?

### The situation

- An executive at a large enterprise hands you **thirty AI use cases** and asks which to build.
- Every item is a **one-line idea** somebody is enthusiastic about.
- The executive usually has a **favourite**, usually the **most impressive demo** on the list.
- It's also the item **least likely to survive contact** with the data, the regulator and the users.

### The hard constraint

- **Nothing gets drawn until the list has been cut.**
- No architecture diagram at the start: the question is about a **portfolio**, not a system.
- **A good answer is a repeatable method**, not a pick.
- **The ranking must:**
  - Hold up when its **weights change**.
  - Never let an idea with a **fatal flaw** buy its way back in with a **high value score**.

### The terms that carry the whole case

| Term | Meaning |
|---|---|
| **Card** | A one-page description every idea is rewritten into, with **the same fields** for each, so ideas can be compared |
| **Gate** | A **pass-or-fail** check applied **before** any scoring |
| **Weighted score** | Each dimension's score × an agreed weight, added up |
| **Enabler** | A shared platform component (a model gateway, a document ingestion service) no user touches directly but several use cases need |
| **Wave** | A funded slice of the delivery plan with a start, an end and **something it must prove** |
| **Kill criteria** | The result that would stop a pilot, **written down before the pilot starts** |
| **SME** | Subject-matter expert: the person in the business who knows the domain well enough to say whether an answer is right |

### The core idea in one sentence

> **Cut the list with gates before you score it, and fund the shared platform with the first wave.**

**thirty ideas → the same card for each → gates (outcome, owner, permitted decision, right tool)**
- **Fail** → "Not ready".
- **Pass** → score seven weighted dimensions → stress-test the weights → waves with kill criteria.

### How to read the flow

- It's a **funnel with one exit before scoring**.
- A card that fails a gate **never reaches scoring**, so **no amount of value can rescue it**.
- Only after scoring and a stress test do survivors become a **funded sequence of waves**.
- **The architecture appears late**, and only as the shared platform that makes later items cheaper.

---

## 2. Follow One Idea Through the Method

### The running example

- A **mid-size property and casualty insurer**: a company insuring homes, cars and businesses against damage and liability.
- **The source invented all thirty use cases and every number.** They show the method; they aren't data from a real insurer.

### Idea #7: contact-centre call summary and wrap-up notes

- After every call, an agent spends time writing up what happened.
- **The idea:** draft that note automatically for the agent to check.

1. **Card.**
   - **Who:** contact-centre agents.
   - **Which step changes:** post-call wrap-up.
   - **How often:** **1.2 million** calls a year.
   - **Depends on:** the model gateway, an evaluation harness and observability.
2. **Gates: passes all four.**
   - **Measurable outcome:** wrap-up minutes per call.
   - **Business owner:** named.
   - **Permissible decision:** a draft a human reviews, not an action on a customer.
   - **Right tool:** no cheaper rule or purchase would do it better.
3. **Value**, rebuilt from volume rather than enthusiasm:
   - `1.2 million calls × 3 minutes saved × $0.75 per agent-minute × 70% adoption ≈ $1.9 million a year`, before run cost.
4. **Score** on seven dimensions, 1 to 5:

| V | F | D | E | R | T | P | Total |
|---|---|---|---|---|---|---|---|
| 4 | 4 | 4 | 4 | 4 | 5 | 4 | **4.10** |

   - The **highest on the list**, with **no dimension below 3**.
5. **Wave.**
   - Ships **first**, in months **2 to 4**.
   - Runs in **shadow**, then **limited production**.
   - The gateway, evaluation harness and observability are **built underneath it**.

### The executive's favourite takes a different path

- **#29: autonomous settlement of small auto claims.**
- Scores **5 on value** but **1 on risk** and **1 on time to value** → **2.75**, in the **Later** bucket.
- **The method doesn't reject it.** It makes it the **programme's destination**, reached through **#1 and #2** and **four evidence-gated steps**.

### Humans stay in the loop throughout

- The **business owner** signs each card.
- The **SME** labels the test set.
- **Claims leadership and compliance** sign off before **any** claim is settled without an adjuster.

---

## 3. What You Need to Work Through

### The prompt (verbatim)

> "An executive gives you a list of 30 potential AI use cases. How do you decide what to build first?"

### The task

- Design the **decision process**.
- Name the **evidence that could change its recommendation**.
- Produce the **funded sequence** that comes out of it.
- **Defend it against:**
  - The follow-up the prompt itself supplies: a **high-value but high-risk favourite**.
  - A **cost pivot**.

### Where the prompt comes from

- A **problem-decomposition interview bank**.
- It supplies **ten** prioritisation criteria, **six** properties of a good first pick, and **one** follow-up with its expected answer (all quoted in walkthrough step 1).
- It has **talking points but no worked answer**.
- The source builds one from the site's delivery, cost and decomposition material. **This casebook teaches that worked answer.**

### Who it's for

- Engineers preparing for **Forward Deployed, solutions or applied-AI** interviews.
- Especially a **case or decomposition round** asking where to start, or a **customer conversation about an AI roadmap**.

### What it assumes

- **No deep technical background.**
- It helps to know what makes an AI use case hard to deliver:
  - Data quality
  - Evaluation
  - Regulation
  - Adoption

### By the end you should be able to

- Run the method **end to end at interview depth**: idea cards and gates → a funded, sequenced portfolio.
- Answer follow-ups on:
  - Estimating value
  - Stress-testing a weighted score
  - Funding the platform
  - Kill criteria
  - Saying no to an executive's pet project
  - The cost pivot

### How to use the casebook

- The original page was a single mandatory Interview Guide in **three** parts; the full casebook spreads it across **five** sections.
- **Before the worked portfolio:** score a few of the insurer's ideas yourself with the **scoring drill** (Practice, full casebook) and compare.
- **Rehearse** the **45-minute** delivery plan aloud with a timer.
- **The night before:** the **level calibration** (full casebook) and the **Quick review**.

---

## Quick Recall: Lines to Say in the Interview

- "This is a portfolio question, so nothing gets drawn until the list is cut."
- "I'll give you a repeatable method, not a pick."
- "A card that fails a gate never reaches scoring, so no value can rescue it."
- "#7 is about $1.9 million a year and scores 4.10, so it ships first."
- "Your favourite is the destination, reached through four evidence-gated steps."
- "Humans sign every card, label every test set and approve before any claim settles without an adjuster."
