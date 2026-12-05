# Model Development and Post-Training — Quick Review (Interview Format)

> **One sentence:** pin the target, use verified data, keep SFT short, score the model's own attempts with the right checker, and promote only checkpoints that pass a clean multi-dimensional gate.

## 30-Second Cheat Sheet

- **Ask first:** maths level, answer or working, tools, users and cost of a wrong answer, adapt or pretrain, GPU and device budget.
- **The path:** checkable data → dedupe and decontaminate → **SFT for format** → sample → score → **controlled update** → **held-out gate**.
- **Who decides:** the model is **only trained**; deterministic checks and human labels decide which checkpoint advances.
- **The money:** SFT ≈ **2 GPU-hours**; post-training costs about **ten times** SFT.
- **The memory:** full Adam ≈ **16 bytes/parameter**, **112 GB** for 7B, over one **80 GB** card.
- **The gate:** maths accuracy, general regression, ill-posed answers, harmful compliance, over-refusal; **suspect leakage** on any big gain.
- **Pivots** change one stage each: **compute**, **harm**, **phone**.

---

## 1. Ask first, then draw the path

### Ask first

1. Which **maths level**?
2. **Final answer** or **valid working**?
3. Are **tools** allowed?
4. **Who uses it** and what does a **wrong answer cost**?
5. **Adapt a base model** or **pretrain**?
6. What's the **GPU and device budget**?

### The whiteboard path

**checkable data → dedupe and decontaminate → SFT for format → sample model attempts → verifier, step or preference score → controlled update with a drift penalty → held-out eval gate → optional distil and quantise → serve → reviewed data feedback**

- **The model is only trained.** Deterministic checks and human labels decide which checkpoint advances.
- **A failed gate** returns to **error analysis and the data mix**.

---

## 2. Numbers are source assumptions

> Every run size is a **whiteboard assumption**; the arithmetic on it is exact.

| Item | Value |
|---|---|
| Training rule | ≈ **6ND** FLOPs |
| Generation rule | ≈ **2N** FLOPs per token |
| SFT | 7B × 50M tokens ≈ **2.1e18 FLOPs**, about **2 GPU-hours** at an assumed **3e14 FLOP/s** |
| Rollouts | 50K prompts × 8 rollouts × 1K tokens = **400M tokens** |
| Post-training compute | ≈ **5.6e18** to generate plus **1.68e19** to update → about **ten times SFT** |
| Full Adam state | about **16 bytes/parameter** → about **112 GB** for 7B before activations, exceeds one **80 GB** card |
| Pretraining | about **20 tokens/parameter** → **140B tokens** for 7B, **5.88e21 FLOPs**, about **5,444 GPU-hours** or **21 hours on 256 GPUs** |
| Phone | **3B at 4-bit ≈ 1.5 GB** for weights alone; a **1 to 2 GB** budget points to about **1B** |
| Source-reported example | **94%** offline, **78%** production, honest **83%** |
| Source-reported dedup | **140,000** traces → about **9,000** distinct requests |

---

## 3. Gate and pivots

### The gate

- **SFT teaches format**; verified rollouts **optimise correctness**.
- Add **step grading** when the working itself matters; use **preference pairs** for tone.
- **Decontaminate** and split by **source and time**; report pass@1 **with its sampling settings**.
- Gate on:
  - [ ] Maths accuracy
  - [ ] General regression
  - [ ] Ill-posed answers
  - [ ] Harmful compliance
  - [ ] Over-refusal
- **Suspect leakage** on any large gain.

### The pivots

| Pivot | Answer |
|---|---|
| **Compute** | Small ablations, adapters, targeted rollouts, full-state checkpoints, **evaluation gain per GPU-hour** |
| **Harm** | Harmful compliance **down** without over-refusal **up**; a written policy; preference pairs; red-team set in the gate; a classifier as a **faster outer layer** |
| **Phone** | Distilled student; **4-bit weights plus KV cache and runtime overhead**; on-device politeness, latency and battery checks |

> **Sixty-second close:** "Pin the target, use verified data, keep SFT short, score the model's own attempts with the right checker, and promote only checkpoints that pass a clean multi-dimensional gate."

---

## 4. Key takeaways

| Topic | Takeaway |
|---|---|
| **Target** | Pin it first: level of maths, answer vs working, tools and users decide the **data, reward and evaluation** |
| **Requirements** | Testable as held-out **pass@1**, a **maximum general regression**, a **fabrication rate** and a **compute budget** |
| **Sizing** | SFT is cheap and rollouts are expensive, so the budget belongs to **post-training and evaluation** |
| **Architecture** | A loop: data, SFT, post-training, **a gate that blocks**, deploy, and a gated flywheel back into data |
| **Data** | Checkable: verify answers by program, dedupe, decontaminate, split by **time and source** |
| **SFT** | Teaches the **shape** of an answer; keep it short, mixed with general data, with **legal refusals** |
| **Post-training** | Finds answers; **the scorer is the design**, and the **drift penalty** stops the model gaming it |
| **Evaluation** | Only on problems the model never saw; report sampling settings; **suspect leakage** when a gain looks large |
| **Compute budget** | Tokens per parameter picks the **model size**, memory picks the **parallelism**, checkpoints make the run **survivable** |
| **Harm** | Two numbers on one chart; a release **lowers harmful compliance without raising over-refusal** |
| **Phone** | Sized by **bytes per parameter**, made good by **distillation**, compressed by **quantisation**, evaluated **on the device** |
| **Weights** | Parameter updates earn their cost for **behaviour, vocabulary or a latency ceiling**, never for **missing knowledge** |
| **The hour** | Goes to **the scorer and the evaluation**; a mid-round constraint changes **one stage**, not the whole design |
| **Compute pivot** | Small ablations, adapters, targeted rollouts, checkpoints and **evaluation gained per GPU-hour** |

---

## Flashcard Drill

<!-- DIAGRAM:quick-review START -->
The HTML version has an interactive flashcard deck built from this page. Cards marked "added" come from the full casebook's Practice follow-ups; every other card's answer also appears in the sections above.
<!-- DIAGRAM:quick-review END -->

---

## Quick Recall: Lines to Say in the Interview

- "Before I pick a method: which level of maths, answer or working, and may it use tools?"
- "The model is only trained. Checks and human labels decide which checkpoint advances."
- "SFT is about 2 GPU-hours; post-training rollouts cost roughly ten times that."
- "16 bytes a parameter puts a 7B full fine-tune at 112 GB, over one 80 GB card."
- "SFT teaches format; verified rollouts optimise correctness."
- "Report pass@1 with its sampling settings, and suspect leakage on any large gain."
- "Harmful compliance down, over-refusal not up."
- "A phone model is 4-bit weights plus KV cache and runtime overhead, measured on the device."
- "A mid-round constraint changes one stage, not the whole design."
