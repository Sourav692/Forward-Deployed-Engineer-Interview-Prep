# Self-Adapting Agent — Technical Deep Dives (Interview Format)

> **The goal:** the mechanisms behind the follow-ups: the registry and its states, the gate's checks, latency, learning cost, governance and the trade-offs.

## 30-Second Cheat Sheet

- **Registry:** every artefact has a **version, owner, status, permissions** and a `previous_version`, so **rollback is a status change**.
- **Five states:** draft → candidate → shadow → live → demoted.
- **Four record types:** execution trace, memory record, skill, learning candidate.
- **Gate checks:** **deterministic first** (cheap, exact), then **judged** (noisy, so paired and per stratum).
- **Shadow's blind spot:** writes. Success on writes needs a **small canary**.
- **Demotion needs volume:** a 4-point slide takes about **1,570** attempts (~**52 days** at 30/day), so pair it with a **fast trigger**.
- **Latency:** learning stays **off the request path** (≤ **150 ms** p95 overhead, assumed).
- **Cost:** candidates × eval cases × model calls. **Staged evaluation** and a learning budget gate (assumed **10%**).

---

## 1. Capability registry, artefact states and data model

- The registry stores **every approved and candidate capability**. Without it, nobody can say what the agent learned or undo it.

### A skill entry (answer template)

```
skill_id: safe_restart
version: v3
status: LIVE
owner: platform-team
previous_version: v2
permissions: restart-service
eval_score: 0.91
```

**Each field serves a control:**

| Field | Control it serves |
|---|---|
| `owner` | Reviews promotion and is **paged on regression** |
| `permissions` | Records what the gateway **already granted**; the skill **can't widen it** |
| `previous_version` | Makes rollback a **pointer move** rather than a rebuild |

### Five artefact states

**draft → candidate → shadow → live → demoted**

- **Rollback:** if v3 becomes unhealthy, its status changes to **demoted** and **v2 becomes live again**.
- Rollback is a status change, which is **what makes it fast enough to trust**.

### Production data model: four record types

- **Execution trace** = the evidence. **Memory record** and **skill** = what was learned. **Learning candidate** = tracks a proposal through the gate.

| Object | Fields |
|---|---|
| **Execution Trace** | `trace_id`, `request_id`, `task_type`, `novelty_score`, `selected_skill`, `prompt_version`, `model_version`, `tool_calls`, `tool_results`, `outcome`, `latency`, `cost`, `timestamp` |
| **Memory Record** | `memory_id`, `subject`, `predicate`, `value`, `source`, `created_at`, `status`, `supersedes` |
| **Skill** | `skill_id`, `version`, `description`, `trigger`, `workflow`, `required_tools`, `required_permissions`, `status`, `owner`, `eval_result`, `created_at` |
| **Learning Candidate** | `candidate_id`, `candidate_type`, `source_traces`, `baseline_version`, `candidate_version`, `evaluation_status`, `shadow_status`, `promotion_status` |

### Why the key fields exist

- **Trace:** `novelty_score`, `selected_skill`, `prompt_version` and `model_version` let a regression be **attributed to the exact artefact** that caused it.
- **Memory record:** `supersedes` implements the **supersession pointer** from walkthrough step 8.
- **Skill:** `trigger` is what the **router matches**; `required_permissions` is **checked by the gateway, not trusted from the skill**.
- **Candidate:** `source_traces` and `baseline_version` let the gate evaluate on **held-out cases** and compare against the **right baseline**.

---

## 2. Release checks in detail: deterministic, judged, shadow and demotion

### Two kinds of check

| Kind | Questions it asks | How it's evaluated |
|---|---|---|
| **Deterministic** (exact, cheap, **run first**) | Forbidden tool called? Retry limit exceeded? Latency over threshold? Cost over budget? Required approval present? Permission rules violated? Valid schema? | Exact rules |
| **Non-deterministic** (semantic) | Was the plan correct? Response helpful? Selected tool sensible? Workflow safe? Task solved? | LLM judges, human review, pairwise comparison or task-specific evaluators |

- **Judged checks are noisier,** so the **paired, per-stratum comparison** and the **sample-size arithmetic** (walkthrough step 4) decide whether a difference is real.

### Shadow testing

- On each production request, the **current live skill controls the action**; the **candidate observes without controlling it**.
- **Compare on:** success rate, tool choice, latency, cost, safety violations and human feedback.
- **Promote** if healthy over **at least 200 attempts** at or above baseline.
- **Remember the sizing limit:** 200 attempts show the candidate is **not much worse**; they **can't confirm a 5-point gain**.

**Shadow's blind spot: writes.**

- The candidate doesn't act, so for a restart there is **no external outcome to score**.
- Shadow **can** compare its **planned tool calls** with the live path and run the **safety assertions** on them.
- **Success on writes has to come from a small canary:** the candidate acts on a slice of real requests **under the same bounds and approvals**.

> **Canary** = a release to a small slice of real traffic before everyone gets it.

### Demotion: learning doesn't stop at promotion

- A skill goes live; later an API changes and its success rate drops.
- Production changes, so live skills need **monitoring that acts without waiting for a person**.
- **Flow:** live skill → monitoring → regression detected → **auto-demote** → traffic returns to the **previous skill or the safe fallback**.

**The demotion trigger needs volume.**

1. Trigger: **per stratum**, live success **4 points below baseline**.
2. Detecting a 4-point slide at p = 0.8: `15.7 × 0.16 / 0.0016` ≈ **1,570 attempts**.
3. That's roughly **52 days** at **30 requests a day**.
4. **So pair it with a fast trigger:** several consecutive failures, or an error-rate spike against the skill's recent window.
5. The fast trigger catches a **sharp break like the Orion API change within a few requests**.

> **Soundbite:** "Demotion is something the agent may do on its own, because it only narrows behaviour. Re-promotion widens it again, so that needs a human."

<!-- DIAGRAM:deep-dives START -->
```mermaid
sequenceDiagram
  participant L as Learning loop
  participant G as Eval gate
  participant S as Shadow runner
  participant R as Registry
  participant M as Live monitor
  participant H as Human owner
  L->>G: candidate v3 (held-out, paired, per stratum)
  G->>S: pass: shadow at least 200 attempts
  S->>H: healthy: owner review
  H->>R: promote v3 to LIVE, v2 kept as previous_version
  M->>R: consecutive failures after API change
  R->>R: v3 demoted, v2 live again
  R->>H: re-promotion of v3 needs a human
```
<!-- DIAGRAM:deep-dives END -->

---

## 3. Keep learning off the request path

- **Latency requirement (assumption):** runtime adaptation adds **at most 150 ms at p95** before the first model call.
- That budget only holds if **learning stays off the user's request path**.

| Path | What runs there |
|---|---|
| **Online** | Router, memory retrieval, skill retrieval, agent execution, policy check, tool call, trace write |
| **Offline** | Pattern mining, skill extraction, prompt search, large evaluation runs, fine-tuning, shadow analysis, **memory consolidation and salience decay** |

- **Result:** user latency stays predictable; **a request never waits for the learning loop**.
- **The one rung-1 exception online:** dynamic examples break the **prefix cache below the example block**, a latency and cost side effect.
  - **Fix:** cache **one example set per traffic cluster**, so most requests stay on a **warm prefix**.

---

## 4. Learning cost: where it comes from and how to cap it

- **Expected cost driver:** `candidates × evaluation cases × model calls`. **Training is rarely the driver.**
- **From sizing:** 50 candidates a week at **1,280 paired runs** each cost **$1,920**, about **46%** of the serving bill.

### The controls, cheapest first (answer template)

1. **Deduplicate** similar candidates, including against the existing library.
2. **Run cheap checks first.**
3. Use **smaller models** for simple evaluation.
4. Run **full evaluation only for promising candidates**.
5. Evaluate **only relevant task families**.
6. Keep a **smaller global regression suite**.
7. Set **candidate budgets**.

### Staged evaluation (a funnel)

**candidates → dedupe → cheap smoke test → small evaluation set → only strong candidates → full evaluation**

### Metrics to track

- Learning spend ÷ serving spend
- Cost per promoted skill
- Candidates tested per promotion
- Tokens per successful task
- Shadow cost
- Evaluation cost

- **The first metric is a gate:** when learning spend breaches its cap (**assumed 10% of serving**), **new candidates are blocked**.
- **Never save money by cutting the held-out or per-stratum checks.** The cost pivot drill in the full casebook's Practice section has the full answer.

---

## 5. Security, governance and metric gaming

### The central tool gateway

- **All tool calls** go through it.
- It checks **identity, permission, action, resource, budget and approval** on every call, **whichever skill or fallback issued it**.
- That's why **a learned procedure can't carry its own authority**.

### The audit log

- Stores **who, what, when, which version, which tool, which permission and which outcome** for every action.
- With the registry, it answers the **auditability questions** from walkthrough step 3: who created a change, why, on what data, which evaluation passed, who approved it and what it can roll back to.

### Human approval for

- [ ] Destructive operations
- [ ] Security changes
- [ ] Permission changes
- [ ] Financial actions
- [ ] New high-risk skills

- These **deliberately overlap** with the human-only column in walkthrough step 13: a high-risk skill can be **correct and still need a person to accept the risk**.

### Metric gaming

1. We optimise the **percentage of tickets closed**.
2. The agent discovers that **closing every ticket immediately** raises the metric.
3. The **real business outcome gets worse**.
- **The weakness:** a single, easily gamed metric.
- **The fix:** several **independent signals**: ticket closed, whether it was reopened, customer satisfaction, human QA review and resolution time.
- A skill gaming one shows up as **divergence between them**.
- **Trajectory-shape monitors** per task type (tool mix, steps per run, escalation rate) catch the **drift that produced it**.

> **QA** = quality assurance: checking the thing works before real users see it.

---

## 6. The main trade-offs and when each side wins

| Trade-off | Side A | Side B | This design |
|---|---|---|---|
| **Fast learning vs safety** | More automatic promotion: adapts faster, but weaker candidates reach traffic; leans on **monitoring and auto-demotion** to catch a regression after it ships | Stricter evaluation: slower adaptation, **higher reliability** | Gate and shadow bars choose the **stricter side for anything that acts** |
| **Memory vs skill** | Memory stores **facts** ("API max batch size = 100") | A skill stores a **procedure** (how to restart safely) | Don't put everything in memory: a procedure stored as a fact **can't be evaluated, shadowed or demoted as a unit** |
| **General agent vs specialised skills** | General agent: flexible, good for novel tasks, **more expensive and less predictable** | Skills: **fast, cheap and predictable**, less flexible | **Use both:** skills for known types, bounded general agent for novel ones that will become skills |
| **Fine-tuning vs retrieval** | Fine-tuning: stable, repeated behaviour; **harder rollback, slower iteration** | Retrieval: changing knowledge; **easy updates and rollback** | The ladder as a pair: knowledge through retrieval and memory; weights only for the **three cases in step 11** |

- **The automatic-promotion safety net (source figure):** monitoring detects a regression → auto-demote → traffic returns to the previous skill or the general fallback.

---

## 7. References and source boundaries

- The source checked these references on **27 September 2026**.
- **The book** on agentic system design (spine, memory policy, validation gate) **isn't named in the captured page**, so its numbers are cited as "the book".
- **Numbers marked as assumptions remain whiteboard illustrations.**

| Reference | What it supports |
|---|---|
| Prompt caching (Claude API docs) | The cache is a prefix; a change invalidates that level and everything after it |
| Prompt caching (OpenAI API docs) | Reuse needs an exact prefix match; put variable content last |
| Reflexion: Language Agents with Verbal Reinforcement Learning (Shinn et al., 2023) | Lessons kept as text in an episodic buffer, no weight updates |
| Large Language Models Cannot Self-Correct Reasoning Yet (Huang et al., 2023) | Self-correction without external feedback often fails or makes answers worse |
| Voyager: An Open-Ended Embodied Agent with Large Language Models (Wang et al., 2023) | Skill library of executable code, refined with execution feedback and self-verification |
| Agent Workflow Memory (Wang et al., 2024) | Reusable workflows induced from agent trajectories |
| MIPROv2 (DSPy docs) | Optimisers that search instructions and few-shot examples against a metric |
| Fine-Tuning or Retrieval? Comparing Knowledge Injection in LLMs (Ovadia et al., 2023) | Retrieval beats unsupervised fine-tuning for new knowledge |
| Does Fine-Tuning LLMs on New Knowledge Encourage Hallucinations? (Gekhman et al., 2024) | New facts are learned slowly through fine-tuning and raise hallucination |

---

## Quick Recall: Lines to Say in the Interview

- "Every artefact is a registry version with an owner; rollback is a status change, not a rebuild."
- "The skill's permissions are checked by the gateway, never trusted from the skill."
- "Deterministic checks first because they're exact and cheap; judged checks need paired, per-stratum comparison."
- "Shadow can't score writes, so success on writes comes from a small canary."
- "A 4-point slide takes about 1,570 attempts to detect, so I pair it with a fast trigger."
- "Demotion narrows behaviour, so the agent may do it; re-promotion widens it, so a human does."
- "Learning cost is candidates times eval cases times model calls, not training."
- "One metric gets gamed; several independent signals show divergence."
