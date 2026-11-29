# Decomposition Classics: 911, Bank Fraud, Medication Errors — Design Walkthrough (Interview Format)

> **The goal:** one six-step method that turns any vague prompt into a mission, owners, an input map, ordered workstreams, a walking skeleton and a live re-plan, inside sixty minutes.

## 30-Second Cheat Sheet

- **Six steps on a 60-minute clock**, each leaving something visible on the board.
- **Every goal hides a conflict:** speed vs. cost vs. equity; three meanings of "unify"; what the system may do at all.
- **One north star plus guardrails**, each guardrail chosen to expose the trade the headline hides.
- **Input map before any model:** source, shape, **owner**, freshness, what it can answer, **quality risk**.
- **Order workstreams by the unknown that kills the project.** In all three cases that's **the data**.
- **Walking skeleton:** real data end to end, even with mocked agent logic.
- **One evaluation ladder:** backtest → shadow → matched pilot. **The existing process stays the primary path.**
- **When an input disappears:** re-derive, say what coverage is lost, shrink the pilot.

> **Opening line (source's spoken version):** "Before proposing a solution, I'd like to clarify the business outcome, primary user, current workflow, constraints, and how success will be measured."

---

## 1. Run Six Steps on a Sixty-Minute Clock

### The six steps fitted to a 60-minute round

| Minutes | Step | Output to leave on the board |
|---|---|---|
| **0-5** | **Clarify the mission.** "Are we optimising for response time, cost, accuracy, or equity of coverage? Who's the primary user?" | One sentence naming the objective, and the objectives it trades against |
| **5-10** | **Stakeholders and success metrics.** "Who calls this a success, and which number moves?" | A named owner per metric, and one north-star number |
| **10-20** | **Map the inputs.** "What data exists, what shape, who owns it, how fresh?" | The input-map table from section 3 |
| **20-30** | **Decompose into workstreams, sequence by risk.** Data ingestion and quality, the agent or model layer, the operator-facing surface | Three to five workstreams, ordered, with the ordering justified |
| **30-45** | **Walking-skeleton MVP, then iterate.** Ship the thinnest end-to-end version, even with mocked agent logic | A first slice, its architecture, and its evaluation |
| **45-60** | **Adapt live.** The interviewer changes a constraint mid-round | A re-derived plan, with no defence of the old one |

> **MVP** = minimum viable product: the smallest version that proves the idea works for real users. Not a demo; something people actually use.

### Why the last row matters most

- It matters **more than its fifteen minutes suggest**: that moment is where **adaptability is scored**.
- **The canonical curveball:** "you lost access to the GPS feed."
- **Right response:** re-derive the plan from the steps. **Don't defend the old one.**
- **When the customer won't confirm an assumption:** state it and move on. It's now part of the plan and can be revisited.

> **Spoken answer (one opener for all three cases):** "Before proposing a solution, I'd like to clarify the business outcome, primary user, current workflow, constraints, and how success will be measured."

### The floor for each case

- [ ] **Five** clarifying questions
- [ ] **Three to five** workstreams
- [ ] **Three** measurable success metrics
- [ ] **Two** major trade-offs
- [ ] **Three** failure modes
- [ ] A **phased plan**

- Each deep dive meets that floor.
- **The floor is a preparation aid, not a licence to fill time** with generic questions.
- A clarifying question earns its place **when its answer would change the plan**.

---

## 2. Clarify the Mission and Its Hidden Conflict

### Each goal hides objectives that pull against each other

| Prompt's goal | What it hides | The honest scope |
|---|---|---|
| **"Reduce response time"** | Response time, cost and **equity of coverage** | A citywide average can fall **while the slowest neighbourhoods get slower** |
| **"Unify fraud detection"** | A single investigator queue, one shared rule set, or one new model | **Only the first honestly fits in 90 days** |
| **"Reduce medication errors"** | First, **what the system may do at all** | Narrow: **flag risk for a clinician, never change an order**. The only answer that survives a hospital's review |

### What the first ten minutes produce

1. **Minutes 0-5:** one sentence naming the objective and the objectives it trades against.
2. **Minutes 5-10:** an owner for each metric and **one north-star number**, with **guardrail metrics** beside it.

### Why guardrails: a headline can improve while harm grows elsewhere

| Headline improves | Harm it can hide |
|---|---|
| Faster **average** ambulance response | Leaves the **worst district** behind |
| **More fraud caught** | More **legitimate customers declined** |
| **More safety alerts** | **Overwhelms the nurses** they should help |

- **Each guardrail is chosen to expose exactly that trade.**

---

## 3. Map Every Input Before Naming a Model

- **You can't choose a model before you know the data that feeds it.** The input map forces this.
- Its first columns are **shape, owner and freshness**.
- **Data-oriented thinking is where an FDE candidate stands out**, so this table deserves real time on the board.

### The input-map template (used in all three cases)

| Source | Shape | Owner | Freshness | What it can answer | Quality risk |
|---|---|---|---|---|---|
| name | events, rows, files, free text | the team who can fix it | seconds, hours, days | the question it supports | gaps, drift, label noise, bias |

- **Two columns added to the usual three:**
  - **"What it can answer"** ties each source to the decision it supports.
  - **"Quality risk"** asks what could make the source lie: gaps, drift, label noise or bias.
- **Why the owner column:** a quality problem without an owner stays a quality problem, because no one is able to fix it.

### Watch the quality-risk column most closely

- **The interviewer's first curveball usually lands there.**
- In all three cases it's where the plan turns:
  - **911:** traffic sensors that are **thinnest where equity is judged**.
  - **Fraud:** labels that **mean three different things**.
  - **Medication:** dispensing logs that **don't show what was actually administered**.

---

## 4. Sequence Workstreams by Risk, Then Build a Walking Skeleton

### The usual three workstreams

1. **Data ingestion and quality**
2. **The model layer**
3. **The operator-facing surface**

- **Order them by risk and say why.**
- *The source's author notes from experience* that **the interesting workstream is rarely the riskiest one**.

### How to find the order

- Ask: **which unknown, if it turns out badly, kills the project?**
- **That unknown goes first**, because every later workstream inherits its answer.
- **In all three cases it's the data, not the model:**
  - **911:** where the minutes actually go.
  - **Fraud:** whether one consistent fraud label can exist.
  - **Medication:** whether the hospital's records show administered doses at all.

### Then build the walking skeleton

- **The thinnest end-to-end version**, even with mocked agent logic.
- **Its job:** prove the integration story, that real data can flow from source to the person who acts on it.
- **A mocked model with real data flowing end to end teaches more than a clever model on a spreadsheet**, because the joins, owners and access problems surface early.

### Borrow the gate vocabulary

- **Scoping to Deployed Agent** carries the matching delivery mechanics:
  - Stage gates.
  - Named sign-off authorities.
  - Refusing to start without measurable success criteria.
- Use its gate vocabulary **when the interviewer asks how a phase ends**.
- **The fraud plan is the clearest example**, with an exit gate and a named signer for every phase.

---

## 5. Evaluate in Stages, Keep the Baseline, Re-plan Live

### One evaluation ladder for all three

**backtest on history → shadow → pilot against a matched comparison → expand**

- **Hold out a labelled set** the model never trains on.
- **Log every recommendation** with its reason, and **every accept or override** with the human's reason.
- **A cluster of overrides** shows where the system is wrong.
- **Falling override rates on cases later confirmed correct** are the evidence for widening automation.
- **The owners named in step 2 decide** when that happens.

### Keep the existing process as the primary path

| Case | Baseline that stays live |
|---|---|
| **911** | The dispatcher's **standard view** |
| **Bank fraud** | The bank's **legacy fraud rules** |
| **Medication** | The pharmacy's **order-time checks** |

- **The new system adds a check**, so an outage removes the addition and **never the baseline**.

### When an input disappears

1. **Re-derive** what can still be measured.
2. **Say plainly** what coverage is lost.
3. **Shrink the pilot** to match.

- Each deep dive ends with its own curveball worked this way.

<!-- DIAGRAM:walkthrough START -->
```mermaid
flowchart LR
  P[Vague prompt] --> M[Mission + hidden conflict]
  M --> O[Owners, north star, guardrails]
  O --> I[Input map: owner + quality risk]
  I --> R[Riskiest unknown first]
  R --> S[Walking skeleton]
  S --> E{Backtest, shadow, matched pilot}
  E -->|pass + owner signs| X[Expand]
  E -->|fail or unsigned| H[Hold in shadow]
  S --> C{Constraint changed?}
  C -->|input lost| D[Re-derive, state lost coverage, shrink pilot]
```
<!-- DIAGRAM:walkthrough END -->

---

## Quick Recall: Lines to Say in the Interview

- "Before proposing a solution, I'd like to clarify the business outcome, primary user, current workflow, constraints, and how success will be measured."
- "A citywide average can fall while the slowest neighbourhoods get slower."
- "Only a single investigator queue honestly fits in 90 days."
- "The system flags risk for a clinician; it never changes an order."
- "A quality problem without an owner stays a quality problem."
- "The interesting workstream is rarely the riskiest one."
- "A mocked model with real data end to end teaches more than a clever model on a spreadsheet."
- "The new system adds a check, so an outage removes the addition, never the baseline."
- "You lost the GPS feed? I'll re-derive the plan, not defend the old one."
