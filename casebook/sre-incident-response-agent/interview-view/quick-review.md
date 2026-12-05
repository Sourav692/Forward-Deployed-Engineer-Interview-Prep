# SRE Incident Response Agent — Quick Review (Interview Format)

> **One sentence:** query anything authorised and change nothing autonomously; dedupe first, show evidence and source gaps, and stage any mitigation for human approval.

## 30-Second Cheat Sheet

- **Three boundaries:** model calls only **after dedupe**; **read-only** before human approval; **one gateway** for every approved write.
- **Burst numbers:** ~**1,200 alerts/day**, **400 in 90 s**, first summary **under 30 s**, approval **~10 s**.
- **Five tool states:** `SUCCESS`, `EMPTY`, `UNAVAILABLE`, `DENIED`, `INVALID`. **EMPTY is not UNAVAILABLE.**
- **Proposal must include** blast radius, dry run, rollback path and expiry, or nothing executes.
- **Gateway order:** authorise → validate → execute → classify → trim → log.
- **Falsifying metric:** **hypothesis precision** from post-incident review.
- **Latency answer:** **send less** raw telemetry; measure, route, bound, cache safely.

---

## 1. The Design in One Breath

### One sentence

Query anything authorised and **change nothing autonomously**; **dedupe first**, show **evidence and source gaps**, and **stage any mitigation** for human approval.

### Flow

**Alerts → dedupe and correlate → cap per-service investigations → parallel read-only telemetry → typed coverage → ranked hypothesis with evidence → proposal → owner and commander approval → gateway → verify effect and record in the timeline**

| Job | Who does it |
|---|---|
| Dedupe | Rules or a small model |
| Hypothesis synthesis | The strong model |
| Production writes | Humans approve |

### Three boundaries

1. **Model calls only after dedupe.**
2. **Read-only investigation before human approval.**
3. **One gateway for every approved write**, with the whole data plane **outside the affected blast radius**.

### Ask first

1. Which **alert class**?
2. Who **approves**?
3. Which **sources and owners**?
4. What is **read-only**?
5. What **burst and first-output target**?
6. What **evidence or simulation** is required?
7. What is the **pilot oracle**?
8. What **audit and rollback evidence**?

---

## 2. Numbers, States and the Proposal

### Source planning numbers

| Item | Value |
|---|---|
| Daily average | About **1,200 alerts a day** |
| Burst | **400 alerts in 90 seconds** |
| First useful summary | **Under 30 seconds** |
| Interactive follow-ups | **3 to 8 seconds** |
| Human approval mid-incident | About **10 seconds** is acceptable |

**Budget slices:**

| Slice | Budget |
|---|---|
| Dedupe | Under **1 s** |
| Context | **1 to 2 s** |
| Slowest query | **5 to 10 s** |
| Streamed synthesis | **10 to 15 s** |

> **Caveat:** these are interview planning assumptions, not observed load.

### Five tool states

| State | Meaning |
|---|---|
| `SUCCESS` | Data |
| `EMPTY` | Searched, no match |
| `UNAVAILABLE` | Source did not answer |
| `DENIED` | No permission |
| `INVALID` | Bad arguments |

- **EMPTY is not UNAVAILABLE.**
- **Every summary reports source coverage.**
- **Never explain a denial to the model.**

### Proposal must include

- [ ] Exact command
- [ ] Computed blast radius
- [ ] Evidence
- [ ] Runbook
- [ ] Change-freeze check
- [ ] Simulation or dry run
- [ ] Rollback path
- [ ] Expiry

- **Missing approval, permission or required simulation means no execution.**

### Gateway order

**Authorise → validate → execute with timeout and idempotency key → classify → trim → log**

---

## 3. Failures, Release and the Close

### Failure card

| Failure | Response |
|---|---|
| Telemetry down | Report `UNAVAILABLE`, lower confidence |
| Alert storm | Attach to the cluster; keep the queue visible |
| Stale runbook | Warn, and flag or block the proposal |
| Injection in logs | Treat as data, never instructions |
| Approval or policy down | **Fail closed** on writes |
| Breakers | Trip on a **windowed failure rate with a minimum sample** |

### Release and rollout

- **Falsifying metric:** hypothesis precision from post-incident review.
- **Track:**
  - under 30 seconds under burst;
  - coverage on every run;
  - reversal rate;
  - citations;
  - **zero** unauthorised tool calls or permission violations.
- **Rollout:** historical golden set → shadow → live read-only → approved low-risk actions.
- **Roll back on:**
  - [ ] a leak
  - [ ] an acted-on wrong high-risk hypothesis
  - [ ] a missed latency ceiling
  - [ ] responders ignoring the output

### Latency answer

- **Send less raw telemetry:** pre-aggregate, cap lookback, parallelise reads, stream ranked hypotheses, reserve the strong model for synthesis.
- **At 10×,** telemetry quotas and provider limits bind **before the daily alert average matters**.
- **Measure, route, bound, cache safely.**

> **Interview close:** "The agent buys responders a fast, evidence-backed first view while the observability stack may be failing. It suggests the next safe check or mitigation; humans approve production changes."

---

## Flashcard Drill

<!-- DIAGRAM:quick-review START -->
The HTML version has an interactive flashcard deck built from this page. Every card marked "page" has its answer in the sections above; cards marked "added" come from the full casebook's Practice follow-ups.
<!-- DIAGRAM:quick-review END -->

---

## Quick Recall: Lines to Say in the Interview

- "Query anything authorised, change nothing autonomously."
- "Model calls only after dedupe."
- "1,200 a day is trivial; 400 in 90 seconds is the design point."
- "EMPTY is not UNAVAILABLE, and every summary reports source coverage."
- "No blast radius, dry run or approval means no execution."
- "Authorise, validate, execute, classify, trim, log."
- "Hypothesis precision from post-incident review is the falsifying metric."
- "Humans approve production changes."
