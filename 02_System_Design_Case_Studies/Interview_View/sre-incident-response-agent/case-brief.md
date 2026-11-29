# SRE Incident Response Agent — Case Brief (Interview Format)

> **The case in one line:** an agent that helps the paged engineer during an alert storm, reads anything it is authorised to see and changes nothing on its own.

## 30-Second Cheat Sheet

- **The product:** a bad deploy fires hundreds of alerts; the agent gives the paged responder a **short, accurate summary**, the **likely causes** and the **next check** worth running.
- **The danger runs one way:** a slow summary costs minutes; a **wrong rollback at 3 a.m.** changes production mid-outage and can make it worse.
- **So the rule:** it may **read** anything authorised and **changes nothing** on its own.
- **Hard part 2, dependency inversion:** the incident can break the **observability** stack the agent reads, so it must tell "found nothing" apart from "**could not look**".
- **The running example:** checkout returns **5xx** after a deploy; about **400 alerts in 90 seconds**.
- **The flow:** dedupe → read → hypothesise → propose → **human** → maybe write.
- **The target:** an evidence-backed first summary **within 30 seconds**, even in a burst and with degraded telemetry, and **no production change without human approval**.

---

## 1. What the Agent Does During an Alert Storm

### The product

- A bad deploy goes out and **hundreds of alerts** fire within a minute or two.
- The **site reliability engineering (SRE)** team runs on-call, incident response and service reliability.
- They want an agent that helps **the person who gets paged**.
- That person needs:
  - a **short, accurate summary** of what is going on;
  - the **most likely causes**;
  - the **next check** worth running.

### Why it may only read

- **The danger runs in one direction.**
  - A **slow summary** costs a responder a few minutes.
  - A **wrong rollback at 3 a.m.** changes production during an outage and can make it worse.
  - It happens when the people who would catch the mistake are **busiest**.
- So the agent **may read anything it is authorised to see**, and it **changes nothing on its own**.

### Why it is harder than log search

- **Observability** = the systems that tell you what production is doing.

| Signal | Meaning |
|---|---|
| **Metrics** | Numeric time series, such as error rate |
| **Logs** | Event lines a service writes |
| **Traces** | The path of one request across services |

- The incident the agent investigates can **slow down or break those systems**.
- So the agent must tell **"I looked and found nothing"** apart from **"I could not look"**, and say which one happened.

### The core idea (the source's figure, in one line)

**alert storm → dedupe and correlate → read-only investigation → ranked causes + proposal → human approves?**
- **Yes** → the gateway executes it **once**.
- **No** → **nothing runs**.

- Everything left of the human decision may **only read**.
- The single box after "yes" is the **only place a production change can happen**.

### The terms that recur

| Term | Meaning |
|---|---|
| **On-call** | The first responder paged for an alert |
| **Incident commander** | Coordinates a serious incident and decides on mitigations |
| **Service owner** | The team responsible for the affected service |
| **Runbook** | An approved, written procedure for diagnosing or fixing a known symptom |
| **Blast radius** | The services, users or traffic a change could affect |
| **Change freeze** | A declared period, such as a peak sales weekend, when production changes need special approval |
| **Dry run / simulation** | Shows what a command would do without doing it |
| **SEV-1** | The highest incident severity |

---

## 2. Follow One Alert Storm: Checkout 5xx After a Deploy

The source traces one running example, and the rest of the casebook keeps returning to it. A new checkout version is deployed and checkout starts returning **HTTP 5xx** errors.

1. **Intake.** About **400 alerts in 90 seconds**: error-rate, latency, downstream timeouts, synthetic-check failures.
2. **Fold the storm.**
   - Rules or a small model group the alerts by **service and time window** into **one investigation**.
   - Later alerts **attach** to it instead of starting new ones.
   - **No expensive model call** has happened yet.
3. **Attach context.** The service, its **last deploy**, its **owner** and whether a **change freeze** is active.
4. **Read in parallel.**
   - Read-only tools query metrics, logs and traces **at the same time**.
   - Each result is labelled: **data found**, **searched and empty**, **source down** or **access denied**.
5. **Hypothesise.**
   - A **strong model** ranks likely causes from that evidence pack.
   - Each cause carries **citations** to its signals and a note of **which sources could not be reached**.
6. **Propose.** The agent drafts a **rollback command** with its blast radius, the runbook it follows and a **dry-run result**. It **does not run it**.
7. **Approve.** The **service owner** and **incident commander** review the proposal and click yes.
8. **Execute and reconcile.**
   - **One tool gateway** submits the approved command with a **stable operation key**.
   - It checks the effect and writes the **confirmed outcome** to the incident timeline.
   - A **lost response** leaves an **uncertain outcome**: reconcile deployment state before retrying.
   - One effect depends on **downstream idempotency or reliable reconciliation** (the deep dives explain).

- **The flow:** dedupe → read → hypothesise → propose → human → maybe write.
- **Automatic restarts** of production come later, if ever, and only after evidence that they are safe.
- The agent **runs outside the failure** it investigates, so the checkout outage cannot take the investigator down with it.

---

## 3. What You Need to Design

### The task in one sentence

Design the agent so it gives a **useful, evidence-backed first summary within 30 seconds** of an alert, even during a burst and with some telemetry degraded, and so it **cannot change production without human approval**.

> **Caveat:** the source states every workload and timing number in this case as an **interview planning assumption**, not an observed load.

### Five groups who use or govern it

| Group | Role |
|---|---|
| **Primary on-call** | Reads the summary |
| **Incident commander** and **service owner** | Approve mitigations |
| **Platform SRE** and **security** | Own the tool credentials and the audit trail |
| **Engineering manager** | Decides whether the tool has earned continued use |

- Step 1 of the walkthrough maps what each notices first when the agent is wrong.

### The first release

- **In:** one alert class, read-only investigation, staged proposals.
- **Out:**
  - autonomous restarts and rollbacks;
  - destructive commands without a dry run;
  - action during a change freeze without the freeze owner;
  - any source whose **access-control metadata** has not been mapped.

### By the end you should be able to

- Explain the system **end to end from its dangerous constraint**.
- Answer follow-ups on:
  - alert correlation
  - tool result states
  - the proposal and approval boundary
  - latency
  - failure modes
  - evaluation and rollout

### What it assumes you know

- Metrics, logs and traces.
- **Large language model (LLM)** agents that call tools.
- Basic incident response.

### The related source cases (all kept)

| Related source case | What it contributes | How it shifts the emphasis |
|---|---|---|
| **Incident Response Agent for an SRE team** (the anchor) | The four core decisions, latency arithmetic, falsifying metric, 45-minute script, follow-ups, level rubric, recovery moves | The base design taught here |
| **SRE Incident Triage Agent:** worksheet, answer key and two mocks | Requirements, telemetry map, metrics, rollout, the two-minute spoken answer, the mock's probes and objections | Requirements, source ownership, golden set and rollout probes become more explicit |
| **OpenAI-style practice prompt:** Operations / Incident-Response Assistant | The discussion checklist and the "restart production automatically?" progression | Tests read-only → suggested → approved → narrowly autonomous mitigation |
| **Latency self-drill** (Drill Add-ons) | The latency pivot card in the deep dives | Raw telemetry and serial diagnostics dominate; pre-aggregate and parallelise |
| **Reliability pattern vocabulary** | Typed tool results, the tool gateway, the degradation ladder, circuit breakers | Supplies generic pattern diagrams, which is why one gateway figure uses a refund example |

- The source also links a separate **SRE Incident Triage Agent worksheet** for a blank-page attempt. It was **not captured**, so it is not imported.
- The full casebook's Practice section gives an equivalent blank-page exercise with worked answers.

---

## Quick Recall: Lines to Say in the Interview

- "It may read anything it is authorised to see, and it changes nothing on its own."
- "A slow summary costs minutes; a wrong rollback at 3 a.m. can make the outage worse."
- "The incident can break the observability stack, so I separate 'found nothing' from 'could not look'."
- "Dedupe → read → hypothesise → propose → human → maybe write."
- "No expensive model call happens before the storm is folded into one investigation."
- "The only place a production change can happen is the gateway after a human yes."
- "First useful summary within 30 seconds, even in a burst of 400 alerts in 90 seconds."
