# Enterprise Coding Assistant — Quick Review (Interview Format)

> **One sentence:** a private-code completion is a context and latency product. Cache early, retrieve only authorised snippets, use a small LLM, validate, then show.

## 30-Second Cheat Sheet

- **Ask first:** p95 and first-token target, IDEs and tasks, whole-repo context, the **code-host ACL**, on-prem, **training consent**, validation rules, peak load, productivity proof.
- **On push:** symbol and dependency chunks, embeddings, index **with ACL metadata**.
- **On a keystroke:** funnel → **scoped cache** or authorised retrieval → **small LLM** → **validation** → editor.
- **The numbers:** p95 **under 300 ms**; ~10 + ~40 + ~200 + ~50 uses the whole limit, so **reserve headroom**; first token **under 100 ms** (example).
- **Five rules:** funnel, exact cache first, route by task, validate before display, no source in training or telemetry.
- **Failures:** availability → **silence**; permissions → **fail closed**; cross-scope cache hit → **incident**.
- **Release:** acceptance per task, language and repository; **zero** cross-repository and secret leaks; silent mode, one team, one repository at a time.

---

## 1. The Flow and the Numbers

### Ask first

1. Real-time **p95** and **first-token** target?
2. **IDEs, languages and tasks?**
3. **Whole-repo** context?
4. The **code-host ACL**?
5. **Private or on-prem** requirement?
6. **Training consent?**
7. **Validation rules?**
8. **Peak load and cost budget?**
9. How will **productivity be proven**?

### The whiteboard path

**On push:** code host and ACL → symbol and dependency chunks → embeddings → index with ACL metadata

**On a keystroke:** extension → authentication → context funnel → scoped cache hit **or** authorised retrieval → small LLM → validation (syntax, APIs, secrets, licence, unsafe patterns) → editor

- **Explicit tasks** take a **larger reasoning model** on a separate slow lane.
- **The core product is a routed assistant.** A tool-using chat mode is a **separate acting-agent surface** with its own tool and approval controls.

### Numbers

| Item | Value |
|---|---|
| Inline p95 | **Under 300 ms** |
| Cache check | ~**10 ms** |
| Context assembly | ~**40 ms** |
| Streamed inference | ~**200 ms** |
| Validation | ~**50 ms** |
| Sum | Uses the **whole limit**, so reserve headroom |
| First-token target | **Under 100 ms** (example) |
| Cost metric | Per **thousand completions**, not only per request |

- The stage budget is **illustrative**.

---

## 2. Rules, Failures and Release

### Five rules

1. **Funnel** repository → signals → ranked authorised snippets → prompt. **Never send the repo.**
2. **Exact cache first.** Semantic cache only with a **conservative threshold** and a **tenant, permission and version key**.
3. **Small model for completion**; large model for explicit explain, test, fix and refactor.
4. **Symbol-index and security validation before display.** Validator down means **no suggestion**.
5. **Source stays out of training** without consent, and **out of telemetry always**.

### Failure card

| Failure | Behaviour |
|---|---|
| Backend slow or down | **Silence** |
| Index down | Authorised local context or safe cache |
| ACL stale | **Refuse** the affected snippet |
| Cache crosses scope | **Incident:** disable and purge |
| Secret in output or failed validation | **Suppress** |
| Large model down | Visible slow-task queue, **hot path protected** |

### Evaluation and rollout

- **Product signal:** acceptance per task, language and repository.
- **Productivity test:** a **matched-control** comparison of time-to-merge, rework and defects, with **power decided in advance**.
- **Gates:**
  - [ ] **Zero** cross-repository leaks
  - [ ] **Zero** secret leaks
  - [ ] Hallucinated APIs **blocked**
  - [ ] p95 **under 300 ms**
- **Rollout:** one repository and **three developers** with different access → **silent mode** → live for **one team** → add repositories and tasks **one at a time**.

### Takeaways to recall

- **Both constraints** are set before the first box is drawn.
- **Every context signal** carries a cost and a permission.
- **Hot and slow paths** share the index and nothing else.
- **Source transfers** are minimised and mapped across each service boundary, with no source in telemetry or unconsented training.
- **Availability failures** degrade to silence; **permission failures** fail closed.
- **The latency pivot** is answered with the funnel, the prefix cache, the small model and a completion cap.

> **Memory line:** "Cache first, retrieve on a miss, route by task, validate before display."

---

## Flashcard Drill

<!-- DIAGRAM:quick-review START -->
The HTML version has an interactive flashcard deck built from this page. Every card marked "page" has its answer in the sections above; cards marked "added" come from the Practice follow-ups in the full casebook.
<!-- DIAGRAM:quick-review END -->

---

## Quick Recall: Lines to Say in the Interview

- "A private-code completion is a context and latency product."
- "Cache first, retrieve on a miss, route by task, validate before display."
- "Never send the repo: repository, signals, ranked authorised snippets, prompt."
- "Ten, forty, two hundred, fifty uses the whole 300, so I reserve headroom."
- "Validator down means no suggestion."
- "Availability failures go silent; permission failures fail closed."
- "A cache hit across scope is an incident: disable and purge."
- "Zero cross-repository and secret leaks, or it doesn't ship."
