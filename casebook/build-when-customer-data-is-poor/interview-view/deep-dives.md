# Build When Customer Data Is Poor — Technical Deep Dives (Interview Format)

> **What this part covers:** turning review time into trusted labels, building an honest eval set before the labels are clean, naming the failure modes first, and answering the cost pivot.

## 30-Second Cheat Sheet

- **The review queue is a label factory**, but only with three rules: fix in the tool, record who and when, adjudicate disagreements.
- **Routing biases the labels.** Audit a random slice of high-confidence fields and keep some review blind.
- **Dedup, then split by time and user**, never at random. "Approved and not disputed" is a **weak** label, not a gold one.
- **Weak supervision on failure codes** (κ = 0.52): three rules vote; disagreement routes the claim to people.
- **Seed the eval set from week 1's 100 adjudicated claims**, and size it honestly: **n ≈ 15.7 × p(1−p) ÷ δ²**.
- **100 claims detect only about 16-point changes; 200 detect about 11.** Report per stratum, include "insufficient data" cases.
- **Ten failure modes**, mostly from trusting data or labels more than week 1 justifies.
- **Cost driver = expert time, not tokens.** Measure → route → bound → cache.

---

## 1. Grow Labels from the Review Queue

- **Poor labels are a starting condition, not a permanent one.**
- The review queue turns adjuster time into trusted labels, **only if designed that way from day one**.

### Three rules that make a correction usable as a label

1. **In the tool, on the field, with the original value kept.** A fix made directly in the ERP leaves **no trace the system can learn from**.
2. **Record who made it and when.** Labels from a reviewer with **low agreement can be weighted down**.
3. **Adjudicate disagreements**, not "whoever clicked last".

> **Adjudication** = a designated expert, or a defined process, settles the conflict and **records why**.

### Two biases that routing creates

| Bias | Cause | Fix |
|---|---|---|
| **No evidence above the threshold** | Only low-confidence fields reach reviewers, so the label store says little about fields accepted automatically | Send a **small random sample of high-confidence fields** to review too, or threshold tuning has nothing to go on |
| **Anchoring** | Once drafts go live in **phase 4**, a reviewer who sees the draft is anchored by it | Keep **a slice of claims reviewed blind** if those labels will feed evaluation |

### General dataset hygiene, unchanged

- **Deduplicate first.** In the source's words, "100,000 raw traces might be a few thousand distinct problems".
  - Ten copies of one easy claim make a dataset look **ten times larger and easier** than it is.
- **Split held-out cases by time and by user, never at random**, so near-identical records can't sit on both sides.
- **Route low-agreement, high-impact cases** to human adjudication.

### The trap in automatic labels

- "User didn't complain" **isn't** "correct".
- For claims, **"approved and not disputed" is a weak label, not a gold one**: a wrongly approved claim the customer was happy with will never be disputed.

### Weak supervision on the failure-code field (where κ was 0.52)

| Labelling rule | Reads |
|---|---|
| **Keyword map** | Description → code |
| **Part history** | The part's historically most common failure |
| **Extraction model's guess** | The failure description |

1. **Score each rule's votes** against the adjudicated sample to estimate its accuracy.
2. **Discount correlated agreement:** the keyword map and the extraction model both read the **same failure description**, so their agreement is **weaker evidence** than two independent rules agreeing. Weight it accordingly.
3. **Rules agree with high confidence** → the combined label is used for training.
4. **Rules disagree** → the claim goes to the **review queue**.

- **The disagreement itself tells the system where people are needed**, so expert time goes to the genuinely ambiguous claims.

### Synthetic claims: one gap only

- **Rare failure modes the history lacks**, such as a new pump model with no claims yet.
- **Tagged as synthetic** in the label store and **excluded from any headline metric**.

> **Soundbite:** "Rule disagreement is a routing signal. It sends expert time to the claims that are actually ambiguous."

---

## 2. Build the Eval Set Before the Labels Are Clean

- **An eval set can't wait for clean labels, because clean labels are what the project produces.**
- Build a **small, trusted set first** and grow it from the label store.

### Three ways to seed one (the source's)

| Seed method | How |
|---|---|
| **Mine existing records** | Support tickets or an existing FAQ for real questions with known answers |
| **Power users** | "ask 3-4 of their power users for 10 questions each" |
| **Combined** | Sample production traffic, expert labelling, weak supervision and carefully used synthetic examples, plus **measuring grader agreement** and **human review of difficult cases** |

- **For claims, the seed is already in hand:** the **100** claims relabelled in week 1, adjudicated where the two adjusters disagreed.

### Size the set honestly

> **Rule of thumb for comparing two success rates:** `n ≈ 15.7 × p(1−p) ÷ δ²` cases per arm, where `p` is the success rate and `δ` the difference to detect. **15.7** comes from the usual **5%** false-alarm rate and **80%** chance of detecting a real difference.

| Case | Arithmetic | Result |
|---|---|---|
| **Detect a 5-point gain** at p = 0.8 (δ = 0.05) | `15.7 × 0.16 ÷ 0.0025` | **≈ 1,000 cases per arm** |
| **200-case suite** | `δ ≈ √(15.7 × 0.16 ÷ 200)` ≈ 0.11 | Can't reliably detect **less than about 11 points** |
| **100-claim seed** (this casebook's calculation, not the source's) | Same arithmetic | About **16 points** |

- **So a 100-claim seed gates only large changes. Say so out loud.**
- **Detect smaller changes** through **paired evaluation** (both versions on the same cases, so case-to-case variation cancels) or through **production metrics**.

### Stratify the set and report each stratum

| Source's general strata | Claims version |
|---|---|
| Intent | ERP source |
| Tenant size | Product line |
| Data recency | Attachment type |
| Difficulty | Period |

- **Aggregate accuracy hides a collapse on scanned claims from the acquired ERP**, exactly where the data is worst.

### Include "insufficient data" at a realistic rate

- A system **never shown a claim that should be returned for more information learns to always decide**.
- The source makes the same point about **refusal and escalation cases** in general.

### Watch the eval labels as closely as the system

- **The enterprise RAG golden set's first war story was a label defect, not a system defect.**
- A document was reported as leaked to an account manager who was **in fact permitted to read it**; it was merely irrelevant.
- **The fix:**
  - Split the label into two fields: **forbidden access** (gates the release) and **relevance** (only tracked).
  - Add a test that **stops the labels drifting again**.
- **Lesson for claims:** a false alarm from a bad label **costs as much trust as a real failure**.

### Ship the set with a datasheet

- **Contents:** collection window, filters, deduplication method, split strategy, label source, known biases.
- **By one estimate in the source,** an hour of documentation saves **weeks of debugging six months later**.
- **Why:** without it, nobody can tell whether a quality change came from the **model, a different sample or an altered label guide**.

> **Soundbite:** "A 100-claim seed set gates only large changes, about 16 points. Smaller ones need paired evaluation or production metrics."

---

## 3. Name the Failure Modes Before the Interviewer Does

- **Most failures here come from trusting data or labels more than the week-1 numbers justify.**

| Failure | How it shows up | Defence in the design |
|---|---|---|
| **Training on inconsistent historical labels** | High offline accuracy, lower production accuracy | Adjudicated relabel; the **94% → ~78%** routing case as the warning |
| **Random train and test split on repeated records** | Offline numbers inflated by near-twins | Deduplicate; split by time and user |
| **Defaulting a missing value** | A guessed serial number presented as fact | Quarantine or flag; **never default** |
| **Review done outside the tool** | Corrections lost; labels never improve | Corrections only through the review queue |
| **Automation bias in reviewers** | Adjusters accept drafts they should question | Track agreement on **seeded known-wrong drafts** |
| **Segment collapse** | Good average, bad on scanned claims from one ERP | Per-stratum reporting in the gate |
| **Schema drift at source** | A new form version breaks extraction silently | Quality gates on schema; **quarantine spikes alert** |
| **Synthetic data inflating metrics** | Headline accuracy rises with no production change | Synthetic cases tagged and excluded from headline metrics |
| **Upstream never fixed** | The pipeline patches the same defects forever | Data contract with a named owner and a quarantine report |
| **Scope creep into auto-decisions** | Pressure to approve claims without review | Written non-goal; approval only after the **phase 3 gate** |

### Two rows that need a note

> **Automation bias** = reviewers accepting a machine's draft they should question, especially when it's usually right.

- **Defence:** seed the queue with known-wrong drafts and track how often adjusters catch them.
- **A falling catch rate means review has become rubber-stamping.**

> **Schema drift** = a source changing its format, such as a new claim-form version that moves the serial number.

- **Without a schema gate**, it breaks extraction silently.
- **With one**, it shows up as a **spike in quarantine**.

> **Soundbite:** "A falling catch rate on seeded wrong drafts means review has become rubber-stamping."

---

## 4. Answer the Cost Pivot

- **The question:** "what does all this review and relabelling cost, and how do you stop it growing?"
- The source has **no playbook drill** for this case, so its cost card is a **self-drill**.

| Card item | Answer |
|---|---|
| **Dominant driver** | **Human time:** SME relabelling and adjuster review; then extraction calls on scanned pages |
| **Cheapest lever first** | Route only low-confidence fields to review; hash content so unchanged scans are never re-extracted; label a **stratified sample, not the backlog** |
| **Metric that proves it** | **Cost per correctly processed claim, including reviewer minutes**; review rate per field; re-extraction rate |
| **Do not** | Label the entire history before shipping anything, or send every page to the largest model |
| **60-second line** | The expensive resource here is expert time, not tokens. Spend it only where confidence is low, turn every minute of it into a reusable label, and never pay twice to extract the same page. |

### The four verbs, in order (the source's cost playbook)

1. **Measure** cost per correctly processed claim, **including reviewer minutes**. Token cost alone misses the dominant driver.
2. **Route** easy fields to a cheap extractor and uncertain ones to people.
3. **Bound** the review queue with **per-field thresholds** tuned from measured precision.
4. **Cache** safely by **content hash**, so a re-sync never re-extracts an unchanged scan.

<!-- DIAGRAM:deep-dives START -->
```mermaid
sequenceDiagram
  participant S as Scanned claim
  participant P as Pipeline (hash, gates, extract)
  participant R as Confidence router
  participant A as Adjuster
  participant L as Label store
  S->>P: ingest, content hash
  P->>R: extracted fields with confidence
  R->>A: only low-confidence fields
  A->>L: correction in the tool, who and when
  L->>R: per-field thresholds from measured precision
  S->>P: re-sync, same hash: skip re-extraction
```
<!-- DIAGRAM:deep-dives END -->

### Will review cost fall on its own?

- **The source's author expects it to**, as labels accumulate and thresholds are set from **measured precision rather than caution**.
- **Treat that as a prediction to verify on the dashboard**, not a guarantee.
- **It's the economic argument for building the label store in phase 1** rather than later: every reviewed field makes the next threshold better informed.

> **Spoken answer (60-second line):** "The expensive resource here is expert time, not tokens. Spend it only where confidence is low, turn every minute of it into a reusable label, and never pay twice to extract the same page."

---

## 5. Sources and Provenance

### What's assumed, reported or added

| Item | Status |
|---|---|
| Warranty scenario, scorecard thresholds, phase timings and gates | **Explicit source assumptions** |
| The routing case and the golden-set war story | **Source-reported incidents** |
| The kappa example, the illustrative extraction confidence, the 100-claim sample-size figure | **Added by the casebook**, labelled where they appear |

- **This casebook adapts a constructed interview answer.**

### Related cases (cross-reference, not repetition)

| Case | What it covers |
|---|---|
| [Scoping to Deployed Agent](https://forwarddeployedprep.com/design/scoping-to-deployed-agent#full-pack) | Delivery gates, the `data_access_granted` gate and intake refusal |
| [Evaluation and Release Gating](https://forwarddeployedprep.com/design/evaluation-and-release-gating#full-pack) | The release gate |
| [Enterprise Knowledge Assistant](https://forwarddeployedprep.com/design/enterprise-knowledge-assistant#full-pack) | Messy enterprise documents, quarantine and permission normalisation |
| [NL Over Governed Data](https://forwarddeployedprep.com/design/nl-over-governed-data#full-pack) | Governed metric definitions |
| [Decomposition Classics](https://forwarddeployedprep.com/design/decomposition-classics-67-68-69) | The bank-fraud case built on inconsistent labels |

### Fact-check sources (checked by the source on 27 September 2026)

| Source | What it supports |
|---|---|
| [Snorkel: Rapid Training Data Creation with Weak Supervision (Ratner et al., 2017)](https://arxiv.org/abs/1711.10160) | Labelling functions vote, and their accuracies are estimated **without ground truth** |
| [Cohen (1960), A Coefficient of Agreement for Nominal Scales](https://doi.org/10.1177/001316446002000104) | Kappa as **agreement corrected for chance** |

---

## Quick Recall: Lines to Say in the Interview

- "A correction counts as a label only if it's made in the tool, records who and when, and disagreements are adjudicated."
- "Only low-confidence fields reach reviewers, so I audit a random slice of the confident ones too."
- "Approved and not disputed is a weak label, not a gold one."
- "Dedup first, then split by time and user, never at random."
- "n is about 15.7 times p(1−p) over delta squared: 1,000 per arm for 5 points at 80%."
- "A 200-case suite can't see anything smaller than about 11 points."
- "Aggregate accuracy hides a collapse on scanned claims from the acquired ERP."
- "The expensive resource here is expert time, not tokens."
