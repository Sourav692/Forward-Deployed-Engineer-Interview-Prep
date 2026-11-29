# Enterprise Coding Assistant — Technical Deep Dives (Interview Format)

> **The goal:** answer the follow-ups on cache correctness, source protection, failure behaviour and the latency-and-cost pivot without loosening a permission or a budget.

## 30-Second Cheat Sheet

- **Cache placement:** the scoped completion cache sits **in front of** embedding, retrieval and the model. A cache after the expensive work saves nothing.
- **Exact match first.** A semantic cache adds **false-match risk**, so it needs a conservative threshold and a **false-hit budget**.
- **The key:** tenant, permission signature, repository and content version, prompt and model route, language, task context. An ACL change **invalidates now**, not at expiry.
- **Cross-scope cache hit = security incident:** disable the cache path and purge.
- **Source flows** host → index → prompt for the requesting developer → that developer's editor. **Never** into training or to a third party without contract.
- **Telemetry records the event, never the code.** Store a hash; the hash still needs its own access and retention policy.
- **Degrade to silence on availability, fail closed on access.**
- **The pivot ("slow and expensive"):** measure, route, bound, cache safely. Not a global model downgrade.

---

## 1. Exact Completion Reuse, Semantic Reuse and Invalidation

### Where the cache sits

- **A cache placed after the expensive work saves nothing.**
- The scoped completion cache sits **immediately in front of** the embedding service, the vector database and the model.
  - A valid hit **skips all three** and goes to **output validation**.
- **What gets cached is what repeats:** framework boilerplate, standard algorithms, popular API usage.
- Cache-first speeds up **repeated requests only**. A miss still goes through the funnel and the permission-filtered index.

### Two ways to match

| Cache | How it matches | Risk |
|---|---|---|
| **Exact match** | Reuses a completion only when the key is identical: same scoped request, same code version, same prompt version | Can still be wrong if the key **omits** relevant buffer text, suffix, dependency versions or policy state |
| **Semantic** | Embeds the request, finds the nearest stored request, reuses its answer when similarity passes a **threshold** | Adds a **false-match risk** beyond exact matching: close wording can expect different code |

### The false-match example

- Illustrative: completing `total = sum(` inside an **invoice module** and inside a **metrics module**.
  - They look nearly identical but need **different helpers**.
- A naive semantic cache serves the wrong answer **confidently**. The answer isn't stale, just **wrong for this request**.
- **So:**
  - Tune the threshold **conservatively**.
  - Set a **measurable false-hit budget** beside the hit-rate goal.
  - **Never match across permission scopes or tenants**, however close the wording.

### Invalidation

- **Exact-match entries clear cleanly** when the code they answered from changes.
- **A semantic cache** must decide when a stored answer's whole **neighbourhood of similar requests** is no longer trustworthy.
- That's why **exact match is the safer starting point**, and semantic caching comes next **only when the hit rate justifies the risk**.

### The cache key

- **Tenant**
- **Permission signature**
- **Repository and content version**
- **Prompt and model route**
- **Language**
- **Task context**, where relevant

- **A role change or repository ACL change invalidates the affected entries.** Revocation can't wait for a convenient expiry.
- **A cached completion is still validated** before display.
- **A hit that crosses a permission scope is a security incident** even if the code compiles: **disable the cache path and purge** the affected entries.

<!-- DIAGRAM:deep-dives START -->
```mermaid
sequenceDiagram
  participant D as Developer IDE
  participant C as Completion cache
  participant I as Permission mirror + index
  participant V as Validator
  D->>C: keystroke, key = tenant + permission + version + prompt
  C-->>D: hit only inside the same scope
  I->>C: ACL revoked (no new push): invalidate entries now
  D->>C: same request after revocation
  C->>I: miss, recheck access at retrieval
  I-->>V: only authorised snippets reach the prompt
  V-->>D: validated suggestion, or nothing
```
<!-- DIAGRAM:deep-dives END -->

### Two more caches beside it

| Cache | What it reuses | What it doesn't do |
|---|---|---|
| **Prompt-prefix cache** | Provider-supported processing of an **identical leading prefix**, such as stable instructions and repository conventions | Doesn't return a completion, remove access checks or guarantee only the tail is tokenised. Eligibility, invalidation, read/write charges and retained state **depend on the serving implementation** |
| **Embedding cache** | Vectors for chunks unchanged since the last push | Doesn't return an answer |

- **Neither returns an answer and neither grants access**, and neither replaces tenant and repository scope.
- They save tokens and indexing work. **The completion cache saves the whole request.**

> **Soundbite:** "Exact-match caching is the safer starting point. A similarity-threshold cache risks confidently serving a wrong answer for two questions that are close in wording but expect different answers, and it must never match across permission scopes."

---

## 2. Source Protection Without Building a Second Code Store in Telemetry

### Say which way code flows

- **Source code is the most sensitive asset** in the pipeline. The design is judged on **how little of it moves**.
- **It flows:**
  1. Code host → index, under the host's permissions.
  2. Index → prompt, **only for the requesting developer**.
  3. Model → **that same developer's** editor.
- **It never flows** into training, or to a third party, without an **explicit contract** and a **deployment decision by the customer**.

### The controls that follow

- [ ] Never train foundation models on private enterprise code **without explicit consent**.
- [ ] Encrypt **in transit and at rest**.
- [ ] Enforce **repository-level access control** and organisational permissions during retrieval.
- [ ] **Mask secrets** and credentials before context leaves the IDE, and **scan generated output** again.
- [ ] Support deployment inside the customer's **private environment** for regulated industries.
- [ ] Keep **audit logs**.

- **IP and licensing** (from the enterprise prompt): the licence check in validation keeps public code under an **incompatible licence** out of suggestions.

### Telemetry: record the event, never the code

Each event holds:

- Task type
- Latency by stage
- Cache hit or miss
- Tokens in and out
- Model version
- Prompt template version
- Validation outcome
- Accept, partial accept or reject

**Store a hash of the suggestion, never the suggestion itself**, so a repeated complaint about the same output can be matched.

### What event-only telemetry can't do, and what to use instead

- These fields locate **timing and route regressions**.
- They **can't reconstruct the semantic reason** every suggestion failed.
  - Use a **source-free golden set** and **local diagnostics** for reproduction.
  - Any **separately consented debugging capture** needs its own access and retention rules.
- They keep the telemetry store **out of scope for a source-code breach**, so observability doesn't become a **second code repository**.
- **Source's caution:** a hash still **links events to code**, so it needs its own access and retention policy. It isn't anonymisation by itself.

---

## 3. Degrade to Silence, Fail Closed on Access

- **A wrong suggestion is worse than no suggestion.** A suggestion the developer may not see is a **breach**.
- So: **degrade to silence** on availability problems; **fail closed** on permission problems.

| Fails | Behaviour |
|---|---|
| Backend unreachable | No suggestion; the editor keeps working; the extension retries in the background |
| Vector database down | Completion from local context and cache only; slow-path retrieval reports degraded |
| Small model over budget | **Suppress** rather than show it late; log the stage that overran |
| Large model unavailable | Slow-path requests queue with a **visible status**; completion is unaffected |
| Validation service down | **No suggestion. Never show unvalidated code** |
| Permission mirror stale | Retrieval **refuses** chunks whose ACL version is older than the last push; index refresh is triggered |
| Cache serves across a permission scope | Treated as an **incident, not a bug**; the cache key must include the permission scope |
| Secret detected in context or output | **Masked** before the prompt; **suppressed** after the model; audit event |

### Two rows, followed through

- **Vector database down** (availability):
  - The developer still gets completions from the **current file and safe cache hits**.
  - Telemetry marks retrieval as **degraded**.
- **Permission mirror stale** (access):
  - Retrieval **refuses the affected chunks outright**.
  - Guessing about access is **the one thing the design never does**.

### Source's qualification on the stale-mirror row

- **An ACL version isn't a code-push version.**
- Someone can **lose access without any new code being pushed**.
- So a permission change must **invalidate cached entries and force a recheck on its own**, not wait for the next push.

### The secret row works both ways

1. **In the context:** masked **before** the prompt is assembled.
2. **In the output:** the suggestion is **suppressed** and an **audit event** is written **without storing the secret**.

### Diagnosing cost and latency trouble

- Trace: input context size, output tokens, cache hit rate, first-token time, total p95, acceptance, **cost per thousand completions**.
- **Trim context and cap generated length** before moving every request to a stronger model.

---

## 4. Diagnose Slow Suggestions and Rising Cost

- **The usual pivot:** "the completions are slow and the bill is rising".
- **Dominant drivers:** input tokens and output tokens inside a **hard latency budget**.

### The ten-minute pivot card (source's self-drill)

| Card field | Answer |
|---|---|
| **Dominant driver** | Output tokens and context size inside a hard latency budget |
| **Cheapest lever first** | Context funnel so only nearest files enter the prompt; prompt-prefix caching; small fast model for completions, strong model only for explicit refactors; cap completion length |
| **Metric that proves it** | First-token latency; tokens per completion; acceptance rate; cache hit rate |
| **Do not** | One big model for completions and chat alike |
| **60-second line** | "Completions are a latency product. Funnel the context, cache the prefix, keep completions short and fast, and reserve the strong model for the tasks a user waits for." |

### The two drivers behind almost every cost surprise

| Driver | Why it grows | The fix | Watch out |
|---|---|---|---|
| **Input tokens** | The funnel loosens. Teams count the cursor line and forget the system prompt, retrieved snippets and history, so the bill rises with **flat traffic** and quality drops because the model is distracted | Trim, compress and deduplicate context; cache the static prompt parts; watch first-token latency separately | |
| **Output tokens** | Completions run long; teams measure **requests**, not generated tokens | Maximum-token cap, concise templates, short defaults, longer expansion on demand | A cap set **too low** gives incomplete suggestions, so check acceptance after changing it |

### Four verbs, in order

1. **Measure:** trace latency and tokens by stage first.
2. **Route:** match the model to the task.
3. **Bound:** cap context, completion length and timeouts.
4. **Cache safely:** put the **permission scope and prompt version** in the key.

### The wrong response

- **A global model downgrade, or one large model for every path**, is wrong for a measured context problem.
  - It weakens the explicit tasks that need reasoning.
  - It leaves the oversized prompt in place.
- **A cheap suggestion developers keep rejecting hasn't improved anything.**

> **Soundbite:** "Completions are a latency product. Funnel the context, cache the prefix, keep completions short and fast, and reserve the strong model for the tasks a user waits for."

---

## 5. References and Where the Case Comes From

### Boundaries on the claims

- **GitHub code referencing** describes matching against **public-code indexes**, not blanket licence clearance.
- **Claude prompt caching** documents prefix reuse and **provider-specific** cache behaviour.
- **The latency allocations are illustrative, not benchmarks.**
- The source fact-checked its claims on **27 September 2026**.
- **The most important qualification is the latency target:**
  - GitHub's talk about its completion service described a **sub-200 ms mean** service target, **not a 300 ms p95**.
  - The **300 ms p95** here is **this case's own interview requirement**.

### What the source combined

The source page folds one worked design and one practice prompt into a single read, using the source's own section numbers.

| Case in the group | What it contributes here |
|---|---|
| AI-Powered Coding Assistant, Copilot-class, with a sub-300 ms target set by the case (**anchor**) | The design, funnel, cache, routing, validation, latency arithmetic, security and follow-ups (source sections 1 to 14) |
| OpenAI-style practice prompt, Enterprise AI Coding Assistant | The discuss list folded into indexing, validation and evaluation (sections 3, 8 and 12); its productivity follow-up in the sixty-minute plan (section 14) |
| Self-drill, Drill Add-ons tab | The latency and cost pivot (section 15) |
| Cross-cutting tutorials on caching, CI/CD, prompt injection and egress; cost drivers 1 and 2 | Cache placement, validation, source protection and the pivot (sections 6, 8, 10 and 15) |

### Reference list (each supports one claim)

| Reference | Claim it supports |
|---|---|
| [ZenML LLMOps DB: GitHub's low-latency global code completion service (copilot-proxy talk, 2024)](https://www.zenml.io/llmops-database/building-a-low-latency-global-code-completion-service) | GitHub discussed a sub-200 ms mean target; the 300 ms p95 is the case's own |
| [Shi et al. 2023, Large Language Models Can Be Easily Distracted by Irrelevant Context](https://arxiv.org/abs/2302.00093) | Irrelevant context can lower answer quality, which is why the funnel trims |
| [Liu et al. 2023, Lost in the Middle](https://arxiv.org/abs/2307.03172) | Models use long contexts unevenly |
| [Huang et al., Neural Code Completion Tools Can Memorize Hard-Coded Credentials](https://arxiv.org/abs/2309.07639) | Code models can emit memorised secrets, so output scanning lowers the risk but can't promise "never" |
| [GitHub code referencing (Enterprise Cloud docs)](https://docs.github.com/en/enterprise-cloud%40latest/copilot/concepts/completions/code-referencing) | Matching against public-code indexes, not blanket licence clearance |
| [GitHub Docs: GitHub Copilot code referencing](https://docs.github.com/en/copilot/concepts/completions/code-referencing) | Licence checks on verbatim public-code matches |
| [Claude prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) | Prefix reuse and provider-specific cache behaviour |
| [OWASP GenAI LLM01:2025 Prompt Injection](https://genai.owasp.org/llmrisk/llm01-prompt-injection/) | Injected text can steer output even when the model has no tools |
| [OpenAI API docs: GPT-4o model page (snapshots)](https://developers.openai.com/api/docs/models/gpt-4o) | A moving alias can be repointed; dated snapshots stay fixed |
| [Claude docs: Models overview](https://platform.claude.com/docs/en/about-claude/models/overview) | Model IDs are pinned snapshots |

---

## Quick Recall: Lines to Say in the Interview

- "A cache placed after the expensive work saves nothing."
- "Exact match first; a semantic cache needs a conservative threshold and a false-hit budget."
- "A cross-scope cache hit is an incident: disable the path and purge."
- "Revocation can't wait for expiry, and an ACL change isn't a code push."
- "Telemetry records the event, never the code. A hash still needs its own policy."
- "Degrade to silence on availability; fail closed on access."
- "Validator down means no suggestion."
- "Measure, route, bound, cache safely."
- "GitHub's figure was a sub-200 ms mean; the 300 ms p95 is this case's own."
