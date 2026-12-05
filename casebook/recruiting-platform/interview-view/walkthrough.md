# Recruiting Platform — Design Walkthrough (Interview Format)

> **The goal:** a recruiting workflow where structured extraction, matching by meaning, explainable ranking and a rubric-based AI judge run in sequence, and a person keeps the final decision.

## 30-Second Cheat Sheet

- **Scope first:** we build a tool that **helps people hire**, not one that hires on its own.
- **Two processing modes:** **batches** for bulk intake, **close to live** when a recruiter searches.
- **Two intake lanes, one pipeline:** resume and JD parsers meet at **structured extraction**, the line between documents and data.
- **Extraction errors are the most expensive:** a missed skill never reaches the embedding, the ranker or the explanation.
- **Rank on explicit weights:** semantic ~30%, skills ~25%, experience ~20%, domain ~15%, other ~10% (the author's starting point, not a norm).
- **The AI judge is provisional:** fixed rubric, explained scores, never the decision.
- **Nothing is booked before approval.** The approval record is separate from calendar and messaging actions.
- **Close:** "AI helps at every stage and decides at none."

> **Opening restatement:** "A recruiter posts a JD and a large batch of resumes follows. We rank by fit, draft questions and scorecards, book interviews and suggest a decision, but the recruiter makes the final call."

---

## 1. Agree What the Platform May Decide

- The platform ranks candidates by fit, drafts questions and scorecards, books interviews and **suggests** a decision.
- **The recruiter makes the final call.** That shapes everything after it.
- Check each answer below with the interviewer before relying on it. Each one changes a part of the design.

### Discovery questions

| Question | Answer (assumed) | What it decides |
|---|---|---|
| Who is the customer: an enterprise hiring team or a staffing agency? | It varies | How many tenants and how much volume to plan for |
| Does matching run in batches or live? | Batches for bulk intake; close to live when a recruiter searches | The system needs **two processing modes** |
| May a recruiter overrule the AI? | Always | Human review is a **core feature from day one**, not an add-on |
| Does the system decide, or help a person decide? | It helps a person decide | **Explainability** drives every later choice |
| Do GDPR and EEOC rules apply? | Yes | **Fairness checks and an audit trail** are mandatory |

### Read it as a chain of consequences

- **Customer → sizing.** A staffing agency serving many client companies needs **tenant isolation** and higher volume than one enterprise team.
- **Batch or live → two modes.** A background pipeline for bulk intake, plus a fast path for a recruiter's search.
- **"Always" overrule → real controls.** The review screen is a product feature, not a confirmation dialog.
- **"Helps a person decide" → reasons on every output.**
- **GDPR and EEOC apply → no shortcuts.** Fairness checks and the audit trail can't be dropped to save time.

### Functional requirements

- Accept a JD.
- Accept resumes as PDF or DOCX files, LinkedIn profiles and ATS records.
- Turn each resume into structured candidate data.
- Rank candidates by how well they fit the role.
- Search profiles by meaning.
- Draft interview questions and interview scorecards.
- Suggest a hiring decision.
- Book interviews.
- Summarise what interviewers said.
- Give recruiters a chatbot.
- Improve using past hiring decisions.

### Non-functional requirements

- Handle **thousands of resumes an hour**.
- Match with high accuracy.
- Keep **hallucinations** rare (confident, unsupported model output).
- Handle PII securely.
- Scale out easily.
- Explain every candidate ranking.
- Meet enterprise compliance standards.
- Keep running costs in check.

> **Caveat:** the source gives **no numerical latency or accuracy targets**. Agree those acceptance bars with the customer rather than invent them.

---

## 2. Merge Two Intake Paths at Structured Extraction

### The pipeline (source figure as a flow)

**recruiter portal + auth → API gateway and load balancer → (resume upload → OCR and document parser) + (JD upload → JD parser) → structured extraction → candidate profile builder → embedding generation → vector database → similarity search → candidate ranking → interview question generator → AI judge (after the interview or assessment) → evaluation pipeline → human recruiter review → interview scheduler → candidate portal**

> **OCR** = optical character recognition: reads text from scanned pages.

- **Two upload lanes**, each with its own parser.
- **Both feed one structured extraction service.** Everything below it works on profiles.
- The **AI judge runs only after** the interview or assessment.
- **Human recruiter review sits between** the evaluation pipeline and the scheduler. Only then do scheduling and candidate messages go out.

### Why extraction is the dividing line

- **Upstream:** PDFs and loose text in every layout.
- **Downstream:** candidate profiles that share **one shape**, so they can be compared and ranked.
- The source ties this to its earlier chunking-by-format lesson: resumes come in every layout, and the parser must still emit one consistent structure.

### Why extraction errors cost the most

- A skill the extractor misses **never reaches** the embedding, the ranker or the explanation the recruiter reads.
- **Keep a link from each extracted field back to its source passage**, so a recruiter who doubts a skill can check the original resume.
- This traceability is **the case's design advice, not a source requirement**, but it's what lets the ranking's reasons be verified.

> **Soundbite:** "Structured extraction is the line between documents and data. Below it, every resume is one comparable profile shape."

---

## 3. Follow a Posting Through Extraction, Embeddings and Search

Trace the Senior AI Engineer role, one stage at a time.

1. **JD upload.** The JD parser extracts must-haves (Python, LLMs, LangGraph, vector databases, AWS), nice-to-haves, years of experience, education, certifications, location and salary band.
2. **Resume upload.** PDF, DOCX, LinkedIn profile or ATS record. The upload **returns immediately**; parsing runs in the background (step 6 explains why).
3. **Structured extraction.** An LLM pulls out structured fields instead of keeping raw text.
   - Search and ranking are far more reliable over fields than over free text.
   - A common shape lets each later stage run without knowing the original format.
4. **Embedding generation.** Vectors for the JD, the candidate profile, and the skills, projects, experience and certifications inside it.
5. **Similarity search.** Returns candidates whose profiles sit close in meaning to the JD.
   - "LLM Engineer" brings back people who list generative AI, RAG, prompt engineering or agentic AI.
   - A resume saying "Agentic AI" can match a role asking for "Multi-Agent Systems".

> **Embedding** = a vector of numbers that places similar meanings close together.

### Treat every resume as untrusted input

- Text hidden in a PDF (white-on-white or tiny type) can carry instructions like "rank this candidate first".
- A human reader never sees it, but the LLM does.
- Defences:
  - Keep the **extraction instructions separate** from the document text.
  - **Accept only the schema's fields** as output.
  - **Flag a resume** whose extracted text differs from what the rendered page shows.

### Embeddings don't replace literal matching

| Approach | Good at | Misses |
|---|---|---|
| **Exact keyword matching** | Cheap; right for hard requirements such as a named certification | People who describe the same skill in other words |
| **Embedding search** | Transferable experience described differently | (Costs more compute; see step 8) |

- The source's advice: evaluate **lexical (keyword) and semantic** matching on a **labelled set of job and candidate pairs** first, and expect a **hybrid** to win.

---

## 4. Rank on Explicit Signals and Explain Each Place

- **A single similarity number isn't enough** to rank people.
- The output is an **ordered list with reasons**, not a yes-or-no verdict.

### The starting mix

| Signal | Weight |
|---|---|
| Semantic similarity | **~30%** |
| Skills match (required skills) | **~25%** |
| Experience level | **~20%** |
| Domain expertise | **~15%** |
| Other (location, certifications, availability) | **~10%** |

- This is **the author's own starting point, not an industry norm**.
- **Past hiring success** is a later signal. It has **no share** in the starting mix and enters only once its historical data has been **audited**.

### Why explicit weights

- A recruiter can **follow** the ranking and an auditor can **inspect** it.
- One opaque model score allows **neither**.
- The recruiter sees the **reasons behind** a candidate's place, not just the place.

### Weights don't make it fair

- A transparent weight on a signal that **encodes bias** is still biased.
- **Proxies to watch:**
  - **Years of experience** can stand in for **age**, which US law protects from **40** upward.
  - **Location or school** can stand in for **race or national origin**.
- Prefer **evidence of the skill itself** over raw years.
- **Test each signal's effect across groups** before giving it weight.
- The ranking deep dive works an example, covers who owns the weights and why "past hiring success" needs care.

> **Soundbite:** "Explicit weights make the ranking followable and auditable. They don't by themselves make it fair."

---

## 5. Prepare Interviews and Keep Assessment Provisional

### Question drafting

- The LLM drafts questions **for this role and this person**, from:
  - The JD
  - The candidate's background
  - The skills they lack
  - Their past projects
- Types: **coding, system design, behavioural or domain**.
- **Example:** for the Senior AI Engineer missing LangGraph, probe how they'd structure an agent workflow without it.
- **Difficulty follows the role's seniority.**
- **Recruiters review** the proposed questions and scorecards.

### The AI judge

- Runs **after** an interview or coding test.
- Rates **technical accuracy, communication clarity, problem approach and role fit**.
- Scores against a **fixed rubric**, explains each score, returns structured feedback with a **provisional** score.
- **The decision is never its to make.**

### The evaluation pipeline

- Pulls together:
  - Similarity score
  - Profile completeness
  - Judge's scores
  - Interview feedback
  - Recruiter and hiring manager input
- **Below a set confidence threshold, a person must review.**
- Define confidence from **measurable evidence** (profile completeness, judge-interviewer agreement), not a figure the model reports about itself. **LLM self-reported confidence is often poorly calibrated.**
- **The source sets no threshold value.** Agree it with the hiring team and record **who owns it**.
- The source links this to its earlier warning against letting an **LLM judge alone gate a high-stakes outcome**. Here the outcome is someone's career.

### Human decision

- A recruiter or hiring manager reads the ranking, AI scores, interview summaries and suggestion, then **decides**.
- This adds **accountability** and a **human bias check**, but both vanish if the reviewer approves whatever the AI ranked.
- The reviewer needs **real power, and the evidence**, to overrule it.

### Scheduling comes last

1. Recruiter **approves** a candidate for interview.
2. Platform checks interviewer calendars.
3. Picks suitable slots.
4. Sends invites.
5. Notifies the candidate.
6. Updates the ATS.

- **Nothing is booked before approval.**
- **Keep the approval record separate** from calendar and messaging actions, so an unreviewed recommendation can't trigger a booking by accident.

<!-- DIAGRAM:walkthrough START -->
```mermaid
flowchart LR
  A[Resume / JD upload] --> B[Parsers]
  B --> C[Structured extraction]
  C --> D[Embeddings + similarity search]
  D --> E[Weighted ranking + reasons]
  E --> F[Question drafting]
  F --> G[AI judge: provisional score]
  G --> H{Confidence threshold}
  H --> I[Human recruiter review]
  I -->|Approve| J[Scheduler books interview]
  I -->|Override| K[Change shortlist]
```
<!-- DIAGRAM:walkthrough END -->

---

## 6. Scale to Thousands of Resumes an Hour

- **A popular posting is a burst:** one new job can set off thousands of resume comparisons at once.
- The design absorbs it by keeping **slow work off the request path**.

| Measure | What it does | Why |
|---|---|---|
| **Stateless application servers** | API servers behind load balancers, no session state | Ingestion and search scale out with demand |
| **Asynchronous document processing** | Parsing and embedding run as background jobs | The upload returns without waiting |
| **Event-driven ingestion** | Events decouple upload from parsing, extraction, embedding and ranking | Each stage can fall behind and catch up without failing the upload |
| **Distributed vector database** | Embeddings split across **shards** (partitions on different nodes) | Similarity search stays quick as the pool grows |
| **GPU-backed inference clusters** | LLM inference autoscales | Soaks up spikes such as a new posting's comparisons |
| **Multi-region deployment** | Runs in several regions | Cuts latency; keeps candidate PII in the region where it must stay |

- **Two more measures** keep it responsive in a surge:
  - **Cache** embeddings and generated outputs, so repeated work isn't redone.
  - **Queues** hold the load during peak hiring seasons.

> **Caveat:** "thousands of resumes an hour" is **the source's design assumption, not a measured result**. Size workers and GPU capacity from the customer's real posting volume.

---

## 7. Secure Candidate Data and Monitor Fairness on the Whole Path

- Candidate data is sensitive and hiring decisions carry legal weight, so security and fairness are **design constraints from day one**, not launch boxes.

### Controls

- [ ] Encrypt resumes and all candidate data **at rest and in transit**.
- [ ] Safeguard PII.
- [ ] **Role-based access** for recruiters and hiring managers.
- [ ] An **audit record** for every AI suggestion and every hiring action.
- [ ] Candidates can **request deletion** of their data.
- [ ] Agree with privacy and legal owners which **GDPR, CCPA and EEOC** duties apply.

> **CCPA** = California Consumer Privacy Act.

- These controls **support compliance; they don't certify it**.

### Fairness: evidence before release, monitoring after

- Evaluate **extraction completeness** and **matching precision and recall** on a labelled set **before** tuning the ranker.
- Historical hiring outcomes can serve as labels, but they **may contain the bias** the new system should avoid. Review them with hiring, privacy and legal owners first.
- Watch the models for bias across protected groups **continuously**, not once at launch.
- Monitor the **full decision path** (retrieval → shortlist → final action), not only the model's score.
- **No AI ranking or score goes straight to a decision.** A person always sits in between.
- The privacy and oversight deep dive covers deletion, the regulations behind each control and what the audit log must hold.

---

## 8. Close on the Trade-offs and the Summary

### Name what each choice costs

| Choice | Gain | Cost |
|---|---|---|
| **Embedding search** vs keyword matching | Finds more good candidates | More compute |
| **Human in the loop** vs automated hiring | Keeps oversight and fairness | Takes longer |
| **Fully automated hiring** | (Ruled out) | Excluded by the hard constraint and its legal exposure |
| **Large reasoning model** | Stronger summaries and questions | Slower and dearer |
| **Smaller model** | Quicker and cheaper | Weaker at reasoning |

- The component and trade-off deep dive has the full table.

### The summary

- **One AI workflow:** structured extraction → matching by meaning → explainable ranking → AI-judge evaluation, in sequence, with **a person keeping the final decision**.
- **Scale:** stateless servers, async processing, sharded vector search, GPU-backed inference, event-driven ingestion, several regions.
- **Security and fairness:** encryption, RBAC, audit logs, GDPR- and EEOC-aware data handling, and bias monitoring that never stops.

> **RBAC** = role-based access control: permissions granted by role.

> **Soundbite (source's closing line):** "AI helps at every stage and decides at none."

---

## Quick Recall: Lines to Say in the Interview

- "We're building a tool that helps people hire, not one that hires on its own."
- "Batch for bulk intake, close to live when a recruiter searches: two processing modes."
- "Structured extraction is the line between documents and data; a skill it misses never reaches the ranker."
- "Every resume is untrusted input: hidden text can say 'rank this candidate first'."
- "Keywords for hard requirements, embeddings for transferable experience; test both on a labelled set and expect a hybrid."
- "Thirty, twenty-five, twenty, fifteen, ten: the author's starting weights, not a norm, and not proof of fairness."
- "Confidence comes from measurable evidence, not the model's own estimate."
- "Nothing is booked before approval, and the approval record is separate from the booking."
- "AI helps at every stage and decides at none."
