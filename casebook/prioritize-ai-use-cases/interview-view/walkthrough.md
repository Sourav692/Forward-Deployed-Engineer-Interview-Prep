# Prioritize AI Use Cases — Design Walkthrough (Interview Format)

> **The goal:** turn thirty AI ideas into a defensible, sequenced portfolio. Gate out what can't be measured or allowed, score the rest, and fund the platform the winners share.

## 30-Second Cheat Sheet

- **Refuse the most impressive demo.** It's often the use case whose production cost is least visible.
- **Ask what "prioritise" decides:** one pilot (learning, credibility) or a funded portfolio (also reuse and balance).
- **Make every idea the same object:** a **use-case card**. Can't fill the card → not ready to score.
- **Gates before scores:** measurable outcome, named owner and SME, permissible decision, right tool.
- **Seven weighted dimensions**, 1–5, with 5 always good (so risk is inverted).
- **Value = volume × saving × unit cost × adoption**, minus run cost. #7 is **~$1.9M**, not the slide's $5M.
- **Fix the weighted sum's five failures:** compensation, dependencies, double counting, false precision, portfolio balance.
- **Wave 1 is #7 call wrap-up** plus the gateway, eval harness and observability. Kill criteria are written before any code.

> **Opening line (source's spoken framing):** "I won't pick a winner from the list. I'll gate out the ones that can't be measured or can't be allowed, score the rest on value and on what makes value real, then check the ranking against dependencies and portfolio balance. The first build is the one with a measurable outcome, available data and a credible eval, and it should also lay platform that makes the next three cheaper."

---

## 1. Refuse to Pick the Most Impressive Demo

### The ten criteria the prompt names

1. Business value
2. User pain
3. Feasibility
4. Data availability
5. Integration complexity
6. Risk
7. Time to value
8. Adoption likelihood
9. Reusability
10. Evaluation difficulty

### The instruction that matters most (verbatim)

> "You should explicitly avoid selecting the most impressive demo."

### Properties of a good first pick (verbatim)

- A measurable outcome
- A realistic path to adoption
- Manageable risk
- Available data
- A practical integration path
- A credible evaluation strategy

### Why the demo trap is real

- A demo and a production system reward **different things**.
- **A demo hides:**
  - Traffic shape
  - **Tail latency** (how slow the slowest requests are)
  - How usage expands once people rely on a tool
  - The cost of governing it
- So the most impressive demo **looks cheapest exactly where it will be most expensive**.
- **Say this in the first two minutes**, then make the **method** the answer.

---

## 2. Ask What "Prioritise" Decides

- A ranking is only useful if it **changes a decision**. First ask which decision this one feeds.
- **Picking one pilot** and **funding a two-year portfolio** sound alike but need different methods.

| Question | What changes with the answer |
|---|---|
| Who is the sponsor, and who owns each use case's outcome? | Whether a use case with no business owner is scored at all. **Rule:** refuse work with no measurable metric and no SME. |
| What budget and horizon: one team for a quarter, or a programme for two years? | How many items fit in wave 1, and whether platform enablers can be funded ahead of their first user |
| Does "prioritise" mean pick one pilot, or fund a portfolio? | One pilot optimises for **learning and credibility**; a portfolio also optimises for **reuse and balance** |
| What is the risk appetite, and which regulator watches? | Where the **risk gate** sits. Insurance regulators expect governance and human oversight of models deciding about customers; in the EU a customer can contest a solely automated decision and ask for a human. |
| What has already been tried, and why did it stall? | Whether the real blocker is **data access, adoption or trust**, which moves the weights |
| Build, buy or both? | Commodity use cases, such as a coding assistant, **leave the build list** entirely |

> **SME** = subject-matter expert: the person at the customer who knows the domain and can tell you if an answer is right.

### Two answers reshape the whole exercise

- **One pilot vs a funded portfolio:** a portfolio adds reuse and balance, which is why **enablers** and **waves** appear later.
- **The regulatory answer** sets where the risk gate sits.

### When the interviewer won't answer: state assumptions aloud

- A **mid-size property and casualty insurer**
- A **two-year** programme
- **One platform team of about eight engineers**
- A sponsor who wants **visible value inside two quarters**
- **Why aloud:** every later number depends on these, so the interviewer can change one and watch what moves.

---

## 3. Turn Thirty One-Liners into Comparable Cards

- Thirty ideas arrive as **thirty sentences of different shapes**.
- "Use AI for fraud" and "summarise call notes" **can't be compared** until each becomes the same object.
- **The card is that object.**
- A use case that **can't fill the card isn't ready to be scored**. That's a finding to report back to the sponsor.

### The use-case card

| Card field | What it forces into the open |
|---|---|
| **User and workflow step** | Who does what differently on Monday; "the business" is not a user |
| **Outcome metric and today's baseline** | The number that must move, and its value today; **no baseline means no measurable outcome** |
| **Volume and frequency** | How many times a year the step happens; value scales with this, **enthusiasm doesn't** |
| **Decision type** | Inform, recommend, draft for approval, or act; **each step up raises the risk tier** |
| **Data sources, owner and access status** | Whether the data exists, who can grant it, and whether anyone has asked |
| **Integration points** | Which systems it reads and writes; **writes cost more than reads** |
| **Evaluation plan in one line** | How correctness is judged, and by whom; "users will tell us" is not a plan |
| **Risk and regulatory notes** | Customer impact of a wrong answer, and the rule that applies |
| **Platform dependencies** | Ingestion, retrieval, gateway, eval harness; what it shares with other cards |
| **Business owner and SME** | The person who signs the outcome, and the expert who labels the test set |
| **Kill criteria** | The result that would stop it, **written before the build** |

### Where the fields come from

- The prompt's **ten criteria** and **six first-pick properties**, plus the intake rules from the site's delivery framework.

| Criterion | Lands in the field |
|---|---|
| Adoption, value, user pain | User, metric and volume |
| Data availability | Data |
| Evaluation difficulty | One-line evaluation plan |
| Reusability | Platform dependencies |

- **Kill criteria** exist so stopping is decided **before anyone is invested**.

### Worked card: #7, contact-centre call wrap-up notes

*Fields the source doesn't supply are marked illustrative.*

| Field | Entry |
|---|---|
| User and workflow step | Contact-centre agents, post-call wrap-up note |
| Outcome metric and baseline | Wrap-up minutes per call; today's figure **must be measured before the pilot** (illustrative: the source gives the 3-minute saving, not the baseline) |
| Volume and frequency | **1.2 million calls a year** |
| Decision type | Draft for the agent to approve (illustrative) |
| Data, owner and access | Call records held by the contact-centre systems (illustrative) |
| Integration points | Reads the call, writes a note the agent confirms (illustrative) |
| Evaluation plan | Notes checked against a golden set the SME labels (illustrative) |
| Risk notes | A wrong note is caught by the agent before it's saved (illustrative; the source scores #7's risk 4) |
| Platform dependencies | LLM gateway, evaluation harness, observability |
| Kill criteria | Adoption under the card's floor at **week 4** of limited production |

### How long cards take

- The source estimates thirty cards take **a week of interviews, not a month**. Treat that as its assumption: a slow data owner can stretch it.
- **Delivery framework rule:** a stage is done when a **checkable thing is true**, not when time has passed.
- **A card is finished** when every field is filled **and the business owner has signed**.

---

## 4. Apply Gates Before Scoring Anything

### Why gates

- A weighted sum's weakness: a **high score on one dimension buys back a fatal score on another**.
- A **$5 million** idea on paper can outscore a merely good one, **even if it makes an unreviewed decision about a customer**.
- So some properties are **gates**: checked first. Failing one means the item **never reaches the scoring table**.

> **Source quote (delivery framework intake refusal):** "A two-week clock against an unmeasurable goal is worse than no clock." The source adds: a score against an unmeasurable goal is worse than no score.

### The four gates

| Gate | Fails when | What happens to the item |
|---|---|---|
| **Measurable outcome** | No metric, or no baseline anyone can produce | Back to the sponsor to define one; not scored |
| **Named owner and SME** | Nobody will sign the outcome or label a test set | Not scored; **three of the delivery framework's six gates need an SME** |
| **Permissible decision** | The model would take an **adverse action on a customer with no human review** | Reshaped into decision support, or rejected |
| **Right tool** | A deterministic rule, an existing statistical model or a purchase would do it better | Routed to rules, the existing model team, or procurement |

- **Keep the reason for each in the register**, so "not on the build list" never reads as "technically impossible".
- The gates build on the delivery operating model's **intake refusal** and its rule that an **SME is a contractual prerequisite**.

### The gate candidates forget

- **The fourth: right tool.** (The source author's experience.)
- Low-value workflows are a common cause of **runaway bills**.
- **Not every item on an AI list needs a language model.**
- A rule engine routing emails by keyword, or an off-the-shelf coding assistant, can beat a custom build on **cost and risk at once**.

---

## 5. Score Seven Dimensions with Stated Weights

### How the ten criteria collapse into seven (none lost)

| Criterion | Becomes |
|---|---|
| Adoption likelihood | A **multiplier on value** (unused value isn't value) |
| Integration complexity | Folded into **feasibility** |
| User pain | **Evidence for value**, not a separate score |
| Reusability | **Platform reuse** |
| Evaluation difficulty | **Evaluability** |

- Each dimension is scored **1 to 5**. **5 is always the good end**, so risk is inverted: **5 means low risk**.

### The seven dimensions

| Dimension | Weight | A 5 looks like | A 1 looks like |
|---|---|---|---|
| **Value, adoption-adjusted (V)** | **25%** | Over $3M a year, with users who asked for it | Under $100k a year, or nobody's workflow changes |
| **Feasibility and integration (F)** | **15%** | Read-only, one system, a proven pattern | Writes into several core systems, novel technique |
| **Data readiness (D)** | **15%** | Data exists, is accessible and is labelled | Data is missing, locked or unlabelled |
| **Evaluability (E)** | **10%** | Ground truth exists; correctness is cheap to check | No agreed answer; only experts can judge |
| **Risk, inverted (R)** | **15%** | A wrong answer is caught by a human before it matters | A wrong answer reaches a customer or regulator |
| **Time to value (T)** | **10%** | Measurable result inside one quarter | Over a year before anyone sees an effect |
| **Platform reuse (P)** | **10%** | Builds a component four other cards need | A dead end that shares nothing |

### The weights are a stated opinion, not a truth

- They add to **100%**. **Say them aloud** so the interviewer can argue.
- **Value 25% (largest):** the sponsor funds outcomes.
- **Data readiness and risk 15% each (tied second, alongside feasibility):** in the source author's judgement, the two dimensions that **most often stop a project that scored well**.
- **Evaluability 10% (its own line):** the decomposition prep material names it as a winning habit: tie every design choice back to how it'd be evaluated.

### Only the ends are anchored

- The source doesn't define bands **2, 3 and 4**. **State your own** when you score.
- The value anchors: a 5 is over **$3 million** a year with users who asked for it; a 1 is under **$100,000** or no workflow change.
- **Example:** #7's **$1.9 million** sits below the 5 anchor (over $3M), so it's scored **4**.

---

## 6. Estimate Value from Volume, Not from Enthusiasm

- Executive value estimates are usually **a revenue number with no mechanism**.
- **Rebuild each one from four factors:**

**`Annual value ≈ volume × saving per occurrence × unit cost × adoption rate`**

### Worked estimate: #7 (every input an assumption)

| Input | Value |
|---|---|
| Volume | **1.2 million** calls a year |
| Saving per call | **3 minutes** of wrap-up |
| Unit cost | **$0.75** per agent-minute, fully loaded (salary plus overheads) |
| Adoption | **70%** |

1. 1,200,000 calls × 3 minutes = **3,600,000** agent-minutes saved
2. 3,600,000 × $0.75 = **$2,700,000**
3. $2,700,000 × 0.70 = **$1,890,000** → about **$1.9 million a year**

### Why the slide said $5M

- **Adoption:** 30% of agents not using the tool removes **$810,000** on its own.
- **Minutes saved ≠ lower cost:** a saved minute only becomes money if it **reduces paid hours**.

### Three honesty rules

1. **Separate hard from soft savings.**
   - Fewer contractor hours = **hard**.
   - Minutes that go back into the same shift = **soft**. They may improve service but don't reduce the bill.
2. **Discount by adoption**, using the pilot's **measured** rate once it exists instead of the 70% guess.
3. **Subtract the run cost.**
   - The executive's real question: **"does the value justify the spend?"**, not "is there value?".
   - **Run cost scales with volume; value scales with adoption.**
   - #7 drafting a note for every call at an assumed **$0.02** of model spend: 1,200,000 × $0.02 = **$24,000 a year**, paid whether or not the agent uses the draft.
   - Against $1.9 million it's small. **The larger run cost is people:** those keeping the gateway, the evaluation set and the integration working.

### Use both forms of the result

- Put the **1-to-5 band** into the score.
- Keep the **dollar figure on the card**, so anyone can challenge the band.

---

## 7. Stress-Test the Weighted Sum Where It Breaks

- A single ranked column **looks rigorous and hides five known failures**.
- **Name them before the interviewer does**, each with its fix.

| Failure | What goes wrong | Fix |
|---|---|---|
| **Compensation** | A 5 on value buys back a 1 on risk | Gates handle fatal cases. A **floor** handles the rest: nothing enters "do now" with **any dimension below 3**. |
| **Dependencies** | Platform components score badly on value alone (nobody uses an ingestion service directly), yet top items can't ship without them | Enablers get **their own bucket**, funded with the use cases that need them |
| **Double counting** | Feasibility, data readiness and time to value are correlated; summing all three **triples the weight of difficulty** | Keep them, but check whether the ranking changes **when one is dropped** |
| **False precision** | **3.85 and 3.75 are the same number**, given how inputs were produced | Rerun under **two or three** plausible weightings; only items near the top under all are decided |
| **Portfolio balance** | The top five are often **five variants of one pattern** (say, five summarisation tools). Efficient, but teaches nothing new and concentrates risk in one component. | Keep a deliberate slot for **one strategic learning item** |

- The scoring deep dive runs these checks on the insurer's numbers.

---

## 8. Score the Worked Portfolio

- The running example is the **mid-size property and casualty insurer**.
- **All thirty use cases, every score and every bucket are the source's assumptions.**
- Scores use the step 5 weights and are **computed, not eyeballed** (every row rechecked).

**#7's working:** `0.25×4 + 0.15×4 + 0.15×4 + 0.10×4 + 0.15×4 + 0.10×5 + 0.10×4 = 4.10`

### Bucket rules, applied in order

1. A **gate failure** → **No**.
2. A **commodity capability** → **Buy**.
3. A **shared component** → **Enabler**.
4. Score **3.8 or more** with **no dimension below 3** → **Now**.
5. Score **3.3 or more** → **Next**.
6. Score **under 2.6** → **No**, even with every gate passed (the auto-generated board pack, #24, scores **2.05** and is No).
7. The rest → **Later**.

<!-- DIAGRAM:walkthrough START -->
```mermaid
flowchart LR
  A[Use-case card] --> G1{Measurable outcome?}
  G1 -- no --> X1[Back to sponsor]
  G1 -- yes --> G2{Owner and SME?}
  G2 -- no --> X2[Not scored]
  G2 -- yes --> G3{Permissible decision?}
  G3 -- no --> X3[Reshape or reject]
  G3 -- yes --> G4{Right tool?}
  G4 -- no --> X4[Rules / model team / procurement]
  G4 -- yes --> K{Commodity or shared?}
  K -- yes --> B[Buy / Enabler]
  K -- no --> S[Weighted score]
  S --> N1{>= 3.8 and no dim < 3?}
  N1 -- yes --> NOW[Now]
  N1 -- no --> N2{>= 3.3?}
  N2 -- yes --> NEXT[Next]
  N2 -- no --> N3{< 2.6?}
  N3 -- yes --> NO[No]
  N3 -- no --> LATER[Later]
```
<!-- DIAGRAM:walkthrough END -->

### The complete thirty-item portfolio (illustrative, sorted by score)

| # | Use case | V | F | D | E | R | T | P | Score | Bucket |
|---|---|---|---|---|---|---|---|---|---|---|
| 7 | Contact-centre call summary and wrap-up notes | 4 | 4 | 4 | 4 | 4 | 5 | 4 | **4.10** | **Now** |
| 1 | Claims intake summary for adjusters | 4 | 4 | 4 | 4 | 4 | 4 | 4 | **4.00** | **Now** |
| 12 | Commercial submission intake extraction | 5 | 3 | 3 | 4 | 4 | 3 | 5 | **3.95** | **Now** |
| 28 | LLM gateway and evaluation harness | 2 | 4 | 5 | 5 | 5 | 3 | 5 | 3.90 | Enabler |
| 6 | Adjuster policy-wording Q&A with citations | 3 | 4 | 4 | 4 | 4 | 4 | 5 | **3.85** | **Now** |
| 13 | Underwriting-guideline Q&A | 3 | 4 | 4 | 4 | 4 | 4 | 5 | **3.85** | **Now** |
| 20 | HR policy assistant | 2 | 5 | 4 | 4 | 4 | 5 | 5 | 3.85 | Next |
| 9 | Inbound email triage and routing | 3 | 4 | 4 | 5 | 4 | 4 | 3 | 3.75 | Next |
| 15 | Broker email summarisation | 3 | 4 | 4 | 4 | 4 | 4 | 4 | 3.75 | Next |
| 2 | Claims document extraction (estimates, invoices) | 4 | 3 | 3 | 4 | 4 | 3 | 5 | 3.70 | Next |
| 21 | Coding assistant for internal developers | 3 | 5 | 5 | 3 | 3 | 5 | 1 | 3.60 | Buy |
| 26 | Document ingestion and OCR service | 2 | 4 | 3 | 5 | 5 | 3 | 5 | 3.60 | Enabler |
| 11 | Complaint classification for regulatory reporting | 3 | 4 | 3 | 4 | 4 | 4 | 3 | 3.50 | Next |
| 16 | Loss-run parsing | 4 | 3 | 2 | 4 | 4 | 3 | 4 | 3.45 | Next |
| 18 | Regulatory-change digest | 2 | 4 | 4 | 3 | 4 | 4 | 3 | 3.30 | Next |
| 19 | IT helpdesk agent with reset actions | 3 | 3 | 4 | 4 | 3 | 3 | 3 | 3.25 | Later |
| 22 | Marketing copy drafts | 2 | 5 | 5 | 2 | 3 | 5 | 1 | 3.25 | Buy |
| 8 | Customer-facing policy chatbot | 4 | 3 | 3 | 3 | 2 | 3 | 4 | 3.20 | Later |
| 25 | Actuarial model documentation drafts | 2 | 4 | 4 | 3 | 4 | 4 | 2 | 3.20 | Later |
| 27 | Permission-aware enterprise retrieval | 2 | 3 | 3 | 4 | 4 | 3 | 5 | 3.20 | Enabler |
| 10 | Live agent-assist during calls | 4 | 2 | 3 | 3 | 3 | 2 | 4 | 3.10 | Later |
| 5 | Subrogation opportunity detection | 4 | 3 | 2 | 3 | 3 | 2 | 3 | 3.00 | Later |
| 17 | Reinsurance treaty clause comparison | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3.00 | Later |
| 23 | Month-end variance commentary | 3 | 3 | 3 | 3 | 3 | 3 | 2 | 2.90 | Later |
| 3 | Fraud-referral triage assist for investigators | 5 | 2 | 2 | 2 | 2 | 2 | 3 | 2.85 | Later |
| 29 | Autonomous settlement of small auto claims | 5 | 2 | 3 | 2 | 1 | 1 | 3 | 2.75 | Later |
| 30 | Voice bot replacing the tier-1 phone line | 4 | 2 | 3 | 2 | 2 | 2 | 3 | 2.75 | Later |
| 4 | Auto-sent claim denial letters | 4 | 3 | 3 | 2 | 1 | 3 | 2 | 2.75 | No |
| 14 | LLM-set premiums | 5 | 1 | 2 | 1 | 1 | 1 | 1 | 2.15 | No |
| 24 | Auto-generated board pack | 2 | 3 | 2 | 2 | 2 | 2 | 1 | 2.05 | No |

> **LLM** = large language model. **OCR** = optical character recognition: turning scanned pages into text, often where document pipelines quietly lose accuracy.

### Totals

| Now | Next | Later | Enabler | Buy | No |
|---|---|---|---|---|---|
| 5 | 7 | 10 | 3 | 2 | 3 |

- **Read the table for what the sum hides**, not only its order.

### What the table shows

- **The floor did real work.**
  - The HR policy assistant (**#20**) ties the Now items at **3.85** but has a value of **2**.
  - Easy, fast and reusable, but **not worth one of five wave-1 slots**.
  - The floor moved it to **Next**, where it's a cheap second tenant of the retrieval enabler.
- **The gates did the rest.**
  - **Auto-sent denial letters (#4)** fail the **permissible-decision** gate: an unreviewed adverse decision on a customer.
    - The reshaped version, "draft the letter for the adjuster to approve", **folds into claims intake (#1)**.
  - **LLM-set premiums (#14)** fail the **right-tool** gate.
    - Pricing belongs to the actuarial models.
    - In most US states, property and casualty rates must be **filed with the insurance regulator**.
- **The highest-value items are all Later.**
  - Fraud triage (**#3**), autonomous settlement (**#29**) and the tier-1 voice bot (**#30**) score **4 or 5 on value**.
  - Each fails on **data, risk or evaluability**.
  - That's the prompt's follow-up in table form, answered by the executive deep dive.
- **The ranking survives reweighting where it matters.**
  - Rerun under **value-heavy**, **risk-heavy** and **speed-heavy** weightings: **#7, #1 and #6 stay in the top five every time**.
  - **#12** drops out only when **speed dominates**: extraction from submission packs takes a quarter to prove.
  - Under **value-heavy**, claims document extraction (**#2**) overtakes **#13**.
  - **#6 and #13** score identically on all seven dimensions, so no weighting separates them. #2 passes both at once, and they tie for fifth.
  - The tie-break (**reuse, then evaluability**) can't split them either, so **#6 keeps the slot**: it serves the same adjusters as #1, so one rollout reaches both.

> **Spoken answer:** "#7, #1 and #6 are decided; #12 and #13 depend on whether the sponsor values speed or value more."

---

## 9. Fund the Platform the Top Items Share

### The architecture here is the platform, not a use case

- It earns a diagram because **enablers make every later card cheaper**, which explains the sequencing.
- **The delivery framework's governing question, applied to a portfolio:** for each new use case, how much is pulled from a library and how much is built from scratch?

### What the two source figures show

- **Hub view:** everything passes through the shared **LLM gateway (#28)**.
  - Into it: the wave-1 and wave-2 use cases (#7; #1; #6 and #13), the Later items (#3 fraud triage, #29 settlement), the claims, policy-admin and contact-centre systems, and the portfolio office.
  - Out of it: document ingestion and OCR (#26), permission-aware retrieval (#27), per-use-case evaluation and release gates, and tracing of cost per successful outcome and adoption.
- **Layer view:** use cases above, shared platform below.
  - Every use case calls the gateway.
  - **#1 and #12** also need **ingestion**.
  - **#6/#13** also need **retrieval**.
  - The gateway feeds the **evaluation harness** (golden sets, release gate) and **observability** (traces, cost per outcome, adoption).
  - Both report to the **portfolio office** (card register, scores, stage gates).

### What each component covers

- **Gateway controls:** identity, routing, quotas, guardrails, audit, cost per use case.
- **Ingestion:** claims, submissions and **loss runs** (the claims-history reports brokers send with commercial submissions).
- **Retrieval:** policy wording, underwriting guidelines and HR documents. **Permission-aware**, because those documents have different audiences.

### Enablers

| Component | Why it's funded in wave 1 | First use case needing it | Later cards it makes cheaper |
|---|---|---|---|
| **LLM gateway (#28)** | Every use case calls a model; cost and audit per use case need **one choke point** | #7 | All of them |
| **Evaluation harness** | No item leaves pilot without a **golden set and a release gate** | #7 | All of them |
| **Document ingestion and OCR (#26)** | Claims and submissions arrive as scans and PDFs | #1, #12 | #2, #16, #5, #3 |
| **Permission-aware retrieval (#27)** | Policy wording and guidelines have different audiences | #6, #13 | #20, #8, #18, #17 |
| **Observability** | Cost per successful outcome and adoption are **the portfolio's scoreboard** | #7 | All of them |
| **Portfolio office** | Holds the card register, re-scores quarterly, records kill decisions | Wave 0 | The next thirty ideas |

- Related cases: **Production LLM Gateway** designs the gateway in full; **Evaluation and Release Gating** covers the harness.

---

## 10. Sequence the Portfolio in Waves

- A ranked list **isn't a plan** until it has dates and dependencies.
- **Sequence by what each wave proves.** Each wave pays for the platform the next one needs.
- Durations are the **source's assumptions**.

| Wave | When | What ships | What it proves |
|---|---|---|---|
| **0** | Weeks 1–4 | Thirty cards, gates applied, scores and buckets agreed with the sponsor; data-access requests filed for wave 1 | The organisation **can say no**, and write down why |
| **1** | Months 2–4 | **#7** call wrap-up in shadow then limited production; gateway, eval harness and observability underneath | **One measurable win**, and the platform's first tenant |
| **2** | Months 4–8 | **#1** claims intake summary and **#6** policy Q&A on ingestion and retrieval; **#13** as a second retrieval tenant | **Reuse:** the second and third use cases cost a fraction of the first |
| **3** | Months 8–14 | **#12** submission extraction; Next items riding existing components (#9, #15, #2, #20) | The **platform carries the portfolio**, not individual heroics |
| **4** | Months 14–24 | One strategic Later item, most likely **#29 as decision support** built on #1 and #2 evidence | The organisation can take on a **high-risk item with gates it already trusts** |

### Why wave 1 is low-risk and high-volume, not the biggest

- It has to **earn credibility** and **build the gateway**.
- It **must not create a headline** if it fails.
- A call summary an agent checks before saving **can't embarrass the insurer** in front of a customer. An autonomous settlement can.
- **Two-phase delivery makes the same move:** narrow the first build to prove the approach, then expand.

### Rule

- **Advance a wave when its proof is in**, not because the calendar says so.

---

## 11. Set Kill Criteria Before the Pilot Starts

- A portfolio without kill criteria **only ever grows**. Stopping then becomes **a political event** instead of a scheduled outcome.
- **Write the stop condition on the card before any code exists**, while nobody is invested.
- **Stage gates reuse the delivery framework's shape:**
  - A named, checkable condition.
  - Signed by the right role.
  - **No seniority override:** a senior executive can't wave an item through a gate its signer hasn't passed.

| Stage | Exit condition | Who signs | Kill if |
|---|---|---|---|
| **Card** | All fields filled; gates passed | Business owner | No measurable baseline after **two** attempts |
| **Discovery (2 weeks)** | Data access granted; golden set drafted with the SME | Customer SME | Data access still pending after escalation |
| **Pilot in shadow** | Eval baseline met on the golden set | Delivery lead | Below baseline after **two** iterations |
| **Limited production** | Adoption and outcome metric moving; rollback tested | Delivery lead | Adoption under the card's floor at **week 4** |
| **Scale** | Outcome metric met; cost per successful outcome within plan | Executive sponsor | Value under run cost at the next quarterly re-score |

### Where the gates come from

- They adapt the delivery operating model's **six gates** from a single engagement to a portfolio, including:
  - `data_access_granted`
  - `eval_baseline_met`
  - `rollback_tested`
  - `success_metrics_met`
- **Two of its metrics carry over:**
  - **Week-4 retention** becomes the **adoption kill signal**. It's recorded as **"none" until measured, never a fake zero**, so an unmeasured pilot can't look like a failed one or a passing one.
  - **Accelerator reuse rate** (how much of each new use case comes from shared components) becomes the **portfolio's platform health metric**.

### Re-score every quarter

- Pilot data **replaces estimates**, so the portfolio corrects itself.
- A Later item whose data problem was solved by an enabler **moves up without anyone lobbying for it**.
- **Scoping to Deployed Agent** covers the gate mechanics in depth.

---

## 12. Close with a Recommendation the Executive Can Keep

### End with a recommendation, not a table

- **Wave 1:** #7 with the gateway, evaluation harness and observability underneath.
- **Next:** #1, #6 and #13 on ingestion and retrieval.
- **Every card carries kill criteria.**
- **The register is re-scored quarterly.**
- **The executive's favourite, #29**, becomes the **destination rather than the first stop**, with the four-step route that earns it (executive deep dive).

### Close with the metrics that will prove the choice

- **Cost per use case to production**, falling wave on wave
- **Accelerator reuse rate**
- **Cost per successful outcome** for each live use case
- The cost deep dive explains why these are the numbers to report.

---

## Quick Recall: Lines to Say in the Interview

- "I won't pick a winner from the list. I'll gate, score, then check dependencies and balance."
- "Does 'prioritise' mean one pilot or a funded portfolio?"
- "A use case that can't fill the card isn't ready to be scored."
- "Gates come first, because a weighted sum lets value buy back a fatal risk."
- "Value is volume times saving times unit cost times adoption, minus run cost: $1.9 million, not $5 million."
- "3.85 and 3.75 are the same number. Only what survives reweighting is decided."
- "#7, #1 and #6 are decided; #12 and #13 depend on speed versus value."
- "Wave 1 earns credibility and builds the gateway. It can't create a headline."
- "Kill criteria are written on the card before any code exists."
