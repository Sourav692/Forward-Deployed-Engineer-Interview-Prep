# Reliable Workflow Orchestration — Design Walkthrough (Interview Format)

> **The goal:** a durable orchestrator that applies each business effect exactly once, keeps every case visible and compensates failed steps, so a crash after payment never charges the customer twice.

## 30-Second Cheat Sheet

- **Open with the outcome, not the tool:** apply each business effect of a long-running process **exactly once**, keep its **state visible**, and **compensate** when a step fails.
- **Size it:** 100M activities/day ÷ 86,400 s ≈ **1,157/s** average; plan peaks at **3x to 10x**; ~**400 GB** of raw history at 40 events × 1 KB.
- **Split deciding from doing:** the **control plane** (registry, scheduler, timers, signal gateway, compensation engine, operations UI) decides; **queues and workers** act.
- **One owner of progress:** only the **durable history store**. Queues deliver, workers suggest effects, the scheduler rebuilds from history.
- **One key per side effect:** `pay:`, `crm:`, `mail:`, `refund:`. Never one key for the whole workflow.
- **Retry is not compensation:** backoff spaces out attempts; only an explicit step such as a **refund** reverses a charge that landed.
- **Name each failure policy:** fail closed on approval, payment and repairs; email **degrades**; CRM sync **queues**.
- **Release one workflow:** prove **replay determinism and crash recovery** first, add operator visibility, then migrate **by version** behind a canary.

> **Spoken answer (source's two-minute opening):** "So we have a document sign-off, a payment, an email and three in-house systems to coordinate, and each step might fail or stall for days. First I'd pin down whose workflow this is, which business event counts as done, and which steps need a person to approve and which run on their own. My working goal: apply each business effect of a long-running process exactly once, keep its state visible, and compensate when a step fails. Unless you say otherwise, I'll take durable state, retries, an audit history and recovery from worker crashes as given. Next I'd size the volume, the latency and how much failure we can absorb. Then I'd build the orchestration, security and observability on top of those numbers."

---

## 1. Frame the Outcome and the People It Serves

### Turn the feature request into an outcome

- **Resist naming a tool first.** Compare two framings:

| Framing | The line | Problem |
|---|---|---|
| **Feature-led** | "Let's build an orchestrator that calls the payment, email and three internal APIs." | Accurate, but puts the wiring ahead of what the customer wants |
| **Outcome-led** | "Apply each business effect of a long-running process exactly once, keep its state visible, and compensate when a step fails." | Already demands most of the design |

- **What the outcome-led line forces:**
  - **Exactly-once effects** need idempotency and durable state.
  - **Visible state** needs a history people can read.
  - **Compensation** needs an explicit undo path.
  - **Days-long waits** need pauses for human approval.
  - **An auditor** needs a trail.
- It names what we protect: **a business transaction spread over days**, not a stream of messages.
- Turning vague customer words into a measurable goal is **the habit panels hire FDEs for**.

### Separate the four jobs

- Group stakeholders by **the job each needs done**, not by title. Lump them together and you optimise the wrong part.

| Stakeholder | Job to be done | What "reliable" means to them |
|---|---|---|
| **Workflow participants** | "Look at a case and decide, with the full context in front of them." | Clarity about what they are approving |
| **Operations teams** | "Spot stuck cases, learn the cause and bring each one back safely." | Recovering cases without crossing integration boundaries |
| **Application developers** | "Connect a system once, without writing bespoke retry code for every corner case." | One integration contract instead of hand-rolled retries |
| **Auditors** | "Rebuild the trail of decisions and check that each control held." | A trail they can follow |

**Make each group concrete with the order:**

- The **end user** is a real person waiting for an approval or a payout, not "the API".
- The **operator** is whoever is on call when a worker dies just after the payment went through.
- The **security owner** rules on who may resume or override a stuck case.
- The **executive sponsor** wants a predictable process that passes compliance and never has to be pieced back together from spreadsheets.
- A strong answer meets every group's need, and **no single group steers the whole design**.

### Open with a two-minute answer

- The opening above (under the cheat sheet) does four things in **under two minutes**:
  1. Repeats the ask.
  2. Names who it serves.
  3. Sets the goal.
  4. Flags each assumption where facts are missing.
- **Under time pressure:** ask fewer questions and make each one count.

**What panels listen for:**

- Can you go from a customer's pain to a concrete design **without vague platform talk**?
- Name the people, state assumptions out loud and describe success **in the customer's words**.
- **Draw the architecture only once** you can say whose workflow changes and how success is measured. Before that, you are listing software features.

---

## 2. Ask the Questions That Change the Design

### Spend questions where doubt is highest

- You don't need equal depth on every subsystem. The interviewer will answer **only some** of what you ask.
- Pick questions that **remove the most doubt per minute**.
- **Guard the riskiest constraint first:** no business effect may happen twice when a step fails, pauses or comes back in the wrong order.

**Four groups do most of the work:**

| Group | Questions |
|---|---|
| **The business finish line** | Which event says the workflow is done? Success when every technical step finishes, or when the business effect lands exactly once? For each kind of failure, roll back or compensate? |
| **The workflow shape** | No humans, a person in the loop, or a blend? Which steps pause for minutes, hours or days? Can a case fork, loop back or be cancelled halfway? |
| **Blast radius and ownership** | Which team owns each internal integration? Whose pager goes off when a case stalls? Who may resume, rerun or override a case? |
| **Trust and compliance** | Which evidence must we keep for audit? Which actions need an approval log or signature trail? Do residency, retention or data-minimisation rules apply? |

### Tie each question to the decision it changes

- A question earns its place when its answer **moves a specific design choice**. The source's question tree:

| Question | What the answer decides |
|---|---|
| In what order do the steps run, and can any branch or be skipped? | A simple sequential runner, or a **real state machine** |
| Which steps can be undone after they succeed, and which cannot? | Where **compensation is safe** and where retries need extra caution |
| What is the longest a workflow may stay open before it times out, is archived or is cancelled? | Storage and timers; **week-long waits rule out in-memory state** and short-lived queues |
| At what point does a person approve, and how long may that approval sit? | How to model **paused states, reminders, escalations** and cases nobody returns to |
| Do downstream systems accept idempotency keys, block replays or take a unique business reference? | Yes → retries are safe. No → the orchestrator wraps each call in **its own deduplication layer**, which narrows the duplicate window but **cannot close it**: after a crash between the call and the record, choose to **resend (at least once)** or **skip and reconcile (at most once)** |
| If a definition changes mid-flight, how do older running instances stay compatible? | **Versioning**, which bites the moment someone adds an approval step while **10,000** old workflows are live |

**Partial answers are no reason to stall.**

- State an assumption and tie it to the risk it covers.
- When the interviewer holds back a fact, say so and record the gap.

> **Spoken answer (source's example):** "I can't tell yet if payment is the final business effect or only one link in a longer approval chain. So I'll treat a payment retry as safe only when the provider honours idempotency keys and a durable workflow record proves the effect landed once."

- **The safest anchor:** payment is the riskiest step and cannot be reversed. Whatever else degrades, **the design must still block a second payment**.

### Keep an assumption ledger

> **Assumption ledger** = a running list of things you treat as true until the customer says otherwise. Four fields: assumption, impact, verification, owner or follow-up.

| Assumption | Impact | Verification | Owner or follow-up |
|---|---|---|---|
| The payment provider accepts idempotency keys | Decides whether a retry can run **without charging twice** | Check the provider docs or ask whoever owns payments | Payment integration team, **before the design is final** |
| Participants can live with a pause of several days | Shapes how long state is kept, when cases expire and how people are notified | Check with the business sponsor and the support team | Product owner, **ahead of any sizing work** |

- Every discovery blends confirmed facts with provisional guesses.
- **A guess nobody writes down quietly turns into a design decision.**
- Separating checked requirements from assumptions often earns **more credit than naming a product**, and the ledger costs almost no time.

### Leave discovery with four outputs and a success test

Discovery is real design work: it gives the system its shape. Leave with:

| Output | What it holds |
|---|---|
| **Scope** | The workflows we will handle and the ones we will not |
| **Assumptions** | The beliefs we act on until someone confirms them |
| **Risks** | Where duplicates, lost data or unauthorised actions could creep in |
| **Owners** | The named owner of every integration, approval, escalation and support route |

**Describe success the way the business would:**

- "Messages processed" and "tasks retried" are **infrastructure measures**.
- **Measure instead:** completed workflows, duplicate-prevention rate, compensation success rate and **mean time to detect stuck cases**.
- Check an operator can walk through any case from first step to last.
- **Interview-sized success test:**
  - [ ] The business effect landed **once**.
  - [ ] The user sees **where the case stands**.
  - [ ] Each exception leads to a **known compensation or escalation**.

---

## 3. Rank Requirements and Fence the Scope

### Must, should and could

- A ranked list, not a wish list. Each must-have is there because **a specific failure would otherwise hurt the customer**.

| Rank | Requirement | Why it is there |
|---|---|---|
| **Must** | Durable state machine | The workflow outlives a crashed process and waits out long pauses |
| **Must** | Persisted transition history | Operators see what happened; a restarted worker recovers intent from the record instead of guessing |
| **Must** | Idempotent activity execution | Retries will happen; a retry with no deduplication is **a duplicate side effect under a nicer name** |
| **Must** | Retry and timeout policies | Outside systems break, slow down and sometimes stay silent forever |
| **Must** | Human signals and timers | An approval usually arrives as a **business event**, not an API callback |
| **Must** | Saga compensation and operator recovery | Some steps can be reversed and some can't; the design has to show which is which |
| **Should** | Versioned workflow definitions | Running instances can evolve without breaking |
| **Could** | Deeper analytics, bespoke dashboards, user-configured branching | Allowed only if none of them puts correctness at risk |

### Keep functional and nonfunctional requirements apart

- **Functional (short):** each case goes from approval → payment → notifications and internal record updates.
- **Nonfunctional:** how safely it must do that. Survive crashes and even a lost region, keep an inspectable history, never pay twice, change without breaking workflows under way.
- **Mixed together** the two lists hide trade-offs. **Kept apart** they show what the system does and how safely.

**Each nonfunctional requirement in a testable form:**

| Requirement | Testable form |
|---|---|
| **Survive process and region failures** | After losing a worker or a whole site, the workflow resumes with **no committed state lost**. For a site loss, that holds only if a history write is **replicated to a second region before it is acknowledged**. With asynchronous replication the last few events can be lost on failover, so the recovering region must **check the provider for any payment it has no receipt for**. |
| **No duplicate payment** | A business key, durable deduplication or the provider's idempotency mechanism guards the payment, and **the same guard is used every time** |
| **Inspectable history** | Transitions, retries, approval signals, timeouts and compensation events all land in **durable, queryable storage** |
| **Compatible evolution of running instances** | A definition change leaves **no older execution stranded**, and no running state machine is reinterpreted halfway through |

### Label constraints and preferences

- A **constraint** shrinks the set of safe designs. A **preference** makes the system nicer but can give way.

| Item | Label |
|---|---|
| Irreversible payment handling | **Constraint** |
| Human approval latency | **Constraint** if the business waits days; **preference** if approvals usually land within hours |
| Workflow versioning | **Constraint** once the customer confirms in-flight cases will outlive a deployment |
| A polished dashboard | **Preference** |

- When an interviewer adds a "nice to have" partway through, **label it before you respond**. That keeps scope creep out of the architecture.

### State what the first release will not do

**MVP non-goals:**

- No branching logic written freely by users, no multi-tenant visual rule builders, and **no promise of exactly-once delivery** to every downstream system.
- **No attempt to make every action reversible.** Payment and some external writes cannot be safely undone.
- **No keeping transition history forever.** A clear retention policy sets how long it lives.
- **No single compensation strategy** for every step. Some failures will need a person.

> **MVP** = minimum viable product: the smallest release that proves the idea.

- Trust comes from **handling a few hard problems well**, not from posing as a complete business-process platform on day one.

### Trace each requirement to a component

- The traceability table links each requirement to the parts that deliver it, and later to implementation and operations.

| Requirement | Primary component(s) |
|---|---|
| Durable state machine | Workflow engine, persisted workflow store |
| Persisted transition history | Event/history store, audit log |
| Idempotent activity execution | Activity executor, deduplication keys, provider idempotency adapter |
| Retry and timeout policies | Scheduler, timer service, retry policy engine |
| Human signals and timers | Signal intake, approval queue, deadline manager |
| Saga compensation and operator recovery | Compensation handlers, admin console, manual override path |
| Survive process and region failures | Replicated storage, replayable execution model, failover procedures |
| No duplicate payment | Payment guardrail, unique business reference, payment ledger check |
| Inspectable history | Query API, history viewer, event export |
| Compatible evolution | Versioned workflow definitions, migration rules, compatibility gates |

> **Spoken answer (source's close for this step):** "My assumptions are that payment can't be reversed, approvals can sit for days, and definitions will change while old instances are still live. Given that, I'll optimise for durable state, a clear history, idempotent side effects and version compatibility."

- From patchy input that gives a system **safe to ship, small enough to reason about and open to growth**.
- Next: turn these requirements into numbers and **SLOs** (service level objectives).

---

## 4. Size the Envelope That Breaks the First Draft

### Why the average hides the problem

- **The usual first draft:** a workflow service, a queue, a pool of workers, a state database and a blob store for attachments. **At average load it holds.**
- **Its weak spot is timing as much as volume:**
  - Workflows idle for days.
  - Then approvals arrive in a batch, a payment gateway recovers or a downstream system comes back.
  - **The work spikes at once.**
- Sized for the mean, it misses business deadlines once live.
- **So estimate the envelope:** concurrent workflows, events emitted, state needing durable retention, task dispatch speed, and slack for peaks and partial outages.

### Turn the scenario into a rate

- Treat the scenario figures as **planning inputs, not fixed truth**: **10 million** active workflows, **100 million** activities a day, week-long waits.
- That's a durable state machine whose population **mostly sits idle** while a smaller slice keeps moving.

**The arithmetic:**

- 100,000,000 activities/day ÷ 86,400 s/day ≈ **1,157 activities/s on average**, roughly **1.2k**.
- **Don't provision for the mean.** Work bunches in office hours, reminders go out in a morning batch, and a dependency outage holds retries back then releases them together.

**The source's own planning choices** (to defend, not to quote as industry standards):

| Dimension | Planning value |
|---|---|
| **Average dispatch rate** | Roughly **1.2k** activities/s |
| **Peak dispatch rate** | **3x to 10x** the average, set by how the customer uses the system |
| **Headroom** | For a new system, **at least double the observed peak**; more if regional failover or retries matter |
| **Growth** | Run the numbers at both **2x and 10x** before fixing partition counts or storage layout |

### Keep workflow state small

- **Common scaling error:** pushing everything into workflow history.
- **Durable state needs only** the facts to replay, resume, audit and compensate: version markers, step status, timestamps, business references and correlation IDs.
- **Documents, PDFs, images and internal payloads** live in object storage or a document store. The workflow keeps a **pointer**.

| Payoff | Why |
|---|---|
| **Replay cost** | If every retry or rehydration drags megabytes into the engine, latency climbs and worker memory strains |
| **Retention cost** | Audit often keeps histories a long time; large payloads on the hot path turn the operational ledger into a costly archive |
| **Blast radius** | If every event carries its own payload copy, a leak or accidental change does far more harm |

> **Soundbite:** "The workflow points at the payload; it never becomes it."

### Estimate history storage

- **Formula:** active workflows × events retained per workflow × bytes per event.
- **10 million** is the scenario's figure. **40 events** and **1 KB per event** are the **source author's illustrative choices**.

| Case | Arithmetic | Raw history |
|---|---|---|
| **Base** | 10,000,000 × 40 × 1 KB | ≈ **400 GB** |
| **Bigger events** | 2 KB per event | ≈ **800 GB** |
| **Bigger active set** | 20 million instead of 10 million | **Doubles again** |

- All **before** replication, indexing, compaction overhead and backups.
- The estimate tells you **which dimension drives storage design**. It's not a final figure.
- For long retention, give the **colder audit path its own home**, apart from the hot execution path (task leases, execution metadata). Compaction, tiering and retention get simpler.

### Estimate queue throughput

- **The task queue is where operations choke:** every status update, payment request, internal call and approval notification becomes a queued task.
- At 100 million/day: accept, lease and complete a sustained flow **above ~1,157/s**, and that still hides load.

| Queue traffic | Volume |
|---|---|
| **Task enqueues** | Roughly in line with activity count |
| **Leases and acknowledgements** | One or more per activity, more once retries start |
| **Retry traffic** | After transient failures or worker restarts |

- Each activity needs **at least an enqueue and a dequeue**; leasing, visibility timeouts and requeues add more.
- The queue must **survive a retry storm and still serve new tasks**.
- **Split queues** by priority class, workflow type or tenant, so no single customer or runaway workflow family can **monopolise dispatch capacity**.

### Check what breaks at 10x

| Scenario | Active workflows | Activities/day | Avg activities/sec | Likely architectural pressure |
|---|---|---|---|---|
| **Base case** | 10M | 100M | ~1.2k | Durable history, moderate partitioning, a warm worker pool |
| **10x growth** | 100M | 1B | ~11.6k | More aggressive sharding, tighter queue isolation, heavier compaction and tiering |

- **The source author doesn't expect application-server CPU to give out first.**
- More likely to hit the wall: **replay latency, queue hot spots, storage fan-out or operating cost**.
- If the design would need a full rewrite for that growth, **say so**, and pick a layout that partitions easily from day one.

### Define SLIs the customer can feel

> **SLI** = service level indicator: the measured quantity behind an objective.

| SLI | What it measures |
|---|---|
| **Availability** | Share of time workflow submission, progress updates and operator controls can be reached |
| **Latency** | Time to accept a new step, send out an activity and show a state change in the UI |
| **Freshness** | Lag between a real-world event and its appearance in workflow state |
| **Quality** | Rate of stuck workflows, failed compensations, missed transitions or duplicate side effects |
| **Security** | Fraction of requests that pass authorisation correctly and are audited. Sensitive-data exposure is **pushed toward zero by design, never claimed impossible**. |
| **Cost** | Cost per workflow or per thousand activities, plus the support effort operator intervention demands |

- **Turn them into objectives the customer feels.**
- Few customers care whether a task lease takes **80 ms or 120 ms**.
- They **do** care when:
  - A payment step shows in the UI so late that an operator thinks it was lost and **retries it by hand**.
  - A workflow that ought to be compensating **stays hidden for hours**.

### Keep retry and compensation apart

- **Capped exponential backoff with jitter:** `backoff_n = min(cap, base × 2^n) + jitter`.
  - Spaces out attempts so a transient incident can clear and dependencies aren't hammered.
  - The retry deep dive works through the variables and an illustrative schedule.
- **Backoff is not compensation:**

| Situation | Right move |
|---|---|
| Payment goes through, **email fails** | **Retry** the email |
| Payment goes through, workflow later finds a **validation error** | No backoff reverses the charge: **explicit compensation** (refund, or mark the case for review) |

- **Retry says** "try once more, later".
- **Compensation asks** "which business action reverses or limits a side effect that already happened?"

> **Soundbite:** "Backoff never stands in for a business-level reversal." Interviewers like to set this trap.

### Let the stress point choose the components

- **Total workflow count rarely decides the architecture.** The mix of long waits, visible state and safe side effects does.
  - Week-long waits → durable storage and replay.
  - 100 million daily activities → a scalable queue and a partition strategy.
  - Side effects you can't undo → compensation tooling, unique business keys and idempotency.
- **The source's figure as a decision:** find the estimate that dominates, then invest where it points.

| Dominant estimate | Invest in |
|---|---|
| **History volume** | Storage tiering and retention |
| **Dispatch rate** | Queue partitioning and worker elasticity |
| **External APIs** | Retries, circuit breaking and per-integration throttles |
| **Manual recovery cost** | Observability, the operator UI and audit trails |

### Say the uncertainty out loud

> **Spoken answer (source's example):** "I'd take 10 million active workflows as the starting working set. But I'd plan partitions and queue namespaces for a 10x sensitivity case, since growth and retry bursts rarely spread load evenly. If the customer later says only 20% of workflows run long, storage gets simpler. If they say 80% have week-long waits, retention and the replay path jump to the top of my list."

- Pick the **smallest design that stays safe** under realistic growth and failure. Don't build for every imaginable future.
- **Each number should back a choice or a limit.** If a metric leaves partitioning, storage, retry policy, latency budget and support model all unchanged, it probably doesn't belong at the front of your answer.

---

## 5. Separate Deciding From Doing

### Draw the outcome boundary first

- Design back from the outcome: each business effect **exactly once**, state **visible**, failed steps **compensated**.
- **Retries still happen.** "Exactly once" means:
  - Nobody is charged twice or sent the same message twice.
  - No step goes missing unnoticed.
  - **You can show all of that.**

### Name the components and their plane

- **First draw the line:** the **control plane** decides what happens next; the **data plane** does the work. Without it the parts never fall into place.

| Component | Plane | What it does |
|---|---|---|
| **Workflow definition registry** | Control | Holds approved templates: step order, retry and timeout rules, which compensation undoes which step |
| **Durable history store** | System of record | Logs every attempt, signal, state transition, receipt and final outcome |
| **Workflow scheduler** | Control | Derives the next runnable transition **from durable history** and hands it off |
| **Timer service** | Control | Brings a workflow back after a delay, at a deadline or when a human wait ends |
| **Signal/approval gateway** | Control | Takes explicit signals from people or systems and releases the waiting workflow |
| **Compensation engine** | Control | After a terminal failure, runs business actions that undo, as far as they can, the steps already finished |
| **Operations UI** | Control | Live state, who blocks whom, retry history; pause, resume and override controls |
| **Activity task queues** | Data | Buffer the handoff from scheduler decisions to workers |
| **Workers** | Data | Make external calls, apply internal side effects, run local validation |

- **Why the split:** decision-making scales **separately** from side-effect execution. A burst of payment calls adds workers; it doesn't slow the scheduler's decisions about other workflows.

### Follow a request top-down

1. A caller sends an HTTP request carrying an **idempotency key**.
2. The **Workflow API** looks up the permitted template and policy in the **definition registry**.
3. It writes the **opening event** to the durable history store, and may notify the scheduler that a fresh instance can run.
   - If that notification is lost, the scheduler still finds the instance by **scanning history for runnable work**. A lost message **delays** the run but never strands it.
4. The **scheduler** reads durable history and pushes runnable work onto the **activity task queues**.
5. **Workers** pull from the queues and call internal systems A, B and C, the external payment system and the approval/document service.
6. Workers write **results and receipts** into the durable history store.
7. The **timer service** tracks deadlines and wakes workflows. The **signal/approval gateway** passes approvals, rejections and outside-system signals to the scheduler.
8. When finished work must be unwound, the **compensation engine** sends compensations out **through the queues**.
9. The **operations UI** reads the store and scheduler state, so operators can watch, pause, override or resume safely.

<!-- DIAGRAM:walkthrough START -->
```mermaid
flowchart LR
  C[Caller + idempotency key] --> API[Workflow API]
  API --> H[(Durable history store)]
  H --> S[Scheduler]
  S --> Q[Activity task queues]
  Q --> W[Workers]
  W --> X[Payment / approval-document / internal A, B, C]
  W -- results + receipts --> H
  T[Timer service + signal/approval gateway] --> S
  S -- terminal failure --> CE[Compensation engine]
  CE --> Q
  OPS[Operations UI] -. reads .-> H
```
<!-- DIAGRAM:walkthrough END -->

- **The source's architecture figure:** control-plane services decide; queues and workers act on payment, approval/document and internal systems; the history store records every result.

### Give each trust boundary its own policy

- **Three trust boundaries**, each with its own **authentication, authorisation and logging** policy. Merging them into one generic "service layer" loses the differences that matter.

| Boundary | Why it differs |
|---|---|
| **Public or customer-facing API** | Accepts the start request and its idempotency key, but **can't count on the caller retrying with care** |
| **Worker edge** | Outside systems here may **fail, time out or only partly finish** |
| **Human approval path** | Slow, error-prone, and **every decision must be auditable** |

### Give progress exactly one owner

- **Only the durable history store owns canonical progress.**
- **Queues** handle delivery; the truth doesn't live in them.
- **Workers** suggest effects; they hold no truth either.
- **The scheduler** doesn't trust its memory and **rebuilds its view from history each time**.

> **The central consistency rule:** once an event is accepted, recovery runs off the history store's record of it.

### Draw the synchronous edge narrowly

| Synchronous (small) | Asynchronous (most) |
|---|---|
| Validating the start request | Activity dispatch |
| Authentication and permission checks | Approval waits |
| Writing the first history event | Timer wakeups |
| Returning the workflow ID | Retries and compensation |
| Most operations-UI reads | Most downstream calls |

- The boundary keeps the **API quick** while the business process behind it waits for days.
- **Everything synchronous** → a fragile chain of requests that snaps when a human is slow.
- **Everything asynchronous without a solid history model** → nobody can explain what happened; operators lose control.

### Place queues, backpressure, caches and policy deliberately

- **Queues** sit at the seam between scheduling and execution, **not in the state store**. They absorb bursts and stop slow workers holding up the rest.

> **Backpressure** = slowing intake when downstream capacity is full.

- **Backpressure belongs in the scheduler and on queue admission.** If one tenant, partition or dependency backs up, throttle new dispatches so retries can't swamp the fleet.
- **Cache only low-risk, often-read data:** workflow definitions and UI summaries. **A cache must never be the sole home of execution state.**
- **Enforce each policy where its decision is made:**

| Policy | Enforced in |
|---|---|
| Retry limits | The scheduler |
| Approval rules | The signal gateway |
| Permission checks | Ahead of any compensation or manual override |

- **The partitioning key** (tenant ID, workflow ID, or a customer or process key) decides how history and queue load spread.
  - Aim for **fewer hot spots and causal order** where the business needs it, not raw scale alone.
  - When two steps of one instance must never race, pick a key that puts them in the **same partition**.

### Tell four stories with one diagram

- A product owner thinks in invoices and approvals; engineers think in retries, locks and queue depth. **Both must follow the architecture.**

| Story | Carried by |
|---|---|
| **Data** | Caller → history → scheduler and worker → back |
| **Identity** | Authentication, idempotency keys and approval context |
| **State** | Durable history |
| **Failure** | Retries, timers and compensation, **rather than optimism** |

---

## 6. Trace the Happy Path and the Crash After Payment

### The happy path, handoff by handoff

- Time runs top to bottom, actors left to right. **Skip no handoff:** the interviewer should hear control leave the model, reach deterministic services and return.

1. Caller → Workflow API: start a workflow with an **idempotency key**.
2. Workflow API → durable history store: append the **scheduled transition**.
3. Workflow API → scheduler: notify that the instance is runnable.
4. Scheduler → activity task queues: dispatch the activity and **record the attempt**.
5. Queues → worker: deliver the activity.
6. Worker → external system: execute the payment, approval lookup, email or internal change.
7. Worker → durable history store: commit the **completion receipt**.
8. Scheduler → timer or signal gateway: wait on a timer or a human signal; it later **wakes the workflow**.
9. Scheduler → queues: on a **transient failure**, retry per policy.
10. Scheduler → compensation engine: on a **terminal failure after partial completion**, compensate the completed steps; the engine issues and records compensating actions.
11. Scheduler → durable history store: close the workflow with an **audit summary**.

### Read the flow as consistency points

**The same flow as eight numbered guarantees:**

1. An **idempotency key** arrives with the start request, so a retry can't spawn a second business process.
2. The API checks the request, then appends a **scheduled transition** to durable history.
3. The scheduler picks it up, queues an **activity** and logs the attempt.
4. A worker runs the side effect and writes a **completion receipt** to durable history.
5. The workflow enters a **wait state** until a timer fires or a person signals.
6. A transient failure gets a **retry** under policy, not instant escalation.
7. A terminal failure after some steps are done triggers **compensating actions** for those steps.
8. The workflow ends with an **audit summary**: route taken, waits and retries, manual interventions and the final effect.

**Three consistency points hold it together:**

- The request is **durable before** anything downstream changes.
- The side effect **lands before** the workflow reports success.
- The audit summary **comes last**, because it's built from history, not worker memory.

### The failure to rehearse above all others

- **Inject the fault:** the payment goes through and the worker **crashes before writing the receipt**. Trace `o-123`:

1. Caller starts with `start:o-123`; the API records the scheduled transition.
2. Scheduler dispatches the payment activity and logs an attempt; the queue hands it to a worker.
3. Worker sends the charge with **`pay:o-123`**; the payment system reports **success**.
4. **The worker dies** before the completion receipt is written.
5. The scheduler notices no completion arrived or a timeout expired, and **chooses a path from the state on record**.
6. **Transient or recoverable:** the queue redelivers. The redelivered call **reuses `pay:o-123`**, so the provider **returns the existing charge**, and the worker records the receipt.
7. **Terminal after some steps are done:** the compensation engine compensates the finished steps through the queue.
8. The history store closes the workflow with an **audit summary**.

- The charge may have gone through before the worker died, so **"worker lost" must never be read as "business action lost"**.
- **Only the record prevents a double charge.**

> **Soundbite (know it cold):** "The durable history and the completion receipt decide whether to redeliver or compensate; worker memory never does."

---

## 7. Decide Failure Policy Before the Failure

### Start from the uncomfortable question

- **The design review:** security, operations and the customer's admin are in the room. Within minutes: *"The payment went through, then the worker died; now what?"*
- That one injected fault teaches **more than twelve happy-path questions**: it shows the system's real edges.
- **What the orchestration layer protects:** money movement, approval state, customer messages and downstream integrations.
- **From what:** half-finished runs, replays, operator mistakes and hostile access.
- **A design that fails this drill is a best-effort script with a database behind it.**

### Four security controls

- The **threat model comes before failure policy**. It rests on four controls:

| Control | What it means |
|---|---|
| **Authorise starts, signals and repairs at the correct strength** | **Start:** at least permission to read the customer object it will change. **Signals** (approval, rejection, resubmission, cancellation, override): authenticated, limited to the right tenant and instance, checked against the current state machine. **Repairs:** the tightest control, because they can skip the normal sequence and change an effect after it happened. |
| **Keep secrets out of history** | History is how the system remembers, so it's a target. A token, API key, password or full payment artifact stored there can be replayed, exported or shown to operators. Keep **opaque references** only; the worker fetches a **short-lived secret** at execution time from a secret manager or KMS-backed vault, narrowest scope, clear expiry. |
| **Restrict operator mutation paths** | Operators pause, inspect and resume. They **don't rewrite transitions** or quietly mark money as collected. Every manual change goes through a **narrow repair API** (validates input, checks versions, logs the approval). Admin auth, role-based checks, immutable audit logs and state-machine rules guard the same boundary from different sides. |
| **Audit every compensation and manual override** | Reversed payments, voided approvals and hand-repaired CRM records leave a trail: **who, why, which instance, which state version**. The post-incident review then rests on facts. |

> **KMS** = key management service.

### Name how each branch fails

- Say which branches **fail closed, degrade, queue, need a person or may fail open**. Using those words with care is itself a sign of judgement.

| Policy | Steps it applies to |
|---|---|
| **Fail closed** | Approval completion, payment authorisation, repair mutations, and any step that could record a business effect that never happened |
| **Degrade** | Email can fall back to queued sending or a later notice, **if the customer accepts eventual delivery** |
| **Queue** | CRM sync, internal analytics updates and noncritical enrichment wait while a transient outage clears |
| **Human intervention** | Unclear approvals, poison messages that keep failing, policy exceptions code can't settle safely |
| **Fail open, only with extreme caution** | Occasionally a **read-only status view**; never an external side effect that can't be undone |

**Blast radius is a working control:**

- **Partition** every retry queue, dead-letter stream and repair lane by **tenant, region, workflow type and dependency**.
- So a stuck CRM connector **can't block document approvals for unrelated tenants**.
- A regional outage must not spill across a region line unless **both the customer contract and the data policy** allow it.

> **Dead-letter stream** = holds items that keep failing, so they stop blocking the queue and wait for inspection.

### Five drills, each with detect, contain, recover and prevent

#### Drill 1: the worker crashes after payment succeeds

| Phase | Action |
|---|---|
| **Detect** | The lease expires, heartbeats stop or the orchestrator's timeout fires |
| **Contain** | **Never send the charge a second time** |
| **Recover** | Replay the history, see the charge step finished, continue at the **first unfinished step** |
| **Prevent** | An idempotency key on the payment request; durable history writes the **intent before the call** and the **completion once the acknowledgement arrives** |

- **A lease expiry presumes the worker is dead but doesn't prove it.**
  - A slow worker can still complete the charge after redelivery starts.
  - So the payment key must protect **concurrent calls** as well as later retries.
  - **Stripe** answers a second same-key request that arrives while the first is still executing with a **conflict** and saves nothing; the worker retries later.
- **The source's figure:** lease timeout → replay without reissuing the charge → check the recorded payment → transient loss continues from the next unfinished step; terminal failure triggers a refund.
- **This drill matters most.** Security and operations inject the crash; you show how the system **limits damage and keeps the evidence**, not how you'd scramble.
- A lost worker is not a lost business action. Tie detect, contain, recover and prevent back to **durable history every time**.

#### Drill 2: email succeeds but the CRM update fails

| Phase | Action |
|---|---|
| **Detect** | Track side effects **per step, not per job**. The email worker may report success while the CRM update times out or returns a permanent error. |
| **Contain** | The workflow **doesn't claim full success**; it moves to a state that can be compensated or repaired |
| **Recover** | Retry the CRM call idempotently, hand it to dead-letter handling, or open a **manual reconciliation task** when a person must validate the record |
| **Prevent** | A status for each step, explicit correlation IDs, and a policy that **workflow state is authoritative and notifications are not** |

#### Drill 3: approval waits seven days

- In orchestration **a long wait is ordinary**: durable timers, visible state and a way to deal with stale instances.

| Phase | Action |
|---|---|
| **Detect** | **No failure alarm fires.** A timeout threshold routes the instance to the queue that should act on it. |
| **Contain** | Don't burn worker capacity on polling that never ends |
| **Recover** | By policy: **send the reminder again, escalate to a manager or let the request expire** |
| **Prevent** | Waiting is a **first-class state**, not an improvised sleep loop |

#### Drill 4: the definition changes while instances run

- Treat it as **versioning**, not only deployment.

| Phase | Action |
|---|---|
| **Detect** | The runtime notices the **definition hash or version** doesn't match |
| **Contain** | Each old instance keeps running on **the version it began with**, unless an explicit migration path exists |
| **Recover** | Route steps by version so old instances stay forward compatible, or run a **controlled, tested and audited migration** |
| **Prevent** | Each durable instance **stores its definition version**; each deployment publishes a compatible contract or declares a deliberate break |

#### Drill 5: an external API never answers

- **Four mechanisms:** bounded timeouts, retries that back off, a **circuit breaker**, and a route to dead-letter handling or escalation.

> **Circuit breaker** = stops calling a failing dependency for a while after repeated errors.

| Phase | Action |
|---|---|
| **Detect** | No progress inside a known limit |
| **Contain** | Stop hammering the dependency and **shield the worker pool** |
| **Recover** | A scheduled retry, a fallback queue, or a person stepping in when the downstream system stays down for long |
| **Prevent** | A **time bound on every dependency call**; policy treats transient and permanent failures differently |

### Have the evidence ready

**Before go-live, be able to answer:**

- [ ] Who may start a workflow?
- [ ] How does someone request a repair, and who signs it off?
- [ ] Where do compensation logs live?
- [ ] How is a replay explained to support?
- [ ] How do you **prove a crash didn't cause a duplicate payment**?

- Make the evidence **searchable by tenant and workflow ID**, kept as long as the customer's policy and jurisdiction require.

**Observability:**

- Trace each transition with **correlation IDs**.
- Emit counters for **retries, compensations, dead-letter items and manual overrides**.
- **Alert when requested, completed and compensated step counts drift apart.**
- Beyond "something is broken", know **which tenant, which dependency and which failure policy** is absorbing the impact right now.

### Answer the trade-off pushes

- Each push changes a dial and has a cost you should name:

| Push | Dial | Cost |
|---|---|---|
| **Faster recovery** | Automate more compensations | Higher chance an automated undo gets it wrong |
| **Stronger correctness** | Fail closed more often | Deeper queues and more work for people |
| **Many tenants** | Sharper blast-radius boundaries, tighter operator permissions | Not stated as a cost in the source |

- An FDE is accountable for **safe rollout, support and incident response**, not only the happy path.
- A good answer keeps the business effect safe, **preserves evidence for the postmortem** and moves the workflow forward **without repeating any irreversible action**.

---

## 8. Release One Workflow Behind Evidence

### Model one workflow, not the platform

- The prototype runs; the customer asks when they can rely on it. The conversation becomes a **delivery plan** with measurable gates, a named owner per step and a route into support.
- **Model a single workflow explicitly:** document approval → payment → email → the three internal updates.
- That slice shows whether business effects **survive retries, pauses and crashes**, and is small enough to reason through every transition.
- **The aim is learning, not breadth.** Confirm:
  - The definition holds steady.
  - Anyone can inspect the state model.
  - The team can say what happens when a worker dies **after the card is charged but before the email goes out**.
- Naming that first workflow signals **MVP thinking** and a staged rollout instead of one risky launch.

### Make determinism and crash recovery the first gate

**Test two things before any traffic grows:**

1. **Replay determinism:** feed a recorded history back through the engine; every decision must come out the same.
   - Only possible if workflow code is **deterministic**: it takes time, random values and activity results **from history**, never from the wall clock, a random generator or a direct network call inside the workflow.
2. **Crash recovery:** kill workers mid-run, bring them back, check the engine resumes from durable state **without blindly firing side effects again**.

> **Spoken answer (source's gate):** "I won't promote this until we can replay a run from its history, recover from a worker crash, and show that no irreversible effect happens twice."

- Replay and crash recovery **first**, ahead of operator tooling and wider release, marks a seasoned plan. A weaker answer promises to **"add monitoring later"**.

### Give operators visibility before widening scope

- With recovery proven: dashboards, logs, traces and admin screens.
- **Support should answer three things fast:** what's in flight, what has stalled, what needs a human.
- **Workflow-level state in the business's words:** pending approval, payment authorised, compensation pending, completed.
- **Beside it, activity signals:** retry counts, timeouts, failed workers, queue depth and downstream latency.
- **Link the two** so a user complaint leads straight to the failed step.
- **A good dashboard reads like the business story, left to right:** request received → approval pending → payment authorised → internal systems updated → email sent → run closed.
- Triage gets faster, the customer sees **no black box**, and visibility becomes part of what they buy.

### Version workflows instead of mutating them

- Ship changes as a **new workflow version**. **Never edit running executions in place.**
- A run may wait days; swap its logic while it waits and old and new instances behave differently.
- **With versions:**
  - A run keeps the rules it began with.
  - New runs get the new logic.
  - During an incident, operators know **which history applies**.
- Customers trust the platform once **changes ship predictably**.

### Score the rollout on six layers

- Strong candidates don't squash every number into "the system is up". Each layer has its own **data source, owner and alert**.

| Layer | Metric | Data source | Owner | Alert when |
|---|---|---|---|---|
| **Technical health** | Workflow completion time: start to terminal state | Orchestration history and timer records | Platform team | p95, or a customer-agreed threshold, moves well above baseline |
| **Technical health** | Activity retry rate: retries over total attempts | Worker and scheduler telemetry | Worker-runtime owner | A sudden spike, or a rate that stays high over a rolling window |
| **Technical health** | Stuck workflow age: how long the oldest non-terminal run has waited past expected | Durable state and queue inspection | Operations | Any run passes the maximum acceptable age |
| **Model quality** | Replay determinism pass rate: sampled histories giving identical decisions on replay | Replay test jobs and history checks | Workflow-runtime engineering | Drops under the release gate, because **nondeterminism can break the whole model** |
| **Model quality** | State-transition validation failures caught by tests, canaries or runtime guards | Engine validation and canary telemetry | Platform team | Any persistent rise: the model or versioning rules may have drifted |
| **Model quality** | Schema or definition compatibility failures: changes old or new runs can't load | Versioning checks and deploy-time validation | Release engineering | Any failure in staging or canary |
| **Reliability and correctness** | Duplicate effect count: effects caught happening twice | Idempotency logs, downstream receipts, reconciliation jobs | Workflow platform and integration owner | **Any confirmed rise**, because even a handful is costly |
| **Reliability and correctness** | Compensation rate: share of runs taking a compensating action | Workflow history | Product and operations | An unexpected climb: a bad release or brittle dependency |
| **Operational burden** | Manual repair count: runs needing a person | Operator actions and support tickets | Support operations | Outgrows team capacity or climbs release over release |
| **Adoption** | Workflows real customers start, share of teams migrated, operator log-ins to visibility tools | Product usage | Not named in the source | Not specified |
| **Business outcome** | Fewer failed approvals, shorter payment-to-email gap, fewer escalations, shorter end-to-end cycle | Business reporting | Not named in the source | Not specified |

> **p95** = the value 95% of runs fall within.

- **"Model quality" means the orchestration model itself:** whether the definition, replay behaviour and state transitions still match the business logic. **Not an AI model.**
- **Adoption matters:** an elegant platform nobody trusts has failed as a product.
- Technical health says the machine works; **business outcomes say the customer gains from it**.

### Phase the rollout with owners and rollback triggers

| Phase | Owner | Exit criteria | Rollback trigger |
|---|---|---|---|
| **1. Model one workflow explicitly** | A platform engineer with product or a customer design partner | The definition has settled, each transition is written down, everyone agrees on the business effect | The workflow can't be modelled cleanly, or the customer disputes what success means |
| **2. Test replay determinism and crashes** | Platform engineering with QA (quality assurance) or release engineering | Crash-recovery tests pass, replays are stable, failure drills show **no duplicated side effects** | Some crash path repeats an irreversible action with no idempotency guard |
| **3. Add operator visibility** | Operations with the orchestration team | Operators find stalled work, explain its state and carry out approved repairs from written runbooks | Support can't diagnose an incident without pulling in engineering |
| **4. Migrate workflows by version** | Platform owner and release manager | Old and new versions run side by side, migration rules are written down, **no in-flight run is rewritten** | A versioned migration gives inconsistent results or blocks recovery |

- **A real go/no-go gate never asks whether the code compiles.** It asks:
  - [ ] Can support run it?
  - [ ] Can we execute the rollback?
  - [ ] Can the customer live with the remaining risk?

### Decide what is core, adapter, configuration or shared

- **The core engine shouldn't hold everything.**

| Layer | What goes there | Why |
|---|---|---|
| **Core product** | Durable workflow state, retry policy, compensation orchestration, replay, versioning, building blocks of operator visibility | Reusable behaviours the platform should own |
| **Adapters** | Payment gateway, email providers, document systems, the three internal systems | Each behind its own interface, because they **differ between customers and environments** |
| **Configuration** | Retry budgets, timeout windows, approval routing, escalation thresholds, per-tenant visibility | Change more often than code, so adjusting them must be safe |
| **Shared services** | Identity, audit logging, metrics export, notification plumbing where a standard exists | Reuse cuts duplication **only if ownership lines and support commitments stay intact** |

- **Product judgement:** extract reusable value from the pilot rather than building a bespoke engine for one customer.

### Train operators and own the risks

**Production readiness means trained people and written guidance.** The runbook covers:

- A worker crash after payment.
- An outside call timing out during approval.
- An upstream system sending the **same callback twice**.
- A run waiting on a human reply.

- The docs explain how to **read state**, when and how to **escalate**, and which compensations an operator may **safely trigger by hand**.
- **Teach through scenarios:** a stalled run, a clean replay and a rollback decision.
- **If operators can't explain a workflow from the dashboard and runbook, it's not ready for wide use.**

**The owned risk register (short, so rollout doesn't drift into wishful thinking):**

| Risk | Owner | Mitigation | Trigger |
|---|---|---|---|
| **Worker crash after payment succeeds** | Platform engineering | Idempotency keys, durable state, replay tests; history and the completion receipt decide redelivery or compensation | A payment event with **no terminal workflow record** |
| **Replay nondeterminism** | Workflow-runtime team | Deterministic APIs and history-driven replay tests | A replayed decision differs from the recorded one |
| **Operator overload** | Operations | Dashboards, runbooks and tuned alerts | The manual repair count keeps rising |
| **Version migration error** | Release manager | Version gating and a canary rollout | Old and new runs reach different outcomes |

**The rollout story, in order:**

**prove one workflow end to end → check replay and crash recovery → give operators visibility → migrate by version behind a canary and a rollback plan**

- **Watch six numbers throughout:** completion time, retries, stuck age, duplicated effects, compensations and manual repairs.
- **Don't call it a success** until customers use it, the business process improves and support runs it **without heroics**.
- **The measurable impact:** each business effect exactly once, visible state, compensated failures, recovery under control and manual work falling. Approval, payment, email and internal updates run as **one dependable service** instead of a chain of brittle scripts.

---

## Quick Recall: Lines to Say in the Interview

- "Apply each business effect exactly once, keep its state visible, and compensate when a step fails."
- "About 1,157 activities a second on average, but I plan peaks at 3x to 10x and at least double the observed peak."
- "The workflow points at the payload; it never becomes it."
- "The control plane decides, the data plane acts, and only the history store owns progress."
- "Backoff never stands in for a business-level reversal."
- "A lost worker is not a lost charge: the redelivered call reuses `pay:o-123` and the provider returns the existing charge."
- "Fail closed on approval, payment and repairs; email degrades, CRM sync queues."
- "I won't promote this until we can replay a run from its history, recover from a worker crash, and show no irreversible effect happens twice."
