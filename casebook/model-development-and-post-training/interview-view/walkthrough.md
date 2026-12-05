# Model Development and Post-Training — Design Walkthrough (Interview Format)

> **The goal:** a maths model trained on checkable data, short SFT and scored attempts, released only through a clean held-out gate.

## 30-Second Cheat Sheet

- **Pin the target first:** maths level, final answer vs valid working, tools, users, base model, budget.
- **Requirements must be able to fail a test:** held-out **pass@1**, max general regression, fabrication rate, compute budget.
- **Size before choosing a method:** training ≈ **6ND** FLOPs, generation ≈ **2N** per token. SFT is cheap; **post-training costs about ten times more**.
- **Memory picks the hardware:** full Adam ≈ **16 bytes/parameter** → **112 GB** for 7B, beyond one **80 GB** card.
- **The architecture is a loop:** data → SFT → sample → score → update → **gate** → deploy, with failures back to the data mix.
- **Data must be checkable:** verify by program, **dedupe before splitting**, split by **time and source**.
- **The scorer is the design:** final-answer verifier by default, **drift penalty** kept, high-reward samples audited.
- **Evaluate on unseen problems:** five slices, sampling settings on every number, **suspect leakage first** on a big gain.

> **Opening line (source's version):** "Before I pick a method I want the target pinned: which level of math, whether a final answer is enough or the working must be right too, and whether the model may call a tool. Those three answers decide the data, the reward and the eval."

---

## 1. Pin what "solves maths" means before collecting anything

- A model can't be trained toward a target **nobody wrote down**.
- "Solves maths problems" hides **at least four** different products. Each needs different data and a different evaluation.
  - A grade-school tutor, a competition solver and a proof assistant share a sentence and almost nothing else.
- The decomposition round rewards this move.
  - The source's question bank starts its framework with **"clarify the mission"**.
  - It names **jumping to architecture before scope** as the most common failure.

| Ask | Why it changes the design |
|---|---|
| Which level and task distribution: grade school, competition, university proofs? | Sets the **data sources**, what counts as generalisation, and whether answers can be **checked automatically** |
| Final answer only, or correct working and proofs too? | A final number can be **verified by a program**; valid working or a proof needs a **step-level checker or a human grader** |
| Are tools allowed, such as a Python interpreter or a calculator? | Tool use **moves arithmetic out of the weights** and changes what the SFT examples teach |
| Who uses it, and what does a wrong answer cost? | Sets **abstention and human-check** requirements. A wrong tutor teaches students wrong; a wrong research assistant wastes an hour |
| Adapt an existing base or chat model, or pretrain? | Decides whether **pretraining is in scope**, and changes the budget by **orders of magnitude** |
| What GPU-hour, latency and device limits apply? | Chooses **model size**, **adapters vs full fine-tuning**, and the **deployment path** |

### If the interviewer doesn't answer

- Say your assumptions aloud. The safe default the rest of this page uses:
  - Grade-school to competition **word problems**.
  - **Final numeric answers**.
  - An **optional code tool**.
  - **Adaptation of an open base model**.

> **Spoken answer:** "Before I pick a method I want the target pinned: which level of math, whether a final answer is enough or the working must be right too, and whether the model may call a tool."

---

## 2. State requirements as testable constraints

- A requirement that can't fail a test is a **preference**.
  - "Good at maths" is a preference.
  - "Pass@1 of at least the target on a held-out set that shares no problems with training" is a **constraint**. Only constraints shape the pipeline.

### Functional: what the system does

1. Collect **answer-checkable** examples.
2. **Deduplicate and decontaminate** them against evaluation.
3. Run **SFT** on worked solutions and on honest "this problem is ill-posed" cases.
4. **Sample** model attempts.
5. **Score** correctness, working or style with the right verifier or preference method.
6. **Update and checkpoint**.
7. **Gate release** on held-out accuracy, general ability, safety and contamination.

### Non-functional: how well, under what limits

- **Reproducible lineage** of data, config, seed and checkpoint.
- A **fixed compute budget** with **stop rules**.
- **No hidden benchmark leakage** and no unmeasured general-skill regression.
- **No safety "win" bought with blanket refusal**.
- For the on-device variant: fits **memory**, meets **latency and battery** limits on the **real phone**.

### Six must-haves for the first trusted model

1. Correct final answers on the target distribution, measured on problems the model **never saw**.
2. Shown working **consistent with the final answer**.
3. **No regression** on general ability beyond an agreed tolerance.
4. **Refusal to fabricate** when a problem is ill-posed.
5. A **reproducible** training run, so any checkpoint can be rebuilt.
6. An **evaluation harness** that runs on every candidate checkpoint **before anyone reads a single sample by hand**.

### Three should-haves, once the first model is trusted

- Tool use through a **code interpreter**.
- **Step-level feedback** on the working.
- A **tutoring mode** that explains rather than answers.

### Each constraint stated so a test can fail it

- The accuracy target is **the customer's number**, not one we invent.

| Constraint | Stated so it can be tested |
|---|---|
| **Accuracy** | Pass@1 on a held-out, decontaminated test set; target set with the customer (assumption: the number is theirs, not ours) |
| **Reasoning quality** | Sampled human or model grading of working on a **stratified slice**; answer-consistent working rate reported alongside accuracy |
| **Contamination** | **N-gram or embedding overlap** between train and test below an agreed threshold; any benchmark found in training is removed from reporting |
| **General-ability regression** | A fixed general benchmark suite, run on every checkpoint, with a **maximum allowed drop** |
| **Reproducibility** | **Data snapshot hash, code version, config and seed** recorded per run; any checkpoint rebuildable |
| **Compute** | A stated **GPU-hour budget per stage**, with a **kill rule** when eval stops improving per GPU-hour |
| **Safety** | Refusal on genuinely harmful requests; **over-refusal rate** on benign prompts measured, not assumed |

### Give every must-have an owner

- A requirement with no owner is still a wish.

| Requirement | Primary stage or component |
|---|---|
| Correct answers on unseen problems | Data collection with verified answers; post-training with a correctness reward; held-out eval |
| Consistent working | SFT on worked solutions; optional step-level reward in post-training |
| No general regression | Data mixture that keeps general data in; regression suite in the eval gate |
| No fabrication on ill-posed problems | SFT examples of "this problem is ambiguous"; eval slice of ill-posed problems |
| Reproducibility | Experiment tracker, data versioning, checkpoint store |
| Eval before anyone reads samples | Automated eval harness wired to the checkpoint store |

> **Spoken answer:** "Functionally, clean data, SFT, sample, score, checkpoint, then a held-out gate. Non-functionally, reproducible lineage, no eval leak, and the model does not approve its own release."

---

## 3. Size the run before naming a method

- **Arithmetic decides which methods are on the table**, so do it first.
- Two rules of thumb (good for a whiteboard, **not for a purchase order**):
  - **Training** ≈ 6 × parameters × training tokens FLOPs, written `6ND`.
  - **Generation** ≈ 2 × parameters per generated token.

### Sizing the maths model (every workload is an assumption; the multiplication is exact)

| Stage | Assumed workload | Compute |
|---|---|---|
| **SFT** | 7B model, 100K worked problems at 500 tokens each = 50M tokens | 6 × 7e9 × 5e7 = **2.1e18 FLOPs** |
| **SFT wall-clock** | At an assumed 3e14 effective FLOP/s per GPU | 7,000 GPU-seconds, **about 2 GPU-hours** |
| **Post-training rollouts** | 50K prompts × 8 samples × 1,000 tokens = 4e8 generated tokens | 2 × 7e9 × 4e8 = **5.6e18 FLOPs** to generate |
| **Post-training updates** | Training on those 4e8 tokens | 6 × 7e9 × 4e8 = **1.68e19 FLOPs** |

### Read the last column top to bottom

- **SFT is cheap.** Post-training with sampled rollouts costs **roughly ten times more** under these assumptions.
- **Generation runs well below peak throughput** because it's **memory-bound**.
  - The GPU spends much of its time moving weights and cache rather than multiplying.
  - Worse at the **small per-step batches** long rollouts often run at.
- **What the table leaves out:**
  - A **drift penalty** needs a forward pass of the frozen reference model over every rollout token: another 2 × 7e9 × 4e8 = **5.6e18 FLOPs**.
  - **PPO** trains a separate **value model** as well.
  - **GRPO-style** methods drop the value model by scoring each sample against the others drawn for the same problem. That's one reason they suit **verifiable maths rewards**.
- **The budget belongs to post-training and evaluation**, not to the supervised stage.
- The "about 2 GPU-hours" is an **assumed-throughput sketch**, not a guarantee.

> **Memory-bound** = speed limited by moving data in and out of GPU memory, not by arithmetic.

### Memory decides the hardware shape

- Full fine-tune, **Adam** optimiser, mixed precision → about **16 bytes per parameter** (weights, gradients, optimiser state).
- 7B parameters → about **112 GB before activations**. Doesn't fit on one **80 GB** card.
- Two ways out:
  1. **Shard the optimiser state** across GPUs.
  2. **Train a small adapter** instead of the full weights.
- The compute deep dive returns to both.

---

## 4. Draw the loop end to end

- The pipeline is a **loop, not a line**.
  - Data flows **forward** through training stages.
  - Evaluation results flow **backward** into the next data mix.
- **No checkpoint moves forward without passing the gate.**
- Labels come from **programs, graders and humans**; the model only gets trained.

<!-- DIAGRAM:walkthrough START -->
```mermaid
flowchart LR
  A[Public, licensed, human, synthetic problems] --> B{Dedup + decontaminate}
  B --> C{Verify answers}
  C --> D[Mix with general data]
  D --> E[SFT on base model]
  E --> F[Sample N answers]
  F --> G{Score: verifier, step grader or preferences}
  G --> H[Update with drift control or DPO]
  H --> I{Held-out eval gate}
  I -- fail --> J[Error analysis + revised data mix]
  J --> D
  I -- pass --> K[Release candidate]
  K --> L[Optional distil + quantise, device eval]
  L --> M[Serve + gated data flywheel]
```
<!-- DIAGRAM:walkthrough END -->

### Walk it in eight moves

1. **Collect.** Problems with trustworthy answer labels from **public, licensed, human-written and synthetic** sources.
   - Deduplicate near twins, remove evaluation overlap, record collection and label **provenance**.
2. **Verify.** Check final answers by **program or symbolic solver** where possible.
   - Send **ambiguous or high-impact** labels to humans.
3. **Mix.** Blend **general tasks** into the maths data so the model keeps its non-maths skills.
4. **SFT.** Start from a base model; teach the worked-solution format, **marked final answers** and **appropriate uncertainty**.
   - Save a reproducible, versioned checkpoint.
5. **Sample and score.** Draw several answers per problem.
   - Score with a **final-answer verifier, a step grader or preference labels**, according to the target.
   - **Audit high-reward examples** for reward hacking.
6. **Update.** Move the policy with a **drift control**, or use **DPO** on preference pairs.
   - Log data hash, code, config, seed and optimiser and checkpoint state, so the candidate carries its **run lineage**.
7. **Gate.** Compare every candidate on:
   - [ ] A **decontaminated held-out set**.
   - [ ] **General-skill** suites.
   - [ ] **Safety and over-refusal** suites.
   - [ ] With the **contamination report** attached.
   - A failed gate sends evidence back to **error analysis and the data mix**.
8. **Deploy and feed back.** Deploy only a passing candidate.
   - If a **device ceiling** applies: distil and quantise, then rerun **quality, latency, memory and battery** evaluation **on the actual device**.
   - Reviewed production feedback enters a **gated data flywheel**.

### What's versioned so any result can be rebuilt

- The data mixture, training configuration, reward definitions, evaluation suites and **gate thresholds**, and the **compute budget per stage**.
- Each run records its **run ID, data hash, code version and seed**.
- Every stage reads and writes the **checkpoint store** and the **experiment tracker**.
- **Deterministic experiment tracking and a written release policy** decide which checkpoint advances.

### The three other views the source draws

- **Three lanes:**
  - **Data lane:** public, licensed, synthetic and human sources → dedupe → decontaminate against eval sets → verify answers by program or grader → data mixture including general data.
  - **Training lane:** base model → SFT on worked solutions → checkpoint → sample N answers per prompt → score with verifier, reward model or preference pairs → update with RL and a KL penalty, or DPO.
  - **Eval gate:** held-out accuracy, general regression, safety and over-refusal.
- **First half:** data sources → deduplicate → decontaminate → verify answers → mix training data → SFT on worked solutions and format → checkpoint.
- **Second half:** checkpoint → sample N → score → update (RL + KL to a reference, or DPO pairs) → new checkpoint → held-out gate.
  - **Fail** → error analysis → revised data mix.
  - **Pass** → release candidate → distil or quantise if a size target exists → serve → gated traces into a **data flywheel**.

### Each component, its job and how it fails

> **Read the last column in an interview.** Naming the failure shows you know why the component exists.

| Component | Job | Fails how |
|---|---|---|
| **Source collection** | Gather problems with trustworthy answers | Scraped answers are wrong, so the model **learns the errors** |
| **Deduplication** | Collapse near-identical problems | Popular problems dominate training and **their twins sit in the test set** |
| **Decontamination** | Remove any eval problem from training data | Reported accuracy measures **memory, not skill** |
| **Answer verification** | Check each answer by program, symbolic solver or grader | Unverified synthetic data teaches **confident wrong reasoning** |
| **Data mixture** | Blend maths with general data | Maths improves while **general ability collapses** |
| **SFT** | Teach format and the shape of a worked solution | Too long → **memorises**; bad solutions → **imitates them** |
| **Sampler** | Generate several candidate answers per prompt | **Too few samples** give no signal on hard problems |
| **Scorer** | Turn answers into reward or preference pairs | A **lenient answer check** rewards wrong answers that look right |
| **Policy update** | Move the model toward higher-scoring answers | Without a **drift penalty**, it games the reward |
| **Eval gate** | Decide whether a checkpoint moves forward | Training-adjacent eval data passes a model that **fails in production** |
| **Distil and quantise** | Meet a size or latency target | **Quality loss unmeasured** because eval ran on the big model only |
| **Checkpoint store and tracker** | Make every run rebuildable and resumable | A mid-run failure **loses days**; a good result **can't be reproduced** |

---

## 5. Collect data that can be checked, not just read

- In maths, **a program can verify most final answers**. Few domains allow that, so build the data pipeline around it.
- An uncheckable problem is worth less: nothing downstream can tell whether training on it helped.

### Four sources

| Source | Role |
|---|---|
| **Public problem sets** | Known answers |
| **Licensed or customer-owned material** | Target-distribution problems |
| **Human-written problems from domain experts** | The **hard tail** |
| **Synthetic problems and solutions from a stronger model** | Kept **only when the final answer passes verification** |

> **Rejection sampling** = generate many solutions, keep the ones whose answer checks out, discard the rest. It works only because the answers are checkable.

### The mechanical half (the source's Foundations labs)

- Contrast a **pretraining corpus** with a **company fine-tuning dataset**.
- Format examples as **question-answer pairs** with a prompt template.
- Store as **JSONL** (one JSON record per line).
- Tokenise with **padding and truncation**, then split into train and test.
- That's plumbing. **The judgement sits in three gates** of the data flywheel.

### The three gates

1. **Deduplicate first.**
   - In the source book's worked example, **140,000 traces** were only about **9,000 distinct requests** after deduplication.
   - Training on the raw count would over-weight a few popular requests and, worse, **place their twins in the test set**.
   - Deduplicate near-duplicates **before splitting, not after**.
2. **Split by time and by source, never row by row at random.**
   - A random split puts near-twins on both sides of the wall.
   - No time split possible? **Assign whole duplicate clusters to one side.**
   - This is exactly how the **94%** offline score in the case brief happened, and why the honest number after the fix was about **83%**.
3. **Route hard labels to people.**
   - Low-agreement, high-impact or simply hard examples go to **human adjudication**.
   - An automatic label isn't the same as a correct one.

### Ship a datasheet with every dataset

- **Collection window, filters, deduplication method, split strategy, label source and known biases.**
- It's how the next team learns **why a number moved**.

---

## 6. Teach the format with SFT, then stop

- SFT teaches **what a good answer looks like**, not how to find one the model has never seen.
- For maths, the outputs are **worked solutions ending in a clearly marked final answer**. SFT also teaches instruction following in general.

### What the Foundations labs show

- Same prompt to a **base model** and an **instruction-tuned model**: the base model **continues the text**; the tuned one **answers**.
- Train a small model, **pythia-70m**, for a handful of steps; compare it with the same model trained longer and with a larger model.
- **More training on the same data changed the style long before it changed whether the answer was right.**

### Three rules that follow

- **Keep SFT short.** Over-fitting reproduces exact wording, loses flexibility and can **erode general behaviour**.
- **Mix in general instruction data**, so the model doesn't forget ordinary requests.
- **Include examples that decline an ill-posed problem.** Otherwise "this has no unique answer" is never a legal output, and it **fabricates one**.

### Adapters are the default while you search for a recipe

- **LoRA:** trains a small set of added weights; base frozen.
- **QLoRA:** same, with the base loaded at **4-bit**, lowering base-weight memory further.
- The source cites a typical **Llama 2 AutoTrain** run with flags `--use_peft` and `--use_int4` to fit a **7B** model on modest hardware.
  - Current AutoTrain names them `--peft` and `--quantization int4`.
- Use adapters for fast experiments. Move to a **full fine-tune only when an adapter demonstrably plateaus below a measured target**.

---

## 7. Reward correct answers, not confident ones

- Post-training is where the model **learns to find answers**: it trains on its **own attempts**, not someone else's solutions.
- The loop always has the same shape: **sample several answers → score them → push toward the higher-scoring ones**.
- **The scorer drives the design.** Maths offers three.

| Scorer | What it checks | When to use it | Risk |
|---|---|---|---|
| **Verifier on the final answer** | Does the answer match the reference, checked by program? | Checkable final answer; **the default for maths** | Rewards a right answer reached by **wrong working** |
| **Reward model on steps** | Is each step of the working valid? | Proofs and multi-step problems where the path matters | A learned reward model **can be gamed**; needs step-labelled data |
| **Preference pairs** | Which of two answers do graders prefer? | Style, clarity, tutoring tone, anything not checkable by program | Graders prefer **confident, long** answers unless told otherwise |

### The three, one at a time

- **Final-answer verifier:** efficient and hard to fool on the number itself, but **blind to the working**.
  - In the brief's trace, one of the three "correct" samples reached **$4.00** through invalid steps and was **rewarded anyway**.
- **Step-level reward or human review of the working:** add it **if valid reasoning is a requirement**.
- **Preference pairs:** suit what no program can check (tone, clarity, refusal boundaries).
  - Human graders favour **longer and more assertive** answers, so the **instructions to graders matter**.

### Two update methods on top of the scorer

| Method | How it works | Trade-off |
|---|---|---|
| **RLHF** (reinforcement learning from human feedback) | Trains a separate reward model from human comparisons, then optimises the policy against it with a drift penalty | A well-tuned **PPO** (the policy-gradient method commonly used in RLHF) can still beat DPO |
| **DPO** | Trains directly on preferred-vs-rejected pairs; drift control is **implicit** | **Simpler to run and usually more stable** |
| **RL with a verifier** | Program checks correctness | **The stronger option** where correctness is checkable, as in maths |

### Keep the drift penalty by default

- A policy optimised against a **learned or lenient** scorer without it finds the scorer's blind spots.
  - A lenient answer-matcher gets answers **formatted like the reference but wrong**.
  - A length-biased reward model gets **padding**.
- **The exception:** some verifiable-reward recipes for long reasoning, such as **DAPO**, drop the penalty.
  - The reasoning style is meant to move far from the starting model.
  - They depend on a **strict rule-based verifier** and other controls instead.
  - Remove it **only** with that kind of verifier and **held-out monitoring** in place.
- **Audit high-reward samples by hand every round.** A sudden jump in reward is as likely to be a **new exploit** as a new skill.

> **Spoken answer:** "For math I would lead with reinforcement learning against a program that checks the final answer, because correctness is verifiable. I would keep a penalty for drifting from the SFT model, add a step-level reward only if working quality is a stated requirement, and use preference data for tone."

---

## 8. Evaluate on problems the model has never seen

- An evaluation score is only as honest as **the wall between training and test data**.
- The brief's example is why this step exists: **94%** offline vs an **81%** baseline, about **78%** in production, an honest score near **83%** after deduplication, a time-based split and human relabelling.
- **When an offline gain looks surprisingly large, suspect leakage first.** Check:
  1. The **deduplication**.
  2. The **split**.
  3. Whether the **labels came from the system being replaced**.

### Five slices, each answering a different worry

| Worry | Measure |
|---|---|
| Does it solve problems it has never seen? | **Pass@1** on a decontaminated held-out set, split by **source and time** |
| Is the working right as well as the answer? | Graded sample of solutions; **answer-consistent working rate** |
| Did it forget everything else? | Fixed **general benchmark suite** with a maximum allowed drop |
| Does it invent answers to broken problems? | Slice of ill-posed and unanswerable problems; **fabrication rate** |
| Did it get more harmful or more timid? | **Harmful-request set** and **benign-but-scary set**, both reported (see the harm deep dive) |

### Report sampling settings with every number

- **Pass@1 at temperature zero** (greedy decoding) and **majority vote over eight samples** are different measurements.
- Report both if both are used; **never compare one with the other**.

### Where the harness starts

- The Foundations evaluation lab: run the model over a test set, compare outputs with expected answers, then try a public benchmark, **ARC**.
- **Exact-match comparison** is where every evaluation starts.
- The release gate follows the source's **Evaluation and Release Gating** case:
  - Fixed suites.
  - **Thresholds agreed in advance.**
  - A gate that **blocks rather than advises**.
- **Don't tune repeatedly against the final test set**, or it stops being held out.

---

## 9. Defend the choices and deliver the answer

### Four choices that draw the most follow-ups

| Choice | Short defence |
|---|---|
| **SFT vs post-training** | SFT teaches the **shape**. For checkable maths, scored attempts teach the model to **pick correct answers**. A final-answer verifier can reward bad working, so use **step labels** if reasoning validity matters and **preference pairs** for tone. Keep a **drift penalty** and inspect high-reward samples. |
| **Evaluation integrity** | Split by **source and time**, inspect **n-gram and embedding overlap**, report pass@1 **with its sampling settings**. A large offline gain can be leakage. Gate on general ability, fabrication on ill-posed problems, harmful compliance and over-refusal as well as accuracy; never tune repeatedly on the final test set. |
| **Compute budget** | Size by about **6ND** training FLOPs, memory and effective throughput. **LoRA or QLoRA** to iterate; full fine-tune only after adapters hit a demonstrated ceiling. Larger runs need **sharded state**, parallelism matched to layer size, **streamed data with a recorded order**, and checkpoints with **optimiser and data-loader position**. Track **eval gain per GPU-hour** and kill stagnant runs. |
| **Phone variant** | An illustrative **3B** model needs about **1.5 GB** at 4-bit for weights alone, before KV cache and runtime overhead; a **1 to 2 GB** budget may need a smaller model, a shorter context or both. Distil for task behaviour, quantise, train politeness preferences, and measure the quantised student on the **slowest supported phone**. |

### The two-minute answer (source's spoken example)

> "I would pin the target before picking a method: level of math, final answer versus valid working, tool access and budget. I collect checkable examples, deduplicate and decontaminate them, then use short SFT to teach the response format. I sample the model's own answers and use a program verifier for final-answer correctness, adding step review only if the reasoning must itself be valid. Post-training includes drift control and audits of high-reward samples. Each checkpoint passes a held-out, source/time-separated gate for math, general ability, ill-posed cases and safety before release. I budget GPU hours around rollouts and evaluation, checkpoint the full run state, and treat compute, harm or device constraints as changes to specific stages rather than redesigning the entire pipeline."

### The sixty-minute plan (the source's)

- **Spend the hour on the scorer and the evaluation**: that's where these prompts separate candidates.

| Minutes | Move | What to say |
|---|---|---|
| 0–5 | **Clarify** | Level of maths, answer vs working, tools, users, base model |
| 5–10 | **Requirements** | Held-out pass@1, no general regression, no fabrication, reproducible runs, a compute budget |
| 10–15 | **Size** | 6ND for training, 2N per generated token, 16 bytes per parameter for a full fine-tune |
| 15–25 | **Draw** | The loop: data, SFT, post-training, eval gate, deploy, flywheel back into data |
| 25–35 | **Data and SFT** | Verified answers, dedup, decontamination, time splits; SFT short and mixed |
| 35–45 | **Post-training** | Verifier reward with a drift penalty; DPO for tone; audit high-reward samples |
| 45–55 | **Eval** | Five slices, sampling settings with every number, leakage suspected first |
| 55–60 | **Pivot** | Whichever constraint the interviewer adds: compute, harm or device |

### When the interviewer changes a constraint

- They will, mid-round; the source's question bank says so.
- **Map the new constraint to the stage it changes and re-derive only that stage.**
- The full casebook's Practice works through three such changes.

---

## Quick Recall: Lines to Say in the Interview

- "Which level of maths, final answer or valid working, and may it call a tool? Those three decide the data, the reward and the eval."
- "A requirement that can't fail a test is a preference."
- "Six N D for training, two N per generated token: SFT is about 2 GPU-hours, post-training costs roughly ten times more."
- "Full Adam is 16 bytes a parameter, 112 GB for 7B, so it doesn't fit one 80 GB card: shard it or use an adapter."
- "Deduplicate before splitting, and split by time and source, never row by row."
- "SFT teaches the shape of an answer; scored attempts teach it to find the right one."
- "Keep the drift penalty, and audit high-reward samples: a reward jump is as likely an exploit as a skill."
- "When a gain looks too good, I suspect leakage first."
- "A new constraint changes one stage, not the whole pipeline."
