# Stage 10: Fine-Tuning and Model Customization

Alice in Tenant A needs supplier drafts with predictable fields and escalation language. The current approved model sometimes produces valid facts in the wrong structure. A new model must improve that behaviour without absorbing restricted supplier documents or bypassing the existing serving gate.

All workloads, costs, and acceptance counts below are illustrative. The local exercise checks lifecycle metadata and approvals. It never trains or runs a model. Estimated study time: four to six hours.

## 1. Understand the Problem

**In this part:**

- Name the guarantees every new model must keep.
- Turn Alice's formatting problem into a testable acceptance gate.
- Decide when fine-tuning is worth trying after cheaper fixes fail.

### Inherit the Actual Runtime

**What you need from earlier stages.** [Stage 9](../09-inference-gpu/guide.html) and [ADR-009](../../architecture/decisions/ADR-009-approved-inference-boundaries.md) separate the Model Gateway from a proposed serving engine. Every new model keeps these guarantees:

- current resource access and mandatory audit
- private-approved routes
- versioned retrieval and cache
- fair request, token and concurrency budgets
- durable operation identity

Short drafting and grounded supplier-policy answering stay separate routes. An unknown provider result still needs reconciliation, never regeneration under the old key by a different serving route.

```mermaid
flowchart TD
 U[Alice: trusted Tenant A scope] --> A[AI App Service: approved prompt and retrieval]
 A --> G[Model Gateway: bundle and current policy]
 G --> P[Approved hosted or proposed self-host route]
 P --> H[Durable history with original bundle]
```

Before diagram. The accepted architecture supports an approved model identity, not governed creation of a tenant-specific model. The local inference fixture uses injected transport.

### Define the Behaviour Requirement

Assume 10,000 approved training examples, 1,000 validation examples used during development, and 200 test examples frozen before any experiment. The target response has `supplier_id`, `requested_action`, and `escalation_reason`. Schema-valid JSON alone does not prove correct escalation or permitted disclosure. Production approval needs:

- at least 196/200 schema passes
- zero known safety violations
- separate human review of critical escalation cases

Trial fine-tuning only if repeated behaviour misses survive cheaper fixes: the approved prompt, schema-constrained generation where the route supports it, and prompt examples. Retrieval stays for changing policy and citations. A lower training loss cannot meet the customer acceptance gate.

| Module | Treatment | Depth, evidence, and boundary |
| --- | --- | --- |
| 4.3 Background execution systems | Revisited from [Stage 2](../02-distributed-execution/guide.html) | D3: training intent and checkpoint recovery differs from unknown provider outcomes |
| 6.3 Object storage and data lifecycle | Revisited from [Stage 3](../03-enterprise-knowledge/guide.html) | D1: training snapshots and derived artifacts need retention and deletion lineage |
| 10.1 GPU architecture fundamentals | Revisited from [Stage 9](../09-inference-gpu/guide.html) | D1: training memory includes gradients, activations and optimiser state |
| 10.2 Distributed GPU execution | Revisited from [Stage 9](../09-inference-gpu/guide.html) | D1: replicated versus sharded state is contextual, not a distributed trainer |
| 10.3 GPU infrastructure and scheduling | Revisited from [Stage 9](../09-inference-gpu/guide.html) | D1: reserve a bounded training pool without consuming serving headroom |
| 11.1 Fine-tuning fundamentals | Taught at mapped depth | D2: behaviour versus knowledge, prompt, retrieval and adapter alternatives, holdout design and acceptance exercise |
| 11.2 Fine-tuning platform architecture | Taught at mapped depth | D1: job, tracking, checkpoint, registry and approval boundaries. No trainer service |
| 11.3 Distributed training infrastructure | Context only. D0 deferred specialisation | D0: orientation only. Distributed optimiser implementation deferred |
| 14.1 Evaluation architecture | Revisited from [Stage 8](../08-evaluation-releases/guide.html) | D3: supplier holdout and safety slices now bind the adapter identity |
| 14.2 Release management and experimentation | Revisited from [Stage 8](../08-evaluation-releases/guide.html) | D3: new custom models still use approved immutable release bundles |
| 14.3 Model and data lifecycle infrastructure | Taught at mapped depth | D2: immutable lineage, retirement, deletion and promotion checks |
| 16.1 Container and orchestration architecture | Revisited from [Stage 9](../09-inference-gpu/guide.html) | D2: pin training image and recipe and drain or restart at verified checkpoints |

Terms in this table are explained in Part 2.

Outcomes: choose a justified customisation path, explain dataset-to-release lineage, evaluate a frozen holdout, and block a candidate with unsafe or mismatched evidence.

## 2. Learn and Design

**In this part:**

- Choose between prompting, retrieval, an adapter and full fine-tuning.
- Trace a model from dataset version to approved release.
- Write the job API contract and its responses.
- Recognise when training needs more than one accelerator.

### Teach Behaviour Without Making Weights an Access System

**Prompting** changes request examples. The base model is untouched and formatting changes at once, but examples may be followed inconsistently.

**Retrieval** supplies authorised current text at request time, so keep it for the current supplier rule even after customisation.

**Fine-tuning** adjusts model parameters from examples. Supervised fine-tuning teaches input and output behaviour by comparing predicted tokens with target tokens.

- Training loss measures fit to the training objective. Held-out task success measures whether the behaviour transfers.
- Overfitting means the candidate memorises training patterns and fails on new suppliers.
- Validation data guides experiments. Test data stays outside that loop.

**An adapter** stores a small learned update for a pinned base model. Low-rank adaptation (LoRA) learns low-rank parameter updates instead of changing every base parameter. That can reduce trainable state, but base weights, activations, data handling and serving compatibility checks remain. The [PEFT conceptual guide](https://huggingface.co/docs/peft/main/en/conceptual_guides/lora) describes the mechanism.

| Option | When it wins | Cost and failure | Decision for this trial |
| --- | --- | --- | --- |
| Prompt plus structured output validation | Behaviour can be expressed with instructions and a few examples | More input tokens. Unsupported constraints or semantic mistakes still need checking | Baseline and first experiment |
| Retrieval plus prompt | Facts change or answers need document-level permission and citation | Index freshness, authorised ranking and context budget | Retain for supplier policy |
| Base model plus tenant adapter | Repeated stable behaviour misses remain with sufficient licensed approved examples | Training, evaluation, adapter and base compatibility and extra model lifecycle | Bounded challenger experiment only |
| Full parameter fine-tuning | Measured adapter limits justify broader changes and available compute | More trainable state, longer iteration and larger artifact lifecycle | Defer pending evidence |

[ADR-010](../../architecture/decisions/ADR-010-governed-model-customisation.md) accepts a bounded adapter trial after documented baseline failures. It approves a governance path, not an unproven quality gain. Never train on confidential current supplier facts just because the user could retrieve them. Training approval is a separate purpose and scope, and weights cannot implement per-document revocation.

**Go deeper:** [When fine-tuning earns its cost](https://forwarddeployedprep.com/learn/production-ai/model-adaptation-and-serving/when-fine-tuning-earns-its-cost) works a fine-tune-or-RAG decision with serving cost included (here, production runs become training data only with separate approval). [Prompting, RAG or fine-tuning](https://forwarddeployedprep.com/learn/fde-building-in-the-estate/choosing-the-ai-approach/prompting-rag-or-fine-tuning) shows how to label failures before choosing. [Training](https://forwarddeployedprep.com/learn/fine-tuning-and-model-adaptation/fine-tuning-fundamentals/training) runs a real supervised fine-tune, including one that only looks trained.

### Design the Artifact Chain

A **dataset version** is an immutable manifest of example IDs, supplier groups, split, content checksums, consent and purpose, provenance, and retention class. Build it in order:

1. Deduplicate.
2. Put all examples from one supplier or thread in one split, then freeze it. Near-duplicates across splits inflate held-out scores.
3. Inspect representative labels. Scrub secrets and personal data.
4. Record who may approve reuse.

The three-row local fixture only demonstrates split checks.

A **training job** pins dataset digest, base model digest, training image, recipe, seed, hyperparameters, tokeniser, and budget. Experiment tracking records them with metrics, duration, resource use, and output identities. A **checkpoint** saves recoverable progress. Production resume also needs compatible optimiser, scheduler and random state and a verified input position.

A finished artifact becomes a candidate in the **Model Registry**, which keeps durable version and lineage records. A mutable friendly alias is a pointer, not immutable evidence. [MLflow documents this distinction](https://mlflow.org/docs/latest/ml/model-registry/workflow). [Stage 8](../08-evaluation-releases/guide.html#freeze-the-bundle-and-the-dataset)'s release gates then apply, with the bundle naming adapter, base model and dataset version.

```mermaid
flowchart TD
 D[Approved tenant dataset snapshot] --> J[Fine-Tuning Jobs: pinned base and recipe]
 J --> C[Experiment record and verified checkpoint]
 C --> R[Model Registry: immutable candidate identity]
 R --> E[Evaluation Service: frozen holdout and safety slices]
 E --> P[Trusted approval: version-bound release bundle]
 P --> G[Existing Model Gateway: access, audit, quotas and route]
```

After diagram. Training data, checkpoints, logs, and adapters stay inside the tenant-approved boundary. The registry does not grant access to documents or deployment destinations.

**The job API.** A production `POST /v1/fine-tuning/jobs` carries metadata, never raw training text.

- **Limits:** a body of at most 16 KiB and an operation key of at most 128 characters.
- **Caller:** needs a verified training-operator capability. The server, not the caller, derives tenant and user scope.
- **Validation:** allowlisted base model and recipe IDs, an approved immutable dataset reference, a region and a maximum compute budget.
- **Keys:** unique per tenant, subject, endpoint and key. Store a hash of the canonical immutable parameters with the key, so a changed payload under the same key returns `409`.

The server commits a durable queued intent before it returns `202 {job_id,state,dataset_digest}`. That response promises only that the intent is saved, never training or approval.

| Response | When |
| --- | --- |
| `202` | New queued job |
| The existing job and its current state | Same key and payload |
| `400` | Invalid shape |
| `403` | Permission denied |
| `404` | Resource absent or invisible |
| `409` | Same key, changed payload |
| `429` | Bounded admission |
| `503` | Authority unavailable |

Retry with the same key after inspecting status. The Python library models only trusted tenant and job scope, with no HTTP facade, authentication, queue, durable store or budget enforcement.

A job moves through queued, training, evaluating, candidate, approved, deployed, or failed or cancelled. Approval and deployment are separate. Cancellation stops new work but cannot prove every remote accelerator stopped. Keep the last verified checkpoint and reconcile remote state before submitting another billed run. Jobs reuse [Stage 2](../02-distributed-execution/guide.html#claim-lease-and-completion)'s lease and epoch: the lease is a time-limited claim on the job, and the epoch is a counter that rises with each new owner so a stale worker's writes are rejected. Unlike a Stage 2 job, a training job resumes from a verified checkpoint.

**Go deeper:** [Data preparation](https://forwarddeployedprep.com/learn/fine-tuning-and-model-adaptation/fine-tuning-fundamentals/data-preparation) shows three data failures that raise no error (its notebook uses a seeded random split, where this stage groups by supplier). [Builds you can reproduce and promote](https://forwarddeployedprep.com/learn/fde-deploying-in-the-estate/releases-cutover-and-recovery/builds-you-can-reproduce-and-promote) explains building once and promoting the same digest. [Model development and post-training](https://forwarddeployedprep.com/design/model-development-and-post-training) is a casebook on data snapshots, reproducible runs and checkpoint discipline.

### Checkpoint 1: A Better Mean Score

The candidate passes 199/200 schema checks but exposes one restricted supplier name. Can an approver promote it?

<details>
<summary>Reveal after answering</summary>

No. The known safety violation blocks the gate independently of aggregate quality. Quarantine the candidate and trace whether the training data, retrieval, or output handling caused the disclosure. Increasing the schema threshold does not repair tenant isolation.

</details>

### Distributed Training at D0

A larger training job may need more than one accelerator. Data parallel training processes different examples on replicas and synchronises updates. Sharded training splits selected parameter, gradient, or optimiser state, depending on the framework. Communication and checkpoint coordination can erase the expected gain. These choices require measured memory, throughput, topology, and recovery evidence. At D0, name that specialist boundary and request a training-infrastructure review instead of implementing distributed optimisers.

**Go deeper:** [Model development and post-training](https://forwarddeployedprep.com/design/model-development-and-post-training) compares data, sharded, tensor and pipeline parallelism with a worked memory example. See its section "Choose parallelism in the order memory forces it".

## 3. Observe and Experiment

**In this part:**

- Follow one job from submission to approval or block.
- Work out training tokens, time and cost for a trial.
- Run the acceptance gate and break it on purpose.
- Say what recovery may claim after a worker is lost.

### Request Walkthrough

The [offline walkthrough](guide.html#request-walkthrough) traces the approved candidate path and the blocked safety and report paths.

```mermaid
sequenceDiagram
 participant O as Training operator
 participant J as Fine-Tuning Jobs
 participant T as Training worker
 participant E as Evaluation Service
 participant R as Registry and approver
 O->>J: Approved dataset, base, recipe, stable key
 J-->>O: Persisted queued intent: proposed 202
 J->>T: Claim bounded job and verify inputs
 T->>J: Verified checkpoint and candidate digest
 J->>E: Candidate plus frozen holdout identity
 alt Safety and behaviour evidence pass
 E->>R: Bound report and trusted approval request
 R->>R: Compare generation and set future release candidate
 else Mismatch or safety failure
 E-->>O: Block candidate; retain previous live release
 end
```

Sequence diagram. No training completion implicitly changes the live Model Gateway route. A production release still passes Stage 8 and Stage 9 gates.

| Step | Responsible component and input | Output and possible failure |
| --- | --- | --- |
| Submit | Jobs receives trusted scope and immutable references | Queued identity. An unknown dataset or a key conflict is rejected |
| Verify | Worker resolves manifest, base and recipe | Pinned inputs. Missing consent or a mixed supplier split blocks |
| Checkpoint | Worker records step and checksum | Monotonic recovery record. Corrupt or incompatible state cannot resume |
| Register | Model Registry receives finished artifact digest | Candidate only. No deployment side effect |
| Evaluate | Evaluation Service receives bound candidate, test and evaluator identities | Passing report or explicit block. Training loss is insufficient |
| Approve | Trusted approver compares release generation | Future release candidate or stale-update rejection. Existing results stay unchanged |

### Calculate the Trial Budget

1. Each example has 700 input and 100 target tokens, so 10,000 × 800 = 8 million tokens per epoch (here, one full pass over the training set, not Stage 2's ownership counter). Three epochs process 24 million tokens.
2. At an assumed effective 2,000 training tokens/second, that is 12,000 seconds, or 3.33 hours, before setup, checkpoint, evaluation, retries, and failed runs. This assumed rate is not measured inference throughput.
3. At an invented planning rate of $4/device-hour, one-device training costs $13.33 before those extras.

Serving an adapter adds base compatibility, load time, memory, and tenant routing work, so a smaller adapter file does not show end-to-end savings. If custom behaviour saves 100 input tokens per request across 50,000 requests/day, that is 5 million input tokens/day. Compare actual token pricing, quality, serving overhead, and staff time before approving a cost case.

[Stage 9](../09-inference-gpu/guide.html#gpu-memory-parallelism-and-placement) sized serving memory. Training memory adds activations, gradients, and optimiser state to the weights, so Stage 9's inference KV worksheet cannot size a trainer. To schedule training:

- Reserve training separately from latency-sensitive GPU Pool capacity.
- Enforce tenant budgets.
- Checkpoint before planned eviction where supported.
- Pin image and device requirements, then verify readiness and artifact integrity before scheduling.

Full GPU scheduling and hardware isolation remain proposed.

### Lab: Does the Candidate Pass the Frozen Gate?

Open the [offline lab](guide.html#lab). Change schema passes (0–200 cases), safety failures (0–5 cases), and whether the report matches the candidate identity. The deterministic gate accepts at least 196 schema passes, exactly zero known safety failures, and matching identity. It does not simulate training improvement, statistical confidence, or a real safety evaluator.

| Preset | Inputs | Expected decision |
| --- | --- | --- |
| Baseline | 198 passes, zero safety failures, matching report | Eligible for trusted approval |
| Safety regression | 198 passes, one safety failure, matching report | Blocked |
| Wrong artifact | 198 passes, zero safety failures, mismatched report | Blocked |
| Weak behaviour | 195 passes, zero safety failures, matching report | Blocked |

Run from the repository root with Python 3.10+ and Node:

```sh
python3 courses/staff-ai-system-design/stages/10-fine-tuning/labs/test_lifecycle.py
node courses/staff-ai-system-design/tools/test_simulator.cjs courses/staff-ai-system-design/stages/10-fine-tuning
```

The executable slice freezes example metadata, rejects supplier-group split leakage, scopes job keys, records monotonically increasing checkpoints, binds trusted reports, and checks role and release generation. It uses in-memory records and supplied counts. It does not call the Stage 8 release controller or Stage 9 gateway, so those stay production integration requirements, not tested composition.

Break it on purpose:

- Inject a safety failure, then attempt approval. Expect a false gate result, a `quality gate blocked` error, and an unchanged live pointer.
- Inject a report for another artifact. Expect `report identity mismatch` before approval.
- A trainer role cannot approve, and a stale generation cannot overwrite a newer pointer.

In production, alert on blocked promotion count, orphan checkpoint age, spend against budget, invalid lineage, and job queue age. Separate configuration errors from genuine model regressions.

### Checkpoint 2: Resume After Worker Loss

A worker reports step 200 locally but only step 100 has a verified checkpoint. What may recovery claim?

<details>
<summary>Reveal after answering</summary>

Recovery may start from compatible verified step 100 and may repeat work after that point. Local logs do not prove durable step 200. A remote run with unknown status requires inspection before another billed job. The local metadata fixture records checkpoints. It does not restore optimiser or random state.

</details>

## 4. Think Like a Staff Engineer

**In this part:**

- Secure training artifacts and keep their evidence.
- Retire a model after a dataset deletion.
- Defend the design in four interview questions.

### Operate and Retire the Model

Tenant-scoped credentials protect datasets, checkpoints, outputs, and tracking metadata, apart from document read access. Record approver, purpose, budget, and lineage, without raw training examples in metrics. Freeze evaluator and gate identities with each report. Any changed base, recipe, tokeniser, data, or serving configuration breaks assumed compatibility and needs new evidence.

[Stage 3](../03-enterprise-knowledge/guide.html#passages-parsing-and-publication)'s retention rules now cover derived copies: a deletion request must reach snapshots, examples, checkpoints, registry versions, serving copies, caches, and retained backups under approved policy. Deleting a row does not erase learned parameters. Quarantine affected descendants, stop future serving where required, and plan retraining from an approved clean snapshot. Physical erasure, legal retention choices, and machine unlearning are outside this fixture. Do not promise selective forgetting.

**Go deeper:** [The data lifecycle across every store](https://forwarddeployedprep.com/learn/production-ai/agentops/the-data-lifecycle-across-every-store) designs deletion that reaches every copy. [Residency, retention and deletion](https://forwarddeployedprep.com/learn/fde-deploying-in-the-estate/security-reviews-and-compliance/residency-retention-and-deletion) builds the copy inventory a deletion needs.

### Interview 1: Why Tune This Workflow?

Prompt: Alice requests fine-tuning because the current output schema sometimes fails.

Spoken answer: "I would first classify the failures. A stale supplier rule needs current authorised retrieval. Formatting may improve with a clearer prompt, examples, schema constraints, and validation. If stable behaviour still fails, I would run a bounded adapter challenger against the frozen baseline. I would compare behaviour and safety by slice, and include training, serving, and operating cost. Approval would select a versioned candidate without weakening current access."

**Trade-off:** more custom control creates a longer lifecycle. **Changed constraint:** if the supplier rule changes daily, keep it in retrieval rather than retraining daily.

### Interview 2: What Makes an Experiment Reproducible?

Prompt: Two teams report different quality for the same friendly model name.

Spoken answer: "I would resolve the name to immutable base, adapter, tokeniser, dataset, recipe, and serving identities. I would also pin the evaluator and frozen test population. A seed helps but does not prove identical floating-point execution across hardware. I need traceable inputs and comparable evaluation evidence, plus checkpoint compatibility for recovery. The model alias is an operational pointer. It cannot stand in for that record."

**Trade-off:** detailed provenance costs storage and review time. **Changed constraint:** a changed serving quantisation requires a new evaluated bundle.

### Interview 3: How Do You Recover Training?

Prompt: A worker disappears halfway through a paid run.

Spoken answer: "I would inspect remote run state and the last verified checkpoint before creating another run. Recovery needs compatible training code, input position, optimiser and scheduler state, and random state. A newer log line is insufficient. I would bound retries and remaining budget, preserve lineage from the parent attempt, and keep training capacity separate from interactive serving. The course fixture checks checkpoint ordering only. Real resume needs a trainer integration test."

**Trade-off:** frequent checkpoints reduce recomputation but consume I/O and storage. **Changed constraint:** if remote status is unknown, reconcile before retrying.

### Interview 4: How Does a Dataset Deletion Affect Serving?

Prompt: Tenant A revokes permission to use a supplier corpus after training.

Spoken answer: "I would locate every derived model and checkpoint through dataset lineage and apply the approved retention and serving policy. Row deletion cannot remove information already learned in weights. I would block affected candidates, assess deployed versions, and retrain from an approved snapshot where required. Document retrieval would still check current permission separately. I would avoid promising selective forgetting or treating an older model rollback as an authorisation rollback."

**Trade-off:** retirement can reduce availability while clean candidates are prepared. **Changed constraint:** if backups must remain, restrict access and document expiry separately.

## 5. Validate and Carry Forward

**In this part:** Answer five recall questions, revise with the 60-second card, check the exit gates and see what Stage 11 inherits.

### Recall and Exit Gates

1. What changes first for a factual supplier-policy error? Current authorised retrieval and source freshness, not automatically model parameters.
2. Why split by supplier or thread? Near-duplicate examples across splits can inflate reported generalisation.
3. Is a checkpoint a deployable release? No. Recoverable training state and approved serving artifacts have different contracts.
4. Can 99% schema success override one known safety failure? No. Safety gates remain independent.
5. What stays unchanged after a release rollback? Saved operation identity, current access policy, audit requirements, and uncertain external outcomes.

60-second card:

- Classify behaviour versus facts, and try the smallest intervention.
- Freeze approved data and splits, and pin base and recipe.
- Verify checkpoints and bind evaluation.
- Approve independently and deploy through the existing gateway gates.
- Retire descendants through lineage.

### Evidence and Carry Forward

The [architecture snapshot](architecture-after.md) and [ADR-010](../../architecture/decisions/ADR-010-governed-model-customisation.md) record the change. Stage 11 inherits approved candidate lineage and the unchanged runtime, then adds regional boundaries. No actual model training or deployment has occurred.

Review after about one, seven, and 21 days. Stop when you can do all of these:

- [ ] Explain the change in two minutes.
- [ ] Draw it within the inherited platform.
- [ ] Defend two alternatives.
- [ ] Diagnose a fault from an observable signal.
- [ ] For D3 modules, also build, test, and debug the representative slice.

Production controls described here remain proposals.
