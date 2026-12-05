# Recruiting Platform — Technical Deep Dives (Interview Format)

> **The goal:** defend the ranking weights, the AI-specific choices, the sixteen components and the privacy and oversight controls, each with its reason and its limit.

## 30-Second Cheat Sheet

- **Weights are illustrative:** ~30 / 25 / 20 / 15 / 10, author-proposed, **not a benchmark or proof of fairness**.
- **Normalise to 0–1, then weight**, and show the recruiter each **contribution**, not only "74.5% fit".
- **Weight changes are governed:** owner, version number, evaluation run, and the audit log records which version ranked.
- **Version every prompt template**, so an audit can say which one produced a score.
- **The threshold decides how deep review goes, not whether it happens.**
- **Sixteen components are responsibilities**, not sixteen deployments on day one.
- **No arrow from AI output to the decision.** The audit log proves the path was followed.
- **Rubber-stamp review fails** GDPR Article 22 and EU AI Act Article 14.

---

## 1. Ranking Weights and Their Limits

### The illustrative mix

| Signal | Weight |
|---|---|
| Semantic similarity | ~30% |
| Skills | ~25% |
| Experience | ~20% |
| Domain expertise | ~15% |
| Other (location, certifications, availability) | ~10% |

- **Author-proposed, not an industry benchmark or proof of fairness.**
- **Past hiring success has no share.** It stays out until its historical data is **audited**, then enters (where it applies) as a **small capped weight** taken from the other shares.

### Worked calculation

- **Normalise each signal to the same scale** (say **0 to 1**) before weighting.
- The source labels this **an added example, not a measured candidate**:

`0.30×0.8 + 0.25×0.9 + 0.20×0.7 + 0.15×0.6 + 0.10×0.5 = 0.745`

| Signal | Score | Contribution |
|---|---|---|
| Semantic | 0.8 | **0.24** |
| Skills | 0.9 | **0.225** |
| Experience | 0.7 | **0.14** |
| Domain | 0.6 | **0.09** |
| Other | 0.5 | **0.05** |

- Show the recruiter the **five contributions and the evidence behind each**, not only "**74.5%** fit".
- **Why:** strong skills with weak domain experience reads very differently from the reverse, even at the same total.

### Who owns the weights

- Recruiters may adjust weights **within a governed configuration**.
- Every weight change needs:
  - [ ] An **owner**
  - [ ] A **version number**
  - [ ] An **evaluation run** before it changes live recommendations
- The **audit log records which version** produced each ranking.
- **Useful:** personalising to a team's required skills or the role's seniority.
- **Risky:** lifting candidates who **resemble earlier successful hires**. It can reproduce whatever exclusion shaped those hires.
  - Investigate that signal.
  - Constrain how much it can move a ranking.
  - Monitor outcomes across groups continuously.

> **Soundbite:** "Show the five contributions, not just 74.5% fit. Same total, very different candidate."

---

## 2. Extraction, Prompts and the AI Judge

The AI-specific choices interviewers listen for:

| Choice | Job it does | Why |
|---|---|---|
| **Structured extraction** | An LLM reshapes each resume into a profile with the same fields | No two resumes share a layout; keeps matching accurate and later steps format-independent |
| **Embeddings** | Vectors for skills, experience, projects, JDs and certifications | Match on meaning, not keywords alone |
| **Similarity search** | Semantic search spots transferable experience | "Agentic AI" matches "Multi-Agent Systems"; exact keywords would miss it |
| **Prompt management** | Separate templates for resume extraction, candidate summaries, question drafting, evaluation and recommendations; a prompt builder assembles them per call | Version every template to improve over time, keep output consistent, and let an audit say which template produced a score |
| **AI judge** | Assesses coding tasks, technical and behavioural interviews, and communication against a standard rubric, explaining each score | It **never** makes the hiring decision |
| **Evaluation pipeline** | Combines similarity score, profile completeness, judge scores, interview feedback, recruiter feedback and the hiring manager's view | **Confidence thresholds** decide when a person must review |

### The judge and the threshold work as a pair

- **The rubric** makes judge scores **comparable** across candidates.
- **The threshold** catches thin or contradictory evidence:
  - An incomplete profile.
  - A judge score that disagrees with interviewer feedback.
- **Neither gives the system permission to decide.**
- **Even a high-confidence case goes to the recruiter.** The threshold only decides whether review is **mandatory and detailed**, not whether it happens.

> **Soundbite:** "The threshold decides how deep the review goes, never whether it happens."

---

## 3. Services, Alternatives and Operating Cost

- The reference design splits the platform into **sixteen services**, one job apiece, in pipeline order.
- Treat them as **responsibilities with clear contracts**, not sixteen separately deployed services on day one. Several can share a deployment at first and split as load demands.

### The sixteen components

| # | Component | Responsibility |
|---|---|---|
| 01 | Recruiter Portal | Where recruiters post JDs, review candidates and run hiring |
| 02 | Candidate Portal | Where candidates submit resumes and follow their application |
| 03 | Authentication Service | Controls sign-in and assigns roles |
| 04 | Resume Parser | Pulls the text out of each resume |
| 05 | JD Parser | Turns a job description into structured requirements |
| 06 | Structured Extraction Service | Reshapes loose documents into structured profiles |
| 07 | Embedding Service | Produces vectors that capture meaning |
| 08 | Vector Database | Holds the candidate and JD embeddings |
| 09 | Similarity Search Engine | Finds the closest-matching candidates |
| 10 | Ranking Engine | Orders candidates on several signals |
| 11 | Prompt Builder | Assembles prompts for question drafting and evaluation |
| 12 | LLM Inference Service | Writes interview questions and summaries |
| 13 | AI Judge | Scores interviews and coding tests |
| 14 | Evaluation Pipeline | Combines AI scores, feedback and confidence |
| 15 | Human Review Dashboard | Lets recruiters check results and overrule them |
| 16 | Scheduler | Books interviews against calendars |

### The reference architecture (source figure as a flow)

**recruiter portal → authentication → API gateway and load balancer → (resume upload → OCR and document parsing) + (JD upload → JD parser) → structured extraction → candidate profile → embeddings → candidate and job vector database → similarity search → candidate ranking → interview questions → AI judge scoring → evaluation → human recruiter review → interview scheduling → candidate portal**

- Same pipeline as the walkthrough figure, with shorter labels: "Candidate profile" (profile builder), "Evaluation" (evaluation pipeline), "Interview scheduling" (scheduler).
- Both start at the portal, authentication and API gateway and load balancer.
- Both end at the **candidate portal**, where approved candidates receive invitations.
- Components **01 to 16** map onto these boxes. **Human recruiter review is the only path** from evaluation to interview scheduling.

### Trade-offs in pairs

Each row's cost is the reason the other row exists.

| Decision | Pros | Cons |
|---|---|---|
| Keyword matching | Quick and easy to build | Misses people who describe the same skill in other words |
| Embedding-based search | Surfaces more good candidates | Costs more compute |
| Fully automated hiring | Decisions come sooner | Greater legal and ethical exposure |
| Human-in-the-loop | Stronger oversight and fairness | The process takes longer |
| Large reasoning model | Better summaries and questions | More latency and higher cost |
| Smaller model | Quicker and cheaper | Weaker at reasoning |

### How each pair resolves

- **Matching → hybrid.** Keywords for hard requirements, embeddings for transferable experience, compared on a labelled set.
- **Automation → already decided** by the hard constraint. The real question: make human review **fast enough that recruiters don't rubber-stamp it**.
- **Model size → per task.** A smaller model may be enough for bounded extraction once evaluated; candidate summaries and tailored questions may justify the larger one.

<!-- DIAGRAM:deep-dives START -->
```mermaid
sequenceDiagram
  participant R as Resume
  participant X as Extraction
  participant K as Ranker
  participant H as Recruiter
  participant S as Scheduler
  R->>X: Upload (may hide instructions)
  X->>K: Schema fields only
  K->>H: Ranking + contributions
  H->>S: Approve (separate record)
  S->>H: Booked, audit logged
```
<!-- DIAGRAM:deep-dives END -->

---

## 4. Candidate Privacy, Deletion and Meaningful Oversight

### Where PII lives

- Resumes
- Extracted profiles
- Embeddings
- Interview notes
- Calendar invitations

### Controls

- **Encrypt** at rest and in transit.
- **RBAC:** recruiters and hiring managers see only the jobs and candidates they work on, **scoped by tenant** when the customer is a staffing agency.
- **Deletion must reach every derived copy:** profile, embeddings, cached summaries, plus the original upload, under the retention policy the legal owners approve.

### The decision boundary (source figure as a flow)

**AI ranking and scores → human recruiter review → approve or override → final hiring decision**

- The figure is short on purpose: **no arrow from the AI's output straight to the decision**.
- **The audit log proves the path was followed.** It records:
  - Every AI recommendation
  - The **weight, prompt and rubric versions** that produced it
  - The reviewer's action
  - Any override **and its reason**
  - The final hiring action

### Regulations behind each control (checked 27 September 2026)

| Source | What it says | Design consequence |
|---|---|---|
| **GDPR Article 22** | Right not to be subject to decisions based **solely on automated processing** with significant effects. Regulators' guidance: a reviewer who routinely applies output **without authority or information to change it** counts as no human involvement | Hiring stays human-assisted; review must be real |
| **GDPR Article 17** | Right to erasure | Candidates can request deletion |
| **CCPA** | Right to delete; applicant and employee data covered since **1 January 2023** | Deletion covers applicants too |
| **EEOC guidance** | Covers hiring discrimination and **disparate impact** (a neutral-looking rule that disadvantages a protected group) | Fairness monitoring across protected groups |
| **EU AI Act, Annex III** | AI that filters applications and evaluates candidates is **high-risk** | High-risk obligations apply |
| **EU AI Act, Article 14** | Human oversight; overseers must guard against **automation bias** (accepting machine output without checking) | Real override authority, not rubber-stamping |
| **NYC Local Law 144** | Applies when an automated employment decision tool substantially assists or replaces discretionary hiring for candidates in the city | Bias audit, published impact ratios, candidate notice |

### Disparate impact, in detail

- It rests on **Title VII itself**, not only agency guidance.
- **Executive Order 14281 (April 2025)** told federal agencies to deprioritise disparate-impact enforcement, but it **doesn't change the statute**, and **private plaintiffs can still bring claims**.
- **First screen: the impact ratio.**

`impact ratio = group selection rate ÷ selection rate of the most-selected group`

- The Uniform Guidelines treat a ratio **below four-fifths** as general evidence of adverse impact.
- **It's a rule of thumb, not a safe harbour:**
  - A smaller gap can still be adverse impact when **statistically and practically significant**.
  - A ratio **above 0.8 on a small sample** establishes little.

### EU AI Act timing

- The **Digital Omnibus** amendment adopted in **July 2026** moved the start of Annex III high-risk obligations from **2 August 2026** to **2 December 2027**.
- **Confirm the current date with legal owners.**

### NYC Local Law 144 requirements

1. An **independent bias audit** within the year before use.
2. A **published summary of impact ratios** by sex and by race or ethnicity.
3. **Notice to candidates at least ten business days** before use, including how to request an alternative process or accommodation.

- **Other jurisdictions add their own rules**, such as Illinois's notice-and-consent law for AI analysis of video interviews.

### Why rubber-stamp review fails

- Five techniques work together:
  - Demographic masking
  - Varied evaluation data
  - Continuous monitoring
  - Scheduled audits
  - Real override authority
- Each catches a **different failure**; **no single technique** makes the workflow fair.
- Agree obligations with privacy and legal owners. These engineering controls **support compliance and don't certify it**.

> **Soundbite:** "A reviewer without the authority or information to change the output is, legally, no human at all."

---

## 5. Sources and Provenance

- The source page has an **interview casebook** and a **longer reference design** that repeat the same workflow.
- This adaptation **consolidates the repetitions**, keeping each unique example, component and qualification.
- Regulatory references keep their check date of **27 September 2026** and **need a current legal review before production use**.

### Primary references

- Article 29 Working Party guidelines on automated decision-making
- 29 CFR 1607.4 Uniform Guidelines
- Executive Order 14281
- The European Parliament's adopted Digital Omnibus text
- New York City's automated employment decision tools page
- The Age Discrimination in Employment Act
- OWASP LLM01 prompt injection

### Cited sources

| Source | Point |
|---|---|
| GDPR Article 22: automated individual decision-making | Right not to be subject to solely automated decisions with significant effects |
| GDPR Article 17: right to erasure | Candidates can request deletion |
| CCPA, California Attorney General | Right to delete; applicant and employee data covered since 1 January 2023 |
| Prohibited employment policies and practices (EEOC) | Hiring discrimination and disparate impact |
| EU AI Act, Annex III | AI that filters applications and evaluates candidates is high-risk |
| EU AI Act, Article 14: human oversight | Overseers must guard against automation bias |

---

## Quick Recall: Lines to Say in the Interview

- "The weights are the author's starting point, not a benchmark and not proof of fairness."
- "Normalise to zero-to-one, weight, and show each contribution with its evidence."
- "Every weight change has an owner, a version and an evaluation run, and the audit log names the version."
- "Past hiring success stays out until audited, then enters as a small capped weight."
- "Version every prompt template so an audit can say which one produced a score."
- "Sixteen responsibilities with contracts, not sixteen deployments on day one."
- "Deletion has to reach embeddings and cached summaries, not just the upload."
- "Four-fifths is a rule of thumb, not a safe harbour."
- "No single technique makes it fair; masking, audits, monitoring and real override authority each catch something different."
