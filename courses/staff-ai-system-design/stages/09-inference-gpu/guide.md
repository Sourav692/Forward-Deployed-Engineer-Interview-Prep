# Stage 9: Inference and GPU Infrastructure

Alice's supplier workflow now has an approved behaviour and release process. But hosted generation cost, queueing and data-path constraints motivate a comparison with self-hosted inference, where the platform runs the model on its own GPUs. Keep the Model Gateway responsible for approved routes and stable operations. Do not replace an uncertain hosted call with an automatic second call merely because another GPU or endpoint is available.

This is the same hypothetical platform. The gateway executes injected fixture transport while composing actual Stage 5 budget, Stage 6 security and Stage 8 release code. The GPU worksheet performs memory arithmetic only. No model, GPU, tokeniser, container cluster or real provider runs. All architecture sizes, utilisation and costs are assumptions, not benchmarks or current prices. Estimated study time: six to eight hours.

## 1. Understand the Problem

**In this part:**

- Recall which earlier guarantees an inference route must keep.
- Tell apart four different reasons to change the serving architecture.
- Define prefill, decode, KV cache, TTFT, ITL and inference parallelism.

### Inherit the Approved Runtime

**What you need from earlier stages.** The coverage table says what changes for each idea.

- [Stage 1](../01-mvp/guide.html): estimation.
- [Stage 2](../02-distributed-execution/guide.html): bounded concurrency and "unknown" remote outcomes.
- [Stage 3](../03-enterprise-knowledge/guide.html): retrieval with access checks and provenance.
- [Stage 4](../04-application-scaling/guide.html): safe immutable caches.
- [Stage 5](../05-overload-fairness/guide.html): admission, queues, backpressure, fair shares and token budgets.
- [Stage 6](../06-enterprise-security/guide.html): trusted routes, current policy, audit and egress.
- [Stage 7](../07-reliability-consistency/guide.html): read consistency and critical-path latency.
- [Stage 8](../08-evaluation-releases/guide.html) and [ADR-008](../../architecture/decisions/ADR-008-versioned-quality-releases.md): evaluated bundles, release pointers and versioned telemetry.

```mermaid
flowchart TD
 C[Protected supplier request] --> R[Approved release bundle]
 R --> G[Model Gateway adapter]
 G --> P[Hosted provider: finite budgets]
 P --> D[Saved result and versioned evidence]
```

Before diagram. The hosted provider is a logical boundary with no measured performance. Approval and current data policy stay separate decisions.

### Identify the Real Pressure

Each pressure needs its own evidence:

- an enterprise requires a particular network or data-handling path
- it requires a reproducible model revision
- time to first token rises at busy times at an unchanged average rate
- self-hosted weights fit a GPU, but long contexts fill the rest

| Concrete observation | Term | What it does not prove |
| --- | --- | --- |
| Read the input once before generating | Prefill | It is not the whole request duration |
| Produce the next token using prior attention state | Decode | Equal token counts do not imply identical latency on every workload |
| Keep attention key and value state for active tokens | KV cache | This is inference state, not an authorisation or content cache |
| Wait until visible generation starts | Time to first token (TTFT) | Good first-token timing does not prove total completion or saved success |
| Time between generated tokens | Inter-token latency (ITL) | High aggregate throughput can coexist with poor per-user token latency |
| Split or replicate a serving model | Inference parallelism | More devices do not guarantee proportional speed or automatic safe memory sharding |

### Coverage by Required Depth

| Module | Treatment | Assigned depth and scope |
| --- | --- | --- |
| 7.2 AI gateway and provider management | Taught at mapped depth | D3: approved route policy, envelopes, budgets, durable replay, and unknown-outcome and commit-failure tests |
| 9.1 LLM execution and inference fundamentals | Taught at mapped depth | D2: prefill and decode, tokens, TTFT and ITL, and a peak context and memory exercise |
| 9.2 Model serving architecture | Taught at mapped depth | D2: gateway and engine separation, readiness, batching and deployment alternatives |
| 9.3 Inference performance optimization | Taught at mapped depth | D1: quantisation, batching and prefix caching implications and profiling boundary, not kernel tuning |
| 10.1 GPU architecture fundamentals | Taught at mapped depth | D1: VRAM versus bandwidth and compute and practical memory accounting |
| 10.2 Distributed GPU execution | Taught at mapped depth | D1: replicas versus tensor or pipeline sharding and communication cost |
| 10.3 GPU infrastructure and scheduling | Taught at mapped depth | D1: placement, memory reservations, sharing and isolation and finite capacity |
| 16.1 Container and orchestration architecture | Taught at mapped depth | D2: image and model identity, startup, readiness and drain, device resources and lifecycle exercise |
| 1.2 Estimation and capacity planning | Revisited from Stage 1 | D3: inference memory, tokens, utilisation and conditional economics |
| 2.3 Gateway and service communication | Revisited from Stage 6 | D3: provider and private-route constraints remain trusted policy |
| 4.1 Concurrency fundamentals | Revisited from Stage 2 | D3: active sequences and remote calls are bounded independently of app replicas |
| 5.1 Admission, 5.2 queueing, 5.3 backpressure, 5.4 fair scheduling and 5.5 AI workload management | Revisited from Stage 5 | D3, D2, D3, D2 and D3: apply token, slot, queue and share budgets to inference. Do not repeat those tutorials |
| 8.2 Search architecture | Revisited from Stage 3 | D3: retrieved context changes token and memory demand while access and provenance remain mandatory |
| 12.3 Latency and performance | Revisited from Stage 7 | D3: separate queue, prefill, decode and final persistence in the critical path |
| 14.2 Release management and experimentation | Revisited from Stage 8 | D3: only approved bundles enter eligible routes. Preserve saved operations on change |
| 15.1 Observability systems | Revisited from Stage 8 | D3: correlate model, engine and bundle, token phases and redacted outcomes |
| 11.1 Fine-tuning fundamentals | Deferred | Stage 10, D2: no training, adapters or optimisation research added here |

Terms in this table are explained in Part 2.

## 2. Learn and Design

**In this part:**

- Separate gateway policy from the serving engine, and keep one operation through an unknown outcome.
- Decide hosted versus self-hosted for a stated reason.
- Explain prefill, decode, batching and quantisation at the depth an architect needs.
- Account for GPU memory, choose replicas or sharding, and plan container readiness and drain.

### Keep Gateway Policy Separate From the Serving Engine

**Two roles.** The gateway binds trusted principal, operation key, current source policy, approved bundle and provider profile. The serving engine runs generation for one model revision. A profile is trusted route configuration: context and output bounds (the envelope), model and engine versions, readiness, approved network and data path, credential reference and quota scope. User or model text never turns an unregistered route into a destination.

**Trusted policy, not request flags.** Tenant A's private-approved profile is trusted configuration the caller cannot downgrade. The boolean tests policy composition, not real privacy. The Stage 6 retrieval and audit gate still runs before new disclosure, with scoped secret references and provider allowlists. The fixture accepts a supplied token estimate. Real adapters count tokens under the actual model's rules.

**Bound, then reserve.** Check input plus requested output against the model context, and output against the profile maximum. Reserve shared request, token and concurrency budgets before transport, whatever replicas or GPUs are ready. Only a fresh grant (a new reservation) permits a provider attempt. A duplicate grant means inspect or replay, never call again.

**Replay keeps the original.** A completed same-key operation returns its original saved result and bundle once its original sources pass current access checks. A changed release pointer never selects a new model. If the original evidence is now forbidden, the fixture refuses replay. That is a choice for protected grounded results, not the general drafting endpoint. Conflicting parameters need a new operation identity.

**Unknown stays unknown.** Save an unknown transport outcome as unknown, and keep its budget reservation at the worst-case size. Never fall back to another route automatically. This course chooses a route only before dispatch: a call that timed out after dispatch keeps its unknown outcome. If the final write fails, the gateway cannot report success. Five steps are recorded separately: claim, grant, dispatch, result and settlement, which charges or releases the reservation once the outcome is known. A record left at `prepared` or `dispatching` needs inspection, and its capacity stays held until reconciliation. The fixture handles its typed unknown outcome explicitly. Other failures propagate and leave durable incomplete evidence.

**Go deeper:** [What a Model Gateway Owns](https://forwarddeployedprep.com/learn/production-ai/scaling-and-reliability/what-a-model-gateway-owns) lists the gateway's duties and a stable internal contract. [Production LLM Gateway](https://forwarddeployedprep.com/design/production-llm-gateway) works a full gateway design, and [Route From Evidence and Fall Back With Care](https://forwarddeployedprep.com/learn/production-ai/scaling-and-reliability/route-from-evidence-and-fall-back-with-care) treats a fallback as a different system. Unlike this course, those two fall back to another provider after retries or a timeout.

### Choose Hosted Versus Self-Hosted for a Reason

| Design | Benefit | Operational cost or failure | Decision criterion |
| --- | --- | --- | --- |
| Approved hosted model | Managed engine and hardware operations, quick capacity access | Provider quotas, data and network constraints, usage price and opaque performance changes | Retain when approved policy and measured service meet needs |
| Self-hosted approved model | Control of model, engine and placement, and potentially the data path | GPU idle cost, capacity and availability, warmup, patching, model quality and on-call burden | Add only with quality, policy and utilisation evidence |
| Multiple approved providers | Dependency diversity and workload routing options | Semantic and version differences, duplicated budgets and uncertainty on fallback | Select before dispatch under explicit policy. No blind retry after unknown effects |
| One replica per model on a single GPU | Simpler serving when peak memory fits | One failure domain and finite active context | Useful baseline to profile, not a throughput guarantee |
| Model sharded over several GPUs | Fit larger models or change execution profile | Communication and topology, rollout and failure coordination | Use only after model and engine support and profiling justify it |

A lower per-token price alone does not justify migration. Weigh quality and refusals, source handling, tenant policy, burst headroom, operations and utilisation. A self-hosted route is a new evaluated bundle, not an endpoint alias. Stage 8 gates still apply, and an older hosted result stays its original operation.

### Understand Execution Without Studying Kernels

**Prefill and decode.** Prefill reads the input tokens and builds attention state. Decode generates one token at a time, reusing the cached keys and values (the KV cache). Long retrieved context adds prefill work and KV memory. Long output grows the cache and holds a slot longer. The context window is an interface limit, not a performance promise.

**TTFT and ITL.** TTFT includes queueing, scheduling and prefill. ITL covers the tokens after the first. Total latency adds verification, retrieval, the final save and audit. Streaming improves perceived progress, but success still waits for the commit. A dropped stream does not prove generation stopped, so inspect the operation.

**Batching.** Batching groups work for engine efficiency. Static batches make short requests wait for long ones. Continuous batching swaps sequences in as others finish, within engine and memory limits. Bigger batches may raise throughput but worsen latency.

**Prefix reuse.** Reusing a cached prompt prefix needs compatible model, tokenisation and engine state and an approved isolation policy. It is not Stage 4's immutable-body cache and never grants document access. [vLLM's paged attention design](https://docs.vllm.ai/en/latest/design/paged_attention/), which stores the KV cache in fixed-size blocks, is a reference implementation, not a dependency.

**Optimisation at D1.** Know the decision boundaries:

- Weight quantisation (fewer bits per weight) may cut weight memory but changes quality and hardware compatibility.
- KV quantisation is a separate choice.
- Cache management and batching cut waste but cannot create bandwidth or unlimited context.

[Transformers optimisation guidance](https://huggingface.co/docs/transformers/main/en/llm_optims) gives examples. Profile the approved model, dtype (number format such as FP16, 16-bit floating point), engine and workload instead of copying a speed claim.

**Go deeper:** [Latency: Prefill, Decode, Streaming, and the Tail](https://forwarddeployedprep.com/learn/production-ai/cost-and-latency/latency-prefill-decode-streaming-and-the-tail) separates the two phases and shows why streaming helps perception, not speed.

### GPU Memory, Parallelism and Placement

**Capacity is not speed.** VRAM (GPU memory) holds weights, KV state, activations, workspaces and runtime allocations. Capacity decides fit. Bandwidth, compute, scheduling and communication decide speed. A capacity sum cannot show achieved compute, tokens per second, TTFT or p95. Keep decimal bytes and binary GiB apart.

**Replicas versus sharding.**

- A data-parallel replica usually loads another full model copy for independent work.
- Tensor parallelism splits tensor computation and storage across devices, adding communication.
- Pipeline parallelism puts layer stages on different devices, adding stage and queue coordination.

KV partitioning depends on attention layout and engine, so never divide every memory component by GPU count. [vLLM parallelism and scaling documentation](https://docs.vllm.ai/en/latest/serving/parallelism_scaling/) describes concrete choices.

**Placement.** Placement weighs model and dtype compatibility, peak memory, interconnect topology when sharded, warm capacity and tenant isolation. Time-sharing or a shared process is not strong isolation. Hardware partitioning or virtualisation may offer other boundaries, not shown here. Stage 5 admission and fair queues still limit active work before device scheduling.

**Go deeper:** [Self-hosted Inference Capacity](https://forwarddeployedprep.com/learn/fde-building-in-the-estate/choosing-the-ai-approach/self-hosted-inference-capacity) budgets one GPU's memory and compares the levers when it runs out. [LLM Inference Serving](https://forwarddeployedprep.com/design/llm-inference-serving) works a full serving design. Unlike this gateway, it lets unstreamed requests retry under a budget.

```mermaid
flowchart TD
 C[Verified request and stable operation] --> G[Model Gateway: approved bundle and tenant policy]
 G --> B[Shared token slot and queue budgets]
 B --> H[Approved hosted adapter or self-host serving engine]
 H --> P[Ready model replica or supported GPU shard group]
 P --> D[Result commit and known or unknown settlement]
```

After diagram. Self-hosting is a proposed option behind the existing gates, not a new permission authority. The executable replaces both transports with a fixture and allocates no GPU.

### Checkpoint 1: Weight Fit Is Not Request Fit

The raw FP16 weights fit in an assumed 24 GiB allocation. Can you admit any number of 8,192-token active sequences?

<details><summary>Reveal after answering</summary><p>No. KV state grows with total cached tokens and active sequences, and workspaces and runtime also need memory. Bound the envelope and concurrency using the actual model and engine layout, then profile. Weight fit alone proves neither full-request memory fit nor useful latency.</p></details>

### Container and Serving Lifecycle at D2

**Package and pin.** Package the tested engine and runtime, and pin the model artifact. Never fetch a mutable model revision at startup. Resolve secrets through runtime identity, restrict artifact and egress access, and check driver compatibility. Resource declarations must match schedulable devices and placement constraints. [Kubernetes GPU scheduling documentation](https://kubernetes.io/docs/tasks/manage-gpus/scheduling-gpus/) is an example, not a requirement or a deployment made here.

**Startup is not readiness.** A started process may still be loading weights, warming kernels and caches, or missing dependencies. Readiness reflects the intended model revision and supported envelope before the gateway routes work. A liveness check (the probe that restarts a process it judges stuck) must not keep killing a slow but healthy load. Give cold replicas a startup budget and admission headroom.

**Drain.** On replacement or scale-in, stop new routing, drain bounded active requests and preserve unknown external outcomes. A new replica needs its own capacity and warm-state assumptions. Multi-device groups need compatible versions and joint readiness, since one missing shard can make the model unavailable.

**The design exercise.** Specify image and model IDs, device limits, startup, readiness and drain conditions, network and secret policy, and a canary plan. Do not run an unreviewed cluster manifest.

**Go deeper:** [Config, Compute and Kubernetes Choices](https://forwarddeployedprep.com/learn/fde-deploying-in-the-estate/deployment-models-and-environments/config-compute-and-kubernetes-choices) covers one image with per-environment configuration, startup validation and when Kubernetes is worth it.

## 3. Observe and Experiment

**In this part:**

- Step through an approved dispatch, a refused route and a lost provider response.
- Compute peak GPU memory for weights and KV state, and see where it stops fitting.
- Run the memory lab and the gateway tests.
- Compare hosted and self-hosted cost with explicit variables.

### Request Walkthrough

The [offline walkthrough](guide.html#request-walkthrough) compares an approved dispatch, a forbidden or unready route and a lost provider response. Read the static boundary table before advancing the interactive steps.

```mermaid
sequenceDiagram
 participant C as Client
 participant G as Model Gateway
 participant S as Current security and release policy
 participant B as Shared budget guard
 participant E as Fixture serving adapter
 participant D as Durable operation store
 C->>G: Stable scoped key and generation envelope
 G->>S: Verify current source access and approved route
 G->>D: Inspect replay or reserve new operation identity
 G->>B: Fresh token/request/slot grant
 alt Policy envelope or budget rejects
 G-->>C: Explicit refusal or blocked state; no transport
 else Grant and ready route
 G->>E: Approved context and bounded generation request
 alt Known result and successful commit
 G->>D: Save answer with original bundle
 G->>B: Settle known completion
 else Unknown response or failed final save
 G->>D: Preserve incomplete/unknown evidence
 end
 end
```

Sequence diagram. No branch creates a second provider call after an uncertain outcome. Identity, route approval, budget reservation and result commit remain distinct evidence boundaries.

| Step | Owner and input | Output and possible failure |
| --- | --- | --- |
| Authorise | Gateway and current security receive identity and original and current source refs | Permitted evidence and audit, or denial. A route cannot bypass access |
| Select | Release pointer and trusted profile registry | Approved compatible private and ready route. An unknown profile is rejected |
| Bound | Adapter validates input plus output and capability limits | Valid generation envelope. The caller cannot downgrade tenant network policy |
| Reserve | Operation store and shared budget guard | One durable operation and fresh grant. Duplicates never dispatch again |
| Execute | Approved hosted or self-host adapter | Fixture result or typed unknown outcome. No hardware or model runs |
| Persist | Operation store plus reservation settlement | Commit saved answer before success, or preserve uncertainty without automatic fallback |

### Work the Peak Memory Example

**The assumptions.** Take a hypothetical dense decoder with 8 billion parameters, 32 layers, 8 KV heads, head dimension 128 and FP16 KV elements. These are authored inputs, not a recommendation. Cached tokens means the total retained input plus generated tokens at the evaluated instant.

**Weights and KV.**

- Raw FP16 weights: `8,000,000,000 × 2 = 16,000,000,000 bytes`, about 14.90 GiB.
- KV per cached token per sequence: `2 (K and V) × 32 layers × 8 KV heads × 128 dimensions × 2 bytes = 131,072 bytes`, or 128 KiB.

**Three cases.**

1. At 4,096 cached tokens and eight active sequences, KV is `131,072 × 4,096 × 8 = 4 GiB`. With an assumed four-GiB runtime and workspace reserve, the total is about `14.90 + 4 + 4 = 22.90 GiB`. That fits an assumed 24-GiB budget with little unmodelled headroom. The reserve is not measured and does not guarantee allocation.
2. At 8,192 cached tokens and the same eight sequences, KV becomes eight GiB and the total about 26.90 GiB, over 24.
3. Raw four-bit weights are about 3.73 GiB. With KV still FP16, the 4,096-token, eight-sequence total is about 11.73 GiB.

Real quantisation metadata, workspaces, padding, allocator fragmentation and engine overhead can differ. Changing weight bits does not quantise KV or preserve answer quality.

**A latency worksheet.** Assume queue, verification and retrieval total 300 ms, prefill 200 ms, and decode 300 tokens at 30 ms per token. The total before final persistence is about 9.5 seconds. A first token near 500 ms does not establish a five-second saved-answer service level objective (SLO). This is arithmetic, not a benchmark or a prediction for the memory example's hardware.

### Lab: Change Memory Assumptions Without Claiming Speed

Open the [single-device memory experiment](guide.html#lab). Four controls vary cached tokens per sequence, active sequences, raw weight bits (16 or 4) and assumed VRAM. KV stays FP16 and the reserve four GiB. No GPU, kernel, engine or real model runs.

| Case | Assumptions | Arithmetic result |
| --- | --- | --- |
| Baseline | 4,096 tokens, 8 active, 16-bit weights, 24 GiB VRAM | Weights 14.90, KV 4, total 22.90 GiB. Within assumed budget |
| Longer contexts | 8,192 tokens, otherwise baseline | KV 8, total 26.90 GiB. Exceeds assumed budget |
| Four-bit weights only | Baseline context and active count, 4-bit weights | Weights 3.73, KV still 4, total 11.73 GiB |
| Smaller memory | Baseline with 16 GiB VRAM | Exceeds assumed budget |
| One active sequence | 4,096 tokens, 1 active, 16-bit, 24 GiB | KV 0.5, total 19.40 GiB |

A "within" result means only that the sum is below the entered capacity. It is not readiness, a token-rate prediction, a quality check or proof of isolation. The static table works without JavaScript.

```bash
python3 courses/staff-ai-system-design/stages/09-inference-gpu/labs/test_inference.py
```

[inference.py](labs/inference.py) computes memory independently. [gateway.py](labs/gateway.py) composes the real Security, Gate and Releases fixtures with a durable operation table. Twelve tests check:

- approved dispatch
- readiness and private constraints
- registry and provider denial
- context and output bounds
- quota before transport
- unknown replay without retry
- original bundle preservation across release changes
- current revocation on saved replay
- input conflicts
- memory arithmetic
- final-write failure without success or a second call
- partial revocation of original multi-source evidence.

1. **D3 gateway:** fail transport after a fresh grant, change the release pointer and retry the same key. It stays unknown or original and never invokes a new model.
2. **D3 gateway:** fail the final result update. Replay must show incomplete `dispatching` evidence, not a completed answer.
3. **D2 serving and orchestration:** write a deployment, readiness and drain checklist and a representative load-test plan.
4. **D1 GPU topics:** explain memory, placement and the trade-off, then stop.

### Compare Economics With Explicit Variables

**Hosted.** Expected request cost is input tokens times the input price plus output tokens times the output price, in the provider's units and actual usage.

**Self-hosted.** Spread GPU and runtime cost, idle and reserved headroom, storage and network, maintenance and operator effort across successful approved requests. Count quality, refusal and reliability differences, not every token as useful work.

**A dimensionless example.** Take an all-in serving replica with these assumptions:

- cost `C=10` units/hour
- busy capacity `q=20` successful requests/second
- effective utilisation `u=0.5`.

It completes `3,600 × q × u = 36,000` successful requests an hour, so its infrastructure allocation is `C/(3,600qu) ≈ 0.000278` units/request, before costs omitted from C. Neither C nor q is a current price or measured throughput. If bursty traffic lowers utilisation, idle cost per success rises. Do not make a purchase decision from this worksheet.

**Go deeper:** [AI Cost Per Successful Task](https://forwarddeployedprep.com/learn/fde-deploying-in-the-estate/reliability-performance-and-cost/ai-cost-per-successful-task) prices work per successful task rather than per token.

### Checkpoint 2: A Cheaper Fallback Can Still Be Wrong

A permitted hosted request times out after dispatch. An available self-hosted route has spare memory. May the gateway automatically retry there with a new operation identity?

<details><summary>Reveal after answering</summary><p>No. Memory fit does not establish that the first provider stopped or that a new route is policy- and quality-approved for this tenant. Preserve the stable operation and unknown outcome, then use a documented reconciliation or safe retry contract. Another endpoint is not evidence the original call had no effect.</p></details>

## 4. Think Like a Staff Engineer

**In this part:**

- Choose the signals that separate queue, prefill, decode and memory problems.
- Ship performance changes as versioned, evaluated releases.
- Defend the gateway, memory fit, replicas versus sharding and replay in interview answers.

### Observe the Phase and Protect the Tenant

**What to record.** Bundle, model and engine identity, route type, queue wait, token counts, TTFT, ITL, total completion, memory occupancy and eviction, and bounded error reasons, correlated with policy, audit, grants and result state. Exclude raw context and credentials. Utilisation without queue, token and phase context is not a serving SLO.

**Where to look.**

- **TTFT rises:** split admission wait, cold loading, prefill and network setup.
- **Streaming stalls:** check decode scheduling, active sequences, memory pressure and communication, not app CPU alone.
- **Memory errors after weights load:** compare peak tokens and concurrency with real overhead. Paging or eviction can save memory but hurt latency, so measure both.

**Performance changes are releases.** Dtype, quantisation, engine, prompt and model changes need quality and safety evaluation. Batching, prefix reuse and sharding can change timing, reproducibility and isolation. Ship them as versioned Stage 8 releases, not "performance-only" flags. If the envelope cannot fit, reject or degrade within policy.

**What a real test needs.** The approved model, engine and hardware with real context and output mixes, concurrent tenants, startup and drain, failure and cancellation, budgets, privacy, egress and recovery. No fixture validates that.

### Interview 1: Why a Model Gateway?

**Prompt:** Every app replica could call whichever endpoint looks cheapest. Why centralise the logical policy?

**Spoken answer:** "The gateway binds approved model and release identity, tenant data path, current access, context and output limits, and shared budgets before dispatch. It normalises provider outcomes while preserving stable operation identity. That logical role may be implemented with replicated processes, but its authority must not become independent per-app quotas or user-selected destinations. Cheap routing does not justify bypassing policy or retrying unknown effects."

**Trade-off:** A shared control boundary adds configuration and a dependency. **Changed constraint:** If tenants approve different model and network routes, explain a trusted registry and rollout policy.

### Interview 2: Does the Model Fit?

**Prompt:** Raw weights consume 14.9 GiB and the device budget is 24 GiB. Is deployment ready?

**Spoken answer:** "Not yet. I need peak KV for total cached input and output tokens and active sequences, plus real runtime, workspace and allocator overhead. In our hypothetical layout, eight 4,096-token sequences add four GiB of FP16 KV, and the assumed reserve brings total near 22.9. That arithmetic fit has little margin and proves no latency or throughput. I would profile the exact approved engine and workload."

**Trade-off:** Conservative memory bounds reduce concurrency. **Changed constraint:** Doubled context exceeds 24 GiB. Compare bounded context, active sequences, dtype and sharding without promising equal quality or speed.

### Interview 3: More GPUs or More Replicas?

**Prompt:** Two devices are available. Should the model always use tensor parallelism?

**Spoken answer:** "No. If a full model and peak request state fit one device, independent replicas may better serve separate work. Sharding can enable a larger model or another execution profile, but introduces communication and topology costs and coordinated failure and readiness. Actual weight and KV partitioning depends on model and engine support. I would decide from fit and measured workload, not divide all memory and latency by two."

**Trade-off:** Memory fit versus communication and operations. **Changed constraint:** If the devices sit on different hosts with a slow link, what evidence would you need?

### Interview 4: What Survives a Route Change?

**Prompt:** A request completed on the old model, then the candidate becomes stable. What should same-key replay return?

**Spoken answer:** "The original committed result and bundle, after the required current access checks on its original evidence. A release pointer changes future operations, not prior facts or duplicate identity. If the original source access is revoked under this grounded-history policy, deny replay rather than substitute unrelated allowed evidence. An incomplete operation remains inspectable. It is not permission to call the new route again."

**Trade-off:** Conservative replay and access policy can withhold previously visible text. **Changed constraint:** If the product allows immutable historical access, make that a separate auditable policy.

## 5. Validate and Carry Forward

**In this part:** recall questions, exit gates, and what the next stage inherits.

### Recall and Depth-Specific Exit Gates

1. **What does KV memory depend on here?** K/V count, layers, KV heads, head dimension, bytes, total cached tokens and active sequences.
2. **Why is weight quantisation separate from KV?** Fewer weight bits do not automatically change the cached activation representation.
3. **What must be ready before routing?** The approved model and engine and their supported envelope, not merely a running container.
4. **When is another provider safe after timeout?** Only under explicitly approved data handling and behaviour, with known-outcome or reconciliation semantics.
5. **What remains untested?** Real inference and GPU performance, deployment, tokenisation, network privacy and cost.

The 60-second card: approved route, current access, stable operation, bounded envelope, token and slot budgets, prefill versus decode, weights plus KV plus runtime, profile before claiming speed, drain without erasing uncertainty. Review after one, seven and 21 days.

- [ ] Explain the serving path and memory terms without notes in two minutes.
- [ ] Draw protected Gateway, budget guard, engine and replica, device and result boundaries.
- [ ] Defend hosted versus self-hosted, one-device replica and sharding alternatives at their assigned depths.
- [ ] Diagnose queue, prefill, decode, memory and unknown-outcome failures using concrete signals.
- [ ] For D3 Gateway, run and modify the integration and final-write tests. For D2, complete the memory and deployment design exercise. For D1 topics, explain purpose, boundary and trade-off, then stop.

### Decision and Stopping Point

[ADR-009](../../architecture/decisions/ADR-009-approved-inference-boundaries.md) and the [snapshot](architecture-after.md) record the decision.

Stop here. Stage 10 considers fine-tuning and customisation only when behaviour requirements justify it, keeping approved data, release and serving boundaries. No training, GPU provisioning or production endpoint has been performed here.

### Primary References

- [vLLM paged-attention design](https://docs.vllm.ai/en/latest/design/paged_attention/): one concrete KV-management implementation, not a benchmark used by this model.
- [vLLM parallelism and scaling](https://docs.vllm.ai/en/latest/serving/parallelism_scaling/): serving-replica and sharding choices.
- [Transformers inference optimisation](https://huggingface.co/docs/transformers/main/en/llm_optims): implementation examples of cache, compilation and optimisation concerns. Current main documentation is not a pinned runtime here.
- [Kubernetes GPU scheduling](https://kubernetes.io/docs/tasks/manage-gpus/scheduling-gpus/): device resources and placement vocabulary, not a deployed cluster.

Sources checked 2 November 2026. All hardware shapes, timings and costs in the worked examples are explicit assumptions.
