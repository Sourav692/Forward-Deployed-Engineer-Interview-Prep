# Recruiting Platform — Case Brief (Interview Format)

> **The case in one line:** the AI ranks and explains, and a recruiter approves or overrides before anything happens to a candidate.

## 30-Second Cheat Sheet

- **The user:** a **recruiter** who needs a short, ordered list of candidates, each place backed by reasons they can check.
- **The load:** one posting can bring in **thousands of resumes**, so ranking must be quick and the queue short.
- **The hard constraint:** a **person makes every hiring decision**.
- **Why it's hard:** hiring outcomes carry legal weight under **GDPR** and **EEOC** rules.
- **So:** every ranking **explains itself**, every AI suggestion is **logged**, and a recruiter can **always overrule**.
- **The loop:** structured profiles → weighted, explained ranking → **recruiter review** → approve (book) or override (change the shortlist).
- **Override is a normal path**, drawn as prominently as approval.

---

## 1. Help Recruiters Compare Candidates

### The ask

- A hiring team wants AI at **every step** of recruiting:
  - Reading resumes
  - Matching people to open roles
  - Drafting interview questions
  - Scoring candidates
  - Booking interviews
- A single posting can bring in **thousands of resumes**.
- The result the recruiter needs: a **short, ordered list** where each position comes with **reasons they can check**.

### The hard constraint

- **A person makes every hiring decision.**
- Hiring outcomes carry legal weight under the GDPR and the rules enforced by the EEOC.
- Consequences:
  - Every ranking must **explain itself**.
  - Every AI suggestion is **logged**.
  - A recruiter can **always overrule** the system.

### Key terms

| Term | Meaning |
|---|---|
| **GDPR** | General Data Protection Regulation: the EU's data-privacy law (consent, right to be forgotten, where data may live) |
| **EEOC** | US Equal Employment Opportunity Commission, which polices discrimination in hiring |
| **JD** | Job description: the written description of the role that candidates are matched against |
| **ATS** | Applicant tracking system: the existing recruiting system holding candidates, applications and hiring stages |
| **PII** | Personally identifiable information (name, email, phone). Needs masking, access control and care in logs |

### The core idea (source figure as a flow)

**resume + JD → structured profiles → weighted, explained ranking → recruiter review → Approve → book the interview** *or* **Override → change the shortlist**

- Read it left to right.
- **Nothing right of "Recruiter review" happens** without a person choosing one of its two exits.
- An **override is a normal path**, as prominent as an approval. That is what "a recruiter can always overrule" means in practice.

---

## 2. Follow One Role Through the Platform

The source's running example: a **Senior AI Engineer** role asking for **Python, LLMs, LangGraph, vector databases and AWS**.

> **LLM** = large language model: the model that reads and writes text. Powerful, but it will confidently make things up if you let it.

1. **The recruiter uploads the JD.**
2. **A parser extracts** must-have skills, nice-to-have skills, years of experience, education, certifications, location and salary band.
3. **Resumes arrive** as PDFs, DOCX files, LinkedIn profiles or records already held in the ATS.
4. **Each resume is reshaped** into the same set of profile fields.
5. **Each profile is embedded**, so matching works on meaning, not exact words.
   - A search for "LLM Engineer" can surface someone who never used that title but lists generative AI, **RAG**, prompt engineering or agentic AI.
6. **The ranker blends several signals** into an ordered list and attaches the reasons for each place, including the **required skills a candidate lacks**.
7. **The platform drafts questions** aimed at those gaps.
8. **After the interview**, an AI judge returns a **provisional, rubric-based score**.
9. **The recruiter or hiring manager** reads all of it and decides.
10. **Only after that approval** does the scheduler book anything.

> **RAG** = retrieval-augmented generation: fetch the relevant documents first, then have the model answer only from them.

---

## 3. What You Need to Design

### The task

- Build a recruiting platform with **AI at every step**:
  - Reads resumes
  - Matches people to open roles
  - Drafts interview questions
  - Scores candidates
  - Books interviews
  - Supports the hiring manager
- **Scope:** from the first upload to the hiring decision.
- **Four phrases summarise the brief:**
  1. Thousands of resumes an hour
  2. Ranking you can explain
  3. A human makes the call
  4. EEOC and GDPR controls

### Who it's for

- Engineers preparing for **Forward Deployed, solutions or applied-AI** engineering interviews.
- Especially a round asking for a **matching or ranking system**, or any design where an **AI recommendation affects a person**.

### What it assumes you know

- Embeddings and similarity search
- LLM evaluation with a rubric
- Basic cloud architecture

### What you should be able to do after

- Explain the platform end to end, starting from the hard constraint: **the AI recommends, and a recruiter decides**.
- Answer follow-ups on extraction, matching, explainable ranking, the AI judge, scale, fairness and compliance.

### How to study it

- Read the walkthrough first, then rebuild the answer in Practice (in the full casebook).
- The night before an interview, return to the level calibration (in the full casebook) and the Quick review.
- The source notes its shorter Classic AI designs lesson on the recruiting platform covers the same problem in brief.

---

## Quick Recall: Lines to Say in the Interview

- "The AI ranks and explains; a recruiter approves or overrides before anything happens to a candidate."
- "A person makes every hiring decision, because hiring carries legal weight under GDPR and EEOC rules."
- "Every ranking explains itself, every AI suggestion is logged, and a recruiter can always overrule."
- "Override is a normal path, drawn as prominently as approval."
- "Embeddings let 'LLM Engineer' find someone who lists RAG or agentic AI but never used that title."
- "The ranking shows the required skills a candidate lacks, and the questions probe those gaps."
- "The AI judge's score is provisional. Nothing is booked before approval."
