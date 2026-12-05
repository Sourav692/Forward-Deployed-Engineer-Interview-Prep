# Model Development and Post-Training — Case Brief (Interview Format)

> **The case in one line:** train a model that solves maths problems, and prove its score describes problems it has never seen.

## 30-Second Cheat Sheet

- **The prompt:** "design a model that solves maths problems", walking **data collection, SFT, post-training and evaluation**.
- **What decides the case:** whether the **reported score** describes problems the model has never seen.
- **The score that lied:** **94%** held-out vs an **81%** baseline, then about **78%** in production.
- **Why:** a **random split** over heavily duplicated traces put near-copies of test problems in training.
- **The fix:** deduplication, a **time-based split** and human relabelling gave an honest **~83%** offline, and production landed within two points of it.
- **The dangerous constraint:** a **checkpoint** advances only through a **held-out gate** built from problems that share nothing with training.
- **Who approves:** never the model. **Programs, calibrated graders and people** label; a **written release policy** decides.
- **Three variants** change one stage each: **compute budget**, **harm vs helpfulness**, **phone deployment**.

---

## 1. A model that solves maths problems, and the score that lied

### The product

- A team asks for a model that **solves maths problems**.
- The interview walks the whole training pipeline:
  - Collecting data.
  - Supervised fine-tuning (SFT).
  - Post-training.
  - Evaluation.
- Most candidates can name those stages. The case is decided by something less obvious: **is the score honest about unseen problems?**

### The worked failure (source-reported)

| Stage | Number | What it meant |
|---|---|---|
| Fine-tuned model, held-out set | **94%** | Looked like a big win |
| Baseline | **81%** | The comparison point |
| Production | about **78%** | Below the baseline |
| Retrained after the fix, offline | about **83%** | The honest number |
| Later production result | within two points of 83% | The fixed score held |

- **Cause:** the held-out set was **split at random** from traces with **heavy duplication**.
  - Near-copies of test problems sat in the training data.
  - The offline number measured **memory, not skill**.
- **Fix:** **deduplication**, a **time-based split** and **human relabelling**.

### The dangerous constraint

- A **checkpoint** advances only through a **held-out gate** built from problems that **share nothing with training**.
- The model is the thing being trained. It **never approves its own release**.
  - Programs, calibrated graders and people supply the **labels**.
  - A **written release policy** decides which checkpoint moves forward.

> **Checkpoint** = a saved copy of the model's weights at one point in training.

### The core loop (the source's figure, as a flow)

**checkable clean data → short SFT run → sample answers → score them → held-out gate**
- **Pass** → release candidate.
- **Fail** → error analysis → revised data mix → loop again.

- SFT teaches the **format**; scored attempts teach **correctness**.
- A "no" at the gate doesn't end the project. It **sends evidence back to the data mix**.

---

## 2. Terms you need before the walkthrough

| Term | Meaning |
|---|---|
| **LLM (large language model)** | A model that reads and writes text, such as GPT, Claude or Llama. Capable, and willing to state wrong things confidently. |
| **Base model** | Trained only to continue text. Asked a question, it tends to keep writing rather than answer. |
| **SFT (supervised fine-tuning)** | Further training on example inputs paired with the exact outputs wanted, so the model copies that behaviour. Here: worked solutions ending in a marked final answer. |
| **Post-training** | Here, training on the model's **own attempts**. It samples answers (each sample is a **rollout**), a scorer grades them, and an update pushes it toward higher-scoring answers. The wider term also covers SFT and preference tuning after pretraining. |
| **Verifier** | A program that checks an answer, for example by comparing a final number with the reference or by a symbolic check. |
| **Reward hacking** | The model learns the **scorer's blind spots** instead of the task, such as matching the reference's format with a wrong number. |
| **Drift penalty** | Penalises the updated model for moving too far from a reference model. Often written as a **KL penalty** (Kullback-Leibler divergence measures that distance). |
| **DPO (direct preference optimisation)** | Trains directly on "this answer is better than that one" pairs, with **no separate reward model**. |
| **Pass@1** | Fraction of problems solved with **one sampled answer** per problem. Depends on sampling settings such as temperature. With random sampling, draw several answers per problem and average the share correct, because one draw is a noisy estimate. |
| **Decontamination** | Removing any evaluation problem, or a **near-copy** of one, from the training data. |
| **FLOPs (floating-point operations)** | A unit of compute, used to size how much GPU work a run needs. |
| **LoRA and QLoRA** | Adapter methods: train a small set of added weights while the base stays **frozen**. QLoRA loads the base at **4-bit** precision. |
| **KV (key-value) cache** | Stored attention keys and values for every token already processed (prompt and output), so they aren't recomputed. Grows with **context length** and with the number of sequences decoded at once. |

- **Assumes you know:** fine-tuning, optimiser state and held-out evaluation. Each mechanism is still explained where it first matters.

---

## 3. Follow one problem through the loop

> **Illustrative:** the problem and its numbers are invented by the source for the walkthrough.

1. **Arrive.** A word problem from a **licensed** problem set: "Pencils cost $1.20 for three. How much do ten pencils cost?"
   - Reference answer: **$4.00**.
   - A program can check any candidate answer against it.
2. **Deduplicate and decontaminate.**
   - The same problem appears with "pens" instead of "pencils" in a **public benchmark** the team will evaluate on.
   - Decontamination **removes the training copy**. A different, clean problem continues.
3. **SFT.** The model sees a problem paired with a worked solution ending in `Final answer: 4.00`.
   - It learns the **shape**: show the working, then mark the answer.
4. **Sample.** In post-training it samples **eight** answers to a fresh problem.
5. **Score.** The verifier marks **three correct** and **five wrong**.
   - One of the "correct" three reached the right number through **invalid working**.
   - A **final-answer verifier can't see that**.
6. **Update.** The model moves toward the scored winners, with a **drift penalty** holding it near the SFT model.
7. **Gate.** The new checkpoint must:
   - [ ] Solve **clean held-out** problems.
   - [ ] Keep its **general ability**.
   - [ ] **Decline** problems with no unique answer.
   - [ ] Avoid **harmful compliance**.
   - [ ] Avoid **needless refusals**.
8. **Outcome.**
   - **Pass** → release candidate.
   - **Fail** → error analysis → changes the next data mix.

---

## 4. The anchor, its variants and your task

### One pipeline, one changed constraint each

| Case | Prompt as reported | Shared foundation | What changes | Where it's taught |
|---|---|---|---|---|
| **Maths model (anchor)** | Cohere: design a model that solves math problems, walking data collection, SFT, post-training and eval | Verified data → SFT → scored rollouts → eval gate | Correct answers and, if required, valid working | Walkthrough steps 1 to 9 |
| **Compute-constrained LLM training** | OpenAI: design a scalable, efficient system for training an LLM given compute and data constraints | Same data, run and checkpoint discipline | Model size, parallelism and GPU-hour allocation | Compute deep dive |
| **Harmless but useful model** | Anthropic: design a language model that minimises harmful outputs while staying useful | Same post-training and gate | Balance harmful compliance against over-refusal | Harm deep dive |
| **Polite phone model** | Google: design a small LLM that runs on a phone while staying polite | Same trained candidate and eval loop | Distil and quantise to device memory, test on the phone | Phone deep dive |

### Caveats to keep

- **No worked design exists** for any of the four prompts.
- The source grounds the answer in:
  - Hands-on fine-tuning labs.
  - Material on where a model's behaviour can be changed.
  - Quantisation arithmetic from an air-gapped deployment chapter.
- **Every run size, token count and throughput figure is a whiteboard assumption**, not a measured training result. The arithmetic on those assumptions is exact.

### Your task

- Explain the pipeline **end to end at interview depth**, starting from the **gate constraint**.
- Answer follow-ups on:
  - Data quality
  - SFT versus post-training
  - Reward hacking
  - Compute arithmetic
  - The three variants

### Who it's for

- **Forward Deployed, solutions and applied-AI** engineering candidates facing a **model or post-training round**.

### How the sections divide the work

- **Design walkthrough:** the answer you'd give.
- **Technical deep dives:** the follow-ups.
- **Practice** (full casebook): test yourself.
- **Quick review:** the night before.

---

## Quick Recall: Lines to Say in the Interview

- "The case is decided by whether the score describes problems the model has never seen."
- "94% offline against 81%, then 78% in production: the held-out set measured memory, not skill."
- "A checkpoint advances only through a held-out gate that shares nothing with training."
- "The model never approves its own release. Programs, graders and people label; a written policy decides."
- "SFT teaches the format; scored attempts teach correctness."
- "A failed gate isn't the end. It sends evidence back to the data mix."
- "Every run size here is a whiteboard assumption; the arithmetic on it is exact."
