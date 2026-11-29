# Enterprise Chatbot Platform — Design Walkthrough (Interview Format)

> **The goal:** a governed chat platform staff choose over the free tool, where every turn is re-authorised, retrieval obeys the asker's live permissions, output is scanned and every turn is audited.

## 30-Second Cheat Sheet

- **Frame the result:** cut measured consumer-AI egress by **80% within two quarters** while weekly active use reaches **50%**. A launch date is not success.
- **Raise build versus buy yourself.** The usual answer is a hybrid: **buy the model, build** orchestration, connectors and governance.
- **Size on open streams, not QPS:** **40 turns/s × 20 s = 800 concurrent streams** (Little's Law). Provider **TPM** binds first, at **~5.8M tokens/min**.
- **Adoption hangs on TTFT:** p95 **under 1.0 s**, p99 **under 2.0 s**.
- **Coherence rule:** identity at the session, **re-checked every turn**. Nothing enters the context window until it has passed policy and landed in audit. **One path into the prompt.**
- **Effective scope = assistant scope ∩ viewer's live permissions.** A scope caps access and never grants it.
- **Every isolation layer fails closed.** If the audit write fails, the turn fails.
- **Roll out by risk class:** Alpha → Beta → GA → Assistants, each phase adding **one new kind of risk**, each gate a **measurement**.

> **Opening line (source's two-minute opening):** "The goal is to move AI usage off consumer tools and onto a governed platform, without losing what drew people there. I hold two bars. Nothing leaves our boundary unless an agreement we control covers it. And the time to first token roughly matches the free tools. First I'd clarify where the model comes from, the first systems to ground in, how long we keep conversations and who can read them, whether staff can publish assistants, and why we can't just buy. My default is a thin orchestration layer we own over a commercial API, with permission-filtered retrieval and a provider abstraction. Success means shadow-AI traffic falls and weekly active use climbs. A launch date is not success."

---

## 1. Frame the Result, Not the Feature

- **The prompt:** "build us our own ChatGPT".
- **Weak opening:** lists parts ("React frontend, vector DB, LLM gateway") and never says what they're for.
- **Strong opening:** names the **business result** and the **two bars** in the first breath. That tension separates this case from a chat clone.

### Three facts that make the case unusual

1. **The competitor is free**, needs no setup and already sits on every employee's phone.
2. **The outcome has a measurable baseline:** the proxy logs already record consumer-AI egress.
3. **The design centres on the context assembler**, where permissions, cost, safety and quality meet.

### Who is in the room

| Person | Their version of the problem |
|---|---|
| **CIO** | "Last month 6,400 employees reached consumer AI domains. We need one of our own." |
| **General Counsel** | Proof that deal documents never reach a third party's training set, and a way to produce one person's history when legal process requires it |
| **Internal Comms** | The previous chatbot drew **400 users who each came once**. If ours is worse than free, people stay with free. |
| **Platform lead** | What do **40,000 seats** cost each month, and who pays? |
| **AI lead** | Plain chat is the easy part. The hard part is **grounding in internal systems within each person's permissions**. |

- **The feature** is a ChatGPT clone.
- **The business result** is to close a data-leak risk nobody can see **and** deliver a real productivity gain. Both must hold.

**Stakeholders, what each judges, and what happens if ignored:**

| Stakeholder | Judges on | Fails if ignored |
|---|---|---|
| **Employees** | Whether it helps within **90 seconds** | A governed tool that sits unused |
| **Security / legal / compliance** | Evidence on egress, retention and discoverability | The pilot stalls before production |
| **Department admins / power users** | Whether they can build and share assistants | The platform team turns into a ticket queue |
| **Platform operators** | A single fleet they can operate that outlives any one vendor | Cannot be run at 40k |
| **Finance** | A cost per employee per month they can defend | An unplanned budget review by **month four** |

- **Jobs employees bring:** summarise, draft, explain and find.
- A model already handles the first three.
- **Finding** (grounding answers in company systems within each person's permissions) is where the engineering effort goes.

### A testable outcome

- **The source's target:** cut measured consumer-AI egress by **80% within two quarters** while weekly active use reaches **50%** of eligible staff.
- **Why it holds up:** neither a lockdown nor an ungoverned launch can meet it.
  - A **lockdown** keeps egress high because staff route around it.
  - An **ungoverned launch** may get usage but leaves the leak in place.
  - Only a design that satisfies **both bars** passes.
- **The baseline already sits in the proxy logs**, which is rare. Most AI projects never settle whether they worked.
- **The single metric that counts:** consumer-AI egress volume.
- **Weekly active use matters** because adoption is how the safety outcome appears.

> **Soundbite:** "Success means shadow-AI traffic falls and weekly active use climbs. A launch date is not success."

---

## 2. Ask the Questions That Change the Architecture

- Discovery is useful only when an answer **changes what we build**. Six questions do that:

1. **Model sourcing.** A commercial API, our own hosted model, or a mix split by data classification?
2. **Grounding scope.** Plain chat on day one, or company systems too? If systems, which three lead?
3. **Retention and discovery.** How long do we keep conversations, and who may read someone else's, through what process?
4. **Assistant publishing.** May any employee publish an assistant, or does publishing need approval?
5. **Identity and residency.** Is SSO the only login? Regional deployments? Does a **works council** limit usage telemetry?
6. **Build versus buy.** What exactly stops us licensing a vendor's enterprise tier?

> **Works council** = an elected employee body that, in several European countries, must approve systems able to monitor staff.

- **Many candidates skip the sixth question.** Raise it yourself, before the interviewer does.
- It's one of the strongest discovery signals here, and **sometimes the honest answer is to buy**.

**Each question and the decision it controls:**

| Question | What it decides |
|---|---|
| **Model sourcing and data-processing terms** | Weeks of thin orchestration, or quarters spent also running a GPU fleet. Also whether the hot path needs a classification gate. |
| **Grounding scope, and are ACLs query-time resolvable?** | A single index versus federated connectors; pre-filter, post-filter or both. A source whose ACLs we can't resolve waits for phase two, however keen its sponsor. |
| **Retention, legal hold, eDiscovery** | The conversation store, a deletion pipeline, the audit schema, and an admin surface that is **audited too** |
| **Assistant publishing** | A chat app or a platform. A platform brings the harder authorisation problem: scope must stay within the **viewer's** permissions, not the creator's. |
| **Identity, regions, workforce rules** | The deployment topology. In some jurisdictions, such as **Germany and the Netherlands**, the works council must approve per-employee telemetry before engineering even starts. |
| **Build vs. buy** | Sometimes the honest answer is "buy", and the FDE who says so serves the customer well |

> **Query-time resolvable** = we can ask the source system, at the moment of a question, whether this person may open this document. A source that only exposes permissions in a **nightly export** can't meet the safety goal, so it waits.

> **eDiscovery** = the legal process of finding and producing records. **Legal hold** = an order that stops records being deleted while a matter is open.

### Walk the question tree aloud

- The tree turns the discovery list into branches. A **two-minute exercise** worth practising aloud.
- Source figure 2: four questions, each branch naming the design consequence.

| Question | Answer | Design consequence |
|---|---|---|
| **Can prompts leave our boundary?** | No | Self-host, plan GPUs, accept a lower quality bar and a longer timeline |
| | Yes | Thin orchestration, delivered in weeks |
| | It depends | A classifier in the hot path and two backends |
| **Do we ground on day one?** | No | Launch plain chat within **six weeks** and measure demand |
| | Yes | Name the three sources and check their ACLs resolve at query time |
| **Who may publish assistants?** | Nobody | A simpler build |
| | Anyone | Publish review, re-authorisation at view time and a deprecation lifecycle |
| **What is wrong with buying?** | Nothing specific | Recommend buying |
| | A concrete constraint | That constraint becomes the centre of the design |

### State the assumptions aloud

When the customer hasn't answered yet, write assumptions where everyone can see them:

- **Internal-confidential** data may go to a commercial API that has a **zero-retention agreement**. **Restricted** data may not.
- **Identity** comes only from corporate SSO.
- **Grounding starts with three systems:** the intranet, the HR policy library and the engineering wiki.
- **Each conversation belongs to its employee**, yet stays discoverable under legal hold.

**If the interviewer won't answer:** pick a default, give the reason, name the cost of being wrong and invite a correction.

> **Spoken answer (source's example):** "I'll assume a commercial API on zero-retention terms, because it reaches the adoption bar fastest. Behind a provider abstraction, 'it's self-hosted after all' means only the capacity plan and a single adapter change. The architecture holds. If you want self-hosted, tell me and I'll change the order."

---

## 3. Turn the Scope Into Requirements and Exclusions

- **The trap is believing the scope.** The product we're told to copy took years and spans chat, memory, retrieval, voice, images, code execution and a marketplace.
- Sort everything into **four buckets:** functional, non-functional, explicit exclusions and hard constraints.
- **Lean hard on the exclusions.** Naming early what we won't build reads as strength, not timidity.

### Functional requirements

**Must have:**

- **Authenticated streaming chat** with titles, history, branching and regeneration.
- **Permission-aware retrieval** that returns only documents the employee could already open, each with a citation.
- **Model routing through a provider abstraction**, so an outage or a deprecated model never forces a rewrite.
- **Policy checks on input and output**, covering both directions of each model call.
- **Retention, legal hold and admin discovery**, with each admin read written to the audit log.
- **Usage metering and per-user quotas**, so every cost has an owner and a runaway script hits a ceiling.

**Should have:** custom assistants with their own instructions, tools and data, **governed when published and re-authorised whenever viewed**.

**Could have:** an assistant marketplace, memory across conversations, images and voice.

### Safety goals stated as behaviour

- A safety goal is useful only when **a test can fail it**. The source states four:

| Safety goal | What it means |
|---|---|
| **No retrieval above the caller's access level** | Nothing from a document the caller can't open may surface: not a chunk, title, snippet, citation or cached answer, **shared conversations included** |
| **No uncontrolled egress** | Every permitted destination is listed, and the system **enforces** the list rather than trusting habit |
| **A complete audit that reveals tampering** | It must answer "who saw what, and when" |
| **Capped spend per user** | A hard ceiling stops any account before it burns an unlimited budget |

### What the MVP leaves out

The **MVP** (minimum viable product) excludes five things, each for a stated reason:

| Exclusion | Why |
|---|---|
| **Writes to systems of record** | The MVP reads and drafts. Agentic writes need a risk review of their own. |
| **Fine-tuning on company data** | We ground through retrieval, not model weights. **No line calms Legal more.** |
| **Voice, images and a code execution sandbox** | Each is a product in its own right |
| **Outside or customer access** | Only employees signed in through SSO |
| **Long-term memory across conversations** | Needs a privacy consultation first |

### Trace each requirement to an owner

- A requirement **without an owning component and an enforcement point is a wish.**

| Requirement | Owning component | Enforcement point |
|---|---|---|
| **Authenticated streaming chat** | Conversation service + streaming relay | The gateway validates the session on every turn |
| **Permission-aware retrieval** | Retrieval service + connector ACL resolvers | Filtered at query time, **checked again when the citation renders** |
| **Model routing and failover** | Model router + provider adapters | Each turn records its route decision |
| **Input/output policy** | Policy & DLP layer | A scan before dispatch; a scan over the streamed output |
| **Retention, hold, discovery** | Conversation store + retention worker + admin console | Each conversation carries a retention class; a hold stops deletion |
| **Custom assistants** | Assistant registry | Review at publish; scope intersection at view time |
| **Usage accounting** | Usage/quota service | An admission check before the model call goes out |
| **Audit completeness** | Audit pipeline | An append-only write for every turn and every admin read |

- **Permission-aware retrieval is enforced twice:** when chunks are filtered at query time, and again when a citation renders.
- **Why the second check:** in shared conversations, the person reading isn't the person who asked.

---

## 4. Size on Open Streams, Tokens and Quotas

- **Enterprise chat traffic is lumpy:** a sharp spike from **8:30 to 10:00**, a lunch dip, a smaller afternoon peak, near silence overnight.
- Plan for **average, peak, growth and skew.**
  - **Growth headroom** matters because adoption is the goal.
  - **Skew** comes from power users and scripts.

### From employees to turns a second

> **Caveat:** these are assumptions, not measurements.

- **40,000** employees, of whom **12,000** are daily active users (**DAU**).
- Each runs **8 conversations a day × 6 turns** = **48 turns a day**.

1. 12,000 users × 48 turns = **576,000 turns a day**.
2. Over a **10-hour** working day: **57,600 an hour** ≈ **16 turns a second**.
3. Assumed morning peak **2.5×** higher → about **40 turns a second**.

### The number that sizes the system

- **Request rate hides what streaming costs.**

| Traffic | Rate | Hold time | Open at once |
|---|---|---|---|
| **REST call** | 40 requests/s | **50 ms** each | About **2** |
| **Chat stream** | 40 turns/s | Assumed **20 seconds** each | **800** |

> **Little's Law:** concurrent streams = arrival rate × hold time = **40 × 20 = 800**.

- **800 sizes:** the relay tier, the load balancer's connection limits, the provider's concurrency quota and the deployment strategy.

**Long-lived streams break several defaults:**

- **Autoscaling on request count** and **naive round-robin balancing** both assume short requests.
- **Idle proxies close a silent stream** after **60 seconds**, for example during a slow tool call.
  - nginx's `proxy_read_timeout` and the AWS Application Load Balancer's idle timeout **both default to 60 seconds**.
  - **Heartbeat events** keep the connection alive.
- **A rolling restart that severs 800 open streams** is a failure users see, so **deploys must drain connections**.

> **Soundbite:** open the sizing with **800 concurrent streams**, not raw **QPS** (queries per second). Interviewers notice when Little's Law replaces plain request-rate arithmetic.

### Tokens, and the limit that binds first

- **Peak:** 40 turns/s × an assumed **2,400 tokens a turn** = **96,000 tokens a second** ≈ **5.8 million tokens a minute**.
- At this scale the **provider's quota binds first**, before any of our servers.
  - Set in tokens per minute (**TPM**) and requests per minute (**RPM**).
  - **That limit lives in a contract, not a cluster.**

**When the quota falls short:**

- Buy a higher tier.
- Spread load across several deployments or regions.
- Move low-value traffic to a smaller model during the peak.

**Leave spare capacity for:**

- Growth
- **Retry storms** that arrive just when capacity is short
- **One provider taking all load** during failover
- Draining during deploys
- The surge after an **all-hands demo**

### Quotas as control surfaces

- Quotas aren't only billing. **Each one controls a behaviour:**

| Quota | What it controls |
|---|---|
| **Token quota per user** | Limits spend and boxes in scripted or compromised accounts |
| **Concurrency cap per user** | A person needs **one or two** streams. **Fifty means a script.** |
| **Budget per department** | Cost lands on a cost centre; an overspending team shows up before the invoice |
| **Burst allowance** | A genuine heavy session shouldn't be throttled into a poor experience |
| **Priority classes** | When capacity is short, interactive turns beat background jobs |

- **The tension is the two bars again:**
  - **Too tight:** people hit artificial walls, return to the consumer tool, and the project fails.
  - **Too loose:** one script spends the quarter's budget.

### Service level objectives

> **SLO** (service level objective) = the target a measured indicator must meet. **p95** = the time within which 95% of turns start streaming.

- **Adoption hangs on TTFT, not total latency.**
- **Source's rule of thumb:** words on screen within **700 ms** feel quick even when the full answer takes **25 seconds**. A **4-second** spinner feels broken.
- **Targets:** **p95 TTFT under 1.0 s**, **p99 under 2.0 s**.

| Indicator | What to watch |
|---|---|
| **Turn completion rate** | A turn whose stream stops at **80%** has failed. Many teams log it as an **HTTP 200** success, which hides the failure. |
| **Quality** | Regeneration rate (people rarely regenerate a good answer), thumbs-down rate, citation clicks, sampled groundedness |
| **Permission-filter correctness** | A **hard gate with zero tolerance**, not a quality score |
| **Cost** | Spend per turn and per active user per month, plus how often the cached prefix hits |

- **Give each task class its own target:**
  - **Drafting** needs a fast TTFT.
  - **A policy lookup** needs a fast total time, because nobody can act on half an answer.

### What changes at full adoption

> **Caveat:** none of these figures is measured. The table scales the working assumptions up.

| Assumption | Now | Full adoption |
|---|---|---|
| **Daily active** | 12,000 | 32,000 |
| **Turns per user/day** | 48 | ~144 (assumed: about 3× heavier use) |
| **Turns/day** | 576,000 | ~4,600,000 |
| **Peak turns/sec** | 40 | ~320 |
| **Concurrent streams** | ~800 | ~6,400 |
| **Peak tokens/min** | ~5.8M | ~46M |
| **Binding constraint** | Provider TPM | Provider TPM **and** relay connection limits |
| **Cost strategy** | Compaction + caching | Add model tiering by task; perhaps self-host the bulk classes |

- **Same arithmetic:** 32,000 × 144 ≈ **4.6 million turns** → at the same peak factor ≈ **320 turns/s** and **6,400 open streams**.
- **What breaks first:** the single gateway to a single provider.
- So **routing across deployments must exist before full adoption.** Build it early; adding it during an incident costs **a quarter**.

### Decide the recovery bar before the happy path

- **The likeliest outage sits upstream**, at the model provider, outside our control. Decide the response now:

- **Fail over to a second provider.** Counts only if its answer quality was **tested in advance, not live**.
- **Degrade to a smaller model with a clear label.** A labelled weaker answer beats an error.
- **Shed background work** so interactive users keep capacity.
- **Always preserve the message the user typed.** The cheapest reliability win, and teams often forget it.
- **Set separate recovery targets per store:**

| Store | RPO | Why |
|---|---|---|
| **Conversation store** | Close to **zero** | It holds people's work |
| **Retrieval index** | **Hours** | A stale index lowers quality but loses nothing |

> **RPO** (recovery point objective) = how much recent data we can afford to lose.

- The cost side of sizing (why history makes input grow quadratically, and the per-user cost) is in the deep dive **Context budget and unit economics**.

---

## 5. Build the Architecture in Dependency Order

**Write the coherence rule before drawing anything:**

> The session establishes identity and every turn re-checks it. Nothing enters the context window until it has passed policy and landed in audit. **The prompt has no side door:** history, retrieved chunks, attachments and assistant instructions all take one path.

- Every later component is checked against the rule.
- **If a box lets text reach the prompt without passing policy, the diagram is wrong.**

### Order components by what each depends on

Each step exists because the next one needs it:

1. **Identity and session:** sign-in through corporate SSO, a short-lived token and device binding.
2. **Conversation authorisation:** on **every turn**, since people share and revoke access between turns.
3. **Input policy:** scan and classify the message and attachments **before anything leaves**.
4. **Context assembly:** compacted history, the assistant definition, the system prompt and permission-filtered retrieval, assembled within budget and **ordered for the cache**.
5. **Model routing:** choose the model from live health, cost policy, the data's classification and the task class.
6. **Provider adapter:** translate to the vendor's API and normalise the returning stream.
7. **Streaming relay and output policy:** pass tokens on while scanning a sliding buffer, with the ability to **stop mid-flight**.
8. **Persistence:** write the turn **idempotently**, with citations, token counts and route decision.
9. **Audit and usage:** append a record and update the quota ledger.

**Why this order:**

- **Assembly reads data**, so authorisation comes first.
- **Dispatch is egress**, so policy comes first.
- **Routing waits for classification**, which may rule out a destination.
- **Audit trails the action**, but closely enough to be trusted.

### What each component owns

> **Data plane** = handles each turn. **Control plane** = manages configuration and policy.

| Component | Responsibility | Trust boundary | Plane |
|---|---|---|---|
| **Client** | Shows the stream and keeps a draft; **holds no authority** | Untrusted user | Edge |
| **Gateway + session** | Checks the SSO token; admits and shapes traffic | Corporate network → platform | Data |
| **Conversation service** | Owns conversation and message state; authorises each turn | Application authority | Data |
| **Policy & DLP** | Classifies input, scans streamed output, blocks or redacts | Egress control | Data + control policy |
| **Context assembler** | Builds the prompt within budget; **the riskiest boundary in the system** | Prompt construction | Data |
| **Retrieval + connectors** | Fetches only candidates the caller's live permissions allow | Source-system access | Data |
| **Assistant registry** | Stores, versions and governs assistant definitions and scopes | Publishing / delegation | Control |
| **Model router** | Picks provider, deployment and model by class, cost and health | Vendor selection | Control + data hooks |
| **Provider adapters** | Hide vendor API differences; handle retries and timeouts | External vendor | Data |
| **Streaming relay** | Keeps long-lived connections open; handles aborts mid-stream | Connection management | Data |
| **Conversation store** | Keeps conversations under their retention class | Storage and retention | Data |
| **Attachment store + scanner** | Holds uploads, scans them for malware, extracts text | Untrusted content | Data |
| **Usage & quota** | Counts tokens and enforces limits | Shared-resource governance | Control |
| **Audit pipeline** | Keeps an append-only record, admin reads included | Compliance evidence | Data |
| **Admin console** | Runs legal hold, retention, discovery and assistant review | Privileged administrative | Control |

### The happy path, then the failures

**One turn through the architecture:**

1. **Authenticate** through SSO; the gateway adds a verified principal.
2. **Authorise this conversation now**, not from a cache filled at session start.
3. **Scan the input.** A restricted classification can block the turn or reroute it.
4. **Pre-check quota** before spending anything: remaining budget and open streams.
5. **Assemble:** pin the head, compact history, filter retrieval by permission, put the cacheable prefix first. **Then admit on the assembled input size**, because retrieval-heavy turns cost the most.
6. **Route** to a model and deployment by class, cost and health.
7. **Dispatch and stream.** Tokens flow while the output scanner reads a sliding buffer.
8. **Finalise:** save the turn with citations, tokens and route; update usage; emit audit.
9. **Recover:** if the stream fails midway, mark the turn failed, **keep the user's message**, offer a retry or a fallback model.

<!-- DIAGRAM:walkthrough START -->
```mermaid
flowchart LR
  C[Client] --> G[Gateway + SSO session]
  G --> CS[Conversation service: per-turn authorisation]
  CS --> P[Policy and DLP input scan]
  P --> A[Context assembler]
  A --> R[Retrieval + connectors, permission-filtered]
  A --> MR[Model router]
  MR --> PA[Provider adapters]
  PA --> PR[Providers: primary, secondary, self-hosted]
  PA --> SR[Streaming relay + sliding-window output scan]
  SR --> ST[Conversation store]
  SR --> AU[Audit pipeline, append only]
  SR --> Q[Usage and quota]
```
<!-- DIAGRAM:walkthrough END -->

**The architecture figure (source figure 3)** draws the turn path from client to providers, with the stores, audit and quota services it writes to, and three failure overlays:

| Overlay | What happens |
|---|---|
| **Overlay 1** | A restricted class is blocked or rerouted, and **the block is audited**. "We stopped it" counts as evidence only once it's recorded. |
| **Overlay 2** | **Drop the chunk whenever the ACL resolver fails.** An ACL service outage must never widen access. |
| **Overlay 3** | If the provider fails, fall back to a **labelled smaller model**, never an error page. |

**The sequence figure (source figure 4)** shows the same turn in time order:

- **Happy path:** token arrives at the gateway → conversation service authorises → policy allows the message as internal-confidential → quota admits → assembler retrieves chunks the caller may already open → router picks the primary provider → tokens stream through the output scanner → turn, citations, route and tokens are persisted and audited.

| Failure | Trigger | Response |
|---|---|---|
| **Failure A** | Output scanner finds a violation in the buffered window | Relay **halts the stream**, replaces the tail, shows a notice, audits that partial output was suppressed, with the reason |
| **Failure B** | Provider returns **429, 5xx** or timeouts | Router **fails over** to a secondary or smaller model; stream resumes **labelled as a fallback**; audit records the route change, the reason and that the message was preserved |

### Who owns which state

- **The client holds no authority.** Let a client pick its model or its assistant scope and you open a route to privilege escalation.
- **Message state belongs to the conversation service.** The relay passes it each finished turn. The admin console goes **through** it, never around it.
- **The assistant registry owns delegation.** An assistant's scope **caps** access; it never grants it.
  - `effective scope = assistant scope ∩ viewer permissions`
- **Audit records are written on the action path**, append-only, never rebuilt from logs later.

**Consistency differs by data:**

| Data | Consistency | Why |
|---|---|---|
| **Retrieval index** | May be eventually consistent | Staleness costs only quality |
| **Permissions** | May **not** be | A stale revocation is an **incident** |

> **Soundbite:** "The index may be eventually consistent; permissions may not." Say it outright; interviewers read it as a senior signal.

### MVP first, then evolve by trigger

- **The MVP:** a gateway, a conversation service, **a single provider adapter** and **a single retrieval connector**, plus the policy layer, the store and audit.
- **Wait:** assistants, attachments and a second provider.

**Later steps, ordered by value:**

1. **A second provider** for reliability.
2. **Scanned attachments**, the top user request.
3. **The assistant registry**, so departments build their own.
4. **Federated connectors** for breadth.
5. **Model tiering** for cost.

> **Spoken answer:** tie each step to a **trigger, not a date**. "We add the second provider after the first one's first incident, and that incident will come."

### Five things that separate this design

1. **Authorising again on every turn**, not once per session.
2. **Intersecting assistant scope** with viewer permissions.
3. **Retrieval that fails closed** when an ACL lookup fails.
4. **Failure handling built for streaming.**
5. **Treating the provider as something we expect to lose.**

- The records, endpoints and turn-handler code behind this are in the deep dives **Records and the streaming contract** and **The turn handler, line by line**.

---

## 6. Contain the Failures This Platform Invites

- **The threat model is unusual.** Nearly every adversary works for the company, and hardly any mean harm.
- **What usually goes wrong:** a kind colleague pastes in something sensitive, or an assistant exposes more than anyone meant it to.

**Have answers ready for three review questions:**

| Reviewer | Question |
|---|---|
| **General Counsel** | "Someone summarises the acquisition we have not announced. Where does that text end up, who reads it later, and can you delete it?" |
| **Works council** | "Can managers read what their direct reports typed?" |
| **Infrastructure** | "A Finance employee builds an assistant on the finance drive and shares it with the whole company. What happens next?" |

- **Only this product has the failure behind the third question.**

### Isolation layers that each fail closed

> **Fail closed** = when a control can't decide, it denies.

| Layer | Control | What it stops |
|---|---|---|
| **Session identity** | SSO, short-lived tokens, device binding | Access with no login; stolen long-lived tokens |
| **Per-turn authorisation** | Check ownership and sharing again on each turn | Opening a colleague's conversation after the share was withdrawn |
| **Query-time retrieval ACLs** | Look up the caller's current permissions for each chunk | Showing documents the employee has no right to open |
| **Assistant scope intersection** | Effective = assistant scope ∩ viewer permissions | A single privileged author passing their access on to everyone |
| **Egress classification** | Classify data before it leaves; send only to approved backends | Restricted data landing at a provider nobody approved |
| **Output moderation** | Scan in sliding windows that overlap | Secrets and regulated identifiers appearing on screen and in the transcript |
| **Audit completeness** | Append-only writes on the action path, admin reads included | "We have no way to know who saw it" |

- **Trust no layer on its own, and make every one fail closed.**
- Here, **a layer that fails open is a leak.**

### The failure table

| Failure | Blast radius | Detection | Mitigation | Recovery |
|---|---|---|---|---|
| **Provider outage / rate limit** | Every user, at once | Adapter error rate; TTFT breach | Fail over; degrade and label it clearly | Recovers by itself; messages kept |
| **Stale ACL after revocation** | Many users, one document | Permission-drift job vs live ACLs | Resolve at query time, short cache TTL, fail closed | Clear the cache; use audit to find conversations that cited the doc |
| **Over-scoped assistant shared widely** | Possibly the whole company | Review at publish; assert the scope intersection | Intersect with the viewer; review company-wide sharing | Unpublish; audit shows who saw what |
| **Prompt injection via document** | A single conversation, or many | Odd tool-call patterns; injection canaries in the eval set | Untrusted content has no authority | Quarantine the document; scan the corpus again |
| **Silent system-prompt truncation** | Each long conversation, unseen | Check after assembly that the head is still there | Pin the head; cut from the middle | Fix the assembler; the bug has often been live for weeks before anyone spots it |
| **Runaway scripted account** | A department's budget | Unusual token rate | Quota per user, concurrency cap, circuit break | Revoke the token; attribute the usage |
| **Audit pipeline down** | Compliance standing | Error rate on audit writes | **Fail the turn** instead of running it unrecorded | **No backfill**; that's deliberate |
| **Conversation store loss** | Work product employees created | Replication lag; checks that backups restore | RPO close to zero; tested restores | Restore; tell people the true scope |

**Two rows deserve a second look:**

- **Silent truncation is invisible.** The conversation keeps working while the governed assistant quietly turns into **a bare model**.
- **The audit row trades availability for defensibility**, with no backfill, because **a reconstructed audit is not evidence**.

### Drill: the assistant as permission laundromat

- **The failure most specific to this case.** Open the security discussion with it, not a stock prompt-injection answer.
- It sorts candidates who understand **delegated authorisation** from those who don't.

**Setup:** a Finance director builds "Ask Finance" over the finance drive and opens it to every employee. It catches on at once.

| Design | What happens |
|---|---|
| **Naive** | Retrieval resolves the assistant's `data_scopes` with the permissions of its **author or a service account**. "Q3 margins by business unit" now works for any employee, who receives files they have no right to open. Nobody broke in; a helpful colleague used a feature as built. |
| **Correct** | `effective scope = assistant scope ∩ viewer's live permissions`. The Marketing user is told "nothing found that you have access to", and the **empty citation list** makes the reason plain. |

> **Laundromat** = the assistant converts one person's access into everyone's.

**Source figure 5, step by step:**

1. **Detect:** publish review catches company-wide visibility; a scope-intersection assertion runs at query time.
2. **Contain:** effective scope = assistant scope ∩ viewer's live permissions. Marketing gets empty results, not finance data.
3. **Recover:** the empty citation list explains why. No leak occurred, because the intersection was enforced.
4. **Prevent:** publish review for company-wide visibility, a **per-viewer indicator** of reachable sources, an **alert on new-assistant usage spikes**.

- **The interview point:** the authorisation design is wrong **even though no code is buggy**.
- **Normal testing never shows it:** authors test with their own login, and for them the intersection is everything they can already reach.

- The three remaining drills (hidden instructions in an uploaded document, a revocation the cache didn't hear about, a provider outage) are in the deep dive **Failure drills and boundary tests**, with the three tests that prove the boundary.

---

## 7. Roll Out by Risk Class, Gated on Measurements

- **In two weeks the demo will impress people.** Then everyone wants all 40,000 employees on it before the permission model has met live ACLs on production corpora.
- **The delivery plan turns that enthusiasm into risk taken in a deliberate order.**

### Four phases, each adding one kind of risk

> **Caveat:** the source chose these cohort sizes, week ranges and thresholds for this case; they are **not an industry norm**. Each gate is a **measurement, not a date**.

| Phase | Who | Adds | Gate |
|---|---|---|---|
| **1 · Alpha (wk 1–6)** | ~150 from IT, the AI team and volunteers | Plain chat; no grounding, no uploads | p95 TTFT < 1 s held for **two weeks**; audit trail has no gaps; security sign-off on egress |
| **2 · Beta (wk 7–14)** | ~2,000 across two departments | Permission-honouring retrieval on two corpora with ACLs checkable at query time | **zero** permission-boundary violations; thumbs-down below threshold; discovery runbook dry-run done |
| **3 · GA (wk 15–22)** | All 40,000 | Scanned uploads, a second provider, department budgets | capacity proven at peak plus headroom; degraded mode run on a game day; spend inside the envelope |
| **4 · Assistants (wk 23+)** | Everyone, plus a governance group | Assistant building, reviewed before publishing | scope intersection proven; reviewers in place; deprecation lifecycle written |

**Phase order (source figure 6):** Alpha, ~150, general chat → Beta, ~2,000, permission-aware retrieval → GA, 40,000, attachments and second provider → Assistants, governed publishing.

- **Defend the order:** grounding, then attachments, then assistants.
- **Each phase adds one new kind of risk**, so when something fails, **the phase names its cause**.

> **Game day** = a planned exercise where the team deliberately triggers a failure (here a provider outage) to prove the degraded mode works.

### Metrics, and the pair that must be read together

| Metric | Class | Why it exists |
|---|---|---|
| **Consumer-AI egress volume** | Business | The headline figure; the reason the money was approved |
| **Weekly active / eligible** | Product | Adoption is the safety outcome: if few use it, the exposure stays |
| **p95 / p99 TTFT** | Platform | The adoption bar, set by the free tool people already use |
| **Turn completion rate** | Platform | A stream that dies at 80% still shows a healthy HTTP status |
| **Regeneration rate** | Product | A strong hidden quality signal; people retry when an answer missed |
| **Thumbs-down + free text** | Product | The direct signal, and seed material for evals |
| **Citation click-through** | Product | Shows people **trust** the grounding, which citations merely appearing can't show |
| **Permission-boundary violations** | Governance | Aim for zero; any one is **an incident, not a chart point** |
| **Policy block rate + false-positive rate** | Governance | **Always read as a pair** |
| **Permission-drift divergence** | Governance | Index against live ACLs; finds a missed revocation before a user does |
| **Audit completeness** | Governance | Turns recorded over turns served; must hit **100%** |
| **Cost per active user / month** | Business | How finance steers the programme |
| **Cached-prefix hit rate** | Business | After compaction, the biggest token-cost lever |

- **Why block rate and false-positive rate are a pair:** pushing the block rate alone makes the tool so timid that staff go around it.
- The exposure returns, **hidden behind a handsome dashboard**.

### One set of telemetry, three audiences

> **Caveat:** these figures are **invented by the source to show the format**, not taken from a deployment.

| Audience | The story |
|---|---|
| **Board** | "Consumer egress fell 78% QoQ. 61% are active weekly. No permission-boundary incidents." |
| **Department head** | "Your teams ran 14,000 turns last month, most of them drafting or policy lookups. Expense policy was the top gap, so that corpus is next." |
| **On-call** | "We're at 1.4 s TTFT p95; the objective is 1.0 s. The SharePoint connector is slow, not the model." |

- **An FDE who can tell only the on-call story will watch the programme lose its funding.**

### Where future change lands

| Kind | What's in it | Rule |
|---|---|---|
| **Configuration** | Retention classes, quota tiers, department budgets, allowed models per data class, review thresholds | Changed **without a deploy** |
| **Adapters** | One per provider, per retrieval connector, per identity source | **Most future requests land here.** Fix the connector interface early. |
| **Shared services** | Policy/DLP, audit and quota | **Exactly one implementation.** Gaps open the moment a second copy exists. |
| **Core product** | Conversation model, context assembler, streaming relay, permission-intersection rule | **Never forked** |

**The connector interface has four steps:** act as the caller → list candidates → check ACLs live → fetch content.

### Risk register

> **L** = likelihood, **I** = impact, each rated low (L), medium (M) or high (H).

| Risk | L | I | Mitigation | Owner |
|---|---|---|---|---|
| **Uptake stalls; shadow use goes on** | M | H | TTFT as a hard gate; general chat out early; act on regeneration rate | Product + platform |
| **A too-broad assistant leaks data** | M | H | Runtime scope intersection; review before publishing; usage-spike alerts | Platform + governance |
| **Provider fails in working hours** | H | M | Second provider; degraded mode; game day | Platform on-call |
| **Spend breaks the envelope at full uptake** | M | M | Compaction, prompt caching, tiered models, department budgets | Platform + finance |
| **DLP over-blocks and annoys users** | M | H | False-positive rate as a primary metric; quick appeals | Security + product |
| **Works council or privacy body objects to usage telemetry** | M | H | Aggregate analytics by default; consult **before Phase 2, not after** | Legal + HR |

- **Few candidates add the final row.** In European subsidiaries, a works-council consultation can delay a launch like this one.

### The business impact statement

> **Caveat:** the source gives the format with **invented numbers**.

> We moved AI use off unmanaged consumer tools and onto a platform that classifies each prompt, honours existing permissions on each retrieval and audits each turn. Measured consumer-AI egress fell ~78% over two quarters, with 61% of staff active weekly. Staff report saving ~3 hours a week; we read that as a direction, not a precise figure. It costs ~$22 per active user a month versus a ~$30 vendor seat at list price; two connectors no vendor sells justify the gap.

**The structure is the lesson:**

1. **Risk removed** first.
2. Then **adoption**.
3. Then **a frank caveat** on the soft figure.
4. Then **cost and why building paid off**.

- Interviewers notice quickly when **self-reported time saved** is passed off as hard return on investment (**ROI**).

**Phases joined to metric layers (source figure 7):** each gate reads from a named layer.

| Phase | Gate | Layer it reads |
|---|---|---|
| **Phase 1 Alpha**, 150 users, general chat | TTFT and audit | **Platform health:** TTFT, completion rate, provider errors |
| **Phase 2 Beta**, 2,000 users, grounded | Zero boundary violations | **Governance health:** boundary violations, drift, audit completeness |
| **Phase 3 GA**, 40,000 users, attachments and failover | Capacity and cost envelope | **Business health:** egress displaced, cost per active user |
| **Phase 4 Assistants**, publish review and scope intersection | Governance staffed | **Product health:** WAU, regeneration, thumbs-down |

---

## 8. Defend the Trade-offs and Close the Answer

**Two failure modes sink this interview:**

- **The feature list:** ticks off chat, RAG, voice, images, memory and assistants, and time runs out before permissions come up.
- **The lockdown:** a tightly governed product nobody adopts, while the risk stays in the proxy logs.
- **The fix:** say both bars aloud and keep returning to them.

### Five trade-offs, argued both ways

| Trade-off | For the first option | For the second option | Recommendation |
|---|---|---|---|
| **Buy versus build** | A mature product in weeks; the vendor runs the models and carries much of the compliance burden | Connectors and deployments no vendor offers, and control of the data path | **Hybrid:** buy the model, build orchestration, connectors and governance. Raising it first stands out. **Building because it sounds fun is disqualifying.** |
| **Vendor API versus self-hosted** | Top quality for the effort, no GPUs to run; but data leaves the network and the per-token bill climbs with success | A hard boundary, flat cost at volume, an air-gap option; but a lower quality ceiling and an upgrade burden teams underrate | **Begin with the API behind an abstraction**; self-host only where a data class demands it |
| **Full history versus compaction** | Simple and exact; but cost grows **quadratically** and one day the context overflows, quietly and badly | Holds cost near flat and lets chats run on, though a detail sometimes drops out | **Launch with the sliding window**, add summarisation when telemetry asks for it, **keep the head pinned** |
| **Always-on versus tool-invoked retrieval** | Grounds answers reliably; yet "rewrite this paragraph" needs no corpus search | Cheaper and quicker; but the choice can misfire either way and it opens a path for injection | **Middle route:** a cheap intent classifier plus a narrow retrieval tool whose output still passes the permission filter. Retrieval taking **400 ms** consumes about **40%** of a **1-second** TTFT budget. |
| **Strict DLP versus adoption** | Each false positive teaches staff the approved tool is unreliable | A handful sends them back to consumer tools, and the exposure returns in full | **Tier the response:** hard blocks for narrow, clear-cut categories; warn-and-log for vague ones; a **named owner** for the false-positive rate |

> **Soundbite:** "A control that pushes people onto unsanctioned tools leaves security worse off overall."

### The 90-second architecture summary

> **Spoken answer (source recommends rehearsing word for word):** "We own a thin orchestration layer on top of someone else's model API. Each turn, SSO signs the user in and we check their right to this exact conversation. We scan and classify the input. We build context from compacted history, permission-filtered retrieval and the assistant definition. We route by classification and provider health. We stream the reply, scanning a sliding window of output as it goes. Every turn closes with citations, usage figures and an audit record, whether it completed, was blocked or failed. Retrieval permissions come from the employee asking, never from whoever built the assistant. Adapters wrap each provider, which turns an outage into a rerouting rather than an incident. For the MVP: chat and a single grounded corpus. It ships without write tools, voice or memory."

**The case in one sentence:** a platform staff choose over the free option, where prompts are classified before they leave, retrieval obeys the asker's live permissions, every turn leaves an audit trail, and the day the provider disappears is already planned for. **Here, uptake is the safety result.**

---

## Quick Recall: Lines to Say in the Interview

- "The goal is to move AI usage off consumer tools without losing what drew people there."
- "What exactly stops us licensing a vendor's enterprise tier? Sometimes the honest answer is buy."
- "Forty turns a second held for twenty seconds is eight hundred open streams. That sizes the relay, not QPS."
- "The provider's tokens-per-minute quota binds first, and that limit lives in a contract, not a cluster."
- "Nothing enters the context window until it has passed policy and landed in audit."
- "An assistant's scope caps access and never grants it: assistant scope intersected with the viewer's live permissions."
- "The index may be eventually consistent; permissions may not."
- "A reconstructed audit is not evidence, so if the audit write fails, the turn fails."
- "Each rollout phase adds one kind of risk, and each gate is a measurement, not a date."
