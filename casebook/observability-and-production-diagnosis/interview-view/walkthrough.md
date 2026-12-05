# Observability and Production Diagnosis — Design Walkthrough (Interview Format)

> **The goal:** connect user-visible failures to technical causes, quickly and safely, without violating privacy or drowning operators in telemetry.

## 30-Second Cheat Sheet

- **Split the complaint** into three problems: **latency**, **correctness**, **diagnosability**.
- **First design decision is the no-capture list:** full prompts, raw documents, secrets and unbounded labels stay out by default. A narrow, audited **break-glass** path covers deep debugging.
- **Requirements must be able to fail a test.** The functional core is the **support workflow**: complaint → request family, no raw content.
- **Size by collection policy:** 500 rps × ~6 spans ≈ **3,000 spans/s**; keep errors/outliers plus **5%** → about **110–155 GB** for 30 days. **The classifier, not disk, is the constraint.**
- **Tracing-first, two paths:** the **observability path** describes the request path but can never authorise, alter or stall it.
- **Every layer has a failure policy:** telemetry export **degrades**; missing auth, cross-tenant lookup, redaction failure and required audit evidence **fail closed**.
- **Diagnose top down:** user outcome → stage spans → retrieved evidence versus answer.
- **Roll out in four phases** with named owners, an **eight-metric scorecard**, a go/no-go gate and a risk register.

> **Opening line (source):** "Connect user-visible failures to technical causes without violating privacy or drowning operators in telemetry." Then ask the first two questions, state assumptions aloud and invite the interviewer to redirect you.

---

## 1. Split the complaint into three problems

- The customer wants to connect a user-visible failure to a technical cause, **quickly, safely and without drowning operators in noise**.
- **More logging does not achieve that.** A vague complaint can't be instrumented, so the first job is to **make it measurable**.

### "The AI is slow and sometimes wrong, and nobody knows why" is three problems

| Problem | The question it asks |
|---|---|
| **Latency** | Is the request slow, and where in the pipeline does the time go? |
| **Correctness** | Is the answer wrong, and is the fault upstream in retrieval or downstream in the model or a tool? |
| **Diagnosability** | Can support and engineering explain a failure without exposing sensitive content? |

### Each stakeholder wants a different signal

| Stakeholder | Wants |
|---|---|
| **Support** | To triage a complaint without waiting on engineering |
| **Engineering** | To know whether the fault is retrieval, the model or a tool integration |
| **Security** | Assurance that telemetry does not become a new exposure surface |
| **Executive sponsor** | Proof that quality improves release to release. A wall of green dashboards doesn't provide it. |

### Six questions to ask the interviewer

| Question to ask | What it's really asking | What you then decide |
|---|---|---|
| What is slow: first token, full response or a specific workflow percentile? | Is the user staring at a blank box, or waiting for the last sentence? | **SLO** and which spans to time |
| What is wrong: empty retrieval, unsupported answer, tool failure or partial response? | Empty search, made-up answer, tool 500, or a truncated reply? | **Outcome labels** and quality checks |
| Which tenants and workflows are affected? | Is only Acme's German refund flow slow, or everyone? | **Sampling and blast radius** |
| What content is forbidden in telemetry by default? | Can we store the full prompt, or only "retrieval 1.2s, 3 docs"? | **No-capture list** and redaction |
| Who must diagnose incidents, and what may support see? | Can L1 support open another tenant's raw tickets while debugging? | **Tenant-scoped views** and access roles |
| What overhead, retention and sampling budget are acceptable? | Can we afford 100% traces for 90 days, or 5% for 14? | **Collector and store size** |

> **SLO** (service level objective) = the internal target the team commits to, such as "95% of answers in under 3 seconds".

### The complete discovery set (eight questions)

The full design adds two questions to those six and says why each changes the design.

| Question | Why it changes the design |
|---|---|
| What counts as slow: which percentile, on which path, for which workflow? | Sets the **SLO** the whole trace model is built to explain |
| What counts as wrong: incorrect, empty, hallucinated, or a surfaced tool failure? | Decides which **outcome tags** every request carries |
| Which users and tenants are most affected? | Decides **where instrumentation starts** |
| What may be captured by default, and what is contractually off limits? | Writes the **no-capture list** before anything else |
| Who must diagnose a failure: support alone, or engineering every time? | Decides whether a **trace-linked support workflow** is a requirement |
| What telemetry overhead is acceptable? | Makes instrumentation a **budgeted constraint** |
| What retention window applies, and who may read traces under which role? | Sets the store's **retention and the access gateway** |
| What must the sponsor see to believe quality is improving? | Decides the **top panel of the dashboard** |

- **Every answer lands on a concrete artefact:** an SLO, an outcome tag, a no-capture list, a store size, the top dashboard panel.
- If an answer wouldn't change anything you build, the question can wait.

---

## 2. Decide what not to collect first

- **The unusual first design decision is the no-capture list.**
- Full capture maximises forensic power, but it raises **privacy exposure, access-control burden and storage cost** all at once.
- Data never collected **can't leak** through the trace store, **can't overload** a metrics backend and **costs nothing** to store.

| Must be observable by default | Must not be captured by default |
|---|---|
| **Request identity:** a stable request ID and tenant context | **Full prompts** |
| **Retrieval evidence:** what was retrieved, and whether it was relevant | **Raw customer documents** |
| **Model invocation metadata:** model version, prompt template version, generation settings | **Secrets** |
| **Tool call outcomes:** status, latency, error class | **High-cardinality free-form labels:** arbitrary user text, unbounded metadata keys |
| **Timing** at each hop of the pipeline | |
| **User-visible outcome tags:** success, partial answer, escalation | |

> **Cardinality** = the number of distinct values a label can take. `region` has a handful; a label holding free user text has as many values as there are requests, and every distinct value becomes a new series the metrics backend must index. That's why free-form labels sit with secrets.

### The left column becomes a fixed span schema

- Correlation ID, tenant, span name, timing, model and prompt-template versions, retrieval references, tool outcome, error class and user-visible outcome.
- **Retrieval references** are document identifiers and query fingerprints, **not document text**.

### Don't overcorrect

- **"Never capture anything" goes too far the other way.**
- Capture enough structure to diagnose most incidents, **redact by default**, and record **hashes or stable references** instead of content.
- Keep a narrow **break-glass** path for approved deep debugging:
  - [ ] Deeper evidence only **with approval**
  - [ ] **Strict access**
  - [ ] A **short timer** on retention
  - [ ] An **audit record** of every use

### The hidden constraint interviewers inject

- Mid-round: "the customer will not allow raw prompts to be broadly retained."
- A design that started from "capture everything" **has to restart**.
- A design that started from the no-capture list **only has to name its break-glass path**.

---

## 3. State requirements as testable constraints

- **A requirement that can't fail a test is a preference.**
  - "Observable" is a preference.
  - "Support moves from a complaint to the request family without seeing raw content" is a **constraint**, and it shapes the architecture.

> **Request family** = the group of related requests behind one complaint (same user, workflow and time window), found through correlation IDs and outcome tags rather than by reading prompts.

### Functional requirements (what it does)

- **The functional core is the support workflow:** a support agent moves from a user complaint to the exact request family and explains the failure **without seeing raw sensitive content**.
- Five more make that possible:
  1. Attach a **stable correlation ID** to every request and propagate trace context through authentication, tenant resolution, retrieval, model, tools, post-processing and queues, including across services and customer integrations.
  2. Capture **per-hop timing** across authentication, tenant resolution, retrieval, model call, tool use, post-processing and delivery, with outcome tags.
  3. Record retrieval evidence, model version, prompt template version, generation settings and tool outcomes as **structured attributes**.
  4. Keep an **aggregate global dashboard** for platform health separate from **tenant-scoped views** for customer debugging.
  5. Tag every request with a **user-visible outcome**, so complaints map to telemetry. Keep an **access audit** that doesn't depend on sampled debug traces.

### Non-functional constraints, stated so a test can fail them

| Constraint | Stated so it can be tested |
|---|---|
| **Latency** | Instrumentation must not become the outage; telemetry overhead is a budgeted constraint, measured with and without export |
| **Availability** | Telemetry export failure degrades diagnostics but never blocks the user request |
| **Security** | Full prompts, raw documents and secrets never captured by default; sensitive fields classified and hashed before storage; redaction pass rate = **zero raw prompts in any sink** |
| **Compliance** | Audit logs (who accessed what) stay separate from debugging traces (what failed where) |
| **Reliability** | No single global sampling rule governs all error paths |
| **Cost** | Volume scales with request rate, trace rate, retention window and sampling rate, so the first decision is what not to collect |
| **Diagnosability** | Trace coverage high enough that complaints map to traces; mean time to diagnose falls after the support workflow lands |

### The compact version (adds two easy-to-forget items)

- The two additions: **tenant isolation with bounded retention**, and a **stricter failure policy for protected-action evidence** than for ordinary traces.

| Requirement | Example target / constraint |
|---|---|
| **Non-blocking** | Telemetry cannot stall the user request |
| **Overhead** | Stay within an agreed budget |
| **Privacy** | No full prompts, raw documents, secrets or unbounded free-form labels by default; redact before storage |
| **Isolation** | Tenant isolation; bounded retention |
| **Audit** | Protected-action evidence has a stricter failure policy than ordinary traces |
| **Volume (illustrative)** | 500 rps × ~6 spans ≈ 3,000 raw spans/s. Keep all errors/outliers (~2–5%) plus ~5% of normal traffic. ~200 B/redacted span × 30 days ⇒ ~110–155 GB (~270–390 GB at a more typical ~500 B/span). Classifier/export capacity matters more than disk. |

### Every requirement needs an owner

If you can't point to the component that satisfies a requirement, the design has a gap.

| Requirement | Primary component(s) |
|---|---|
| Complaint to request family, unaided | Support and access gateway, tenant-scoped views, outcome tags |
| Correlation across services and queues | Trace collector, queue serialisation contract |
| Per-hop timing | Spans emitted at every hop into the collector |
| Structured evidence without raw content | Sensitivity classifier, keyed hash (HMAC) |
| Global versus tenant views | Two consumers of one store, with a permission boundary |
| Overhead within budget | Sampling policy, attribute caps, bounded retention |
| Audit separate from debug | Audit and redaction pipeline with its own write path |

> **Spoken answer (source), for "What are the requirements?":** "Functionally, one ID through every hop, timings and outcomes, tenant-scoped debug. Non-functionally, don't block the user, don't store the prompt, and still find why it was slow or wrong."

---

## 4. Size the telemetry by collection policy

- **Estimate from collection policy, not raw QPS** (queries per second).
- Volume, storage and query load all scale with **sampling rate, cardinality bounds and retention window**.
- Observability data isn't free. **Instrumentation that isn't budgeted becomes the outage.**
- **Caveat:** the source chapter gives no numbers. These come from a supplementary **V2 tutorial "gap note"**, illustrative only. Say it aloud anyway: the conclusion surprises people.

| Step | Figure (V2 gap note, supplementary) |
|---|---|
| **Peak traffic** | 500 requests/second |
| **Spans per request** | ~6: auth, retrieval, model, tool, post-processing, plus the root request span |
| **Raw span rate** | ~3,000 spans/second before sampling |
| **Tail-biased retention** | 100% for error and latency-outlier traces, roughly 2-5% of volume |
| **Probabilistic sampling for the rest** (decided in the tail sampler) | 5% |
| **Effect** | Raw trace volume cut by roughly 90%, failure population preserved |
| **Stored size** | ~200 bytes/span after redaction, 30-day retention, about 110–155 GB (roughly 270–390 GB at a more typical ~500 bytes/span) |

### The arithmetic behind the last two rows

1. **2% anomalies:** keep that 2% plus 5% of the remaining 98% → about **7%** of spans.
2. **5% anomalies:** keep about **10%**.
3. Seven to ten percent of 3,000 spans/s → roughly **210 to 300 spans/s**. That's the "cut by roughly 90%".
4. **At 200 bytes a span** over the **2,592,000 seconds** in 30 days: 210/s → about **109 GB**; 300/s → about **156 GB**.
5. **At 500 bytes a span:** about **270 to 390 GB**. The typical 500-byte figure comes from Grafana Tempo's trace-ingestion documentation.

### The conclusion

- **Storage is not the constraint at this scale.** Classifier CPU and the correctness of the redaction policy are.
- Every span passes through the classifier before storage, so the classifier sits on the observability path's **critical line**.
- **Caveat:** volume still depends on span size, overlap between sampling classes and traffic shape. Treat these as an **order of magnitude**.

### Head versus tail sampling

| Kind | How it decides | Strength | Weakness |
|---|---|---|---|
| **Head sampling** | At the start of a request | Simple and cheap | Blind to the ending: a 5% head sample drops 95% of failures along with 95% of successes |
| **Tail sampling** | After the request completes | Can keep slow and failed traces | More buffering, infrastructure and careful policy; every trace held until its outcome is known |

- **Scaling tail sampling:** all spans of one trace must reach the **same sampler instance**, so a scaled deployment puts a **trace-ID-aware load balancer** in front of the tail-sampling collectors.
- **The interview-safe position:** retain latency-heavy, error-heavy and anomalous traces first, then keep a **small random share** of the ordinary remainder.
  - **Both decisions belong to the tail sampler** after the trace completes.
  - A head sampler that dropped a request at the start can't keep it later when it fails.

### The figure as a flow

**incoming trace → sampling decision**

- **Head branch** → cheap and simple, but a rare, expensive-to-reproduce failure is dropped with the same probability as a healthy request → **the only bad trace can be lost**.
- **Tail branch** → the decision sees the outcome → latency-heavy, error-heavy and suspicious traces are **retained preferentially**.
- The sampling deep dive adds the overrides that protect rare failures and the drill for when a trace is lost anyway.

---

## 5. Draw the architecture end to end

- **Tracing-first:** structured spans, selective redaction and a stable correlation ID on every request from the edge inward.
- **Two paths run side by side:**
  - The **request path** serves the user. It may use retrieval, an LLM and tools.
  - The **observability path** describes those steps but **cannot authorise, alter or stall them**.
- A **bounded asynchronous export** separates the two. **Nothing raw crosses the classifier boundary** into the trace store.

### Trace one request through the design

1. **Edge.** Give each authorised request a correlation ID and tenant scope; propagate both across services, queues and integrations.
2. **Time each step.** Retrieval, model, tool and post-processing get structured version, error and outcome metadata, while the request continues to the user.
3. **Export asynchronously** through a bounded buffer. If export fails, **serve the user anyway** and alert on the diagnostic gap.
4. **Classify and redact before storage.** Where correlation is needed, replace the value with an **HMAC fingerprint** made with a secret key, and **cap attribute cardinality**.
5. **Bias retention toward error and slow traces**, with exemplars and incident overrides so rare failures stay diagnosable.
6. **Store only bounded, retention-limited traces.** Platform-wide aggregates go to the global dashboard; tenant and role access is enforced for support views.
7. **Write support access events to a separate, durable audit path**, so trace sampling can't erase the record of who viewed evidence.

> **HMAC** (hash-based message authentication code) = a hash made with a secret key. Same input + same key → same fingerprint, but nobody without the key can reverse it by guessing. The redaction deep dive has the detail.

> **Exemplar** = a metric data point that carries the trace ID of one request it measured, so a latency chart links to a concrete trace. The link only helps if the sampler also keeps that trace, so **exemplar traces are exempt from sampling**.

<!-- DIAGRAM:walkthrough START -->
```mermaid
flowchart LR
  A[Auth + tenant + correlation ID] --> B[Retrieval span]
  B --> C[Model call span]
  C --> D[Tool call span]
  D --> E[Response + outcome tag]
  B -. spans .-> F{Bounded async buffer}
  C -. spans .-> F
  D -. spans .-> F
  F -- export down --> G[Serve anyway, alert on gap]
  F --> H{Classifier: redact, HMAC, caps}
  H --> I{Tail sampler: errors and slow + 5%}
  I --> J[Retention-bounded trace store]
  J --> K[Global aggregate dashboard]
  J --> L{Support access gateway: tenant-scoped}
  L --> M[Durable audit log]
```
<!-- DIAGRAM:walkthrough END -->

### The four-line whiteboard version

- **Request:** auth/tenant → retrieval → LLM → tools → response.
- **Spans:** async collector → classify/redact/HMAC → error-and-slow-biased sampling → bounded store → global aggregate and tenant-scoped support views.
- **Access audit is separate.**
- **Telemetry export never blocks the user.**

### The other views the source draws

- **Request path, with trust boundaries:** authenticate and assign correlation ID → resolve tenant → retrieve → model call → tool use → post-process → response and actual outcome. The ID is assigned at authentication; the actual outcome is recorded at the end.
- **Observability path:** per-stage spans and outcome tags → async bounded buffer and trace collector → classifier (classify sensitivity, keyed HMAC, cap cardinality) → tail-biased sampling with error overrides and exemplars → retention-bounded trace store → global aggregate-only dashboard and support access gateway with tenant-scoped view. A separate **durable, fail-closed access audit** records who, when and why.
- **The source chapter's original two-path diagram (kept verbatim in the full casebook):** request path = AuthN and tenant resolution → retrieval → model call → tool use → post-processing → response delivery. Observability path = trace collector (structured spans, correlation ID) → sensitivity classifier (hash or redact) → trace store (sampled, bounded retention) → global health dashboard (platform-wide) and tenant-scoped views (support and customer debugging).

### Two properties that hold in every drawing

1. **Serving never waits for telemetry export.** Buffer or export failure degrades observability without blocking the user.
2. **No raw content crosses the classification boundary.**

### Components and how each fails

Read the "fails how" column: it's the quickest way to see why each boundary exists.

| Component | Primary responsibility | Notes | Fails how |
|---|---|---|---|
| **Trace collector** | Attach correlation ID, propagate context, capture spans per hop | Structured, not raw text by default | Context lost at a queue; orphan spans |
| **Sensitivity classifier** | Classify and hash sensitive fields before they reach telemetry | Runs **before** storage, not after | A missed pattern writes PII into every downstream sink |
| **Trace store** | Durable, retention-bounded storage of exported traces | Retention window is a cost and privacy control | Unbounded retention turns it into a data lake of customer content |
| **Global dashboard** | Platform-wide health, release regressions | Cross-tenant, aggregate only | A tenant label on a global chart explodes cardinality |
| **Tenant-scoped views** | Customer-specific debugging, support triage | Access scoped by role and tenant | One misconfigured view spans every tenant |
| **Support and access gateway** | Role-based, tenant-scoped access to evidence | Enforces least privilege | "Can read all traces" becomes the default |
| **Audit and redaction pipeline** | Enforces retention and redaction on export | Defence in depth: code, collector, review | Combined with debug traces, it inherits their sampling and short retention |

> **PII** (personally identifiable information) = anything that identifies a person: name, email, phone or account number.

### Four questions to answer against the diagram

| Question | Answer |
|---|---|
| How does each request get a correlation ID? | **At authentication**, before anything else runs |
| How does trace context flow across services and customer integrations? | **In headers** between services, and in an **explicit serialisation contract** across queues |
| How does support jump from an alert to the request family without raw content? | Through **outcome tags, fingerprints and document references** in a tenant-scoped view |
| How are global and tenant visibility separated? | **Two consumers of one store** with a permission boundary: aggregates only on the global side, tenant and role checks on the support side |

---

## 6. Name the failure policy for every layer

- Every dependency needs an explicit answer: **what happens when it's gone?**

### Five possible answers

| Term | Meaning |
|---|---|
| **Fail open** | Continue with reduced visibility |
| **Fail closed** | Refuse the action when integrity, privacy or authorisation would be compromised |
| **Degrade** | Serve a reduced but safe experience |
| **Queue** | Buffer the work with explicit bounds and retention |
| **Human intervention** | Escalate when risk or ambiguity is too high for automation |

### The policy for each layer

| Failure | Policy |
|---|---|
| **Auth token missing** | **Fail closed**; don't infer identity; ask the caller to re-authenticate |
| **Telemetry export unavailable** | **Degrade**; keep serving, buffer a bounded summary, alert |
| **Retriever timeout** | Retry **once** with jitter; if still failing, degrade to a reduced-answer path or ask for refinement |
| **Model gateway rate limit** | **Queue** briefly if the SLA allows; otherwise fail gracefully with a specific retry message |
| **Audit sink unavailable** | Usually **fail closed** for the audited action, or require a human; silent loss of audit evidence is unacceptable |
| **Support lookup outside tenant scope** | **Fail closed**; no cross-tenant fallback |
| **Repeated downstream timeouts** | Trip a **circuit breaker**; serve a safe degraded response or queue if the workflow permits |
| **Evidence buffer full** | **Dead-letter** the overflow into a restricted quarantine queue with an incident marker, then alert a human |

> **SLA** (service level agreement) = the promise to the customer, usually with penalties; looser than the internal SLO. **Circuit breaker** = stops calling a dependency after repeated failures, so the system stops waiting on timeouts. **Dead-letter queue** = holds messages that couldn't be processed so they aren't silently lost.

### Say why the rows differ

- A user-facing answer can sometimes **degrade**; an audit trail usually **cannot**.
- A retriever timeout can be **retried**; a permission check **can't be guessed**.
- **In short:** telemetry export may degrade, while missing auth, cross-tenant support lookup, raw-content redaction failure and required audit evidence **fail closed**.

### Name the blast radius

> **Blast radius** = the set of users a failure can reach.

| Axis | Example failure that spreads along it |
|---|---|
| **Tenant** | A raw-prompt leak: usually tenant-scoped but workflow-wide |
| **Workflow** | The same raw-prompt leak spans the whole workflow |
| **Dependency** | A trace break at a queue boundary can hit one integration path across many tenants |
| **Region** | A model outage may be regional |

- A **misconfigured support tool can span every tenant**.
- Limiting blast radius along those axes is what lets **one failure stay one incident**.
- The failure drills deep dive works through four more named failures and the abuse case.

---

## 7. Diagnose from the complaint down

- A dashboard built from component metrics shows rates **without telling anyone whether the user's experience improved**.
- So build it **from one incident story, top down.** The complaint: "the AI is slow and sometimes wrong."

| Panel | Shows |
|---|---|
| **Top: user outcome** | Latency percentile, first-token time, failure and partial-answer rate, incident volume, affected tenant |
| **Middle: likely causes** | Retrieval success, tool success, model error class, token cost. Request time split into retrieval, rerank, model queue, provider, tools and delivery. |
| **Bottom: support mechanics** | Trace coverage, redaction rate, queue age for incidents, mean time to diagnose |

- Track **completion, abandonment and support contacts** alongside the technical signals. **A system can get faster and still fail its users.**

### For latency: first token versus total time

- **Slow first token** → prompt size, prefill, retrieval or queueing before generation.
- **Fast start that drags** → a long **decode**, the token-by-token generation phase.
- The neighbouring prompts deep dive explains why.

### For a wrong answer: compare evidence with the answer

**bad answer reported → did retrieval return relevant evidence?**

1. **No: empty, stale or off-topic** → the fault is **upstream in retrieval**. A better model can't answer from evidence it never received.
2. **Yes, but the answer contradicts it** → suspect the **model or the prompt construction** (synthesis).
3. **Bad answer for only one tenant** → suspect that tenant's **configuration, access control or integration state** before blaming the shared model.

- This only works because of the signals kept in step 2:
  - Request and tenant correlation IDs.
  - Retrieval query fingerprints and document identifiers, not raw text.
  - Model version, prompt template version and generation settings.
  - Tool call status, latency and error class.
  - Outcome tags.

### Alert on customer harm, not telemetry volume

- Sustained latency **above the SLO**.
- Elevated **error rates**.
- Repeated **empty retrievals**.
- A spike in **fallback responses**.
- **Critical tool failures**.
- A sudden rise in **"wrong answer" feedback** for one tenant or cohort.

### Survive the dropped trace

- **Injection:** sampling dropped the only bad trace.
- **Response:** compare complaints with trace coverage → temporarily raise fidelity for the affected slice → reconstruct from gateway and dependency evidence → mark the gap → add error-class overrides and always-on exemplars.
- **A missing trace doesn't mean no failure.** The sampling deep dive has the full four-step drill.

### The two source incidents, in one line each (full versions in the deep dives)

| Incident | What the telemetry showed | Response |
|---|---|---|
| **Latency** | p95 **22.18 s** against a **7 s** target. Retrieval **4.2 s**, reranker **3.1 s**, gateway queue **2.8 s**, provider **9.36 s** stacked up after a larger reranker and a model-route change. | Roll back the route, cap candidates, enable a light-reranker fallback, keep EU traffic near an EU endpoint; load-test peak queue depth before repeating the experiment |
| **Cost** | Requests **+7%**, input tokens **+351%**, cache hit rate **67% → 4%**, and a larger prompt crossed an expensive model-routing threshold | Roll back the template, restore compression and context caps, invalidate the flawed cache entries, version cost gates. The key also lost `role_scope`: a **permission incident** as well as a budget one. |

---

## 8. Roll out in four phases with named owners

- **Observability fails socially before it fails technically.** If no one owns a signal, no one owns the decision.
- So the rollout has **names, gates and exit criteria**, not only components.

### Four phases

| Phase | Owner | Exit criterion |
|---|---|---|
| **1. Define user-facing SLOs first** | Product and engineering, with the customer signing off | Agreed latency targets, acceptable failures, support boundary, definition of a customer-visible incident. **No agreement, no wider release.** |
| **2. Instrument one critical path** | The primary service team, with platform support | One representative request traced end to end through auth, retrieval, model, tool and response assembly |
| **3. Add the trace-linked support workflow** | Support engineering or customer success, with on-call defined | A support agent moves from a complaint to a trace **without asking the user for raw prompts** |
| **4. Add quality and cost signals with sampling** | The observability platform owner, with model and product owners setting thresholds | Enough signal to detect regressions, sampling only what's needed |

### The weekly version (answer key)

1. **Weeks 0-1:** SLOs.
2. **Weeks 1-2:** a measurable "slow" and "wrong".
3. **Weeks 2-3:** one instrumented path.
4. **Weeks 3-4:** redaction scanning.
5. **Week 5:** the support workflow.
6. **Weeks 6-8:** quality and cost signals.

### The eight-metric scorecard

Each metric has a calculation, an owner and an alert condition, so nobody argues about a number during an incident.

| Metric | Calculation | Owner | Alert when |
|---|---|---|---|
| **Availability SLO** | Successful requests / total, excluding agreed out-of-scope failures | Application engineering with platform | The burn rate threatens the SLO |
| **Latency SLO** | Latency at the agreed percentile, usually p95 or p99 | Application engineering | Sustained breach, or a breach after a release or canary |
| **Retrieval and tool success** | Successes / attempts, by dependency and tenant | The owning service team | Below baseline, or a sudden shift in failure class |
| **Token cost** | Tokens per successful request, or cost per tenant per day | Product operations or finance partner | Consumption rises faster than traffic, or exceeds budget |
| **Quality-event rate** | Visible failures, escalations, reviewed bad outputs / sessions | Product and ML engineering | A meaningful rise after any release or config change |
| **Trace coverage** | Traced requests / expected requests on the critical path | Observability platform | Below the minimum needed for the top failure path |
| **Telemetry overhead** | Added latency, compute, storage, network versus baseline | Platform and SRE | Overhead materially raises latency or cost |
| **Mean time to diagnose** | First report or alert to a credible root-cause hypothesis | On-call engineering and support operations | Stops improving, or exceeds the response target |

> **SRE** (site reliability engineering) = the team and practice that keeps production running. **ML** = machine learning.

### Gates

- [ ] **Go/no-go:** trace coverage at or above the minimum, and overhead not moving latency. Otherwise the release **pauses**.
- [ ] **Rollback triggers:** loss of trace propagation, a spike in quality-event rate, or an unsustainable cost slope.

### What is core, shared, adapter or configuration

| Layer | Contents |
|---|---|
| **Configuration** | Per-customer sampling rates, retention windows, alert thresholds |
| **Adapters** | Ticketing and alerting integrations |
| **Shared service** | Collection, redaction, correlation propagation, the access gateway |
| **Core product** | Request lifecycle, outcome tags, the minimal schema |

- That split **keeps customer edge cases out of the core**.

### Launch readiness

- [ ] A **canary** on one tenant or slice, and a **fast rollback switch**.
- [ ] Old and new trace schemas **interoperable** during migration.
- [ ] Support **trained** on what a healthy trace looks like.
- [ ] A published **operations guide**: metric definitions, access rules, rollback steps.
- [ ] Three artefacts before launch: an **evidence policy**, a **response runbook** and an **access review**.

### Risk register

| Risk | Owner | Mitigation | Trigger |
|---|---|---|---|
| **Sampling drops the only bad trace** | Observability platform | Bias sampling toward error paths and reported incidents | Support can't find evidence for an acknowledged failure |
| **Telemetry becomes the bottleneck** | Platform and SRE | Cap attributes, bound storage, monitor overhead | Latency or cost rises after instrumentation changes |
| **Support sees too much or too little** | Security and support engineering | Role-based access, redaction, audit logging | Sensitive content in support artefacts, or triage stalls |
| **Quality signals are noisy** | Product and ML engineering | Separate objective service metrics from subjective labels | Alerts fire on expected experimentation |
| **Adoption mistaken for success** | Product | Track task completion and business outcome | Usage rises while escalations and manual work stay flat |

### What proves the rollout worked

- Mean time to diagnose.
- The **privacy invariant**: zero raw content in any sink.
- Trace coverage and telemetry overhead.
- Latency, retrieval and tool success.
- Quality-event rate and token cost by workflow.
- **Gate wider release on adequate trace coverage and tolerable overhead.**

---

## Quick Recall: Lines to Say in the Interview

- "Slow and sometimes wrong is three problems: latency, correctness and diagnosability."
- "The first design decision is what not to collect."
- "Data never collected can't leak, can't overload the backend and costs nothing to store."
- "500 requests a second, about 3,000 spans a second, about 110 to 155 GB for 30 days. The classifier, not disk, is the constraint."
- "A 5% head sample drops 95% of the failures, so both keep decisions belong to the tail sampler."
- "The observability path describes the request path; it can't authorise, alter or stall it."
- "Telemetry export degrades; missing auth, cross-tenant lookup and required audit evidence fail closed."
- "Compare the evidence with the answer before blaming the model."
- "Observability fails socially before it fails technically, so every signal has an owner."
