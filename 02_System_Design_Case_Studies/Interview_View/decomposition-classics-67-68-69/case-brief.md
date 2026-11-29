# Decomposition Classics: 911, Bank Fraud, Medication Errors — Case Brief (Interview Format)

> **The case in one line:** define the mission and map the inputs before any model, and let the riskiest unknown set the order of work.

## 30-Second Cheat Sheet

- **Three open prompts:** faster **911** response, one **bank fraud** capability from three acquired systems, fewer **medication errors** after surgery.
- **No hidden right architecture.** None of them names a model. Each tests whether you **pin down the mission** before you draw anything.
- **The hard constraint is the clock:** commit early enough to show progress, late enough that the **mission, not the model**, has chosen the plan.
- **Two answers fail:** those that **start with architecture** and those that **hand-wave evaluation**.
- **One six-step method on a sixty-minute clock**, run on all three prompts.
- **The riskiest unknown is the data** in all three cases. The **language model is never the core** of the design.
- **The round scores narration:** messy thinking well narrated beats a polished answer delivered in silence.
- **Every number is an assumption** to state aloud, not a sourced fact.

---

## 1. Three Open Prompts with No Hidden Right Answer

### The situation

- Three short customer requests:
  - A **city** wants faster 911 emergency response.
  - A **bank** wants one fraud-detection capability out of **three systems** it acquired.
  - A **hospital network** wants fewer medication errors after surgery.
- None names a model, and none has a hidden right architecture.
- **Read the prompts exactly as an interviewer would say them**, because the wording carries the constraints.

### The three prompts and what each one tests

| Case | Prompt (verbatim) | What it tests |
|---|---|---|
| **911 response** | "A major city wants to reduce 911 emergency response times. They have call data, traffic sensor data, and ambulance GPS data. You have 60 minutes. Go." | Mission clarification (response time vs. cost vs. equity of coverage), input mapping, sequencing by risk |
| **Bank fraud** | "A regional bank wants to unify fraud detection across three legacy systems acquired through M&A. None of the data is labelled consistently. How do you scope the first 90 days?" | Data quality realism, phased scoping, regulatory constraints |
| **Medication errors** | "A hospital network wants to reduce medication errors in post-surgery care. They have patient records, pharmacy dispensing logs, and nurse assignment schedules. Where do you start?" | High-stakes HITL (human in the loop) design, safety-first decomposition |

> **HITL** = human in the loop: a person approves or corrects the AI before anything risky happens.

### The hard constraint

- **The clock.** Commit to a plan early enough to show progress, and late enough that the mission, not the model, has chosen it.
- **The round fails two kinds of answer:**
  - Those that **start with architecture**.
  - Those that **hand-wave evaluation**.

### The method as a chain

**vague prompt → mission and owners → input map with quality risks → workstreams ordered by risk → walking skeleton → re-plan live**

1. **Define the mission.**
2. **Name the owners.**
3. **Map every input** with its owner and quality risk.
4. **Order the workstreams** by the unknown most likely to kill the project.
5. **Build a walking skeleton.**
6. **Re-plan live** when the interviewer changes a constraint.

### The core idea in one sentence

> **Define the mission and map the inputs before any model, and let the riskiest unknown set the order of work.**

- In all three cases the riskiest unknown turns out to be **the data**.
- The **language model is never the core** of the design.

### The terms that carry the whole case

| Term | Meaning |
|---|---|
| **Walking skeleton** | The thinnest version of the system that runs **end to end on real data**, even if the model inside it is mocked |
| **North-star metric** | The **one number** the customer agrees success should move |
| **Guardrail metric** | A number that **must not get worse** while the north star improves, because it catches harm the headline hides |
| **Shadow mode** | A new model scores live inputs **without its output changing any decision**, so it can be compared with the current process at no risk |

### Every number is an assumption

- The source supplies the **three prompts**, a **six-step framework** and a set of **follow-up probes**, but **no worked answer**.
- Each case section works one answer through the framework.
- **Every number in it is an assumption to state aloud, not a sourced fact.** Examples:
  - An **8-minute** target.
  - A **90-day** plan split into phases.
  - **Three months** of orders.
- **Domain facts** (card dispute windows, clinical practice) are general knowledge and are marked where they appear.
- **The clinical examples describe a design exercise**, not instructions for patient care.

---

## 2. What the Round Scores and What You Need to Do

### The round

- A decomposition round runs **45 to 60 minutes** on a vague enterprise problem.
- **Your task:** break it into **users, data, workflows, constraints** and a **prioritised first version (V1)**, out loud and together with the interviewer.
- **There is no correct answer.** The interviewer watches how you choose a path when none is given.

### Two failure modes that eliminate many candidates

1. **Jumping to architecture before clarifying scope.**
   - One OpenAI FDE candidate reported being stopped mid-design and asked: "What questions would you ask the customer before designing anything?"
2. **Hand-waving evaluation.**
   - "How do you know your AI system is actually working well?" is **asked on purpose**, to separate candidates.

> **FDE** = Forward Deployed Engineer: an engineer who sits with the customer, figures out the real problem, and ships a working system in their environment.

### The scoring rewards narration

- **A polished answer delivered in silence scores worse** than messy thinking that is well narrated.
- **Why:** a reasoning step the interviewer can't hear can't be scored.
- **Think aloud continuously**, and tie every choice to how it would be evaluated.
- Every prompt puts **the business goal first, the data second and the model last**. None of the three asks which model to use.

### Who it's for

- Engineers preparing for **Forward Deployed, solutions or applied-AI engineering** interviews.
- Especially a **problem decomposition or case study round** with an open, non-technical prompt.

### What it assumes

- **No deep technical background.**
- It builds on two other cases and names their ideas rather than repeating them:
  - **Scoping to Deployed Agent:** the scoping mechanics.
  - **Logistics Exception Handling:** the evaluation-first habit.

### By the end you should be able to

- Run the **six-step method on any open prompt within sixty minutes**.
- Decompose the **911, bank fraud and medication error** cases.
- **Open each one in two minutes.**
- Answer the **follow-up probes** and the **cost pivot**.

### How to use the casebook

- Read the **Design walkthrough** for the method first.
- **Before each deep dive**, run the six steps on that prompt yourself, then compare with the worked one.
- Practise the **two-minute openers** aloud, with a timer (Practice, in the full casebook).
- **The night before:** the level calibration (full casebook) and the **Quick review**.
- **Note on the original page:** it held one mandatory Interview Guide in **three** parts (the method; the three cases; the comparison, probes, openers and cost pivot). In the full casebook the method is the walkthrough, the three cases are the deep dives, and the probes, openers, level calibration and self-checks are in Practice.

---

## Quick Recall: Lines to Say in the Interview

- "None of these prompts names a model, so I'll pin down the mission before I draw anything."
- "Mission and inputs before any model; the riskiest unknown sets the order of work."
- "In all three cases the riskiest unknown is the data, not the model."
- "A walking skeleton runs end to end on real data, even with the model mocked."
- "The north star moves; the guardrail must not get worse."
- "Shadow mode scores live inputs without changing any decision."
- "Every number I give is an assumption I'm stating aloud."
- "Business goal first, data second, model last."
