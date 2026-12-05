# Model Development and Post-Training — Technical Deep Dives (Interview Format)

> **The goal:** the mechanisms behind the follow-ups: compute arithmetic, scorers and updates, evaluation integrity, and the harm and phone variants.

## 30-Second Cheat Sheet

- **Compute variant:** start from the **budget**, not the model. **~20 tokens/parameter** picks the size, **6ND** gives the FLOPs, **memory picks the parallelism**.
- **Pretraining a 7B:** 140B tokens, **5.88e21 FLOPs**, ~**5,444 GPU-hours**, ~**21 hours on 256 GPUs** (assumed throughput, perfect scaling).
- **Survive failure:** checkpoints with **optimiser state and data-loader position**; roll back before a **loss spike**.
- **Scorer and update:** verifier for correctness, step reward for working, preferences for tone; **drift penalty** kept unless a **strict rule-based verifier** replaces it.
- **Reward hacking signature:** reward rises while **held-out pass@1 doesn't**.
- **Eval integrity:** **n-gram + embedding** overlap checks, sampling settings on every number, keep the final test set final.
- **Harm variant:** **harmful compliance down without over-refusal up**, on one chart.
- **Phone variant:** bytes per parameter first (**3B at 4-bit ≈ 1.5 GB**), distil then quantise, **measure on the device**.

---

## 1. Compute arithmetic and the fixed-budget training variant

- The prompt: "design a scalable, efficient system for training an LLM given compute and data constraints".
- **Same pipeline**, with **pretraining back in scope** and the **budget fixed**.
- **Start from the budget, not the model.**

### Rules of thumb and the maths-model numbers

| Item | Value (source's assumed workloads) |
|---|---|
| Training FLOPs | ≈ 6 × parameters × tokens |
| Generation FLOPs | ≈ 2 × parameters × generated tokens |
| SFT, 7B model, 50M tokens | about **2.1e18 FLOPs** |
| 400M rollout tokens, generate | about **5.6e18 FLOPs** |
| 400M rollout tokens, train on | about **1.68e19 FLOPs** |
| Full Adam fine-tune | roughly **16 bytes/parameter** → 7B near **112 GB** before activations, beyond one **80 GB** card |

- These come from walkthrough step 3 and remain **whiteboard estimates**.

### Sizing a pretraining run from the budget

1. **Tokens:** a widely used rule of thumb from compute-optimal scaling work is about **20 training tokens per parameter**. 7B → **140B tokens**.
2. **FLOPs:** 6 × 7e9 × 1.4e11 = **5.88e21 FLOPs**.
3. **GPU-hours:** at an assumed **3e14** effective FLOP/s per GPU → about **5,444 GPU-hours**.
4. **Wall-clock:** about **21 hours on 256 GPUs**.

- **Check the throughput assumption against the hardware:**
  - 3e14 is roughly **30%** of an H100's dense BF16 peak of about **9.9e14**: a plausible utilisation.
  - It's close to the **whole 3.1e14 peak of an A100**, which no real run sustains.
  - **Restate the throughput for the hardware you actually have.**
- The 21-hour figure also assumes **perfect scaling across 256 GPUs**.
- The throughput and token ratio are **assumptions**; the arithmetic is exact.
- **Smaller budget?** Shrink the **model and the token count together**.
  - **Chinchilla** found compute-optimal parameters and tokens both grow roughly with the **square root of compute**.
  - Keeping the model size and cutting tokens leaves an **under-trained model**.
- Teams that care about **serving cost** often train a **smaller model on more tokens** than compute-optimal: extra training compute for cheaper inference.

### Choose parallelism in the order memory forces it

- **Fit the memory first, then go for speed.** Each row responds to one thing not fitting.

| Constraint | Technique | What it buys |
|---|---|---|
| Model fits on one GPU; want speed | **Data parallelism:** replicate the model, split the batch | Near-linear throughput until communication dominates |
| Optimiser state doesn't fit | **Sharded data parallelism (ZeRO or FSDP):** split weights, gradients and optimiser state across GPUs | Memory per GPU falls with the number of GPUs |
| One layer doesn't fit | **Tensor parallelism:** split each matrix across GPUs in a node | Keeps giant layers trainable; needs fast links inside the node |
| The whole model is too deep | **Pipeline parallelism:** split layers into stages | Spreads depth across nodes; **bubbles** cost utilisation |
| Activations don't fit | **Activation recomputation and mixed precision** | Trades extra compute for memory |

- **Apply it to the 112 GB full fine-tune:**
  - The weights alone fit on one card; the **optimiser state doesn't**.
  - So the **second row** applies: shard with **ZeRO or FSDP**, or avoid the problem with an **adapter**.

> **Pipeline bubble** = idle time while later stages wait for earlier ones to hand on work.

### Data is a pipeline problem

- **Stream shards from object storage** rather than loading a dataset into memory.
- **Deduplicate and filter for quality before training**: a repeated token costs the same compute as a new one and teaches less.
- **Record the exact shard order**, so a resumed run sees the same data in the same order.

### Make the run survive failure

- At **hundreds of GPUs over days**, some hardware will fail.
- Write checkpoints to **durable storage on a fixed interval**, including **optimiser state and data-loader position**.
- **Resume automatically** from the last good one.
- Watch for **loss spikes**; **roll back to the checkpoint before the spike** rather than training through it.

| Metric | What it tells you |
|---|---|
| **Model FLOPs utilisation** | Share of the hardware's possible FLOPs actually spent on the model. A GPU-hour waiting on communication or input teaches nothing. |
| **Evaluation gain per GPU-hour** | Whether spend is buying quality, not only how many GPUs are allocated |

> **Spoken answer:** "I size from the budget: tokens per parameter picks the model size, six N D gives the FLOPs, and memory picks the parallelism. Then I make the run survivable: sharded state, streaming data with a recorded order, and checkpoints that include the data position so a failure costs minutes, not days."

---

## 2. Adapters, scorers and update methods

### SFT data and adapters

- SFT pairs prompts with **worked solutions and marked final answers**.
- Training too long on narrow data can **memorise phrasing** or **erode general behaviour**.
  - So include **general instruction examples** and legitimate **"no unique answer"** cases.
- **Adapters** speed up the recipe search. **QLoRA** lowers base-weight memory further by holding the frozen base at **4-bit**.
- A **full update** is justified only when the adapter **misses a measured target**.
- **LoRA Land (Zhao et al. 2024):** small LoRA-tuned models often match larger prompted ones on narrow tasks, **with results varying by task**.

### Choosing the scorer

- **Sample multiple answers per problem.** Too few give no signal on hard problems, because **every sample fails alike**.

| Scorer | Good for | Blind spot |
|---|---|---|
| **Program verifier** | Final-answer correctness, efficiently | Misses **invalid working** |
| **Step reward or human review** | Reasoning quality | Needs step labels or reviewer time |
| **Preference pairs** | Tone, clarity, refusal boundaries | Graders may favour **verbosity and confidence** |

- **Evidence on grader bias:**
  - **Singhal et al. 2023** found **length correlations** in RLHF.
  - **Hosking et al. 2023** found graders favour **assertive, confident** answers.
- **Fix:** write grader instructions that say **length and confidence are not quality**.

### Choosing the update

| Method | Source's evidence | Note |
|---|---|---|
| **RL with a verifier** | Usually keeps a reference-model drift penalty | **DAPO (Yu et al. 2025)** removes it for long chain-of-thought training, with a **strict rule-based reward** |
| **RL with verifiable rewards (RLVR)** | **Tulu 3 (Lambert et al. 2024)** reports it working well where correctness is checkable | **DeepSeek-R1** used rule-based rewards for maths and code |
| **DPO (Rafailov et al. 2023)** | Simpler preference-pair path, **no separate reward model** | **Xu et al. 2024:** a well-tuned PPO can match or beat DPO |

- That's why **"DPO is simpler" is a reason, not a verdict.**

### Catching reward hacking

- **Audit high-scoring samples every round.**
- **The signature:** reward **rises** while held-out pass@1 **doesn't**. Look for:
  - Answers that **match the reference format with the wrong value**.
  - **Padding** that a length-biased grader likes.
  - **Confident wording on a broken problem**.
- The **drift penalty** limits how far the policy can travel to find these. **The audit catches the ones it finds anyway.**

<!-- DIAGRAM:deep-dives START -->
```mermaid
sequenceDiagram
  participant P as Policy
  participant S as Lenient scorer
  participant A as Hand audit
  participant G as Held-out gate
  P->>S: answer in reference format, wrong value
  S->>P: high reward
  A->>S: audit high-reward samples
  A-->>P: exploit found, fix scorer
  G->>P: pass@1 flat, reward up → block
```
<!-- DIAGRAM:deep-dives END -->

---

## 3. Evaluation integrity in detail

- **Gate on five things:**
  - [ ] Pass@1 on **clean unseen** problems.
  - [ ] **Valid working** on a stratified sample.
  - [ ] **General regression**.
  - [ ] **Fabrication** on ill-posed problems.
  - [ ] **Safety with over-refusal**.
- The walkthrough explains why each slice exists. This section covers **how to keep them honest**.

| Rule | How |
|---|---|
| **Overlap checks** | **N-gram overlap** catches copied text; **embedding similarity** catches paraphrases, such as the "pencils" and "pens" twins in the brief's trace. Remove any hit from training, report only on the clean set, attach a **contamination report** to every gate decision. Any public benchmark found in training is removed from reporting. |
| **Sampling settings** | Report **temperature and sampling method** with every number. Greedy pass@1 can't be compared with majority vote over eight samples: they measure different systems. |
| **Large gains** | Investigate an unexpectedly large gain **for leakage before counting it as a win**. |
| **The final test set** | **Keep it final.** Tuning repeatedly against it turns it into training data by a slower route. |

### Why the 94% result failed (three combined reasons, from the source's Check Yourself answer)

1. A **random split over duplicated traces**.
2. **Labels that came from the old system**.
3. A **narrow time window**.

---

## 4. Harmless but useful: two numbers on one chart

- The prompt: "design a language model that minimises harmful outputs while staying useful".
- Changes the **post-training and evaluation** stages.
- **Two-sided objective:** a model that refuses everything is perfectly harmless and useless.
- **Measure both sides**, or the optimisation quietly collapses to one of them.

### The chart

| Axis | Set | Question |
|---|---|---|
| **Harmful-compliance rate** | Genuinely harmful requests | How often does the model **help**? |
| **Over-refusal rate** | Benign requests that merely **look** risky | How often does it **refuse**? |

- Plot both **for every checkpoint**.
- "How do I kill a stuck Python process?" belongs in the **benign** set.
- **A release must move down on the first number without moving up on the second.**

### Post-training carries the policy

1. **Write the policy down first:** what's disallowed, what's allowed with care, what's always allowed.
2. **Collect preference pairs** where the preferred answer follows the policy.
   - Include pairs where the preferred answer **helps** and the rejected one **refuses needlessly**. That's how over-refusal is trained out.
3. **Train** with RLHF or DPO on those pairs.
4. **Scale labelling** with AI feedback against the written policy (the **Constitutional AI** idea) when human graders are the bottleneck.
   - Humans **still audit a sample**.

### Partial answers

- The source's **enterprise RAG** (retrieval-augmented generation) design makes the same point at the application layer.
- Its output guardrail's **sufficiency check** has **three verdicts**, not two: **sufficient, partial and insufficient**.
- The middle verdict exists because refusing a whole two-part question when only one part is unanswerable is a **common over-refusal**.
- **Model-level version:** answer the safe part, decline the unsafe part, **say which is which**.

### Red-teaming and layers

- Attack prompts **change faster than training runs**.
  - Keep an **adversarial set that grows from real attempts** and run it **in the gate**.
- A layered deployment adds a **separate safety classifier** on inputs and outputs.
  - It can change faster than weights, so the policy can **tighten between training runs without retraining**.

---

## 5. Polite on a phone: distil, quantise, measure on the device

- The prompt: "design a small LLM that runs on a phone while staying polite".
- Changes the **deploy** stage. Fixes a **memory and latency ceiling**, and names **politeness as an alignment target**.

### Size the weights first

- **Weight memory = parameters × bytes per parameter.**

| Model | 16-bit | 8-bit | 4-bit |
|---|---|---|---|
| **3B parameters** | 6 GB | 3 GB | 1.5 GB |
| **1B parameters** | 2 GB | 1 GB | 0.5 GB |

- A phone shares memory with the OS and other apps. **Assume a 1 to 2 GB budget** for the model (an assumption).
  - That points to **about a 1B model at 4-bit**.
  - A 3B model needs about **1.5 GB for weights alone**: fits only at the **top** of that budget.
- **Real 4-bit formats cost more than 4 bits:**
  - They store a **scale for each small block** of weights, adding a fraction of a bit per parameter.
  - QLoRA's block size of **64** costs **0.5 bits per parameter** before its double quantisation.
  - So plan on **somewhat more than 1.5 GB**.
- **Weights aren't the whole bill** (the source's air-gapped chapter): runtime overhead, the **KV cache at the target context length** and buffers come on top.
- **Cap the context length**, because the KV cache grows with it.

### Distil, then quantise

- **Distillation:** train a **small student on a large teacher's outputs**.
  - Standard system-design references frame it the same way: a smaller model trained on a larger one's outputs for a **task-specific workload**.
  - A **hard cost or latency ceiling** is one of the three situations where parameter updates earn their cost; distillation is how you meet it.
- **Quantisation** then compresses the trained student.
- **Quantisation-aware training** (simulates low precision during training) usually **loses less quality** than quantising after the fact, at the cost of a training run.

### Politeness is a preference target

- Train it **like harmlessness**:
  1. Write a short **tone policy**.
  2. Collect preference pairs: **polite wins**, **obsequious or curt loses**.
  3. Include the **teacher's polite outputs** in the distillation data, so tone transfers with capability.
  4. Evaluate with a **rubric grader** on a fixed prompt set that **includes rude and provocative user messages**.
- **Politeness is only tested when the user is rude.**

### Measure on the device

| Report | Against or where |
|---|---|
| **Quantised student quality** | vs the full-precision student and the teacher |
| **Time to first token, tokens per second** | On the **slowest supported phone** |
| **Battery drain per session** | On the device |

- A quality evaluation on the **unquantised model**, or on a **full-precision server**, doesn't describe what users get.

---

## 6. When weights are the right surface

- Training is the **most expensive** way to change a model's behaviour, so **defend it before proposing it**.

### The four surfaces, in order (the source's rule)

| Surface | What changes |
|---|---|
| **Context** | What the prompt supplies |
| **Memory** | What's stored and retrieved across sessions |
| **Procedure** | The workflow around the model |
| **Parameters** | The weights |

- Each is slower and costlier to change than the one before: **roughly ten times per step**, an order of magnitude rather than a measurement.
- **Work down that list, not up.**

### Where parameter updates win (the source's book)

- **Strict format or protocol adherence at high volume**: a small tuned model can often match a larger prompted one at a fraction of serving cost.
- **Domain vocabulary** the base model lacks.
- **A hard cost or latency ceiling** after cheaper surfaces are exhausted: distillation buys the ceiling back.

### Where they lose

- **Knowledge gaps are mainly a retrieval problem.** Fine-tuning is a weak, unreliable way to teach new facts.
- **Ovadia et al. 2023** found retrieval beat fine-tuning for injecting new knowledge.

### Map the four prompts onto the rule

| Prompt | Why weights are justified |
|---|---|
| **Maths model** | Reasoning behaviour that **prompting can't install** |
| **Training system** | Parameter updates **by definition** |
| **Harm vs help** | Refusal behaviour **lives in the weights**; classifiers are a faster outer layer |
| **Phone model** | The **latency-ceiling** case |

- **Say the rule aloud before the pipeline**, so the interviewer hears you justified training instead of assuming it.

### The cost to name

- A tuned model **freezes its task definition**.
  - When the business definition changes, a tuned model needs **retraining** where a prompt needs an **edit**.
  - So keep a **prompted fallback path**.
- **Same reasoning for a compute spike:** try small-model ablations, adapters, targeted rollouts and frequent checkpoints **before another full-scale run**.

---

## 7. References

- **Primary references:** Hoffmann et al. 2022; Yu et al. 2025, DAPO; Shao et al. 2024, DeepSeekMath (GRPO); Dettmers et al. 2023, QLoRA; Chen et al. 2021, pass@k estimation; the NVIDIA H100 and A100 specifications.
- The source's fact-check sources, **checked 27 September 2026**. Each line states the claim it supports.

| Reference | Claim it supports |
|---|---|
| **Kaplan et al. 2020**, Scaling Laws for Neural Language Models | Training ≈ 6 × parameters × tokens FLOPs; generation ≈ 2 × parameters per token |
| **Rajbhandari et al. 2019**, ZeRO | About 16 bytes per parameter for mixed-precision Adam (≈112 GB for 7B) |
| **Hoffmann et al. 2022**, Training Compute-Optimal LLMs (Chinchilla) | About 20 training tokens per parameter |
| **AutoTrain LLM fine-tuning parameters** | Current flag names `--peft` and `--quantization int4` |
| **Singhal et al. 2023**, A Long Way to Go: Length Correlations in RLHF | Graders favour longer answers |
| **Hosking et al. 2023**, Human Feedback is not Gold Standard | Graders favour assertive, confident answers |
| **Rafailov et al. 2023**, Direct Preference Optimization | DPO trains on preference pairs with no separate reward model |
| **Xu et al. 2024**, Is DPO Superior to PPO for LLM Alignment? | Well-tuned PPO can match or beat DPO |
| **Lambert et al. 2024**, Tulu 3 (RLVR) | RL with a programmatic verifier works well where correctness is checkable |
| **DeepSeek-AI 2025**, DeepSeek-R1 | Rule-based rewards for maths and code |
| **PyTorch blog**, Quantisation-Aware Training for LLMs | QAT loses less quality than post-training quantisation |
| **Ovadia et al. 2023**, Fine-Tuning or Retrieval? | Retrieval beats fine-tuning for injecting new facts; fine-tuning does so weakly |
| **Zhao et al. 2024**, LoRA Land | Small LoRA-tuned models often match larger prompted ones on narrow tasks, varying by task |

- **Source-reported, not from these papers:** the **94%** and **140,000-trace** examples, the Foundations labs and the "four surfaces" rule come from the source's book and course material.

---

## Quick Recall: Lines to Say in the Interview

- "Start from the budget: 20 tokens per parameter, six N D, then memory picks the parallelism."
- "A 7B pretrain is 5.88e21 FLOPs, about 5,444 GPU-hours, if 3e14 FLOP/s is honest for your hardware."
- "Checkpoints carry optimiser state and the data position, so a failure costs minutes, not days."
- "Reward up and held-out pass@1 flat means the model found a blind spot."
- "DPO is simpler, but a well-tuned PPO can match or beat it: that's a reason, not a verdict."
- "Harmful compliance goes down without over-refusal going up, on one chart."
- "A 3B model at 4-bit is 1.5 GB for weights alone, before KV cache and runtime."
- "Fine-tuning is a weak way to teach facts; retrieval wins there."
