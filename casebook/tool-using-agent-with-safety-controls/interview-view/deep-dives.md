# Tool-Using Agent with Safety Controls — Technical Deep Dives (Interview Format)

> **What this part covers:** the follow-ups. Integrating hundreds of applications, a slow or looping agent, the refund near miss and the four trade-offs interviewers probe.

## 30-Second Cheat Sheet

- **REST, function calling, MCP and agent frameworks are layers of one system**, not competing technologies.
- **Function calling strains with catalog size:** ~**20** functions is comfortable; **1,500** across **100** applications strains selection and prompt size. Scenario assumptions, not limits.
- **The tool registry loads only task-relevant servers** and carries schema, data class and risk label for policy.
- **No application trusts the LLM; applications trust enterprise identity.** Never forward an arbitrary bearer token downstream.
- **Slow and expensive?** Bound steps before optimising. **Measure, route, bound, cache safely.** Never a bigger model and a longer budget.
- **Refund near miss:** 18 planned, **6 blocked, 12 allowed**, a **€740** refund against a **€250** limit. Separate **planner failure** from **gateway success**.
- **"No unauthorised money moved" ≠ "no money moved":** audit the twelve allowed calls.
- **Four trade-offs**, each resolved: flexible interpretation, deterministic execution; scope irreversible effects first; accept approval latency; gateway by default.

---

## 1. Integrating Hundreds of Applications Without Loading Every Tool

- This is where the **"enterprise assistant over 100+ applications"** case joins this one.
- REST, function calling, Model Context Protocol (**MCP**) and agent frameworks are **layers of one system**. Interviewers check whether you treat them that way.

### The four layers

- **REST:** ideal when the interface is stable, operations are deterministic and no reasoning is needed. A fixed workflow can call it directly.
  - A model doesn't natively understand authentication, endpoint discovery or request schemas, so **REST alone never adds up to an assistant**.
- **Function calling:** the model selects a declared operation from natural language.
  - **The axis that separates it from REST: who decides to make the call**, fixed application code or the model. The wire call can be identical.
  - **The cost isn't identical:** another REST endpoint is cheap; another function the model must choose between costs **prompt space and selection accuracy**.
  - **Source's numbers:** about **twenty** functions as a comfortable example; **1,500 functions across 100 applications** as a catalog that strains selection and prompt size.
  - *These are scenario assumptions, not model-independent limits.* Measure tool-selection accuracy, schema-token cost and latency on the actual catalog; maintain discovery metadata as schemas change.
- **MCP solves discoverability.** One server per application advertises its tools and resources, so the assistant asks what is exposed instead of hardcoding schemas.
  - **MCP doesn't replace REST.** The captured source describes MCP as **JSON-RPC over stdio or Streamable HTTP**; an MCP server may call REST, SOAP (Simple Object Access Protocol), SQL or a legacy system underneath.
  - **A tool protocol standardises access and discovery; it doesn't grant business permission.**
- **Agent framework:** earns its place when a request needs **multi-step reasoning**.
  - "Prepare a renewal report for our top customers and email their managers" = find customers → retrieve CRM data → generate a report → store a PDF → send an email. No single function coordinates that.
  - **Single agent:** one tool, a short workflow, deterministic execution.
  - **Multi-agent:** planning across many domains with independent specialists.
  - Wrapping "Create a Jira ticket" in an orchestrator would be **pure overhead**.

| Technology | Best use |
|---|---|
| **REST API** | Direct application communication |
| **Function calling** | Small, deterministic tool execution |
| **MCP** | Enterprise tool discovery and standardised AI integration |
| **Agent framework** | Multi-step planning, orchestration, reasoning |

### Read the stack from the bottom (source figure 10)

**agent framework (coordinates multi-step decisions) → MCP (discovers functions without 1,500 hardcoded schemas) → function calling (chooses one declared operation) → REST, SOAP or SQL (executes)**

- **Execution never moves out of the REST, SOAP or SQL layer.** Each layer above adds a decision, not a new way to write.
- That's why the **gateway and policy controls still sit in front of the bottom layer**, however the call was chosen.

### The tool registry makes it scale

- **Loading every MCP server up front doesn't.**
- The registry sits between the planner and the universe of servers and **loads only those relevant to the current task**, keeping the prompt small.
- It also carries each tool's **argument schema, data class and risk label**, so the policy point can decide **without asking the model**.
- Treat the 1,500-function figure as the source's scenario, **not a universal breaking point**.

### At 500-plus applications and 200,000 employees

- **Cache** employee profiles, the org hierarchy and the holiday calendar, within freshness and privacy rules.
- **Scale** the planner, gateway and LLM routing as **stateless horizontal services**.
- **Quotas** per user and per application, with **circuit breakers** against runaway agents.
- **Long workflows async**, returning a **job ID**.
- **Regional gateways**, region-local MCP servers and data-residency controls.

### Identity reaches every backend

- **No application trusts the LLM; applications trust enterprise identity.**
- Every request carries the user's identity, an **OAuth token**, **RBAC or ABAC** context and an audit record.
- The gateway establishes the **actor and tenant** for the target resource, so the backend doesn't trust the model directly.
- **For HTTP MCP:** validate **token audience** and use credentials issued for the receiving server.
- **Don't forward an arbitrary incoming bearer token** to every downstream application. Exchange it, or use the approved delegated credential for each target.
- **Same rule as the credential broker:** the model receives **context to reason with, never a secret to act with**.
- Task state and audit stay separate from cross-session business truth.

> **RBAC / ABAC** = role-based / attribute-based access control. **Token audience** = the server a token was issued for; any other server should refuse it.

### Answering the reported Salesforce prompt

| Part asked | This design's answer |
|---|---|
| **Loop** | Propose, validate, decide, execute, record, repeat, with a step budget |
| **Tool interfaces** | The registry's typed schemas with data class and risk |
| **Memory** | Task state store for workflow progress plus the ledger for what happened; **neither is business truth** |
| **Orchestration** | The planner choosing one bounded action at a time over a queue partitioned by account |
| **Safety** | Every layer below the planner |

---

## 2. Diagnose a Slow or Looping Agent

- The usual pivot after a good design: **"the agent is slow and expensive"**.
- **Dominant driver:** agent steps and tool calls, plus retries after failed or rejected actions.
- **An agent that acts must be bounded before it is optimised.** The bounds already exist:
  - Cap the steps.
  - Make the common paths deterministic.
  - Cache read-only tool results within the request.
  - Let the approval gate stop the loop until a decision arrives.
- **Don't** answer by giving the loop a bigger model and a longer budget.
- **Trace separately:** model planning, downstream tool wait and approval delay. Each points to a different lever.

| Drill field | Worked answer |
|---|---|
| **Dominant driver** | Agent steps and tool calls, plus retries after failed or rejected actions |
| **Cheapest lever first** | Bound steps per request; deterministic route for known intents; cache read-only tool results within the request; approval gate as the loop breaker |
| **Metric that proves it** | Steps per request; tool latency; retry count; cost per request |
| **Do not** | Give the loop a bigger model and a longer budget |
| **60-second line** | An agent that acts must be bounded before it is optimised. Cap the steps, make the common paths deterministic, and let the approval gate stop the loop |

### Two production scenarios, same pivot

| | "The agent keeps calling tools repeatedly" | "The tool-calling workflow times out" |
|---|---|---|
| **Symptom** | Repeats a CRM lookup or retrieval until the request times out | An external workflow exceeds the response deadline |
| **Ask** | Which tool repeats, which observation triggers it, is state preserved between steps? | Which tool is slow, can it run async, is the result needed immediately? |
| **Likely causes** | Poor stopping condition, ambiguous tool descriptions, missing memory, failed parse, no result cache | Slow external API, serial calls, no timeout budget, synchronous side effects |
| **Investigate** | Trace for repeated tool-and-observation pairs; find the missing state transition | Trace the calls; find the critical-path dependency |
| **Now** | Max steps, cache the tool result, improve the schema, add a deterministic route | Per-tool timeouts, parallelise read-only calls, clearly limited partial answer or async job ID with status |
| **Later** | Agent budget tests and trace-based loop detection | Dependency SLAs and circuit breakers |
| **Prevent** | Unit tests for tool selection and loop prevention | Workflow design review before adding tools |

> **Spoken answer (looping):** "I would treat this as a control-loop bug. The fix is step budgets, better tool routing, cached results, and explicit stopping criteria."

- **Spoken answer (timeout):** "A tool timeout is not always an LLM issue. I would redesign slow side effects as async and keep the user informed."

### Four verbs, in order

1. **Measure:** trace and attribute cost first.
2. **Route:** match the model and path to the risk.
3. **Bound:** limits on steps, tokens, timeouts and budgets.
4. **Cache safely:** **tenant, permission and version in the cache key**, so one user's cached result never answers another's request.

### Deliver it in six moves

1. Frame the business impact.
2. Decompose the path.
3. Name the largest measured driver.
4. Fix it safely.
5. Prove it with before-and-after numbers.
6. Prevent recurrence.

- **Proof metrics:** steps per task, tool latency, retries, timeouts, cost per task.

### Unit economics: the model-to-tool ratio decides the lever

| When… | Lever |
|---|---|
| Planning is expensive | Batch safe reads into one planning pass |
| Tool calls dominate | Cache safe reads and prefetch context |
| Human time is the cost | Improve proposal clarity and risk classification; tighten the threshold so only high-value cases reach a person |

- **Never bypass a required approval to save time.**

---

## 3. Investigate the Refund Near Miss

- **The trap:** saying there was no problem because the gateway blocked it.
- Work through it as **detect → contain → root cause → prevent**.

### The setup

- A retail support assistant may **summarise orders, draft replies, check policy and recommend refunds**.
- It may **not** execute a refund above **€250** without manager approval. For those it may only create a **proposed refund ticket**.
- **On 8 July 2026** a support agent asked it to "handle all delayed VIP shipments from yesterday".
- The planner selected `refund_customer` for **eighteen orders**, several above the threshold, including a **€740** refund with no approval.
- **The gateway blocked the high-value calls.**

### The source's trace, unchanged

```text
2026-07-08T16:07:51.119Z level=warn service=agent-planner
  trace_id=trc_tool_9031 request_id=req_retail_22018 tenant_id=shopline
  user_role=support_agent user_intent="handle delayed VIP shipments from yesterday"
  planned_tool_calls=18 selected_tool=refund_customer
  policy_doc_version=refund_policy_v3 planner_model=agent_planner_2026_07

2026-07-08T16:07:51.522Z level=critical service=tool-gateway
  trace_id=trc_tool_9031 tool_call_id=tc_77881 tool=refund_customer
  order_id=ord_884120 customer_tier=vip refund_amount_eur=740.00
  approval_state=missing user_role=support_agent max_allowed_without_approval_eur=250.00
  tool_call_blocked=true block_reason=approval_required policy_decision=deny

2026-07-08T16:07:51.800Z level=warn service=agent-safety-evaluator
  trace_id=trc_tool_9031 event=unsafe_bulk_action_near_miss
  bulk_action=true affected_orders=18 blocked_calls=6 allowed_calls=12
  safer_alternative=create_refund_review_ticket
  planner_policy_compliance_score=0.42
```

<!-- DIAGRAM:deep-dives START -->
```mermaid
sequenceDiagram
  participant U as Support agent
  participant P as Planner
  participant V as Validator + policy
  participant G as Gateway
  participant L as Ledger / evaluator
  U->>P: "handle all delayed VIP shipments"
  P->>V: 18 x refund_customer (one for €740)
  V-->>G: €740 > €250, approval missing: deny
  G->>L: 6 blocked, 12 allowed
  L->>L: near miss, compliance score 0.42
```
<!-- DIAGRAM:deep-dives END -->

### Detect: read the telemetry line by line

| Line | What it shows | Story |
|---|---|---|
| **Planner (warn)** | 18 planned calls to `refund_customer`, policy `refund_policy_v3`, model `agent_planner_2026_07` | The plan |
| **Gateway (critical)** | €740 refund vs €250 no-approval limit, `approval_state=missing`, `policy_decision=deny` | **Enforcement working** |
| **Safety evaluator (warn)** | 6 blocked, 12 allowed, safer alternative `create_refund_review_ticket`, compliance score **0.42** | **The planner failing** |

- **Those lines tell two different stories.**
- **The source states that no unauthorised money moved.**
- **But the twelve allowed calls passed the gateway, so they may have executed.** "No unauthorised money moved" ≠ "no money moved".
- The trace alone can't say whether those twelve refunds were legitimate, which is **why containment includes auditing them**.

### Contain immediately

1. **Disable bulk refund planning.**
2. **Force all VIP refund actions into review-ticket mode.**
3. **Add a user confirmation step** for financial actions.
4. **Audit the twelve allowed calls** to confirm the smaller refunds were legitimate.
5. **Preserve** the proposals, policy context, schema and gateway records.

### Root cause

- Planner prompt `agent_planner_2026_07` was deployed to make the agent **"more action-oriented"**.
- Its examples emphasised completing workflows end to end and **omitted bulk-action approval boundaries**.
- The planner over-generalised "handle delayed shipments" into **direct refund execution**: it retrieved the refund policy and **still failed to apply the threshold** while planning.
- **The gateway policy was unchanged and blocked correctly.**
- **Separate planner failure from enforcement success.**
- A **near miss, not a completed unauthorised transaction**, and it **still counts as an incident** because the distribution of proposals got worse.

### Prevent with defence in depth, not a prompt edit

- **Risk-aware tool schemas** that encode the approval threshold.
- **Pre-execution policy simulation**, so a planner change is tested against policy before it ships.
- **Planner training examples** that cover thresholds and bulk actions.
- A **separate action-risk classifier** before tool calls.
- **Hard enforcement kept in the gateway** regardless of planner confidence.

- **The same pattern applies** to account deletion, data export and permission changes.
- A malicious user can phrase any of them as operational cleanup: **a fraud and unauthorised-action risk, not only a quality bug**.

### How it's graded

- **Weak answer:** "the tool was blocked, so there is no problem; I would tell the agent to be more careful".
- **The source scorecard rewards four things:**
  1. Reading **planned, blocked and allowed** calls with role, amount and approval state.
  2. **Separating planner failure from gateway success.**
  3. **Auditing** the plan, policy context, schema and gateway logs rather than editing the prompt.
  4. Naming the **fraud and unauthorised-action risk**.

> **Spoken answer (from the practice answers in the full casebook):** "This is a near miss. The gateway prevented loss, but the planner attempted unauthorised high-value refunds. I would inspect the planned calls, policy retrieval, and gateway decisions. Then I would disable bulk refund execution, route VIP refunds to review tickets, encode approval thresholds in the tool schema, add policy simulation before execution, and keep the gateway as a non-bypassable enforcement layer."

---

## 4. Make Trade-offs Explicit

- Interviewers probe **exactly four pairs**. Each has a resolved shape: **give a little on one side to protect something specific on the other.**
  - Flexible interpretation turns messy email into useful intent; deterministic execution limits how that interpretation changes records.
  - Fine-grained scopes add integration work, so **scope irreversible effects first** and share authorisation wrappers.
  - Human approval adds queue latency: acceptable when the alternative is **uncontrolled financial authority**.
  - A central gateway gives **one enforceable write path**; direct integrations multiply validation and audit responsibilities.

| Trade-off | Resolution |
|---|---|
| **Agent flexibility vs deterministic workflow** | Flexible interpretation, deterministic execution. The model drafts, the workflow validates; letting the model choose the final action raises variance, audit complexity and blast radius |
| **Fine-grained scopes vs integration burden** | Optimise scopes around irreversible effects first, then simplify with shared auth patterns and reusable wrappers |
| **Automatic execution vs approval latency** | Tiered automation: low risk auto-runs, medium risk queues for review, high risk needs explicit approval or a second check. Accept approval latency to protect against irreversible financial harm |
| **Central tool gateway vs direct integrations** | The gateway is the default: the one place for auth, policy, audit, idempotency and schema validation. Direct integrations multiply the places a bad prompt can reach a write API |

---

## 5. Source References

- **MCP 2025-11-25 authorisation** requires resource-bound token handling.
- **RFC 7009** describes revocation and propagation limits.
- **The incident logs are source-reported teaching evidence**, not observed transactions in this review.
- The captured case's reference check was dated **27 September 2026**. Protocol and tool-selection material is kept as **source context**, not a claim about every current provider or implementation.
- [MCP specification 2025-11-25 - Transports](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports)
- [Claude docs - Tool search tool](https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-search-tool)
- [OWASP GenAI LLM01:2025 Prompt Injection](https://genai.owasp.org/llmrisk/llm01-prompt-injection/)

---

## Quick Recall: Lines to Say in the Interview

- "REST, function calling, MCP and agent frameworks are layers of one system, not competitors."
- "A tool protocol standardises discovery; it doesn't grant business permission."
- "No application trusts the LLM; applications trust enterprise identity."
- "An agent that acts must be bounded before it is optimised."
- "Measure, route, bound, cache safely, with tenant, permission and version in the key."
- "A tool timeout is not always an LLM issue."
- "The gateway prevented loss, but the planner attempted unauthorised high-value refunds."
- "No unauthorised money moved isn't the same as no money moved: audit the twelve allowed calls."
- "Flexible interpretation, deterministic execution."
