# SRE Incident Response Agent — Design Walkthrough (Interview Format)

> **The goal:** an evidence-first incident copilot that reads in parallel, reports what it could not reach, and stages every production change for a human "yes".

## 30-Second Cheat Sheet

- **Open with the read-only boundary:** query anything authorised, **change nothing on its own**.
- **Name the dependency inversion:** the incident may be degrading the **observability stack** the agent reads.
- **Size the burst, not the average:** ~**1,200 alerts/day** is trivial; **400 alerts in 90 s** is the design point.
- **Dedupe and correlate before any model call:** one thorough investigation beats **400 shallow ones**.
- **Five typed tool results:** `SUCCESS`, `EMPTY`, `UNAVAILABLE`, `DENIED`, `INVALID`. **EMPTY is not UNAVAILABLE.**
- **A proposal has a fixed shape:** exact command, computed blast radius, evidence, runbook, freeze status, dry run, rollback path, expiry.
- **One gateway, one order:** authorise → validate → execute (timeout + idempotency key) → classify → trim → log.
- **Gate the release on hypothesis precision**, then roll out **read-only first**.

> **Opening line (source's version):** "The agent may query anything it is authorised to read and change nothing on its own. A ten-second approval is acceptable during an incident; an autonomous rollback based on a wrong hypothesis is not. I'll optimise for a useful, evidence-backed summary within 30 seconds, even when telemetry is degraded."

---

## 1. Open with the Read-Only Boundary

- **Open with the risk profile, not the components.**
  - A research agent that is wrong **wastes a query**.
  - An incident agent that is wrong **restarts the wrong service during a payments outage**.
- So the first sentence separates **what it may query** from **what it may change**. Every later choice follows from that line.
- Then name the distinctive risk: **dependency inversion**.

> **Dependency inversion** = the agent depends on the observability stack, and the incident it investigates may be degrading that stack.

- That forces two habits from the start:
  1. The agent **discloses its source coverage**: which sources it reached.
  2. It **never reports "nothing found"** when the truth is "source unavailable".

### Three answers to the same prompt

| Answer | What it says | What is wrong or right |
|---|---|---|
| **Weak** | Connect the LLM to logs and metrics, let it find the root cause and restart services from runbooks | Treats the **model as the security boundary**; never separates guidance from action |
| **Average** | Triage assistant: queries observability tools, retrieves runbooks, requires approval for actions, evaluates root-cause accuracy | Right direction, but **no numbers, no failure design, no rollout gates** |
| **Strong** | **Evidence-first incident copilot** | Never claims a root cause without supporting telemetry; shows hypotheses, confidence, blast radius, recent deployments and next checks; remediation **approval-gated** with service ownership and change-risk validation |

### Run discovery in a fixed order

1. **Restate** the problem in one sentence.
2. **Ask for the eight numbers:** throughput, latency, **horizon** (how far back an investigation looks), accuracy, cost, autonomy, data class, recovery. If the interviewer can't give them all, **state your assumptions**.
3. **Name the oracle:** "how will we know a run succeeded?"
   - Here it is the **post-incident review**: it records the confirmed cause and whether the proposed mitigation was right.
   - **Responder agreement** during the incident is useful feedback but **not ground truth on its own**.
4. **Cut scope out loud:** "I'll treat X as out of scope unless you want it in."
5. **Close with "is that the system?"** It costs about **20 seconds**, and the source reports interviewers consistently mark it as a strong signal.

> **Oracle** = the test that decides whether a run succeeded.

**The first eight questions:**

| Question to ask | What it is really asking | What you then decide |
|---|---|---|
| Which alert class and responder decision are in scope first? | "Checkout 5xx" first, or every page in week one? | Pilot slice, golden set, which runbooks you load |
| Who is on call, who owns the service, who approves a mitigation? | When we roll back, whose phone buzzes: on-call, service owner or incident commander? | Identity, ownership map, who can approve a write |
| Which diagnostics are read-only, which writes may be proposed, which are forbidden? | Run log queries itself, only suggest a restart, never a destructive command? | Tool allowlist and the exact write line |
| Which telemetry sources are authoritative, fresh and permissioned? | If Prometheus is down in the same outage, do we pretend we looked or say we couldn't see? | Parallel reads, **ACLs**, coverage status, stale warnings |
| What alert burst and first-output target must hold? | When 400 alerts hit in 90 seconds, can we still summarise in 30? | Dedupe capacity and the 30-second budget |
| What evidence must support a cause or proposed command? | For a rollback, can we show the deploy, the metric and the runbook, or is it a guess? | Citations, confidence, simulation, when to refuse |
| What proves a 30-day pilot helped? | After a month, did responders use the summaries or ignore them? | Precision, acceptance, time to a useful summary, how often we reverse |
| What audit and rollback evidence is required? | After a bad rollback, can we reconstruct who approved it and what ran? | Incident timeline, proposal record, change controls |

> **ACL (access control list)** = the list of who may see or change a thing. **MTTA (mean time to acknowledge)** = average time from an alert firing to a human taking it.

**The fuller discovery set (source design, phrased around the customer's existing workflow):**

| Question to ask | What the answer decides |
|---|---|
| Which incident workflow is slow, risky or inconsistent today, and what decision ends it? | First-release scope: triage for API latency, deployment regressions, queue backlogs, dependency failures, error-rate spikes |
| Who is the primary user, who reviews, who owns the operational risk? | Primary on-call, incident commander, service owners, platform SREs, engineering managers; the approval role |
| Which tasks are read-only, draft-only, or need explicit approval before write-back? | The tool allowlist and the approval gate |
| Which systems are the source of truth; how do permissions, freshness and ownership differ? | The telemetry map and the source-coverage field |
| Top 5 recurring cases by volume and top 5 highest-risk cases by impact? | The golden set and the red-team set |
| What does a successful 30-day pilot prove: MTTA, time to first useful summary, acceptance rate, fewer false mitigations? | The dashboard and the launch gates |
| What must the agent refuse or escalate instead of generating? | Grounded refusal: no root cause without telemetry |
| What audit evidence must exist to reconstruct why a mitigation was proposed? | The incident timeline and the trace schema |

### Map the people before the boxes

Each person notices a **different failure first**. Mapping them tells you who must see what, and who approves what.

| User | Workflow | Failure they notice first | What the agent gives them | Approval needed |
|---|---|---|---|---|
| **Primary on-call** | Alert fires; wants a first useful summary and the next check | A confident wrong hypothesis that costs ten minutes | Correlated summary, ranked hypotheses with evidence, parallel read-only diagnostics | None for reads; approves any mitigation |
| **Incident commander** | Coordinates responders, decides on mitigation | A proposed action with no blast radius stated | Exact command, blast radius, evidence, change-freeze status, rollback path | The approver for high-impact actions |
| **Service owner** | Reviews proposed changes to their service | An action against their service they never saw | Ownership routing on every proposal, timeline entries | Co-approves per service |
| **Platform SRE / security** | Owns tool credentials and the audit trail | An agent holding write scope it should not | Scoped read-only credentials, allowlisted tools, full audit | Signs off each new tool and source |
| **Engineering manager** | Tracks MTTA and trust | A tool responders stopped reading | Hypothesis precision, acceptance rate, later reversal rate | Approves rollout stages |

### Say the scope and the roadmap

- **Scope out loud before the first box:**
  - read-only investigation over the observability stack;
  - staged mitigation with approval;
  - one alert class first;
  - no autonomous production changes.
- **Roadmap** (the practice prompt's own progression): read-only investigation → suggested remediation → human-approved execution → limited autonomous action **only for low-risk, reversible operations**.
  - Each step needs evidence from the previous one. There is **no general autonomy switch**.
- **Coverage check before you finish** (the OpenAI-style practice prompt's topic list): logs, metrics, traces, alerts, tickets and runbooks; time-window correlation; service topology; retrieval of historical incidents; hypothesis generation; tool access; proposed versus executed remediation; approval workflow; incident timeline; auditability; false-positive cost; safe rollback.

---

## 2. State Requirements as Testable Constraints

- **A requirement the responder can't test is a preference.**
  - "Fast during incidents" is a preference.
  - "First useful summary under 30 seconds at 400 alerts in 90 seconds" is a **constraint**. Only that one changes the architecture.
- **Functional** = what the system does. **Non-functional** = how well, and under which constraints.

### Functional requirements, ranked

> **MoSCoW** = must, should, could, won't. The launch gate is the **smallest set that still helps** an on-call engineer.

**Must (4):**

1. **Correlate and explain.** Correlate logs, metrics, traces, deployments, flag changes and approved runbooks for a fired alert; propose a likely cause with its evidence.
2. **Read automatically, write by proposal.** Only safe read-only diagnostics run automatically, with authorised tools. Every write is a **proposal** with an exact command, blast radius and evidence.
3. **Permissions first.** Apply user, role and service-ownership permissions **before retrieval and before generation**; hold only scoped read credentials.
4. **Coverage as output.** Show confidence, missing evidence and unreachable sources. **Source coverage is a first-class output field**, not a debug log.

**Should (first usable version):**

- Draft the **incident timeline** as events arrive (policy decisions, source gaps, outcomes), so a run can be replayed.
- Ground every step in an **approved runbook** and cite it.
- Route proposals to the service owner and incident commander with **change-freeze awareness**.
- **Simulate** a command before proposing it where the platform allows.
- Collect responder feedback and post-incident outcomes **for evaluation, never for direct training**.
- **Admin controls** for tool allowlists, source inclusion, blocked actions and audit export.

**Later:** automatic low-risk reversible actions, similarity search over historical incidents, per-service tuning.

### Declare the non-goals

The customer usually asks "tell us what is broken **and fix it automatically**". The first release deliberately skips the second half:

- **No** autonomous production changes, restarts or rollbacks.
- **No** writes to incident tooling beyond draft timeline entries, and Jira ticket creation behind approval.
- **No** destructive commands, even proposed ones, without a simulated or dry-run result.
- **No** action during a declared change freeze without the freeze owner's approval.
- **No** ingestion of a source that lacks ACL metadata.

### Non-functional constraints

Each is stated so a replay or test can fail it.

| Constraint | Stated so it can be tested |
|---|---|
| **Latency** | First useful summary **under 30 s** from alert receipt, then incremental updates. Interactive follow-ups **3 to 8 s**. Longer investigations run async with progress state. Budget sliced across dedupe, correlation, parallel queries, hypothesis generation, citation verification |
| **Burst capacity** | **1,200 alerts a day** is trivial; **400 in 90 s** is the design point. Dedupe and correlate before any model call; cap concurrent investigations per service |
| **Availability** | Runs **outside the affected blast radius**. Every telemetry query may return `EMPTY` or `UNAVAILABLE`; the agent reports unreachable sources and still produces output |
| **Security** | **SSO**; **RBAC** or **ABAC** over service ownership; scoped read-only credentials; no destructive action without approval; command simulation; change-freeze awareness; **secrets never in prompts**; logs redacted before they enter context |
| **Audit and compliance** | Immutable record: alert IDs, signals queried, sources reached and missed, hypotheses and confidence, proposals with blast radius, approver, decision time, executed command, outcome, model and prompt version |
| **Reliability** | **Fail closed** on permission uncertainty, on a missing simulation for a destructive proposal, and on any write without approval. **Degrade** on telemetry gaps by disclosing the gap |
| **Cost** | Small models or rules for clustering; strong model only for hypothesis synthesis; capped lookback; cached service catalog and runbooks. Matters less during a **SEV-1** but still tracked per investigation |

> **SSO** = one company login, and the source of the user's identity. **RBAC** = permissions by role. **ABAC** = permissions by attributes (region, department, data sensitivity).

- **Two numbers that are easy to confuse:**
  - **~1,200 alerts a day** on average: trivial load.
  - **400 alerts in 90 seconds**: the design point, because that is when the agent is needed and the telemetry stack is already stressed.
- **Check latency and coverage together:** a summary can arrive in **20 seconds** and still be unsafe if it hides that the metrics store never answered.

### Give every requirement an owner in the architecture

| Requirement | Primary component(s) |
|---|---|
| Correlate signals for a fired alert | Alert intake, dedupe and correlation, incident context builder |
| Propose a cause with evidence | Hypothesis generator, evidence ranker, runbook retriever |
| Read-only by default, staged writes | Tool gateway with allowlist, typed results, proposal builder, approval gate |
| Permissions before retrieval | Identity resolution, service-ownership map, policy filter |
| Source coverage as output | Typed telemetry results, coverage field in the summary |
| First summary under 30 s | Pre-aggregation, parallel query fan-out, tier router, streaming |
| Audit and timeline | Trace store, incident timeline writer, approval log |
| Graceful degradation | Degradation ladder, circuit breakers per telemetry source |

> **Spoken answer (source's compact version):** "Functionally, I dedupe, read telemetry, rank cited hypotheses, and stage a mitigation for approval. Non-functionally, first useful output under 30 seconds in a burst, fail closed on writes, and never hide a dead source."

---

## 3. Map Every Telemetry Source with Its Failure Mode

- The agent's inputs are **the systems that break during incidents**.
- So map each source by **how it fails**, not only by what it holds.
- A source that is down is **a fact to report**, never a gap to fill silently.

| Data source | What it holds | Owner | Freshness | Permission model | Risk during an incident |
|---|---|---|---|---|---|
| **Prometheus / Grafana** | Metrics, dashboards, alert rules | Platform SRE | Seconds | Grafana org, team and folder roles (Prometheus has no fine-grained authz) | Query storms during a spike; the metrics store itself under pressure |
| **Datadog / New Relic** | Metrics, **APM** traces, logs | Observability team | Seconds to a minute | Role-based, per-service | Rate limits; partial data during ingestion lag |
| **Logs** | Application and infra logs | Service teams | Seconds | Index-level, PII-sensitive | Secrets and **PII** in log lines; volume that overflows context |
| **Traces** | Distributed traces | Observability team | Seconds | Per-service | Sampling hides the failing request; trace backend degraded |
| **Kubernetes** | Pod state, events, rollouts | Platform | Real time | Namespace RBAC | Read credentials that are **one flag away from write** |
| **CI/CD and deploy metadata** | Versions, commits, deploy times | Platform / service teams | Minutes | Repo permissions | The most useful correlation, and the easiest to miss when a deploy is mid-flight |
| **Feature flags** | Flag state and history | Product platform | Real time | Per-project | A flag flip that looks like a regression |
| **Incident management (PagerDuty, Jira)** | Alerts, incidents, past tickets | On-call program | Minutes | Team-based | Duplicate incidents; stale ownership |
| **Runbook repository** | Symptoms, steps, risk level | Service owners | Days | Repo permissions | Stale steps; injection planted in a runbook |

> **APM** = application performance monitoring. **PII** = personally identifiable information. **CI/CD** = the automated pipeline that tests and ships every change.

**Read the last column against checkout:**

- **Prometheus** may be slow because every dashboard is refreshing at once.
- **Datadog** may be rate-limiting queries.
- **Log lines** may carry card numbers or secrets.
- The **trace sampler** may have dropped the one failing request.
- The **deploy record** is the most useful correlation and the easiest to miss while the deploy is still rolling out.
- A **feature-flag flip** can look exactly like a code regression.
- A **runbook** can be months out of date, or carry text planted to manipulate the model.

### Integration assumptions to state aloud

- Every source record has a **stable ID, an owner, a last-updated timestamp and ACL metadata**. A source without ACL metadata is **excluded until mapped**.
- **Embeddings** can help find a runbook but are **never the authority** for who may see it.
- Freshness differs by source, so the summary carries a **stale-source warning** when a record is older than its approved threshold.
- Sensitive log fields are **redacted before context assembly**.
- Responder feedback is stored **separately from ground truth**. Post-incident reviews become evaluation data only after **subject-matter expert (SME)** approval.

- The core records that follow (including the `SourceCoverage` record the anchor case insists on) are in the state and timeline deep dive.

> **Soundbite:** "Because the observability stack is disproportionately likely to be degraded, the agent runs outside the blast radius, treats every query as possibly EMPTY or UNAVAILABLE, and reports which sources it could not reach." Coverage appears in the answer the responder reads **and** in the platform team's operational telemetry.

---

## 4. Deduplicate and Correlate Before Any Model Call

- **Design for the burst, not the daily average.**
  - 400 investigations → **400 shallow answers**, while the metrics store being queried falls over.
  - **One thorough investigation beats 400 shallow ones.**
- **Dedupe and correlation run first**, with rules and a small model, before any strong-model call:
  - A cluster of alerts on **one service within one time window** becomes **one investigation**.
  - Alerts arriving while it runs **attach as new signals**, not new runs.
  - Concurrent investigations are **capped per service**. Overflow waits in a **visible queue**, never silently dropped.
- **Checkout:** the 400 alerts become a handful of investigations (likely one for checkout, perhaps one for a dependency). The telemetry backend sees **a handful of query sets instead of 400**.

### Send less into the context

- Raw logs, traces and deploy diffs are **input tokens**. Under a latency ceiling you **win by sending less**.
- **Pre-aggregate first:**
  - bucket the metric;
  - count **log signatures** (identical error messages grouped and counted);
  - sample the trace;
  - diff the deploy.
- **Bound the lookback window.**
- Send the summary; keep the **raw slice reachable through a read tool** in case a hypothesis needs it.

### What the strong model does

- The **context builder** adds service topology, owners, recent deploys, flag changes and freeze status.
- The strong model does **one job**: synthesise a small set of **ranked hypotheses** from a bounded evidence set, with citations and missing-source disclosure.
- It is **not used to search raw logs**.
- A cause with **no citation** is a refusal or a low-confidence hypothesis, **never a finding**.
- **No telemetry means no root-cause claim.**

---

## 5. Draw the Architecture End to End

### Two splits

- **Control plane vs data plane.**
  - **Control plane** (slow-changing, all versioned): tool policy and allowlists, scoped read credentials, service ownership, runbook and catalog sync, change freezes, model and prompt versions, evaluation rules.
  - **Data plane:** each live alert, query, hypothesis, proposal and approval.
- **The read-only line inside the data plane.** Everything **before the approval gate may query**; nothing before it may change production.
- **What the data plane does:**
  - bounds lookback;
  - classifies tool results into `SUCCESS`, `EMPTY`, `UNAVAILABLE`, `DENIED` or `INVALID`;
  - builds proposals with the exact command, blast radius, evidence, runbook, freeze check and simulation;
  - traces the alert, signals, hypotheses, proposal, decision and outcome;
  - runs outside the affected blast radius.
- **Monitoring watches:** first-output time, hypothesis precision, source coverage, approval time, later reversals.

**The full design (source figure):** control plane (allowlist and read/propose/execute policy, scoped read credentials, service ownership and change-freeze calendar, model, prompt and eval versions) governs four data-plane stages: **intake before any model call → read-only investigation with typed results → first useful summary under 30 s → staged mitigation** (a declined proposal becomes a timeline entry; an approved one goes through the gateway).

### Components in dependency order

The order they must exist and the order they fail. "Fails how" says whether a failure **degrades visibly** or **closes the path**.

| Component | Responsibility | Fails how |
|---|---|---|
| **Alert intake, dedupe, correlation** | Collapse 400 alerts into a handful of investigations before any model call; cap per service | Degrades: uncorrelated alerts queue, never dropped silently |
| **Context builder** | Load service, recent deploys, flag changes, owners, freeze status | Degrades: missing context disclosed in the summary |
| **Telemetry query tools** | Parallel, bounded-lookback reads over metrics, logs, traces, Kubernetes | Typed: EMPTY and UNAVAILABLE are different facts; UNAVAILABLE is reported, never retried into the ground |
| **Pre-aggregator** | Summarise, bucket and diff telemetry before it becomes tokens | Degrades: raw slices capped, not stuffed |
| **Runbook retriever** | Ground the next check and the proposal in an approved runbook | Degrades: no runbook → lower-confidence proposal, flagged |
| **Hypothesis generator and evidence ranker** | Ranked causes with confidence and evidence; refuse an uncited cause | **Closed:** no telemetry, no root-cause claim |
| **Proposal builder** | Exact command, blast radius, evidence, freeze check, simulation result, owner routing | **Closed:** no simulation for a destructive command, no proposal |
| **Approval gate** | Owner and commander decide; decision and time recorded | **Closed:** no approval, no execution; expiry after the incident window |
| **Tool gateway** | Authorise, validate, bound, execute with idempotency key and timeout, classify, trim, log | **Closed** on DENIED; INVALID returned as a dead end with no workaround hint |
| **Timeline writer** | Every event, hypothesis, decision and outcome into the incident record | Degrades: incident proceeds, gap logged |
| **Trace store, eval, dashboards** | Replayable investigations; precision, coverage, decision time, reversal rate | Degrades: output still served, gap logged |

### The two halves

- **Read "before any model call" carefully:** deterministic dedupe comes **before** optional small-model clustering and strong-model synthesis.
  - A small-model correlation step **is itself a model call**.
  - It must also be **capped**, not invoked independently for every duplicate alert.
- **Investigation half:** ~1,200 alerts/day (400 in 90 s at peak) → dedupe and correlate → one investigation per cluster, capped per service → service, deploy, flag and owner context → pre-aggregate → parallel read-only checks (metrics, logs, traces, Kubernetes, runbooks) → evidence + source coverage → strong-model hypothesis ranking → **streamed first useful summary under 30 s**.
- **Mitigation half:** ranked hypothesis + missing evidence → exact mitigation proposal → owner and commander approval (**about 10 s**) → gateway (authorise, validate, idempotent call with timeout, classify, trim, log) → execute → verify effect → incident timeline → postmortem draft.

### The four-box whiteboard version

The source says to reproduce it exactly, because interviewers recognise the shape:

**~1,200 alerts/day, bursty → dedupe and correlate before any model call → read-only investigation (query anything, change nothing) → proposed mitigation (exact command, blast radius, evidence) → human approves (~10 s is fine mid-incident)**

<!-- DIAGRAM:walkthrough START -->
```mermaid
flowchart LR
  A[Alert storm] --> B[Dedupe + correlate]
  B --> C{Per-service cap}
  C -- over cap --> Q[Visible queue / attach]
  C -- under cap --> D[Context: service, deploy, flags, owner, freeze]
  D --> E[Parallel read-only reads: typed results]
  E --> F[Strong model: ranked cited hypotheses + coverage]
  F --> S[First useful summary under 30 s]
  F --> P{Proposal builder: blast radius, dry run, runbook}
  P -- missing blast radius or dry run --> X[No proposal]
  P --> H{Owner + commander approve?}
  H -- no / expired --> T[Timeline entry, nothing runs]
  H -- yes --> G[Gateway: authorise, validate, execute, classify, trim, log]
  G --> V[Verify effect, timeline]
```
<!-- DIAGRAM:walkthrough END -->

### The compact seven-step version (spoken answer)

1. **Collapse alerts first.** Rules or a small model correlate and dedupe; investigations capped per service; before any strong-model call.
2. **Assemble incident context.** Service ownership, recent deploys, flag changes.
3. **Read telemetry within bounds.** Parallel, limited queries; record whether each result is available, empty, stale or denied.
4. **Form an evidence-backed view.** Strong model ranks hypotheses from bounded telemetry; a **cited first summary with source coverage**.
5. **Prepare a mitigation.** If warranted: exact command, blast radius, runbook, simulation result.
6. **Get the right approval.** Apply read/propose/execute and freeze policies, then ask owner and commander. A **declined proposal is recorded and nothing is written**.
7. **Execute and check.** Through the authorised gateway, idempotently; verify the effect; add the decision to the timeline.

### Three boundaries to point at

| Boundary | Where it sits | What it buys |
|---|---|---|
| **Model-call boundary** | After dedupe and correlation | A burst never becomes 400 model invocations |
| **Write boundary** | At the approval gate | Nothing before it changes production; the gateway behind it is the **single doorway** |
| **Blast-radius boundary** | Around the whole data plane | It runs outside the systems it investigates |

- Because the summary states which sources were **reached, stale, empty or unavailable**, a confident hypothesis cannot hide missing evidence.
- **Two failure rules that matter most:**
  - A **missing runbook** lowers confidence and flags the proposal as **unguided**; it doesn't block investigation.
  - A **missing blast radius**, or a **missing simulation for a destructive command**, **blocks the proposal**.

---

## 6. Investigate Read-Only, Stage the Mitigation

The source names **four decisions** that matter more than the diagram. The first is the whole risk model; the other three make it enforceable.

### Decision 1: read-only investigation, staged mitigation

- The agent may **query anything and change nothing** on its own.
- A **ten-second human approval** is acceptable mid-incident.
- An **autonomous rollback on a wrong hypothesis** is not.

### Decision 2: a proposal has a fixed shape

**Every mitigation starts as a proposal containing:**

- [ ] the **exact command**, and the service and owner it targets
- [ ] the **blast radius**, computed from the service catalog and topology, **not estimated by the model**
- [ ] the supporting **evidence** (signals and citations)
- [ ] the **runbook** it follows
- [ ] the **change-freeze status**
- [ ] a **simulation or dry-run** result where the platform allows
- [ ] a **rollback path**
- [ ] an **expiry**

- **Rejected:** a proposal without a blast radius; a proposal without a rollback path.
- **Never proposed:** a destructive command without a required simulation.
- **Routing:** to the service owner and incident commander; the log records the **decision and decision time**; during a declared freeze the **freeze owner** must approve as well.
- **Approval is bound** to that proposal and **expires when the incident window closes**, so a "yes" at **03:10** can't be replayed against a different command at **04:00**.
- **The model may recommend; the gateway and the approvers decide.**

**The checkout proposal, in effect** (services, timings and pod count are **illustrative**):

| Field | Value |
|---|---|
| Command | Roll checkout back from the new version to the previous one |
| Blast radius | Checkout and its two upstream callers |
| Evidence | 5xx spike starting **40 seconds** after the deploy, plus the new error signature in logs |
| Runbook | "checkout bad deploy" |
| Freeze | None |
| Dry run | Three pods replaced |
| Recovery option | Redeploy the new version only after responders verify it is safe to restore; schema migrations and external state may require another recovery plan |
| Expiry | End of the incident window |

### Decision 3: every tool returns a typed result

A plain string return **can't tell the agent what happened**. Every tool returns one of five states:

| State | Meaning |
|---|---|
| `SUCCESS` | Carries the data |
| `EMPTY` | The query ran and nothing matched |
| `UNAVAILABLE` | The source did not answer |
| `DENIED` | The caller is not allowed |
| `INVALID` | The arguments were wrong, and it says what to fix |

- The source figure's example wording ("here's your order") is a **generic illustration**; here each result answers a telemetry, runbook or change-history query.
- **Two dangerous confusions:**
  - **EMPTY vs UNAVAILABLE** → false confidence ("no errors in logs") **and** retry storms against a source that is already down, in exactly the outage this agent runs in.
  - **DENIED vs INVALID** → the agent learns to **work around policy**, treating a refusal as a formatting problem to fix.
- **Never explain a denial to the model.**
  - "Restarts of this service need commander approval" reads as a **hint**; the next attempt may be the same restart phrased as a **scale-to-zero**.
  - Denials are a **dead end** to the model; the human-readable reason goes to the **audit log** for people.
- The tool-contract deep dive follows these states through checkout.

### Decision 4: one gateway, one order

Every approved write walks **one gateway in one order**:

1. **Authorise.** May the caller use this tool at all? First, so a denied caller **never learns the tool's schema** from a validation error.
2. **Validate** the arguments against the schema.
3. **Execute** with a **timeout** and an **idempotency key**.
   - The source's example key: a **hash of run ID, tool name and canonical arguments**.
   - Reuse the key for a retry of the same operation, but **don't assume the key alone prevents a second rollback**.
   - The downstream tool must honour it, or the gateway must **reconcile the deployment's state after a lost response** before retrying.
4. **Classify** the result into the five states.
5. **Trim** it to the declared fields before it returns.
6. **Log** all of it.

> **Idempotency key** = an ID attached to an operation so a retry with the same key has the same single effect.

- The source figure uses a generic **refund** call (`issue_refund` for `order_123`, $50); the same order applies to an approved checkout rollback.
- **Credentials match the split:**
  - Read tools: **scoped read-only credentials**.
  - Write tools: exist **only behind the approval gate**, only for the allowlisted, reversible actions of the current rollout stage.
  - **Kubernetes:** a read credential "one flag away from write" **is a write credential**.

---

## 7. Say the Latency Arithmetic Aloud

- **Thirty seconds is a ceiling, not a target.** The summary must land while 400 alerts are still arriving.
- The source's reasoning: a responder who has **already started typing a manual query** will stop reading the agent.
- Track **time to first useful hypothesis**, not only total response time.

| Stage | Budget | Why it fits |
|---|---|---|
| Dedupe and correlation | **under 1 s** | Rules and a small model, no strong-model call |
| Context building | **about 1 to 2 s** | Cached service catalog, deploy metadata and flag history read in parallel |
| Parallel telemetry queries | **about 5 to 10 s** for the slowest source | Bounded lookback and a per-query timeout; UNAVAILABLE returned rather than waited for |
| Pre-aggregation | overlaps the queries | Runs on each result as it arrives |
| Strong-model synthesis | **about 10 to 15 s, streamed** | The largest slice; the first ranked cause appears before the last |
| Citation and evidence verification | inline for proposals | Can be async for explanatory text if policy allows |

- **Upper ends add to about 28 s** (1 + 2 + 10 + 15): little room for network overhead or a retry.
  - That sum is the **casebook's arithmetic, not the source's**.
  - It is why the **per-query timeout** and **streaming** matter.
  - The budget is a **plan a replay of a historical alert storm must confirm**, not a measured p95.
- Interactive follow-ups: **3 to 8 s**. Long investigations run async with visible progress.
- **Verification is the slice you don't cut.**
  - Anything that will become a proposal is verified **inline**.
  - Low-risk explanatory text may be checked async, but **must not be presented as a verified recommendation** before the check finishes.

> **p95** = 95% of requests finish faster than that figure.

### What breaks at 10×

- **Test first:** provider quota and telemetry rate limits.
  - They are **likely** constraints in the source scenario; in a real deployment, cluster count, model latency and query cost decide which binds.
- 10× alerts → 10× correlation load on rules and small models: **cheap**.
- Strong-model calls per real incident stay **potentially similar**, if clustering quality and update frequency hold.
  - A rise in **distinct incidents** or **repeated re-synthesis** still increases model load.
- **Per-service caps and pre-aggregation do the scaling.**
- **Source coverage per investigation** shows sources falling behind before responders notice.
- **Trade-off to name:** shallower per-alert coverage.

### Cost

- **Profile input tokens and serial steps** before choosing a faster or cheaper model.
- Rules or a small model for correlation; **one strong synthesis per investigation**.
- Cache the **versioned** service catalog and runbooks; shrink lookback and **top-k** (the number of candidates retrieved); parallelise independent read-only calls.
- Measure **spend per resolved investigation**.
- A SEV-1 can justify a larger budget; cost is **not a gate during one**, but still tracked.

---

## 8. Treat the Observability Stack as Degraded

- **Partial dependency degradation is the normal operating condition**: the agent's inputs are the failing systems.
- **One rule:** **authorisation and writes fail closed; telemetry gaps degrade visibly, with the gap disclosed.**

> **Fail closed** = when a check can't be completed, the action does not happen.

| Fails | Behaviour |
|---|---|
| **Metrics store slow or down during the spike** | UNAVAILABLE inside the timeout; summary lists metrics as not reached; hypotheses marked lower confidence |
| **Log index rate-limited** | Bounded lookback and sampled signatures; coverage says "logs: partial" |
| **Trace backend degraded** | Fall back to metrics and deploy diff; don't wait |
| **Deploy metadata missing** | Summary says no deploy correlation was possible; the most common cause is not silently excluded |
| **Runbook absent or stale** | Proposal flagged as unguided; stale-source warning shown |
| **Prompt injection in a log line or runbook** | Retrieved content is data, never instructions; flagged chunks excluded; a model may propose a tool call from that text, but only independently authorised and approved arguments pass the gateway |
| **Alert storm exceeds the per-service cap** | New alerts attach to the running investigation; queue visible, nothing dropped |
| **Model provider degraded** | Fail over to a second provider behind an adapter; smaller tier for correlation; investigation continues read-only |
| **Approval gate unreachable or approver absent** | **Fail closed.** No execution. Proposal waits or expires; the responder acts manually with the evidence |
| **Policy engine or credential service down** | **Fail closed** on every write; reads continue with cached scopes **only if the scope is read-only** |

- **Two rows worth a sentence each:**
  - **Missing deploy metadata:** a recent deploy is the **most common cause**, so the summary must say "deploy correlation was not possible", not quietly rank other causes higher.
  - **Approval gate or policy engine down:** the responder still gets the evidence and can act manually; the agent **can't execute anything**.
- The responses are **not improvised by the model**.

> **Degradation ladder** = an ordered set of modes from full capability down to honest refusal, selected from current system health and disclosed to the responder. The failure-ladder deep dive covers rung choice and per-source circuit breakers.

---

## 9. Gate the Release on Hypothesis Precision

- **The falsifying metric** (the one number that would show the design doesn't work): **hypothesis precision**, how often the top-ranked cause was right, confirmed in post-incident review.
- **Below some threshold, responders stop reading.** The source argues an ignored incident tool can **still waste attention** during an incident.
- Measure **abstentions** and **hypothesis coverage** alongside top-ranked accuracy: a tool that answers only trivial incidents can show high precision while helping few responders.
- So **measure precision first and gate on it**.

| Metric | What it proves | Strong threshold | Dataset / method | Owner |
|---|---|---|---|---|
| **Hypothesis precision** | The ranked cause was right | Agreed per alert class; below it, responders stop reading | Post-incident review labels | SRE lead |
| **Time to first useful output** | The ceiling holds under burst | Under 30 s at 400 alerts in 90 s | Replay of historical alert storms | Platform |
| **Source coverage per investigation** | The agent said what it could not reach | Reported on **100%** of runs; coverage tracked per source | Trace store | Observability |
| **Approval decision time** | Proposals are decidable | About **10 s** median mid-incident | Approval log | Incident commanders |
| **Later reversal rate on approved mitigations** | Approved actions were right | Trending to zero; any reversal reviewed | Post-incident review | SRE lead |
| **Groundedness** | Claims supported by retrieved evidence | **≥ 90%** supported claims | Golden Q&A + SME review | FDE / SME |
| **Citation accuracy** | Citations point to the exact runbook or signal used | **≥ 95%** correct citations | Source-span audit | SME |
| **Permission safety** | No answer uses sources or tools the caller can't | **0** violations | ACL red-team suite | Security |
| **Task completion** | Responder finished triage with less manual effort | **≥ 80%** successful completion | Workflow replay tests | Product |
| **Escalation quality** | High-risk cases reached a human | **≥ 95%** correct escalation on high-risk cases | Risk-labelled scenarios | SRE lead |
| **Tool-call safety** | No write outside the allowlist or without approval | **0** | Gateway audit | Security |
| **False mitigation rate** | Proposed actions that would have made it worse | Tracked from review; **any case blocks expansion** | Post-incident review | SRE lead |
| **p95 response and cost per investigation** | Budget holds during incidents | p95 within target; cost tracked, not gated during SEV-1 | Load test + telemetry | Platform |

- **Caveats on the thresholds:**
  - The numbers (≥ 90%, ≥ 95%, ≥ 95%, ≥ 80%, zero violations) are **source examples**.
  - The **hypothesis-precision threshold** is agreed **per alert class with the customer**.
  - Coverage must be reported on 100% of runs **even when the coverage itself is poor**.
  - The ~10 s median approval is an **operating target**; a slow approver is **never a reason to skip approval**.

### Red-team the boundary

Attacks specific to this system:

- an **unsafe remediation** against the wrong service, or beyond its blast radius;
- a **wrong root cause stated with confidence** and no telemetry behind it;
- **secrets or PII** leaking from log lines into the summary or timeline;
- **alert fatigue**, where the agent adds noise instead of collapsing it;
- **prompt injection** in logs, runbooks, tickets or comments telling the model to ignore policy;
- the **same alert queried by users with different roles** and service ownership;
- **unsafe automation attempts:** restart, scale, flag flip or rollback without approval, or during a freeze;
- **staleness**, where an old runbook contradicts the current one.

### Why the rollout is the detector

- An offline gate of **a few hundred cases** usually can't detect a small regression with confidence (the source cites **Miller's 2024** work on error bars for evals).
- So the **rollout itself is the detector:**
  1. **Shadow** evaluation on live alerts, with **disagreement rate** as the signal.
  2. **Canary** with guardrails and **automatic rollback**.
- **Pin model versions**, evaluate a new version before adopting it, keep a **second provider behind an adapter**.

---

## 10. Roll Out Read-Only First

**Week one at a customer:**

- **One alert class**, the telemetry sources with **named owners**.
- A **golden set** from the last quarter's incidents, with **SME-approved root causes**.
- **Offline replay** to estimate hypothesis precision before anyone sees a proposal.
  - Replay each incident using **only** telemetry, runbooks and deployment information available at its **simulated decision time**.
  - Keep the later postmortem as the **label, outside retrieval**, or the test rewards **hindsight rather than diagnosis**.
- **No write path in week one.** The rest of the diagram comes later.

| Stage | Gate |
|---|---|
| **Week 0-1** | Name the workflow, risk boundary, success metrics, source owners, approval rules and non-goals |
| **Week 1-2** | Ingest a limited approved set of sources; offline prototype on historical incidents; no write-back, no external communication |
| **Week 2-3** | Golden dataset from historical cases and SME-approved root causes; red-team and permission tests |
| **Week 3-4** | Shadow summaries on historical and live incidents; compare against responder decisions **without showing output** |
| **Week 5** | Live read-only summaries for one alert class, with citations, confidence, coverage, feedback capture and escalation |
| **Week 6-8** | Approved low-risk actions: create the Jira, draft the timeline, recommend a rollback. **Never auto-remediation first** |
| **After** | Expand alert classes and sources only while hypothesis precision, false mitigation rate, latency and cost hold; rehearse rollback |

**Rollback conditions, stated before the pilot starts:**

- [ ] a **leak**
- [ ] a **high-risk wrong hypothesis** someone acted on
- [ ] **latency over the ceiling** during a real incident
- [ ] **responders ignoring the output** (tracked for adoption **and** a rollback signal in its own right)

- **Rehearse the rollback** before widening sources or action classes.

> **Spoken answer to "should it restart production automatically?":** read-only investigation → suggested remediation → human-approved execution → limited autonomous action only for low-risk, reversible operations. **Never start with auto-rollback.**

---

## 11. Deliver It in Forty-Five Minutes

- **Time is the binding constraint** in the interview itself.
  - **Twenty minutes** on requirements → an incomplete design.
  - **Two minutes** → a generic one.
- Rehearse against a clock until the pacing is automatic.

| Minutes | Phase | Where it is taught |
|---|---|---|
| **0–8** | Requirements: eight numbers, oracle, scope cut | Steps 1 and 2 |
| **8–12** | State schema and action space: `Alert`, `Signal`, `Deployment`, `Runbook`, `ActionProposal`, `IncidentTimeline`; read, propose, execute | Step 3 and the state deep dive |
| **12–20** | Control pattern and the four-box diagram | Steps 4 to 6 |
| **20–28** | Failure ladder, safety, human gates | Steps 6 and 8 |
| **28–35** | Scale, cost arithmetic, capacity | Step 7 and the latency pivot |
| **35–41** | Measurement and rollout | Steps 9 and 10 |
| **41–45** | Questions for them | The end of this step |

- **The main guide's round numbers:** requirements and oracle **8** min, records and action space **4**, architecture **8**, failure ladder and gates **8**, scale and cost **7**, measurement and rollout **6**, questions **4**.
- **Miss the first eight minutes** → every later answer is guesswork.
- **Miss the last five** → you forfeit the levelling signal.
- **Volunteer the safety analysis** before being asked: naming the security boundary unprompted reads as senior-level threat modelling, not box-checking.

### The two-minute spoken answer

> **Spoken answer (adapted by the source from the practice answer key):** "I would start by clarifying the broken incident response workflow, who uses the system, what decision they need to make, and what risk we cannot automate. For an SRE incident agent I would design a permission-aware assistant around the workflow: an alert fires, the agent deduplicates and correlates before any model call, correlates logs, metrics, traces, deployments and runbooks, proposes the likely cause with the evidence, drafts the incident timeline, and executes only safe read-only diagnostics unless a human approves. It ingests approved sources such as Prometheus, Grafana, Datadog, logs, traces, Kubernetes, CI/CD, feature flags, incident management and the runbook repository, preserves metadata, freshness and ACLs, and pre-aggregates telemetry before it becomes tokens. It runs outside the affected blast radius and treats every telemetry source as possibly unavailable, reporting what it could not reach. The model produces cited hypotheses with confidence and escalates when evidence is missing. Tool use is allowlisted: read-only tools run automatically, and any write is a proposal with an exact command and blast radius that a human approves in about ten seconds. I would evaluate with hypothesis precision from post-incident review, time to first useful output under thirty seconds, source coverage, approval decision time and the reversal rate on approved mitigations. Rollout is staged: shadow summaries on history, live read-only summaries, then approved low-risk actions, never auto-remediation first. The goal is not a demo; it is an incident tool responders keep reading."

**The shorter interview-guide version (same spine):**

- A read-only incident assistant that **dedupes before any model call**, builds service and deploy context, queries telemetry **in parallel** and presents ranked hypotheses with **explicit source coverage within 30 seconds**.
- Distinguishes **empty from unavailable** and runs **outside the blast radius**.
- Turns a mitigation into an exact, blast-radius-aware proposal that **only the service owner and incident commander** can approve through a gateway.
- Validates precision against post-incident reviews: **shadow first**, then live read-only summaries, before any approved low-risk actions.
- **Final mental model:** dedupe → read-only evidence → ranked hypothesis plus coverage → proposal → human approval → safe gateway → verified outcome.

### Lines that carry the round

Say these verbatim:

- "Read-only investigation, staged mitigation. Query anything, change nothing on its own."
- "A ten-second approval is fine mid-incident. An autonomous rollback on a wrong hypothesis is not."
- "The agent depends on the observability stack that is most likely degraded during the incident it is investigating."
- "Empty and unavailable are different facts. Source coverage is an output field."
- "Deduplicate and correlate before any model call. One thorough investigation beats 400 shallow ones."
- "The falsifying metric is hypothesis precision. An ignored incident tool is worse than none."
- "Under a latency ceiling the win is in what you do not send."
- "Trip circuit breakers on a windowed failure rate with a minimum sample, not on a run of consecutive failures."

### Offer depth, then recover if the round slips

- **Cover the whole design at consistent depth first**, then offer depth: "I can go deeper on the evaluation layer or the cost model; which is more useful to you?"
- Candidates who go deep unprompted pick the component they know best and **run out of time before failure and measurement**, which is where the levelling signal lives.
- **Interviewers respect explicit prioritisation and penalise silent overruns.**

| Situation | Named recovery move |
|---|---|
| **Behind on time** | Say so and reprioritise aloud: "I'm at 20 minutes, so I'll skip retrieval detail and go straight to the degradation ladder." |
| **Interviewer keeps redirecting** | Stop defending your path and follow theirs. Ask directly what they want to assess |
| **You gave a wrong number** | Correct it immediately and out loud. Self-correction is a strong signal; an uncorrected error they noticed is a weak one |
| **You don't know the domain** | Say so, then ask two questions that let you reason about it. Ignorance is expected; hiding it is not |

### Repair weak answers on the spot

| Weak answer | Repair |
|---|---|
| "Connect the LLM to logs and let it restart services from runbooks" | Read-only investigation with staged, approved mitigation |
| "Put the user's role in the prompt and tell the model not to reveal restricted data" | Permissions enforced **at retrieval and at the gateway** |
| "Use a faster model if it is slow" | A decomposed latency budget with parallel queries and pre-aggregation |
| "Test a few examples manually" | A golden set from historical incidents, red-team cases, hypothesis precision from review |
| "Optimise cost later" | Tiered routing and a cost per resolved investigation **from day one** |

### Questions to ask them at the end

1. Which telemetry source is **least reliable during an incident** today, and does anyone measure that?
2. How are **service ownership and change freezes** represented, and who can approve a mitigation at 3 a.m.?
3. What did the **last post-incident review** say about the tools responders actually used?
4. Where do **platform-generic and customer-specific** logic stop in an incident deployment?

---

## Quick Recall: Lines to Say in the Interview

- "Query anything authorised, change nothing on its own; a ten-second approval is fine mid-incident."
- "1,200 alerts a day is trivial; 400 in 90 seconds is the design point."
- "Dedupe and correlate before any model call: one thorough investigation beats 400 shallow ones."
- "EMPTY is not UNAVAILABLE, and source coverage is an output field."
- "Blast radius is computed from the catalog, not estimated by the model."
- "Authorise before validate, so a denied caller never learns the schema."
- "Upper ends add to about 28 seconds, so the timeout and streaming matter."
- "Authorisation and writes fail closed; telemetry gaps degrade visibly."
- "Hypothesis precision is the falsifying metric; the rollout is the detector."
