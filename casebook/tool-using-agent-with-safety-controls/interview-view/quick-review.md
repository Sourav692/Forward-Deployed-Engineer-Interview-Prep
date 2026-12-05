# Tool-Using Agent with Safety Controls — Quick Review (Interview Format)

> **One sentence:** the model proposes; deterministic systems decide; the idempotent gateway executes once and records a receipt.

## 30-Second Cheat Sheet

- **Name the disagreement** between operations, security and finance in the **first two minutes**. It is the design problem.
- **Business systems own truth. Workflow state owns progress.**
- **Four controls:** untrusted observations, narrow credentials, validated proposals, bounded dangerous dimensions.
- **Fail writes closed** on missing policy, credentials or durable evidence. **Reconcile** lost responses, never repeat them.
- **Sizing:** 50,000 users, **20** peak tasks/s, **10** actions/task, **40 to 60** model calls/s in bursts.
- **Zero** observed unsafe and duplicate effects gate each expansion.
- **Near miss:** 18 planned, **6 blocked, 12 allowed**, **€740** vs a **€250** no-approval limit.
- **Reusable control plane:** policy, broker, approval, gateway, ledger. Customers bring adapters and configuration.

---

## 1. Recall the Proposal-to-Receipt Contract

### Ask first

1. Which actions are **reversible**?
2. Where does the **money boundary** sit?
3. **Whose identity** does the agent act as?
4. What needs **approval**?
5. Which systems are the **record**?
6. What must **audit** keep?
7. How do we **stop in-flight work**?
8. What is the **peak task and tool load**?

### The request path

**authenticate → propose one step → resolve a registered tool → validate arguments and data class → evaluate policy → obtain approval if needed → mint a scoped capability → execute with an operation key → persist the receipt → decide whether to continue**

- **Business systems own truth. Workflow state owns progress.**

### Controls and records

- **Keep** observations untrusted, credentials narrow, proposals validated, dangerous dimensions bounded.

| Required record | What it is |
|---|---|
| **Task** | Progress |
| **Tool definition** | The legal operation |
| **Proposal** | A recommendation |
| **Policy decision** | Authority |
| **Approval** | Human sign-off bound to a snapshot |
| **Receipt** | Proof of execution |

- **Recheck** approval snapshot and expiry.
- **Fail writes closed** on missing policy, credentials or durable evidence.
- **Reconcile lost responses** instead of repeating them.

### Numbers and scale

| Item | Value |
|---|---|
| Users | **50,000** |
| Peak tasks | **20/s** |
| Actions per task | **10** |
| Model calls in bursts | **40 to 60/s** |

- *These are the source's assumptions.*
- **At tenfold growth:** partition and apply backpressure.
- **Tool and value limits constrain damage as well as load.**
- **Large catalogs** need task-relevant schema discovery and **enterprise identity at every backend**.

### Rollout

- [ ] **Read-only** comes first.
- [ ] Then **reversible CRM writes** with proven rollback.
- [ ] **Money stays reviewed** in the pilot.
- [ ] **Zero observed unsafe and duplicate effects** gate each expansion.
- Watch **denials, overrides, approval delay and business completion** together.
- **A kill switch withdraws new authority and pauses work, but can't undo completed effects.**

### The two pivots

**Refund near miss:**

- **Eighteen** refunds planned, **six** blocked, **twelve** allowed.
- The **€740** request exceeded the **€250** no-approval limit.
- **Distinguish** the planner's unsafe proposals from the gateway's successful denial.
- **Audit the twelve allowed operations** as well as the six blocked ones.

**Slow or looping work:**

- Trace → route known intents → bound steps and retries → cache safe reads (**tenant, permission and version in the key**) → move slow effects to async jobs.
- **Never extend an unbounded loop to make it more capable.**

### Reuse and the final mental model

- **Policy, broker, approval, gateway and ledger** are the reusable control plane. Each customer brings **adapters and configuration**.
- **Final mental model:** propose → validate → decide → approve if needed → scope the credential → execute once → record → stop or repeat within budget.

> **Closing line:** "I would let the model interpret and propose, keep authority in policy and approval, execute only through a scoped idempotent gateway, and expand autonomy only when unsafe and duplicate effects stay at zero."

---

## Flashcard Drill

<!-- DIAGRAM:quick-review START -->
The HTML version has an interactive flashcard deck built from this page. Cards marked "added" come from the Practice self-checks in the full casebook. Every page card's answer also appears in the sections above.
<!-- DIAGRAM:quick-review END -->

---

## Quick Recall: Lines to Say in the Interview

- "The model proposes; deterministic systems decide; the gateway executes once and records a receipt."
- "Business systems own truth; workflow state owns progress."
- "Fail writes closed on missing policy, credentials or durable evidence."
- "Reconcile a lost response; never repeat it."
- "Twenty tasks a second, ten actions each, forty to sixty model calls a second in bursts."
- "Zero unsafe and zero duplicate effects gate each expansion."
- "Eighteen planned, six blocked, twelve allowed: audit the twelve."
- "A kill switch withdraws authority but can't undo completed effects."
