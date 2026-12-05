# Decomposition Classics: 911, Bank Fraud, Medication Errors — Technical Deep Dives (Interview Format)

> **What this part covers:** the six steps worked on each prompt, then the three answers side by side and the cost pivot. Every number here is an assumption, stated aloud as you would in the round.

## 30-Second Cheat Sheet

- **911:** define "faster" first. North star = **90th-percentile time to scene** for priority-one calls, **by district**. First slice is a **report**, not a model.
- **911 model:** travel-time **regression** plus a **coverage optimisation**. The **dispatcher keeps authority**.
- **Fraud:** "unify" means a **single queue** in 90 days. **Labels are defined three ways**; unlabelled means **uninvestigated, not legitimate**.
- **Fraud plan:** five phases, each with an **exit gate and a signer**. Nothing changes a decision until **model risk signs**.
- **Medication:** the system **only flags**. **Measure the error rate** before claiming a reduction. **Precision is a safety property** (alert fatigue).
- **Medication data gap:** dispensed is **not** administered. With no bedside scanning, the best fix may be **scanning itself**.
- **Side by side:** the mission's conflict, the riskiest input and the human boundary change. **The language model is never the core.**
- **Cost pivot:** these systems are **cheap in compute and expensive in people**.

---

## 1. 911 Response: Define "Faster" Before Touching the Data

*Numbers in this section are assumptions, stated aloud as you would in the round.*

### Clarify the mission

- "Reduce response time" hides three objectives that pull apart: **response time, cost and equity of coverage**.
- **The trap:** a citywide average can fall while the slowest neighbourhoods get slower. **Name it first**, then ask the questions whose answers change the plan.

| Ask | Assumed answer | Implication |
|---|---|---|
| **Which interval counts:** call answered, dispatched, or on scene? | Call received to unit on scene, split into its segments | **Decompose the interval** before optimising it |
| **Average or percentile?** | 90th percentile for the highest-priority calls, assumed at **8 minutes** | **Optimise the tail**, not the mean |
| **Every district, or only the city?** | Every district, and the city reports by district | **Equity becomes a hard constraint** |
| **Can we add units or stations?** | No new budget in year one | The levers are **placement and dispatch**, not headcount |
| **Who acts on a recommendation?** | The dispatcher, who keeps final authority | **The system recommends; a human dispatches** |

- **The last row is the safety boundary.** An algorithm that dispatches ambulances without a human is **out of scope for a first version**.

### Name stakeholders and metrics

| Stakeholder | Role |
|---|---|
| **Dispatcher** | Uses the output |
| **EMS operations chief** | Owns unit placement |
| **City council** | Answers for equity |
| **Residents** | Feel the result |

> **EMS** = emergency medical services.

- **North star:** **90th-percentile time to scene for priority-one calls, reported by district.**

> **90th percentile** = the time within which nine calls in ten are reached. It tracks the slow tail, not the typical call.

- **Three guardrails:**
  - The **worst district's 90th percentile** (must not rise).
  - **Unit utilisation** (must not burn crews out).
  - **Calls left uncovered during peaks.**

### Map the inputs

- Each of the three feeds answers a different question and **can mislead in a different way**.

| Source | Shape | Owner | Freshness | What it can answer | Quality risk |
|---|---|---|---|---|---|
| **Call data** (computer-aided dispatch log) | One row per call with timestamps per stage | 911 centre | Real time | Where the minutes go: answer, triage, dispatch, travel | **Timestamps entered by hand under pressure**; priority recoded later |
| **Traffic sensors** | Speed and volume per road segment | Transport department | Seconds to minutes | Travel-time estimates by time of day | **Sensor gaps in outer districts**, the very places equity is judged |
| **Ambulance GPS** | Position pings per unit | EMS fleet | Every few seconds | Actual routes, actual travel times, unit availability | Dropped pings in tunnels; **units left "available" when they aren't** |

- **The quality risks shape the plan.** Sensors are thinnest in the outer districts, exactly where equity bites hardest.
- So **ambulance GPS**, which records real travel, is the **stronger ground truth for travel time**, and the plan leans on it.

### Sequence by risk

- **Decompose the interval first**, because no one yet knows where the minutes go.
- **Time to scene has four segments:** answering → triage (deciding priority) → dispatch (choosing and sending a unit) → travel.
- **If most of the delay sits in triage, routing optimisation is the wrong project.**

| Order | Workstream | Why here |
|---|---|---|
| **1** | Join call records to GPS tracks and segment every call's interval | Every later choice depends on **which segment is slow** |
| **2** | Descriptive baseline by district and hour | Makes the **equity gap visible** before anything changes |
| **3** | Pick one lever from the baseline: triage, dispatch choice, or unit pre-positioning | **The data chooses the lever**, not the team's preference |
| **4** | Dispatcher-facing recommendation surface | Adoption risk is real, but **only after the lever is right** |

### Build the first slice

1. **Slice one is a report, not a model.** Segment every priority-one call from the last year into answer, triage, dispatch and travel time, by district and hour.
2. **Assume** the result shows **travel dominates in two outer districts at night**.
3. **Slice two** is then a **pre-positioning recommendation**: where idle units should wait, by hour, to cover those districts.

### The model comes last, and it's mostly not machine learning

- **Travel-time estimation:** a regression over GPS history.
- **Pre-positioning:** a **coverage optimisation**, a classic operations-research problem. Choose waiting points so that as many likely call locations as possible are within the target time.
- **Model how often each unit is busy at that hour.** A unit already on a call covers nothing. A plan that assumes every unit is free **overstates coverage exactly at the peaks that matter**.
- **A language model's one sensible role:** summarising free-text call notes to speed triage, **and only if the segment analysis says triage is slow**.

### Draw the architecture

**call logs + GPS + traffic → join by call ID, unit and time → segment intervals (answer, triage, dispatch, travel) → baseline dashboard by district and hour → travel-time model → hourly idle-unit coverage optimiser → recommendation + reason to dispatcher → accept or override, logged → outcome log → equity and tail metrics → review**

- **The loop on the right of the component view:** tail and equity metrics from the outcome log **feed back into the coverage optimiser**, so district results constrain the next recommendation.

| Component | Job | Why it exists |
|---|---|---|
| **Ingest and join** | Link each call to the unit that responded and its GPS track | Without the join, no interval can be segmented |
| **Interval segmentation** | Split time to scene into its four segments | **Chooses the lever** |
| **Travel-time model** | Predict drive time by origin, destination and hour | Feeds the optimiser with realistic times |
| **Coverage optimiser** | Recommend where idle units should wait | The lever for travel-dominated districts |
| **Dispatcher console** | Show the recommendation and its reason | **Keeps authority with the dispatcher** |
| **Outcome log** | Record every accept and override | The evaluation data, and the audit trail |

### Evaluate before anyone asks

1. **Backtest** the optimiser on last year's calls: replay history with the recommended unit positions and estimate time to scene.
   - **Re-simulate unit availability call by call.** Moving one unit changes which units are free for every later call; recomputing each call's travel time in isolation **overstates the gain**.
2. **Pilot in one district at night**, with a **matched district** as the comparison.

- **Two checks gate expansion:**
  - [ ] The **target district's 90th percentile improves**.
  - [ ] **No other district's 90th percentile worsens**, because moving units toward one area uncovers another.
- **Track the dispatcher override rate too.** A high rate means dispatchers think the model is wrong or don't trust it. **Either one needs an answer before the pilot grows.**

### Name the failure modes

| Failure | Consequence | Control |
|---|---|---|
| **The average improves while outer districts worsen** | Equity harm hidden by a good headline | **District-level 90th percentile** as a guardrail metric |
| **GPS marks a busy unit as available** | The optimiser counts a unit that can't respond | Reconcile GPS status with dispatch status; **stale status fails closed** |
| **Pre-positioning exhausts crews** | Fatigue, then slower responses | **Utilisation cap** as an optimiser constraint |
| **Recommendation outage during a major incident** | Dispatchers lose a tool they came to rely on | Console degrades to the **standard dispatch view**; no call waits on the model |

> **Fails closed** = when GPS status is stale, the optimiser treats the unit as **unavailable** rather than counting on it.

### Adapt when the GPS feed disappears

- **The canonical curveball.** Without GPS, **live positions, new travel tracks and live unit availability are gone**.
- **What survives:** GPS history already collected still trains the travel-time model, so **time-of-day estimates survive**.
- **What degrades:** knowing where each unit is **now**. It falls back to its station or last logged location.
- **Re-derive:**
  - Fall back to **traffic-sensor travel estimates**.
  - Take availability from the **dispatch log's status codes**.
- **Say what degraded:** outer-district estimates get worse, because sensors are thinnest there.
  - So the **equity guardrail needs wider error bars**.
  - The pilot should **stay in a sensor-rich district** until GPS returns.

---

## 2. Bank Fraud: Scope Fraud Unification in Ninety Days

*Numbers in this section are assumptions.*

### Clarify the mission

- "Unify fraud detection" can mean three projects: **a single case queue** for investigators, **one shared set of rules**, or **one new model**.
- They carry different risk, and **only the first honestly fits in 90 days**.

| Ask | Assumed answer | Implication |
|---|---|---|
| **What hurts today:** losses, investigator workload, or customer friction? | Investigators work three queues and **miss cross-system fraud** | **Unify the view and the entity first** |
| **Which fraud types matter most?** | Card fraud and account takeover | **Scope the first model to one type** |
| **What does the regulator expect** before a model changes decisions? | Model risk review with documented validation | **Plan a validation phase inside the 90 days** |
| **Can legacy systems be switched off?** | No; all three stay live through the period | **Run beside them, in shadow** |
| **Who owns "confirmed fraud"?** | Each legacy team, each with its own definition | **Label reconciliation is its own workstream** |

### Name stakeholders and metrics

| Stakeholder | Role |
|---|---|
| **Fraud investigators** | Use the output |
| **Head of fraud** | Owns losses |
| **Model risk and compliance** | Approve anything that changes a decision |
| **Customers** | Feel false positives as **declined cards** |

> **Model risk** = the bank function that independently validates a model before it may affect customers.

- **North star:** **fraud losses caught per investigator hour.**
- **Guardrails:**
  - **False-positive rate** on legitimate customers.
  - **Alert volume** per investigator.
  - **Time to decision.**

### Map the inputs

| Source | Shape | Owner | Freshness | What it can answer | Quality risk |
|---|---|---|---|---|---|
| **Legacy system A:** transactions and alerts | Rows, one schema | Team A | Near real time | Its own alerts and outcomes | Its "fraud" label **includes chargebacks later found legitimate** |
| **Legacy system B** | Rows, a second schema | Team B | Hourly batch | Its alerts and outcomes | **Unlabelled cases mean "not investigated," not "not fraud"** |
| **Legacy system C** | Nightly files | Team C | Daily | Its alerts and outcomes | **Customer identifiers differ** from A and B |
| **Investigator case notes** | Free text | All three teams | On case close | Why a case was confirmed or cleared | Inconsistent wording; **the richest signal, the least structured** |
| **Chargebacks and customer disputes** | Events | Card operations | Weeks to months (card dispute windows often run to about **120 days**) | **Late but independent ground truth** | Arrives long after the transaction |

- *The **120-day** dispute window is general knowledge about card schemes, not a sourced figure.*

### The prompt's hardest constraint has two layers

- "None of the data is labelled consistently" means:
  1. **The definitions of fraud differ** between systems: A's label includes chargebacks later found legitimate.
  2. **A missing label means something different in each:** in B an unlabelled case was **never investigated, not cleared**.
- **A model trained on the union of the three would learn three definitions of fraud at once.**

### Plan the ninety days

- **Sequence by risk.** The riskiest unknown is **whether one consistent label can exist at all**.
- So the **label workstream starts on day one**, beside **entity resolution**.

> **Entity resolution** = deciding which customers, cards and devices in A, B and C are the same real-world entity, since the three systems identify customers differently.

| Days | Phase | Exit gate | Signed by |
|---|---|---|---|
| **1-15** | **Discover.** Data access, profiling per system, one written definition of confirmed fraud per type | Access is live; profiling report published; draft label definition exists | Head of fraud; data owners |
| **16-40** | **Unify.** Entity resolution across A, B and C; relabel a stratified sample of past cases to the new definition | Match rate measured on a hand-checked sample; relabelled set reviewed by senior investigators | Senior investigators |
| **41-60** | **Single queue.** One investigator view across all three systems, with cross-system entity links; **no new model** | Investigators use the unified queue; cross-system cases now visible | Head of fraud |
| **61-80** | **Shadow model.** A first model on one fraud type, scoring in shadow beside legacy rules | Beats legacy rules on the relabelled holdout **at the agreed false-positive rate** | Model risk |
| **81-90** | **Validate and decide.** Model documentation, validation pack, go or no-go for a limited pilot | Model risk approval, **or a documented reason to wait** | Model risk; compliance |

- **The honest 90-day deliverable:** the **single queue plus a validated shadow model**, not a new production model deciding on transactions.
- **Say so early.** That's the regulatory realism the round asks for.
- **Ten days is short** for an independent validation that starts cold.
  - **Bring model risk in during Discover** to agree the label definition, the holdout and the validation criteria.
  - Days **81 to 90** then review evidence the validators already expect.

> **Soundbite:** "The 90-day deliverable is one investigator queue plus a validated shadow model, not a production model deciding on transactions."

### Choose the model last

- **The first value comes with no model at all.** Entity resolution plus a single queue shows fraud that **crosses the three systems**, which none of them could see alone.
- **The model then follows from the labels:**
  - With **a few thousand relabelled cases**, a **gradient-boosted classifier** over transaction features is the sensible first choice, partly because **model risk reviewers can follow its explanations**.
  - **Graph features** over the resolved entities come next, since fraud rings show up as shared devices and accounts.
  - **A language model's one bounded role:** summarising case notes for investigators, and extracting structured reasons from them to help relabelling.
- **A human still confirms every label.**

### Draw the architecture

**systems A, B, C → ingest to one schema → entity resolution → unified investigator queue + feature store**
**case notes → assistive note summary → travels with resolved entities into the queue**
**chargebacks + senior investigator review → label reconciliation → relabelled training set**
**feature store + relabelled set → shadow model (one fraud type) → compare with legacy rules → model-risk validation pack**

| Component | Job | Why it exists |
|---|---|---|
| **Ingest to one schema** | Map three schemas to one | Nothing else can compare across systems |
| **Entity resolution** | Decide which customers, cards and devices are the same | **Cross-system fraud is invisible without it** |
| **Label reconciliation** | Apply one definition of confirmed fraud | **The prompt's core problem** |
| **Unified investigator queue** | One place to work every case | **The first delivered value, with no model risk** |
| **Note summariser** | Condense free-text case history | Speeds investigators; **decides nothing** |
| **Shadow model** | Score transactions without acting | Earns evidence before any decision changes |
| **Validation pack** | Document data, method, performance and limits | What model risk needs to approve a pilot |

### Evaluate against a label you trust

- **Hold out a relabelled sample** that no training run ever sees.
- **Compare the shadow model with legacy rules** on that holdout, at a **fixed false-positive rate**.
- **The claim to prove:** a higher catch rate **at the same customer friction**.
- **Two cautions:**
  1. **The holdout favours the rules.** Past cases exist mostly because a legacy rule alerted on them, so they can't show fraud the rules missed. **Relabel a random sample of unalerted transactions as well.**
  2. **The relabelled set is stratified**, so **reweight it to the real fraud rate** before reporting a false-positive rate.
- **Score chargebacks separately**, as a late but independent check. They arrive weeks or months later, so they **validate the model rather than train it**.
- **Measure the note summariser** against investigator judgement on a sample, and **never use it as a label source**.

### Name the failure modes

| Failure | Consequence | Control |
|---|---|---|
| **Training on the raw union of three label definitions** | A model that **learns the labelling team, not the fraud** | Train only on the reconciled label |
| **Reading "unlabelled" as "legitimate"** | Uninvestigated fraud becomes negative training data | **Treat unlabelled as unknown**; sample and relabel |
| **Entity resolution merges two real customers** | One customer's fraud blocks another's card | Match threshold set on a hand-checked sample; **merges reviewable** |
| **A model changes decisions before validation** | Regulatory breach | **Shadow only until model risk signs** |
| **The summariser invents a reason** | Wrong label enters training | Summaries assist; **a human writes the label** |

### Adapt when a legacy system cannot be accessed

- **Assume** the interviewer says system C's vendor won't release data for **60 days**.
- **Re-derive:** deliver the single queue **across A and B**, and design entity resolution to **accept C when it arrives**.
- **Say what that costs:** cross-system fraud touching C stays invisible.
  - Report the queue's coverage as **two of three systems**.
  - **Don't claim unification.**

---

## 3. Medication Errors: Start at the Human Check

*Numbers in this section are assumptions. Clinical practice named here is general knowledge, not sourced material, and **real thresholds belong to the hospital's clinical governance**.*

### Clarify the mission

- This case tests **safety-first decomposition**, so start with **what the system may do**.
- The only answer that survives a hospital's review is narrow: **flag risk for a nurse or pharmacist, never change an order**.

| Ask | Assumed answer | Implication |
|---|---|---|
| **Which errors matter:** wrong dose, wrong drug, wrong time, missed dose? | Missed and late doses of time-critical drugs, and wrong-dose opioids | **Start with two error types**, not all of them |
| **How are errors recorded today?** | Voluntary incident reports, **known to undercount** | **Build a measured error rate** before claiming a reduction |
| **What must a clinician confirm?** | Every alert is advisory; clinicians act | **The system flags, a human decides** |
| **What alerts already exist?** | Pharmacy checks at order time | **Avoid duplicating them**, and avoid adding noise |
| **Who governs clinical decision support?** | A pharmacy and therapeutics committee | **It approves thresholds and rules** |

- **Alert fatigue hides behind "safety-first."** A system that fires constantly gets ignored.
- *The source argues* **an ignored alert is worse than none**, because it trains staff to dismiss the real one.
- So **precision is a safety property** here.

> **Precision** = the share of flags that turn out to be real.

### Name stakeholders and metrics

| Stakeholder | Role |
|---|---|
| **Nurses** | Administer the drugs |
| **Pharmacists** | Verify orders |
| **Chief nursing officer** | Owns ward practice |
| **Patient safety leads** | Own the error measurement |
| **Patients** | Bear the harm |

- **North star:** the **measured rate of target errors per 1,000 doses administered** after surgery.
- **Guardrails:**
  - **Alerts per nurse per shift.**
  - **Alert override rate.**
  - **Time added to administration.**

### Map the inputs

| Source | Shape | Owner | Freshness | What it can answer | Quality risk |
|---|---|---|---|---|---|
| **Patient records** | Orders, allergies, weights, labs, notes | Clinical informatics | Minutes | What was ordered, and for whom | **Weight missing or stale**; free-text notes |
| **Pharmacy dispensing logs** | Rows per dispense | Pharmacy | Real time | What left the pharmacy, when | **Dispensed is not administered** |
| **Nurse assignment schedules** | Nurse to patient to shift | Nursing management | Per shift | Who was responsible, and their load | Swaps and float staff not updated |

- **The finding is the gap between the first two rows.** The data shows what was ordered and dispensed. **It may not show what was administered.**
  - **If bedside barcode scanning exists**, administration records close the gap.
  - **If not**, the first slice measures errors by **reconciling orders against dispensing times**.

### Sequence by risk

| Order | Workstream | Why here |
|---|---|---|
| **1** | **Measure:** reconcile orders, dispensing and administration into a baseline error rate | **Without a baseline, no reduction can be claimed** |
| **2** | **Find where errors cluster:** drug, ward, shift, nurse load | Chooses the intervention |
| **3** | **Retrospective rules**, validated by pharmacists | **Proves precision** before anything reaches a ward |
| **4** | **Advisory alerts on one ward**, in shadow first | Adoption and alert fatigue are tested on real shifts |

- **The nurse schedule enters at step two, as context, not as a target.**
  - It answers whether errors rise with **patient load or at handover**.
  - That answer should drive **staffing and handover decisions**, never a score for individual nurses.
  - **A tool seen as surveillance tends to lose honest incident reports**, and the error measurement depends on them. The AHRQ references (section 6) support this.

### Build the first slice

- **The first slice is retrospective:**
  1. Take **three months** of post-surgical orders for the target drugs.
  2. Reconcile each scheduled dose against **dispensing and administration** records.
  3. Flag doses that were **late, missed, or outside the weight-based range**.
  4. **Pharmacists review a sample** of flags and mark each true or false.
- **Result:** a **baseline error rate and a precision figure** for the rules at once, **without touching a patient**.

### The model comes last

- **Rules cover the first version:**
  - Dose range **per kilogram** for drugs dosed by weight.
  - **Maximum single and daily doses** for the rest.
  - **Time windows** for time-critical drugs.
  - **Duplicate therapy.**
- **A learned risk score comes later**, ranking which patients need a pharmacist review first.
- **A language model's one narrow role:** extracting weight or allergy from free-text notes when the structured field is empty. **A human confirms every extraction.**

### Draw the architecture

**patient records + dispensing log + nurse schedule → reconcile ordered, dispensed and administered doses → rules (dose per kg, time window, duplicate) → advisory risk flag → pharmacist confirms or dismisses → (only after a shadow period) nurse alert on one ward → act or override with reason → outcome log (error rate, precision, alert load)**
**side path: free-text notes → extract weight and allergy → human confirms → feeds dose reconciliation**

- In the component view, the **pharmacist review queue also writes to the outcome log directly**, so **dismissed flags are logged too**.

| Component | Job | Why it exists |
|---|---|---|
| **Dose reconciliation** | Line up ordered, dispensed and administered per dose | Produces the baseline and the signal |
| **Rules engine** | Apply committee-approved checks | **Explainable, auditable, fast to change** |
| **Pharmacist review queue** | Confirm a flag before it reaches a nurse | **The human check that keeps precision high** |
| **Nurse alert** | Show a confirmed risk at the right moment | The intervention itself |
| **Extractor with human confirm** | Fill missing structured fields from notes | **Never writes to the record unconfirmed** |
| **Outcome log** | Record every flag, action and override | The evaluation data and the audit trail |

### Evaluate for precision and harm, not accuracy

- **Three numbers gate the pilot:**
  1. **Precision of flags**, measured by pharmacist review. Low precision breeds alert fatigue.
  2. **Recall on known incidents:** how many reported errors the rules would have caught.
  3. **Measured error rate on the pilot ward** against a **matched ward**.
- **Alert load per nurse per shift is a hard ceiling.**
- **Read override reasons weekly.** A cluster of identical overrides means **a rule is wrong**.

### Name the failure modes

| Failure | Consequence | Control |
|---|---|---|
| **Too many alerts** | Nurses ignore all of them, including the real ones | **Pharmacist confirmation first; per-shift alert ceiling** |
| **A stale weight drives a dose check** | A false alarm, or a missed overdose | Weight age shown with every flag; **stale weight is itself a flag** |
| **Dispensed read as administered** | Missed doses stay invisible | Use administration records, **or say plainly they're missing** |
| **Schedules used to rank nurses** | Reporting stops; safety culture erodes | **Aggregate by ward and shift only**; governance rule |
| **System outage** | Loss of a secondary check | **Existing pharmacy checks remain the primary control** |

### Adapt when administration records do not exist

- **Assume** the interviewer says there's **no bedside scanning**.
- **Re-derive:** measure what can be measured, which is **ordered against dispensed timing**.
- **Say what that misses:** **wrong-patient and wrong-time administration stay invisible.**
- **The strongest recommendation may then be bedside scanning itself, not software.**

> **Soundbite:** "With no bedside scanning, my strongest recommendation may be the scanning itself, not software." That's the **"is AI the right solution?"** judgement the round looks for.

---

## 4. Compare the Three Side by Side

- **The method repeats.** What changes every time is the **mission's hidden conflict**, the **riskiest input** and the **human boundary**.

| | 911 response | Bank fraud | Medication errors |
|---|---|---|---|
| **Hidden conflict in the mission** | Speed vs. cost vs. equity | Catch rate vs. customer friction vs. regulatory approval | Safety vs. alert fatigue vs. nurse time |
| **Riskiest input** | Hand-entered call timestamps, which decide where the minutes go; traffic sensors, thin where equity is judged | Labels, defined three ways | Administration records, which may not exist |
| **First slice** | Interval segmentation report | Single investigator queue | Retrospective dose reconciliation |
| **Model, chosen last** | Travel-time regression plus coverage optimisation | Explainable classifier on one fraud type | Rules first, risk ranking later |
| **Language model's role** | Summarise call notes, if triage is slow | Summarise case notes; help relabel | Extract missing fields, human-confirmed |
| **Human boundary** | Dispatcher keeps authority | Model risk signs before any decision changes | Pharmacist confirms before a nurse is alerted |
| **Guardrail metric** | Worst district's 90th percentile | False-positive rate on legitimate customers | Alerts per nurse per shift |
| **Source curveball or likely one** | GPS feed lost | A legacy system withheld | No bedside scanning |

- **In none of the three is a language model the core.** Each gets a **bounded assisting role on free text, behind a human**.
- **The pattern in practice: goal first, data second, model last.**

---

## 5. Answer the Cost Pivot

- The source's cost card is grounded in **two cost drivers**:
  - **Agent steps and tool calls.**
  - **Batch jobs and evaluation pipelines.**
- **The pivot to expect:** "this is getting expensive, where does the money go?"
- The case numbers below are the **source catalogue's**: **#67** is 911 response, **#68** is bank fraud, **#69** is medication errors.

| Question | Answer |
|---|---|
| **Dominant driver** | **Data engineering and human review time, not model calls:** joins, entity resolution, relabelling and pharmacist confirmation. Model spend is small because the core models are regressions, classifiers and rules, and language models run only on notes. |
| **Cheapest lever first** | **Keep language models off the high-volume streams:** GPS pings, transactions and dispensing events. Run them only on narrow text tasks, **in batch, with a small model**. Spend human review on a **stratified sample**, not every record. **Reuse the relabelled set as the evaluation set.** |
| **Metric that proves it** | **Cost per investigated case** (#68); **pharmacist minutes per confirmed flag** (#69); **cost per recommendation accepted** (#67); **language-model calls per thousand events**, which should stay **near zero** |
| **Do not** | Send every transaction, GPS ping or dispense event to a language model, or **cut human review below the level that keeps precision safe** |
| **60-second line** | See the spoken answer below |

> **Spoken answer (source's 60-second line):** "These systems are cheap in compute and expensive in people. The models that matter are small. The expensive part is building one trustworthy label, so spend review time on a stratified sample and reuse it for evaluation. Keep language models on notes, in batch, and off the event streams."

### The general cost method still generates this answer: four verbs

1. **Measure** human-review minutes and model calls per case.
2. **Route** high-volume events to rules and small models, and text to a language model **only in batch**.
3. **Bound** review to a stratified sample.
4. **Cache** resolved entities and reconciled labels so no one pays for them twice.

- **A lower token bill doesn't prove savings** if investigator or pharmacist review time rises. That's why the proving metrics are **per case and per confirmed flag**.

<!-- DIAGRAM:deep-dives START -->
```mermaid
sequenceDiagram
  participant F as Feeds
  participant J as Join / reconcile
  participant M as Model / rules
  participant H as Human check
  participant G as Gate owner
  participant L as Outcome log
  F->>J: GPS status says unit available
  J->>J: reconcile with dispatch status; stale fails closed
  J->>M: unit treated as unavailable
  M->>H: recommendation + reason
  H->>L: accept or override, with reason
  L->>G: tail and equity metrics
```
<!-- DIAGRAM:deep-dives END -->

---

## 6. References

- *The source's fact-check sources were checked on **27 September 2026**. All three support the medication case's claims about incident reporting and nurse surveillance.*
- **AHRQ PSNet: Reporting Patient Safety Events:** incident reports capture only a fraction of events compared with record review and observation.
- **AHRQ PSNet: Culture of Safety:** reporting depends on a blame-free environment; individual blame impairs safety culture.
- **AHRQ PSNet: Factors influencing the reporting of medication errors and near misses among nurses:** fear of blame and consequences is a barrier to nurses reporting medication errors.

---

## Quick Recall: Lines to Say in the Interview

- "If most of the delay sits in triage, routing optimisation is the wrong project."
- "The first slice is a report, not a model: where do the minutes go, by district and hour?"
- "A unit already on a call covers nothing, so the optimiser models how often each unit is busy."
- "Unlabelled in system B means uninvestigated, not legitimate."
- "A model trained on the union would learn three definitions of fraud at once."
- "Nothing changes a decision until model risk signs."
- "An ignored alert is worse than none, so precision is a safety property."
- "Schedules are aggregated by ward and shift, never used to rank nurses."
- "These systems are cheap in compute and expensive in people."
