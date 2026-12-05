# Recruiting Platform — Quick Review (Interview Format)

> **One sentence:** one AI workflow from resume intake to hire, with a person at the point of decision. **AI helps at every stage and decides at none.**

## 30-Second Cheat Sheet

- **Recruiter makes the final call:** the platform helps people hire, never hires on its own.
- **Explainability** drives every later choice.
- **Two modes:** batches for bulk intake, close to live for recruiter search.
- **Structured extraction** turns every layout into one comparable profile.
- **Weights:** ~30 / 25 / 20 / 15 / 10, the author's starting point, not a norm.
- **AI judge:** fixed rubric, explained scores, never decides.
- **Nothing is booked before approval.**
- **Bias monitoring never stops.**

---

## 1. Recall the Workflow and Constraints

### The control flow

**JD + resume lanes → parsers → structured extraction → embeddings → similarity search → weighted ranking with reasons → question drafting → AI judge → evaluation (confidence threshold) → recruiter review → approve or override → scheduler**

### Core rules

1. **The recruiter makes the final call**, so the platform helps people hire and never hires on its own.
2. **It helps a person decide**, so explainability drives every later choice.
3. **Matching runs in two modes:** batches for bulk intake, close to live when a recruiter searches.
4. **Separate lanes, one extraction:** resumes and JDs have their own parsers and meet at structured extraction, the line between documents and data.
5. **Embeddings match on meaning:** "LLM Engineer" can surface people who list RAG, prompt engineering or agentic AI.
6. **Test keyword vs semantic** on a labelled set and expect a **hybrid** to win.

### Ranking weights

| Signal | Weight |
|---|---|
| Semantic similarity | ~30% |
| Skills | ~25% |
| Experience | ~20% |
| Domain | ~15% |
| Other | ~10% |

- **The author's starting point, not a norm.**
- Weights let a recruiter **follow** the ranking and an auditor **inspect** it. They **don't by themselves make it fair**.

### Judge, threshold, review

- The **AI judge** scores against a **fixed rubric** and explains each score, but **never decides**.
- **Below a set confidence threshold**, a person must review.
- Human review adds **accountability and a bias check** only if the reviewer can **genuinely overrule**.
- **Nothing is booked before approval.**

---

## 2. Scale, Controls and the Closing Line

### Scale

| Measure | Why |
|---|---|
| **Async, event-driven** parse and embed | Thousands of resumes an hour never block an upload |
| **GPU-backed inference**, cached embeddings and outputs, queues | Absorb a popular posting's burst |
| **Stateless servers** | Scale out |
| **Sharded vector database** | Search stays quick as the pool grows |
| **Several regions** | Cut latency; keep candidate PII where it has to stay |

### Controls

- [ ] Encrypt candidate data.
- [ ] Apply RBAC.
- [ ] Audit-log every AI suggestion and hiring action.
- [ ] Honour deletion requests.
- [ ] Agree GDPR, CCPA and EEOC duties with privacy and legal owners.
- [ ] Monitor bias across protected groups **all the time**, not once at launch.

- **Lifting candidates who resemble past successful hires can learn past bias**, so that step needs close fairness monitoring.

### Flashcard drill

<!-- DIAGRAM:quick-review START -->
The HTML version has an interactive flashcard deck built from this page and the full casebook's follow-up questions. Every page card's answer also appears in the sections above.
<!-- DIAGRAM:quick-review END -->

---

## Final Mental Model

**extract → embed → rank with reasons → draft questions → judge provisionally → human approves or overrides → book → audit and monitor**

> **Closing line:** "One AI workflow from resume intake to hire, with structured extraction, semantic matching, explainable ranking and judged evaluation, and a person at the point of decision. AI helps at every stage and decides at none."

---

## Quick Recall: Lines to Say in the Interview

- "The platform helps people hire and never hires on its own."
- "Because it helps a person decide, explainability drives every choice."
- "Structured extraction is the line between documents and data."
- "Expect a hybrid of keyword and semantic matching to win on a labelled set."
- "The weights are the author's starting point, not a norm, and they don't make the ranking fair by themselves."
- "Review only counts if the reviewer can genuinely overrule."
- "Async, event-driven ingestion means thousands of resumes an hour never block an upload."
- "Bias monitoring runs all the time, not once at launch."
- "AI helps at every stage and decides at none."
