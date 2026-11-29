# Enterprise Chatbot Platform — Quick Review (Interview Format)

> **One sentence:** a platform staff choose over the free option, where prompts are classified before they leave, retrieval obeys the asker's live permissions, every turn is audited and the provider's disappearance is already planned for.

## Recall the Two Bars, the Turn and the Gates

### The result

- **Move AI use off consumer tools.** The ChatGPT clone is only the feature.
- **Hold two bars together:**
  - Nothing leaves without an agreement we control.
  - TTFT near the free tool.
- **Success:** consumer-AI egress (already in the proxy logs) **down 80% within two quarters** while weekly active use reaches **50%**.
- **Raise build versus buy before you're asked.** The usual answer is a **hybrid**: buy the model, build orchestration, connectors and governance.

### The coherence rule

- **Identity at the session, re-checked every turn.**
- **Nothing enters the context window** until it has passed policy and landed in audit.
- **One path into the prompt.**

### The turn

**authorise → idempotency check → scan input → assemble with the asker's permissions → admit on the assembled size → route by classification before cost → stream with an overlapping output scan → finalise, record usage and audit on every path**

- **Output scan:** **256-character** windows, **64** overlap.
- **If the audit write fails, the turn fails.**

---

## Numbers to Recall

> **Caveat:** all are the source's **planning assumptions**, not measurements.

| Quantity | Value | Why it matters |
|---|---|---|
| **Turns a day** | 576,000 (12,000 DAU × 48) | Starting point for load |
| **Peak turns a second** | ~40 (16 average × 2.5) | Arrival rate for Little's Law |
| **Concurrent streams** | 800 (40 × 20 s) | Sizes relay tier and load balancer limits |
| **Peak tokens a minute** | ~5.8M (40 × 2,400 × 60) | Provider TPM binds first, in a contract |
| **TTFT target** | p95 < 1.0 s, p99 < 2.0 s | The adoption bar |
| **History cost by turn 40** | ~820 turns' worth of input | Why the head is pinned and history compacted |
| **Cost per user** | ~$22 estimated vs ~$30 vendor seat | Cost doesn't justify building; capability does |
| **Full adoption** | ~320 turns/s, ~6,400 streams, ~46M tokens/min | Route across deployments early |

---

## Permissions

- **Re-authorise every turn.**
- `effective assistant scope = assistant scope ∩ viewer's live permissions`. **A scope caps and never grants.**
- **Index ACLs are a pre-filter only.** The deciding check runs live and **drops unresolvable chunks**.
- **The index may be eventually consistent; permissions may not.**

---

## Failure Responses

| Failure | Response |
|---|---|
| **Over-scoped assistant** | Intersection, publish review, usage-spike alert |
| **Injection** | No authority for untrusted content; no write tools; permission filtering caps the prize; canaries in eval |
| **Stale revocation** | Live check, short TTL, pushed invalidation, nightly drift job as a **security** metric |
| **Provider outage** | Breaker, labelled fallback, shed background work, capped jittered retries, audited route changes, game day |
| **Stream stops at token 300 under HTTP 200** | It has **failed**. Count `done` events. |

---

## Rollout

| Phase | Adds | Gate |
|---|---|---|
| **Alpha** | Plain chat | TTFT and audit |
| **Beta** | Permission-aware retrieval | **Zero** boundary violations |
| **GA** | Attachments and a second provider | Capacity and spend |
| **Assistants** | Governed assistants | Scope intersection, reviewers |

- **One new risk class per phase.**
- **Read the DLP block rate with its false-positive rate.**
- **Consult the works council before the beta.**

---

## Flashcard Drill

<!-- DIAGRAM:quick-review START -->
The HTML version has an interactive flashcard deck built from this page. Cards marked "added" come from the full casebook's Practice follow-ups. Every page card's answer also appears in the sections above.
<!-- DIAGRAM:quick-review END -->

---

## Closing Line

> **Closing line:** "A platform staff choose over the free option: prompts classified before they leave, retrieval obeying the asker's live permissions, an audit trail for every turn, and the provider's disappearance already planned for. Uptake is the safety result."
