# Customer Support Automation — Case Brief (Interview Format)

> **The case in one line:** support automation that answers, asks for approval or hands off with evidence, and never moves money on model confidence alone.

## 30-Second Cheat Sheet

- **The scenario:** "I was charged twice for last month's subscription and need this fixed today."
- **The goal:** cut handling time and cost **without** raising incorrect or harmful resolutions.
- **The design:** a **routed decision pipeline** with a **deterministic policy gateway** as its central control.
- **The rule:** the model can **propose** a refund. The gateway decides whether the refund tool may **execute**.
- **Every write is idempotent:** repeating a request can't create a second effect.
- **First release:** a human sends every final response, and money-moving actions follow explicit approval rules.
- **The dangerous constraint:** no refund or account change on model confidence alone, only after verified identity and a gateway pass.

---

## 1. Resolve the Double Charge Without Creating Another Problem

### The request

> "I was charged twice for last month's subscription and need this fixed today."

### What the assistant must do

1. Establish **who is asking**.
2. Inspect **live billing**.
3. Find the **applicable refund policy**.
4. Avoid issuing a **duplicate refund**.
5. Decide whether to **answer, request approval or hand off**.

- **Key point:** a fluent reply can't establish that a refund is **allowed** or that it **succeeded**.

### Scope and goal

- **Channels:** chat, email and voice transcripts.
- **Goal:** cut handling time and cost **without increasing incorrect or harmful resolutions**.

### Who gets what

| Person | What they get or own |
|---|---|
| **Customer** | A grounded answer or a clear next step |
| **Support agent** | Evidence and attempted actions when taking over |
| **Support operations** | Owns escalation policy and adoption |
| **Security, legal, privacy reviewers** | Approve access and tool permissions |

- **First (agent-assist) release:** a human sends **every final response**.
- **Money-moving actions** stay subject to **explicit approval rules**.

### The design idea

- **Routed decision pipeline:** a sequence of services that classifies each request and sends it down the path its **risk** allows.
- **Deterministic policy gateway:** a service that evaluates **written rules** against identity, action type, value, current facts and approvals.
- **The boundary holds even when the model is confident.**

> **Idempotent** = repeating the same request can't create a second effect.

### The double charge through that idea

**verify identity → fetch live billing facts → model drafts a reply or proposes a refund → gateway → answer or act, *or* approval or handoff**

- The source figure's caption: the model suggests, the policy gateway decides, and risky or uncertain work reaches a human with context.

### First-release exclusions

- Open-ended negotiation
- Autonomous handling of legal complaints
- Unsupervised refunds or cancellations
- Cross-system data repair without review
- Proactive outreach on ambiguous policy violations
- **Lawsuit threats and open negotiation stay human.**

---

## 2. What You Need to Design and What It Assumes

### The task

- Explain the system **end to end at interview depth**, starting from its **dangerous constraint**:
  - No refund or account change may happen on **model confidence alone**.
  - Only after **verified identity** and a **policy gateway** pass.
- Then answer follow-ups on:
  - Identity
  - Source authority
  - Action safety
  - Handoff
  - Failure modes
  - Evaluation
  - Rollout
  - Cost

### Who it's for

- Engineers preparing for **Forward Deployed, solutions or applied-AI** engineering interviews.
- Especially a round asking for **a support agent that can take actions on customer accounts**.

### What it assumes you know

- Retrieval
- Large language model (**LLM**) agents and tool calling
- Idempotent APIs
- Basic cloud architecture

> **Caveat:** all traffic, timings, thresholds and framework examples are the source's **planning assumptions, not measured guarantees**.

---

## 3. The Anchor for Related Support Cases

- This is the **anchor case** for support automation.
- Related cases reuse the **same pipeline** and change **which boundary dominates**.
- **Learn the shared pipeline here** and carry only the difference.

| Related case | What changes from this case | Where it's taught here |
|---|---|---|
| **Customer Support Assistant at 1M conversations a day** | Planner only for multi-system requests; three distinct memory layers; model routing and large-scale serving | Walkthrough step 5 and the scaling deep dive |
| **Multi-Tenant SaaS Support Assistant** | A tenant predicate on every retrieval and tool call; tests for cross-tenant leakage | Multi-tenant deep dive |
| **ServiceNow Ticket Automation Agent** | Classify, prioritise, assign and request missing details; obey the existing ITIL change process | IT service management deep dive |
| **Agentic Support Workflow** (short and full mock) | Probes on handoff quality, wrong refunds, stale facts, confidence, rollout and the requested automation target; the marketplace scenario | Practice |
| **OpenAI-style practice prompt, Customer-Support Agent** | The decomposition list and the 80 percent follow-up | Practice |
| **Six framework mock designs** | How branches, interrupts, retrieval, durable state and specialist tools implement the same control boundaries | Implementation deep dive |
| **Support chatbot with 10,000 daily users** | The cost drill | Practice, cost pivot |

---

## Quick Recall: Lines to Say in the Interview

- "A fluent reply can't prove a refund is allowed or that it succeeded."
- "The model can propose a refund. The gateway decides whether it executes."
- "Every write is idempotent, so a repeat can't refund twice."
- "In the first release, a human sends every final response."
- "Lawsuit threats and open negotiation stay human."
- "This is the anchor case; related cases change which boundary dominates."
