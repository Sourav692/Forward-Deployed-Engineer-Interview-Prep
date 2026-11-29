# Agent Platform for Non-Technical Users — Quick Review (Interview Format)

> **One sentence:** non-technical intent becomes a reviewable spec, and deterministic routing, guardrails, idempotency and checkpointing decide whether a real action runs once and recovers safely.

## 30-Second Cheat Sheet

- **Ask first:** how non-technical, which channels, read-only or destructive, blast radius, multi-tenant from day one.
- **The path:** adapter → tenant **Event** → priority → **entity lock** → pinned-spec orchestrator → typed args → **idempotency** → guardrail → scoped tool → checkpoint.
- **No LLM in the demonstrated engine.** A future model proposes values or a draft spec; **code and humans authorise actions**.
- **Idempotency key** `{tenant_id}:{run_id}:{step_name}:{args_hash}`, checked **before authorisation or billing**.
- **Ordered deny:** step cap, real-dollar spend cap, shadow, not-live, missing destructive-action authority.
- **Failure story:** **$500** against a **$50** cap is refused, never clamped; two bugs, one fix each.
- **Promote one stage at a time**, never self-approved.

---

## 1. Ask first, then draw the path

### Ask first

1. How **non-technical** is authoring?
2. Which **channels**?
3. **Read-only or destructive** actions?
4. **Blast radius**?
5. **Multi-tenant** from day one?

### The whiteboard path

**channel adapter → canonical tenant Event → live-trigger priority → entity lock → pinned-spec orchestrator → typed args → action idempotency → guardrail or approval → scoped tool → checkpoint and trace**

- The demonstrated engine has **no LLM**.
- A future model **proposes values or a draft spec**; **code and humans authorise actions**.

---

## 2. Five rules and the failure story

### Five rules

1. **Priority** chooses which workflow should run; a **lock** stops two that can collide.
2. **Resume and fresh execution share one loop** at `next_step_index`.
3. Key idempotency on `{tenant_id}:{run_id}:{step_name}:{args_hash}`; check it **after caller and tenant access, before authorisation or billing**.
4. The guardrail **denies in order**: step cap → real-dollar spend cap → shadow → not-live → missing destructive-action authority.
5. Promote `DRAFT → TESTING → SHADOW → LIVE → AUTONOMOUS`, **one step at a time, never self-approved**.

### The failure story

- A **$500** refund against a **$50** tenant cap is **refused, never clamped**.

| Bug | What went wrong | Fix |
|---|---|---|
| **Wrong cost** | Checked a **nominal API fee** against a **$5** cap | Correct the amount: read the real refund amount |
| **Replay** | Charged the cap again **despite no second refund** | Place **idempotency before authorisation** |

- The source demo has **21 deterministic tests**.
- **Caveat:** its **in-process stores** still need **durable shared replacements** for production.

> **60-second close (source):** "Non-technical intent becomes a reviewable spec. Deterministic routing, guardrails, idempotency and checkpointing decide whether a real action can run once and recover safely; the model never grants itself authority."

---

## 3. Key takeaways

| Topic | Takeaway |
|---|---|
| **Framing** | The hard part is **trust, not tool selection**; the framing sentence goes on the board in the **first two minutes** |
| **Anchor** | One **$500** refund against a **$50** cap, on an autonomous workflow **without an allow-list entry**, anchors every later claim |
| **Requirements** | Stated as **testable guarantees**, each with a **named owner** in the architecture |
| **Architecture** | One diagram: adapters, **two-check routing**, a checkpointed orchestrator and a guardrail on every step, with **three named exits** |
| **Channels** | Every channel is translated **once at the edge** into a **six-field** canonical event |
| **Routing** | **Priority** answers which workflow should run; the **entity lock** answers whether two can run at once |
| **Spec** | The workflow is **declarative data** the orchestrator walks; the model fills **only typed, validated values** |
| **Durability** | The checkpoint is `next_step_index`; **resume and a fresh run share one loop** |
| **Idempotency** | The key is **on the action**; the replay check runs **before authorisation** because **cost is a side effect too** |
| **Guardrail** | **Five ordered deny rules** decide every step; autonomy **raises the ceiling without removing it** |
| **Promotion** | **Four rollout gates** each answer one question; only someone **other than the author** may promote |
| **Gaps** | The **no-LLM choice** and the **in-process stores** are named gaps with sized fixes, not hidden ones |
| **Cascade Robotics** | Adds the **three-layer map**, the fixture and the **shared decision shape** |
| **The hour** | Goes to **determinism, the guardrail and durability**; the close is a **week-one plan** |
| **Cost pivot** | **Caps per run, budgets per tenant, idempotent actions and a breaker** |

---

## Flashcard Drill

<!-- DIAGRAM:quick-review START -->
The HTML version has an interactive flashcard deck built from this page. Cards marked "added" come from the full casebook's Practice follow-ups. Every page card's answer also appears in the sections above.
<!-- DIAGRAM:quick-review END -->

---

## Quick Recall: Lines to Say in the Interview

- "The hard part is trust, not tool selection."
- "A $500 refund on a $50 cap is refused, never clamped."
- "Priority chooses which workflow should run; a lock stops two that can collide."
- "Resume and a fresh run share one loop at `next_step_index`."
- "The replay check runs before authorisation, because cost is a side effect too."
- "Step cap, spend cap, shadow, not-live, authority: deny in that order."
- "Autonomy raises the ceiling without removing it."
- "The model never grants itself authority."
