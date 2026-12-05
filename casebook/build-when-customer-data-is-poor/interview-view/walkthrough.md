# Build When Customer Data Is Poor — Design Walkthrough (Interview Format)

> **The goal:** prove what the data can support before any model is chosen, then build that and phase the data fixes as value.

## 30-Second Cheat Sheet

- **Model last.** A better model mostly writes more fluent answers from the same broken records.
- **Ask which decision improves.** Only defects that touch it matter; the rest can stay poor for now.
- **Split "poor" into eight measurable failure types.** Inconsistent labels and access restriction fool teams most.
- **Score readiness in one week**, with **day 3's two-SME relabel scored as κ** as the key measurement.
- **Pick a design whose weakest input the data already supplies.** "Not yet" needs three conditions at once.
- **Architecture = a data-repair pipeline with a small decision layer.** The **label store** is what everything else depends on.
- **Gates at ingestion quarantine, never default.** Data contracts fix defects at source.
- **Tell the customer with measurements**, frame phase 0 as value, and **exit each phase on a measured condition**.

> **Opening line (source's sentence to land early):** "I would not begin with model selection. I would first determine whether the available data can support a measurable workflow improvement."

---

## 1. Refuse to Start with the Model

### What a strong answer discusses (the source's list)

1. **Data-quality profiling**, ownership, missingness, duplicates and schema inconsistencies.
2. **Label quality**, freshness and data contracts.
3. **Human-in-the-loop correction**, narrowing the initial use case, and **whether AI is the right solution at all**.

### Why model last

- **Say the opening line in the first three minutes.**
- A better model mostly produces **more fluent answers from the same broken records**.
- If the serial number is missing, a stronger model writes **a more convincing recommendation without it**.
- **What the interviewer tests:** whether that instinct arrives **before the architecture does**.

### Two mistakes from the question bank that bite harder here

| Mistake | Why poor data makes it worse |
|---|---|
| **#1:** "Starting with 'I would use RAG (retrieval-augmented generation) and agents'" | Names a technique **before anyone knows what the data can support** |
| **#5:** "Discussing model accuracy without defining evaluation" | The labels that would define accuracy are **themselves suspect** |

> **Soundbite:** "I would not begin with model selection. I would first determine whether the available data can support a measurable workflow improvement."

---

## 2. Ask the Questions That Decide Whether Data Matters

- **Not every data problem blocks every use case.**
- The questions find which defects **touch the decision** the customer wants improved. The rest of the data can stay poor for now.

| Question | What changes with the answer |
|---|---|
| Which decision or task should improve, and who makes it today? | **Which fields matter**; the rest of the data can stay poor |
| What does "poor" mean to the person saying it? Missing, wrong, or unfindable? | Whether the fix is **collection, correction, or integration** |
| Who owns each source, and who can fix it upstream? | Whether defects get **repaired at source or patched downstream forever** |
| Is there any trusted outcome record: approvals, refunds, audits? | Whether **historical labels exist at all**, and how far to trust them |
| How is the task done today without AI, and how long does it take? | The **human baseline**, the bar the system must beat |
| Which errors are tolerable, and which need a human? | Where **confidence thresholds and review queues** sit |
| What data may leave which boundary? | Whether **scanned documents can go to a hosted model** |
| Is a rules or reporting fix enough? | **Whether AI is the right solution at all** |

### The question candidates skip: the last one

- It comes from **the source's own list**.
- **Some "AI projects" are a missing dropdown on an entry form.**
- If adjusters type free text because the form has no failure-code list, **fixing the form beats building a model to guess what the dropdown would have said**.
- Saying so **signals judgement**. It isn't a failure to sell.

### The reusable opening, plus one promise

- **Question bank's opening:** clarify the outcome, user, workflow, constraints and success measure, then state your assumptions.
- **This case adds:** "and I will measure the data before I trust it."

---

## 3. Split "Poor" into Eight Failure Types You Can Measure

- **"The data is bad" isn't actionable**: nobody can fix "bad".
- Each type has a **different week-one measurement**, blocks **different work** and needs a **different remedy**. Naming the type tells you what to do next.

| Failure type | Symptom | Measure in week 1 | What it blocks | Remedy |
|---|---|---|---|---|
| **Missing** | Empty or placeholder fields ("N/A", "OTHER", 0) | Null and placeholder rate per field, per source | Any feature or answer that needs the field | Extract from free text or attachments; make the field required at entry |
| **Wrong** | Values present but false | Error rate on a **100**-record sample checked by an SME | Trusting any single field without corroboration | Cross-check against a second source; **flag, don't silently fix** |
| **Inconsistent labels** | Same case, different label across teams or years | Agreement between **two SMEs** relabelling the same sample | Supervised training; historical labels as ground truth | Adjudicated relabel of a stratified sample; a written label guide |
| **Stale** | Correct once, not now | Age of last update against how fast the fact changes | Any answer about current state | Freshness per source; a staleness flag shown to users |
| **Siloed or unjoinable** | No shared key across systems | Join success rate on a sample | Any view spanning two systems | Entity resolution with a reviewed match table |
| **Unstructured or scanned** | The fact is in a PDF, photo or email | Share of records whose key fact is only in an attachment | Rules and reports; cheap retrieval | Extraction to a schema, with confidence and review |
| **Biased or unrepresentative** | History covers some segments, not others | Record counts by segment and period against current traffic | Any claim of accuracy outside the covered segments | Stratified sampling; explicit out-of-scope segments |
| **Access-restricted** | Data exists, but the project can't use it | Sources with access granted versus requested | Everything downstream of that source | **Escalate by day 3**; design around the gap |

### Read it by row: the brief's claim carries four types

| Defect on the claim | Failure type |
|---|---|
| "OTHER" failure code | **Missing** in disguise (a placeholder) |
| Empty serial number | **Missing** |
| Scanned invoice | **Unstructured** |
| Claim in both ERPs | **Siloed and unjoinable** |

- **One record can carry four failure types, and each needs its own fix.**

### The two rows that fool teams most (the source's author)

**1. Inconsistent labels are worse than missing labels.**
- A missing label is **visibly missing**, so nobody trains on it.
- An inconsistent one **looks like ground truth**. It gets trained on, and then the evaluation, using the same labels, **scores the model's copied errors as correct**.

**The routing case (source-reported; this casebook didn't measure it):**

| Stage | Number |
|---|---|
| Fine-tuned model, offline | **94%** accuracy |
| Prompted baseline, offline | **81%** |
| Fine-tuned model, production | about **78%** |
| Honest offline after dedup, time split and adjudicated relabel | near **83%**, production matched **within two points** |

- **One of three compounding causes:** labels came from a **previous version of the same system's routing decisions**. The model learned the old system's errors, and evaluation marked them right.

**2. Access restriction is a data-quality problem in disguise.**
- The Scoping to Deployed Agent framework treats data access as its own risk: **"Start day 1, escalate day 3"**.
- **Data nobody on the project can read has quality zero**, whatever it contains.

> **Soundbite:** "Inconsistent labels are worse than missing ones, because they look like ground truth."

---

## 4. Score Readiness in One Week

- The assessment turns "poor" into **numbers the customer can argue with**, and produces the **decision memo** that justifies the build.
- **One week is enough if the scope is one decision** (the adjuster's approve, reject or request-more-information call), not the whole data estate.

| Day | Activity | Output |
|---|---|---|
| **1** | Confirm access; inventory sources, owners and refresh schedules | Source map with an owner per source |
| **2** | Profile every field the decision needs: nulls, placeholders, distinct values, duplicates, schema drift | Profile report per source |
| **3** | Pull a stratified sample of about **200** records; **two SMEs label 100 independently** | **Measured label agreement** |
| **4** | Test joins across systems; check freshness; count records by segment and period | Join rate, staleness, coverage by segment |
| **5** | Score the card; write the decision memo | **Build, narrow, or not yet** |

### Day 3 is the most important day

- Two SMEs relabel the same sample independently, so you **measure label consistency directly** instead of asking.
- **People who own a dataset usually believe it is fine.** Their agreement rate is evidence; their opinion isn't.

### Why kappa, not raw agreement

> **Cohen's kappa (κ)** = agreement corrected for what two random labellers would reach by chance: `κ = (observed agreement − chance agreement) ÷ (1 − chance agreement)`.

- **Raw agreement overstates quality when one label dominates.** Two people who mostly give the majority answer agree often without either being careful.

**Worked example (illustrative, not from the source):**
1. Two adjusters each approve **90 of 100** claims and agree on **90** of them (observed **0.90**).
2. Chance agreement = `0.9 × 0.9 + 0.1 × 0.1 = 0.82`.
3. `κ = (0.90 − 0.82) ÷ (1 − 0.82) ≈ 0.44`.
4. **Ninety per cent raw agreement is, here, a weak result.**

### The floor

- The source sets the agreement floor for an **LLM judge at κ ≥ 0.60**; its author applies **the same floor to a pair of human labellers**.

### The scorecard (illustrative bands; score only the dimensions the target decision depends on)

| Dimension | Green | Amber | Red |
|---|---|---|---|
| Coverage of required fields | **≥ 90%** populated | 60-90% | **&lt; 60%** |
| Correctness on SME spot check | **≤ 5%** wrong | 5-15% | **&gt; 15%** |
| Label agreement (κ) | **≥ 0.75** | 0.60-0.75 | **&lt; 0.60** |
| Freshness versus rate of change | Within tolerance | Lagging, flaggable | Unknown or unbounded |
| Join rate across needed sources | **≥ 95%** | 80-95% | **&lt; 80%** |
| Access to needed sources | All live and verified | Requested, in progress | Refused or no owner |
| Segment coverage versus current traffic | All in-scope segments present | Gaps named and excludable | Main segment missing |
| Ownership and documentation | Named owner, known meaning | Owner known, meaning inferred | Nobody can say what a field means |

### Thresholds flex; the decision rule doesn't

- **The thresholds are assumptions** to adjust for each domain.
- **Red on a dimension the chosen design depends on** → redesign or wait.
- **Red on a dimension the design can route around** → narrow the scope and **say so in writing**.

### Where it plugs into Scoping to Deployed Agent

- That framework already allocates **days 3 and 4** of delivery to data readiness.
- Its gate is `data_access_granted`, signed by the customer's SME.
- **The scorecard raises the evidence behind that signature.** Access being live is necessary, but **access to data that scores red isn't readiness**.

> **Soundbite:** "Their agreement rate is evidence. Their opinion isn't."

---

## 5. Decide What to Build Anyway, or Say Not Yet

- **Rule:** pick a design whose **weakest input is one the data can already supply**.

| Design that tolerates poor data | Why it tolerates it | What it still needs |
|---|---|---|
| **Retrieval over a curated subset** | Uses only documents someone vouched for; ignores the rest | An owner who curates, and a freshness flag |
| **LLM-assisted extraction and normalisation, with review** | Turns scanned or free-text records into structured fields; review catches errors | A schema, confidence scores, reviewer time |
| **Rules plus an LLM** | Rules handle the clean, high-volume cases; the model handles the messy tail | Rules **owned by the business**, not the model |
| **Human-in-the-loop labelling loop** | Every reviewed item becomes a trusted label | Reviewers whose corrections are **captured, not typed around** |
| **Weak supervision** | Several cheap, noisy labelling rules vote; the votes become a training signal | A small trusted set to measure the rules against |
| **Synthetic data** | Covers rare cases the history lacks | Real data to validate against; **never the only evaluation** |

### Weak supervision, explained

- Replaces hand-labelling every record with **several cheap labelling rules** (a keyword match, a lookup table, a model's guess).
- **Each rule is unreliable on its own.** Votes are combined, weighted by each rule's estimated accuracy, into a label usable at scale.
- **Correlated rules** (reading the same evidence) would be **counted twice** by a simple weighted vote, so the label model must account for correlations, **as Snorkel's does**.
- Tools such as **Snorkel** estimate the weights from where rules agree and disagree, **without ground truth**; a small trusted sample checks the result.
- Applied to warranty failure codes in the deep dive "Grow labels from the review queue".

### Synthetic data carries the sharpest caveat

> **Source rule:** "a small, real eval beats a synthetic one for customer-specific evaluation."

- It can **fill coverage gaps**, such as a failure mode that has never occurred.
- It **can't tell anyone how the system performs on this customer's real records**.

### When to say "not yet": all three must line up

- [ ] The target decision depends on a field that **scores red**.
- [ ] **No design can route around it.**
- [ ] **No human process exists** that could generate the missing truth.

- Then the honest answer is **a data project with a date, not an AI project with a hope**.
- **Scoping to Deployed Agent's intake rule** says the same about unmeasurable goals: "Refuse to start. A two-week clock against an unmeasurable goal is worse than no clock."

> **Soundbite:** "Then it's a data project with a date, not an AI project with a hope."

---

## 6. Turn the Warranty Defects into Testable Requirements

- **The scenario is invented by the source.** Every number in steps 6 to 9 and in the evaluation deep dive is an **assumption**.
- About **12,000** claims a month at about **11 minutes** each.
- **The customer wants AI to:** cut that time, and catch defect patterns earlier.

### What week 1 found (source assumptions)

| Source | Defect found |
|---|---|
| **Two ERP systems**, merged after an acquisition | Different failure-code lists; no shared claim key; **14%** of claims appear in both |
| **Failure code field** | **38%** of claims coded "OTHER" |
| **Serial number field** | Missing on **27%** of claims |
| **Attachments** | **55%** of invoices and photos are scanned, with the key facts only there |
| **Decisions** | Outcome recorded; **the reason for the outcome is not** |
| **Relabel of 100 claims by two adjusters** | **κ = 0.52** on failure code; **κ = 0.81** on approve or reject |

### The last row decides the design

| Label | κ | Band | Verdict |
|---|---|---|---|
| **Approve or reject outcome** | 0.81 | Green | **Usable label** |
| **Failure code** | 0.52 | Red against the **0.60** floor | **Not ground truth**: a field the project must **repair** |

- Any design that trains on historical failure codes **would learn the disagreement**.

### Treat 0.52 as an estimate, not an exact value

- On **100** claims, with chance agreement across the code list of about **0.2**, observed agreement is about **0.62**.
- Sampling error is roughly **±0.12**, so the true value could sit from about **0.40 to 0.64**.
- **The verdict holds**, because the design adjudicates failure codes either way.
- But a result this close to the floor **justifies relabelling more claims** before quoting it to the customer as settled.

### Functional requirements (each has a test, so "done" is checkable)

| ID | Requirement | Test |
|---|---|---|
| **FR1** | Extract serial number, part, failure description and invoice amount from each claim and its attachments | Field-level precision and recall on the adjudicated set |
| **FR2** | Normalise failure descriptions to one agreed code list, with a confidence | Agreement with adjudicated codes, reported with κ |
| **FR3** | Link duplicate claims across the two ERPs | Match precision on a reviewed pair set |
| **FR4** | Draft a recommendation with the evidence behind it | Adjuster agreement rate; **every draft cites the fields it used** |
| **FR5** | Route low-confidence fields and all rejections to an adjuster | **No claim auto-decided in phase 1** |
| **FR6** | Capture every adjuster correction as a label | Corrections appear in the label store **within one day** |

### Non-functional requirements (NFRs: how well it must work, with the why)

| NFR | Threshold | Why |
|---|---|---|
| **Latency** | Draft ready **within 5 minutes** of claim arrival | Adjusters work a queue, not a chat |
| **Throughput** | **12,000** claims a month, peaks of **1,500** a day | Month-end surges |
| **Data boundary** | Scanned documents stay in the customer's cloud region | Invoices carry customer names and prices |
| **Auditability** | Every draft stores inputs, model version, confidence and reviewer action | Warranty decisions get disputed |
| **Quality floor** | **No field shown as fact below its confidence threshold** | A confident wrong serial number is worse than a blank |

- **The quality floor is the NFR most specific to poor data.** A confident wrong serial number sends a claim to the **wrong product history**; a blank gets noticed and filled in.

### Success metrics (targets to test, not promised results)

| Metric | Today | Target |
|---|---|---|
| Adjuster minutes per claim | **11** | **6** |
| "OTHER" codes on new claims | **38%** | **under 10%** |
| Defect clusters reaching engineering's queue | about **a quarter** lag | **within two weeks** of the first claim |

---

## 7. Draw the Architecture as a Repair Pipeline with a Small Decision Layer

- **Draw it that way round:** repair first, decision layer on top.
- **Most of the value in phase 1 comes from the repair half**, not from the model.

### One claim's path (the source's first diagram, top to bottom)

**ERP-A + ERP-B + scans → ingest (hash, source, arrival) → validate (schema, required fields, placeholders, freshness)**
- **Reject** → quarantine with reason.
- **Clean or flagged** → extract (schema + confidence) → normalise (codes, units, entities) → **confidence ≥ field threshold?**
  - **Yes** → draft fields and evidence.
  - **No** → adjuster review and correction.
- → **adjuster decides** → adjudicated label store → gold-set growth (time-stratified), per-field threshold tuning, defect clusters for engineering.

### Trace the brief's claim

1. **Ingest** records which ERP it came from and when, and **hashes its content**.
2. **Validation** finds "OTHER" and the empty serial. The record is **flagged, not rejected**, because extraction may recover the serial from the scan. A record failing the schema outright would go to **quarantine with its reason**.
3. **Extraction** reads the serial from the invoice scan with, say, **0.72** confidence (an illustrative value).
4. **Normalisation** maps the description to the agreed code list and **links the twin claim** in the other ERP.
5. **Confidence check:** the serial falls below its field threshold, so **that one field** goes to an adjuster.
6. **The adjuster** corrects it in the tool and decides the claim. **Both the correction and the decision land in the label store.**

### The full component view (the source's second diagram)

- Adds the **evaluation gate** and separates the **three inputs**: ERP-A claims, ERP-B claims, scanned invoices and photos.
- Gold-set growth (stratified, split by time) feeds **an evaluation gate before any threshold change**.

<!-- DIAGRAM:walkthrough START -->
```mermaid
flowchart TD
  A[ERP-A claims] --> S{Readiness score: build or narrow?}
  B[ERP-B claims] --> S
  C[Scanned invoices and photos] --> S
  S -- not yet --> F[Fix the data at its source]
  S -- build or narrow --> I[Ingest: content hash, source, arrival]
  I --> G{Quality gates: schema, required, placeholders, freshness}
  G -- fail --> Q[Quarantine with reason]
  G -- pass or flagged --> X[Extract to schema with confidence]
  X --> N[Normalise: code list, units, cross-ERP match]
  N --> T{Field confidence above threshold?}
  T -- yes --> D[Draft with cited evidence]
  T -- no --> R[Review queue: adjuster]
  D --> J[Adjuster decides]
  R --> J
  J --> L[Adjudicated label store]
  L --> GS[Gold-set growth: stratified, time split]
  L --> TT[Threshold tuning per field]
  L --> DC[Defect clustering to engineering]
  GS --> EG[Evaluation gate before any threshold change]
```
<!-- DIAGRAM:walkthrough END -->

### Components in dependency order

| Component | Job | What goes wrong without it |
|---|---|---|
| **Ingest with content hash** | Records source and arrival; skips unchanged records | Re-extraction cost on every sync; duplicates look new |
| **Quality gates** | Reject or flag records that fail schema, required fields or placeholder checks | "OTHER" and "N/A" flow downstream as real values |
| **Quarantine with reason** | Keeps rejected records queryable, with why | Bad records vanish; nobody fixes the source |
| **Extraction** | Pulls fields from scans and free text into a schema, with per-field confidence | Half the facts stay locked in attachments |
| **Normalisation** | Maps descriptions to one code list; matches claims across ERPs | Two code lists and **14%** duplicates survive the merge |
| **Confidence router** | Sends only uncertain fields to people | Reviewers check everything, or nothing |
| **Draft with evidence** | Recommendation that cites the fields it used | An adjuster can't tell why the draft says reject |
| **Review queue** | Adjusters fix fields in the tool, not around it | Corrections happen in email and are lost |
| **Label store** | Every adjudicated field and decision, with reviewer and time | **The system never gets better data than it started with** |
| **Gold set growth** | Stratified, time-split sample of the label store, topped up with a **random audit sample of auto-accepted fields** | The eval set drifts toward whatever was easy |
| **Threshold tuning** | Per-field confidence thresholds set from measured precision | One global threshold, wrong for every field |
| **Defect clustering** | Groups normalised failures by part and period | The early-warning value never reaches engineering |
| **Evaluation gate** | Blocks threshold or prompt changes that regress on the gold set | A tuning change quietly lowers precision |
| **Data contract with source owners** | Agreed required fields and code list at entry | The same defects arrive again next month |

### Notice how little of it is the model

- **Only extraction and drafting use one.** Everything else is plumbing, review and measurement.
- **The label store is what the rest depend on:** it feeds the gold set, the thresholds and the defect clusters, and it's the only way the system gets better data than it started with.

> **Soundbite:** "It's a data-repair pipeline with a small decision layer on top, and the label store is the component everything else depends on."

---

## 8. Put Quality Gates at Ingestion, Not After the Model

| Where the defect is caught | What it costs |
|---|---|
| **At ingestion** | One rejected or flagged record |
| **After the model** | A wrong recommendation, an adjuster's time to spot and undo it, and **some of the customer's trust** |

- So the gates sit **before extraction**, not in an output guardrail at the end.

### Quarantine, never default

> **Rule from Enterprise Knowledge Assistant's ingestion pipeline:** "An unmappable document is quarantined, not defaulted to internal."

- **Defaulting is how a hidden defect gets indexed and then served as fact.**
- For a claim: a placeholder serial number is **flagged as missing, never assigned a guessed value**.

### Keep the evidence queryable

- That pipeline records `last_synced_at` per source and **every rejected document with its reason**, queryable after the job exits.
- That's **the quarantine box in step 7**. A log line disappears; **a queryable quarantine table becomes evidence**.

### Content hashing belongs here too

- The pipeline hashes each document's text and **skips re-embedding anything unchanged**.
- In the claims design, the hash **stops re-extraction of unchanged scanned invoices**. Extraction is the most expensive step, so it **saves cost** and stops exact re-sends looking like new records.
- **Limit:** it catches only **byte-identical** content. A rescan, or the same claim entered in both ERPs under different claim numbers, hashes differently. **Those duplicates are cross-ERP matching's job** in normalisation.

### Repair at source with a data contract

- **Pipeline repair treats the symptom; source repair treats the cause.**
- **The FDE (Forward Deployed Engineer) cross-team case:** software teams wanted speed; data and AI teams needed stable, high-quality data. "Data contracts turned an ownership argument into an interface agreement."
- **In this design the contract:** makes **serial number required at entry** and fixes **one failure-code list across both ERPs**.
- **The quarantine report is the evidence the contract is needed:** it shows the source owner how many records their form produced that the pipeline couldn't use.

> **Soundbite:** "An unmappable record is quarantined, not defaulted. A queryable quarantine table becomes evidence."

---

## 9. Tell the Customer Their Data Is Poor

- **The hardest part of this case is a conversation, not a component.**
- The person told is **often the person responsible** for the data.

### Lead with measurements, not adjectives

| Say | Effect |
|---|---|
| "Your data is messy." | **Invites a defence** |
| "38% of claims are coded OTHER, and on the failure code your adjusters reach only about half of the agreement possible beyond chance (κ = 0.52)." | **Invites a plan** |

- **Say it that way:** κ = 0.52 **doesn't** mean they agree half the time.
- The scorecard exists partly to make this conversation factual.

### Frame phase 0 as value, not delay

- **The readiness week already produces:**
  - Where the claim backlog is **duplicated across the two ERPs**.
  - A measured estimate of **adjuster time spent hunting for facts in scans**.
  - **An agreed code list** the business needed anyway.
- A data contract that stops "OTHER" at entry **improves every report the customer runs, with or without AI**.

### Offer a narrow first win alongside the repair

- **Extracting serial numbers and invoice amounts from scans** is useful on day one and **needs no historical labels**.
- It shortens every claim while the failure-code work matures.
- The customer sees progress **on the same dashboard** where the data problems are tracked.

### Name what won't be promised (written non-goals)

- **No automatic decisions** in the first release.
- **No defect prediction** for product lines with **under two quarters** of history.
- **Why write them down:** they protect the relationship when the pressure to overpromise arrives.

> **Soundbite:** "38% of claims are coded OTHER. That's a measurement, and it comes with a plan."

---

## 10. Phase the Work So Data Fixes Ship as Value

- **Phases follow the readiness scores**, not a generic timeline.
- **Each exits on a measured condition** (Scoping to Deployed Agent's gates), so moving forward is **a check, not a calendar date**.

| Phase | Weeks | Ships | Exit condition |
|---|---|---|---|
| **0 Readiness** | 1 | Scorecard, decision memo, quarantine report, draft data contract | Customer **signs the scope and the non-goals** |
| **1 Extract** | 2-5 | Field extraction from scans with confidence; review queue; label store | Field precision **≥ 95%** above threshold on the seed set |
| **2 Normalise** | 6-9 | Unified code list, cross-ERP matching, weak-supervision labels | κ between the system and adjudicated codes **≥ 0.70** |
| **3 Draft** | 10-13 | Recommendation drafts with evidence, **in shadow mode** | Adjuster agreement **≥ 85%**, also reported as κ and per outcome; minutes per claim measurably down |
| **4 Assist** | 14+ | Drafts shown live; defect clusters to engineering | Step 6 success metrics trending to target |

### Read the exit conditions as a ladder of trust

1. **Phase 1:** extraction must be **precise** before anything uses its output.
2. **Phase 2:** system codes agree with adjudicated codes at **κ ≥ 0.70**, where two adjusters reached only **0.52** with each other.
3. **Phase 3:** drafts agree with adjusters **before any adjuster sees one live**.

### The raw-agreement trap again

- If most claims are approved, **a draft that always says approve clears 85%**.
- So report **κ and the agreement on rejections and requests for more information** alongside it.

> **Shadow mode** = the system runs on real traffic and records what it would recommend, but **takes no action**, while people compare its output with their own decisions. Its first real action is **never also the first time nobody is watching**.

### The data contract runs in parallel with every phase

- Its effect shows as a **falling quarantine rate** and a **falling "OTHER" rate** on new claims.
- **Both sit on the same dashboard as model quality**, so an apparent model improvement can't hide a deterioration upstream.

---

## Quick Recall: Lines to Say in the Interview

- "I would not begin with model selection. I would first determine whether the available data can support a measurable workflow improvement."
- "And I will measure the data before I trust it."
- "Some AI projects are a missing dropdown on an entry form."
- "Inconsistent labels are worse than missing ones, because they look like ground truth."
- "Day 3: two SMEs relabel the same sample, and I score it with kappa, not raw agreement."
- "Outcomes agree at 0.81, so they're a label. Failure codes agree at 0.52, so they're a field to repair."
- "Quarantine, never default. The quarantine report is the evidence for the data contract."
- "Phase 0 is value the customer keeps without AI."
- "Each phase exits on a measured condition, with shadow mode before any live draft."
