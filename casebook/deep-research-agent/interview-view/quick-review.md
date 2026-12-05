# Deep Research Agent — Quick Review (Interview Format)

> **One sentence:** use multiple agents only where parallel research and permission isolation help. A bounded planner delegates, a typed ledger merges findings, and a verifier plus egress filter turns them into a cited answer with explicit uncertainty.

## 30-Second Cheat Sheet

- **Ask first:** valid citation, private documents, partial-answer rule, is $0.20 hard, what failed tools mean.
- **Separate credentials** for web and private-document agents.
- **Append** branch evidence. Never last-write-wins a shared summary.
- **Read-only** means no approval subsystem, and you **say so on purpose**.
- **`EMPTY` ≠ `UNAVAILABLE`.** Failures become named gaps.
- **Egress firewall** on the rendered answer.
- **The falsifying metric** is the grade distribution after correction.

---

## 1. Ask First and the Whiteboard Path

### Ask first

1. What counts as a **valid citation**?
2. Which documents are **private**?
3. What's the **partial-answer rule**?
4. Is **$0.20 a run hard**?
5. What do **failed tools** mean?

### The whiteboard path

**Auth → bounded LLM plan → parallel public-web + user-scoped document agents → typed evidence ledger → coverage check / capped replan → LLM synthesis → claim verification → egress sanitizer → cited answer + gaps**

### Three rules

- Keep **web and private-document credentials separate**.
- **Append** branch evidence. **Never last-write-wins** a shared summary.
- **Read-only = no approval subsystem.** Say so on purpose.

---

## 2. Numbers and Limits

| Item | Value |
|---|---|
| Daily runs | **40,000** ≈ **28/min** |
| Peak (3×) | ≈ 84/min, rounded up to **100/min** |
| In flight | ~**120** at a **70 s mean** run time (Little's Law needs the mean, not p95) |
| Slots to provision | ~**170** at **70%** utilisation |
| Latency | p95 **< 90 s**, first signal **< 3 s** |
| Cost ceiling | **$0.20/run** |
| Planned steps | **3 to 12** |
| Hop cap | **8** (the example) |
| Naive run | Seven steps, ~**30,000** input tokens on the premium tier → **blows the budget** |

- **Cost levers:** isolation, prefix caching and tier routing. **Measure** them before claiming the run fits.
- **Hard caps:** hops, tools, time and budget, **plus a no-progress signature**.

### Deployed platform numbers

| Item | Value |
|---|---|
| Rate limit | **10 requests per 60 s** per IP |
| Semantic cache hit | **≥ 0.85** |
| Durable memory match | **≥ 0.88** |
| Related context band | **0.50 to 0.88** |

---

## 3. Fail Safely and Evaluate

### Fail safely

- **`EMPTY` ≠ `UNAVAILABLE`.**
- Thin evidence or a failed branch → **state the gap**.
  - **Nine findings and a gap note**, never nothing.
- Cap or outage → **partial answer with the reason**.
- **Strip** image and markup fetches and unapproved links from the final answer.
- **Private caches are user-scoped.**
- **Never downgrade the verifier silently.**

### Evaluate

| What to measure | What to test |
|---|---|
| Claim-citation support | Poisoned pages |
| Coverage | Missing documents |
| Cross-user leaks | Conflicting sources |
| p95 and first signal | Missing tools |
| Cost | |
| Hops, routing, no-progress loops | |

- **Audit the ledger and the sanitizer**, not only the answer.
- **The falsifying metric:** the grade distribution after correction.

---

## 4. Takeaways and the Closing Line

### Takeaways

- **Opening:** the first eight minutes set the **eight numbers**, the **oracle** and the **scope cut**, ending with "is that the system?".
- **Requirements are testable:** ~40,000 runs/day, p95 < 90 s, first signal < 3 s, $0.20/run, read-only, per-user isolation.
- **State:** a concatenating evidence list and a budget **summed across branches**, so no parallel result is lost.
- **Architecture:** an **untrusted web zone** and a **user-scoped zone**, joined only by typed findings.
- **Isolation:** limits parent-context growth and direct tool access. **Measure total cost**, and protect the parent and rendering path too.
- **Arithmetic:** 100 runs/min at peak → ~120 in flight by Little's Law → ~170 provisioned.
- **Exfiltration:** the rendered answer is a channel, so an **egress firewall on rendering is mandatory**.
- **Termination:** done flag, hop cap, no-progress check, per-run budget. Each returns partial results.
- **Failures:** every failed branch degrades to a **gap note**; empty is typed apart from unavailable.
- **Evaluation:** the grade distribution is the falsifying metric; **trajectory** evaluation matters more than outcome alone.
- **Deployed platform:** proves the boxes are real, but lacks **per-user access control** and a **release gate**.
- **Supervisor-worker build:** fans out N independent queries. **Hardcode** a predictable decomposition.
- **Level:** the **45-minute script**, the follow-up bank and the rubric decide the level more than the diagram does.
- **Cost pivot:** cap rounds, deduplicate, compress, cache by topic.

> **Sixty-second close:** "I use multiple agents only where parallel research and permission isolation help. A bounded planner delegates, a typed ledger merges findings, and a verifier plus egress filter turns them into a cited answer with explicit uncertainty."

---

## Flashcard Drill

<!-- DIAGRAM:quick-review START -->
The HTML version has an interactive flashcard deck built from this page. Every card's answer also appears in the sections above.
<!-- DIAGRAM:quick-review END -->

---

## Quick Recall: Lines to Say in the Interview

- "Is that the system?"
- "Read-only means no approval subsystem, and I'm saying so on purpose."
- "Web and private-document credentials are separate."
- "Append evidence; never last-write-wins a summary."
- "100 a minute at peak, about 120 in flight, about 170 provisioned."
- "Empty is a finding, unavailable is a gap."
- "The rendered answer is an exfiltration channel, so render goes through an egress firewall."
- "The falsifying metric is the grade distribution after correction."
