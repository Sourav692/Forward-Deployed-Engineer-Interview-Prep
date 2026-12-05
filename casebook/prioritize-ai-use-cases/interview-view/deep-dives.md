# Prioritize AI Use Cases — Technical Deep Dives (Interview Format)

> **What this part covers:** defending each bucket line by line, giving the executive's high-risk favourite a route instead of a refusal, catching programme failures early, and reporting cost.

## 30-Second Cheat Sheet

- **Show one row live:** #29 = 2.75. Value contributes 1.25, the most of any dimension, yet it's Later because risk and time to value are both 1.
- **The floor separates a score from a bucket:** #20 ties at 3.85 but has value 2, so it's Next.
- **Bucket rules run in order**, so gates and routes aren't overridden by arithmetic.
- **Seven items sit between 3.75 and 3.95.** That's noise, so say which items are decided and which are close calls.
- **The executive's favourite (#29) gets a four-step route**, each step producing the evidence that unlocks the next.
- **Eight failure modes**, each with an observable early signal from the register or platform.
- **The programme's cost driver is people time**, not tokens. Report **cost per use case to production, falling wave on wave**.

---

## 1. Bucket Rules, Arithmetic and Sensitivity on the Insurer's Numbers

- This deep dive runs the walkthrough step 7 stress tests on the actual table, so you can **defend each bucket line by line**.

### Check the arithmetic and the floor

- Every score = the weighted sum of its seven dimensions under the step 5 weights.
- **Showing one row live is worth the minute it takes.**

**#29 autonomous settlement:**

`0.25×5 + 0.15×2 + 0.15×3 + 0.10×2 + 0.15×1 + 0.10×1 + 0.10×3`
`= 1.25 + 0.30 + 0.45 + 0.20 + 0.15 + 0.10 + 0.30 = 2.75`

- **Value contributes 1.25**, more than any other single dimension.
- It still lands in **Later**, because **risk and time to value are both 1**.

### The floor separates a score from a bucket

| Item | Score | Lowest dimension | Bucket | Why |
|---|---|---|---|---|
| **#12** submission extraction | 3.95 | Three dimensions at exactly **3** (feasibility, data, time to value) | **Now** | Clears the floor |
| **#20** HR policy assistant | 3.85 (same as #6 and #13) | Value **2** | **Next** | Breaks the floor |
| **#9** inbound email triage | 3.75 | None below 3 | **Next** | Misses the **3.8** line on score alone |
| **#15** broker email summarisation | 3.75 | None below 3 | **Next** | Misses the **3.8** line on score alone |

### Why the bucket rules run in order

- Several items would qualify for **two buckets**. Order decides.

| Item | On score alone | Rule that catches it first | Bucket |
|---|---|---|---|
| **#28** gateway and eval harness | 3.90 → Now (and value 2 would then hold it at Next under the floor) | **Rule 3:** shared component | **Enabler** |
| **#21** coding assistant | 3.60 → Next | **Rule 2:** commodity | **Buy** |
| **#4** auto-sent denial letters | 2.75 → Later | **Rule 1:** failed a gate | **No** |

- **Without the ordering**, arithmetic would override gate and route decisions. That's the **compensation failure** the gates exist to stop.

### Double counting and false precision in this table

**Double counting**

- **Feasibility, data readiness and time to value move together** in the insurer's table.
- Every item with **feasibility ≤ 2** (#14, #10, #3, #29, #30) also scores **1 or 2 on time to value**.
- **The check:** drop one of the three. If the top five's order doesn't change, difficulty wasn't decisive.

**False precision: the alternative weightings**

- The source publishes **only the names and result** of its alternative weightings (value-heavy, risk-heavy, speed-heavy), not the weights.
- **If asked:** say that, then give your own. Three that reproduce the stated result:

| Weighting | How it's built | Result |
|---|---|---|
| **Value-heavy** | Take **5 points each** from feasibility, data and time to value → V 40%, F 10%, D 10%, E 10%, R 15%, T 5%, P 10% | #12 **4.25**, #7 **4.05**, #1 **4.00**, #2 **3.85**, #6 and #13 **3.70** |
| **Risk-heavy** | Move **10 points** from value to risk | #7 **4.10**, #1 **4.00**, #6 and #13 **3.95**, #12 tied with #9 and #15 at **3.85** |
| **Speed-heavy** | Move **10 points** from value to time to value | #12 drops to **3.75**, behind #9 and #15 at **3.85** |
| *Too weak* | A plain 10-point move from risk to value | #2 reaches only **3.70**, still below #6 and #13 at **3.75** |

- **Look at how close the scores sit:** seven items fall between **3.75 and 3.95**, and the source treats differences that size as **noise**.

> **Spoken answer:** "#7, #1 and #6 are decided, because they stay in the top five under every weighting. #12 and #13 are close calls that depend on the sponsor's preference between speed and value."

### Portfolio balance in wave 1 and 2

- The **Now** bucket mixes patterns **on purpose**:
  - **Summarisation:** #7, #1
  - **Extraction:** #12
  - **Retrieval with citations:** #6, #13
- That balance avoids the **monoculture** failure (see section 3).
- It also gives **ingestion and retrieval** each a real first tenant.

---

## 2. A Path for the Executive's High-Risk Favourite

### The favourite and the follow-up

- The executive who handed over the list usually has a favourite.
- **Here: autonomous settlement of small auto claims (#29).** The model would decide and **pay** small claims without an adjuster.
- It's also the prompt's follow-up, verbatim:

> "The highest-value use case is also the riskiest. What do you recommend?"

### The prompt's expected answer (a list)

- Narrow the initial scope
- Introduce human approval
- Start with decision support rather than automation
- Limit the user population
- Use **shadow mode** (run the model beside humans without letting it act)
- Define explicit go/no-go gates
- Expand only after measured evidence

### Turn the list into a path, not a refusal

- **"No" loses the sponsor. "Not yet, and here's the route" keeps them.**
- The route for #29 runs through **items already in waves 1 and 2**, so the executive sees progress toward their goal from the first months.

| Step | What runs | Evidence required for the next step |
|---|---|---|
| **1** | #1 and #2 summarise and extract small auto claims for adjusters | Extraction accuracy on the golden set; adjuster adoption |
| **2** | A settlement recommendation shown beside the adjuster's own, **in shadow** | **Agreement rate** with adjusters, broken down by claim segment |
| **3** | Recommendation with **one-click approval**, claims under a **low cap**, **one region** | **Override rate falling**; no rise in complaints or leakage |
| **4** | **Straight-through settlement** for the narrowest segment, with sampled audit | The segment's **error rate below the human baseline**, signed off by claims leadership and compliance |

### What each step proves

1. The model can **read** a small auto claim accurately, and adjusters **use** the output.
2. How often its settlement recommendation **agrees** with the adjuster's, by segment, **without any money moving** on its say-so.
3. Adjusters approve with one click, only under a low cap in one region. Watch for **overrides falling** and **no rise in complaints or leakage**.
4. Straight-through settlement **only** for the narrowest segment beating the human baseline, with a sample audited, and only after claims leadership and compliance sign off.

> **Leakage** = money paid out that shouldn't have been.

- **If any step's evidence doesn't arrive, the route stops there**, and the earlier steps **still deliver value**.

<!-- DIAGRAM:deep-dives START -->
```mermaid
flowchart LR
  S1[1. #1 + #2 summarise and extract] -->|accuracy + adoption| S2[2. Settlement rec in shadow]
  S2 -->|agreement by segment| S3[3. One-click approval, low cap, one region]
  S3 -->|overrides falling, no complaints or leakage| S4[4. Straight-through, narrowest segment, sampled audit]
  S2 -.evidence missing.-> STOP[Route stops; earlier steps keep their value]
  S3 -.evidence missing.-> STOP
```
<!-- DIAGRAM:deep-dives END -->

### Say it to the executive in outcome language

- **Rule for any cost conversation:** acknowledge the business concern, show trade-offs as options, commit to a measured follow-up.

> **Spoken answer (dates from the wave plan):** "Autonomous settlement is where this ends up, and it's the most valuable thing on the list. The fastest safe route there starts with the two items that build its data and its evidence. Within eight months your adjusters will be working from claims summaries, and from month fourteen you'll see settlement recommendations running beside them. At that point the case for automation will be made by your own numbers."

### Where the dates come from

| Item | Wave timing |
|---|---|
| Claims intake (#1) | Months **4 to 8** |
| Claims document extraction (#2) | Months **8 to 14** |
| #29 decision support | Wave 4, months **14 to 24** |

- **The script promises step 2 in shadow, not automation.**
- Make the pet project the **roadmap's destination, not its first stop**.
- **The executive keeps the goal; the programme keeps its credibility.**

---

## 3. Failure Modes and the Signals That Catch Them

- Prioritisation programmes fail in **recognisable** ways.

| Failure | What it looks like | Early signal | Mitigation |
|---|---|---|---|
| **Demo-driven pick** | The first build is the most impressive one and stalls in security review | Wave-1 item has a **risk score under 3** | Floor rule; wave 1 must be low risk |
| **Thirty pilots at once** | Every sponsor gets a pilot; none reaches production | **Pilots outnumber engineers**; no item past shadow at **month 4** | Cap work in progress; **fund waves, not requests** |
| **Enablers starved** | Each use case builds its own ingestion and prompts | **Reuse rate falling**; cost per new use case flat | Enabler bucket funded with wave 1 |
| **Score theatre** | Scores tuned until the favourite wins | **Weights changed after scoring** | Weights agreed **before** cards are scored; sensitivity rerun |
| **Zombie pilots** | Pilots never killed, never scaled | **Kill criteria missing** from cards | Kill criteria mandatory at card stage; quarterly re-score |
| **Value never measured** | Launch declared a success with no baseline | **Card baseline field empty** | Measurable-outcome gate |
| **Data surprise** | Top item's data turns out to be unusable | **Discovery overruns** | Data readiness scored before ranking; the *Build When Customer Data Is Poor* case for the playbook |
| **Portfolio monoculture** | All wave-1 items are summarisation | No item exercises retrieval or extraction | **One slot reserved per pattern** |

### Most mitigations point back to an earlier step

- **Floor rule + low-risk wave 1** → stops the demo-driven pick.
- **Funding waves, not requests, with a WIP cap** → stops thirty pilots with none reaching production.
- **Enabler bucket** → stops each use case rebuilding ingestion and prompts.
- **Agreeing weights before scoring + rerunning sensitivity** → stops score theatre.
- **Mandatory kill criteria + quarterly re-score** → stops zombie pilots.
- **Measurable-outcome gate** → stops a "success" with no baseline.
- **Scoring data readiness before ranking** → catches the data surprise early.
- **One slot per pattern** → prevents monoculture.

### Why this is a monitoring plan, not a list of worries

- **Every signal is observable** from the register or the platform:
  - A weight changed after scoring.
  - An empty baseline field.
  - A reuse rate falling while cost per new use case stays flat.

---

## 4. Programme Cost: Driver, Levers and the Metric to Report

### The cost pivot

> "How much will the programme cost, and how do you stop the cost per use case staying flat?"

### The driver

- **Dominant:** engineering and SME time per use case.
- **Then:** pilots that never close.
- **Minor at this stage:** model tokens (the source's estimate).
- **This is an expectation to check against the insurer's real bills, not a measured result.**

### The cheapest levers follow from the driver

- **Fund shared enablers once**, not per use case.
- **Cap the number of pilots** in flight.
- **Use kill criteria to release people on schedule**, so engineers move to the next wave instead of maintaining a pilot nobody will scale.

### The metric that proves it

- **Cost per use case to production, falling wave on wave.**
- Backed by the **accelerator reuse rate** and **cost per successful outcome** for each live use case.

### The four cost verbs, one level up

| Verb | At portfolio level |
|---|---|
| **Measure** | Cost per use case and per successful outcome |
| **Route** | Commodity capabilities to purchase; deterministic problems to rules |
| **Bound** | Work in progress, with a pilot cap |
| **Cache safely** | Reuse platform components instead of rebuilding them |

- **A customer cost complaint ends the same way:** show cost by workflow and propose concrete reductions that preserve value.
- The cost pivot drill in Practice gives the one-minute spoken version.

---

## 5. Sources and Related Cases

### Boundaries on the claims

- The insurer, scores, dollar figures and timeline are **illustrative assumptions**, not customer results.
- The regulatory claims were fact-checked by the source on **27 September 2026**. **Check them again** before relying on them for a real decision.

### Related cases

| Case | Use it for |
|---|---|
| Scoping to Deployed Agent | Gate mechanics |
| Evaluation and Release Gating | The evaluation harness |
| Scale a Prototype to Production | What happens after a Now item's pilot succeeds |
| Build When Customer Data Is Poor | Items blocked on data readiness |
| Decomposition Classics | Decomposing a single chosen use case |
| Production LLM Gateway | The gateway enabler |

### Fact-check sources

| Source | What it supports |
|---|---|
| **NAIC Model Bulletin:** *Use of Artificial Intelligence Systems by Insurers* (Dec 2023) | Insurers need a written AI programme with governance and controls reflecting how far humans are involved in decisions. Supports the regulator row in discovery. |
| **GDPR Article 22** | The right not to be subject to a solely automated decision, and the right to human intervention and to contest it. Supports the **permissible-decision gate**. |
| **EU AI Act, Annex III** | AI for risk assessment and pricing of natural persons in **life and health** insurance is high-risk. It **doesn't reach property and casualty** pricing, so for this insurer the binding rules on #14 are state rate filing and, for EU customers, GDPR Article 22. |
| **NAIC chart:** rate filing methods for property and casualty insurance | States use **prior approval, file-and-use, use-and-file or no-file** regimes, so rate review varies by state. Supports gating out **LLM-set premiums (#14)**. |

---

## Quick Recall: Lines to Say in the Interview

- "#29 scores 2.75. Value gives it 1.25, but risk and time to value of 1 keep it in Later."
- "#20 ties the Now items at 3.85, but a value of 2 breaks the floor."
- "Rules run in order, so arithmetic can't override a gate."
- "Seven items sit between 3.75 and 3.95. That's noise."
- "#7, #1 and #6 are decided; #12 and #13 depend on speed versus value."
- "Not 'no', but 'not yet, and here's the route'."
- "Each step of the route produces the evidence that unlocks the next."
- "The cost driver is people time, not tokens. Report cost per use case to production, falling wave on wave."
