# T16.7 Evaluation and Release Gates: Consolidated Lessons

These eight lessons are the site's teaching copy of module T16.7 "Evaluation and release gates". Each concept is taught once, in the house tutorial format, drawing only on three repository sources. The site publishes them at `/learn/production-ai/evaluation-and-release-gates`.

| # | Lesson | Site slug |
|---|---|---|
| 1 | [The Evaluation Pyramid](../../../../../learn/production-ai-engineering/production-ai/evaluation-and-release-gates/the-evaluation-pyramid.md) | `the-evaluation-pyramid` |
| 2 | [Component and Trajectory Metrics](../../../../../learn/production-ai-engineering/production-ai/evaluation-and-release-gates/component-and-trajectory-metrics.md) | `component-and-trajectory-metrics` |
| 3 | [Golden Sets and Sample Size](../../../../../learn/production-ai-engineering/production-ai/evaluation-and-release-gates/golden-sets-and-sample-size.md) | `golden-sets-and-sample-size` |
| 4 | [Validating LLM Judges](../../../../../learn/production-ai-engineering/production-ai/evaluation-and-release-gates/validating-llm-judges.md) | `validating-llm-judges` |
| 5 | [Release Gates: Safety, Quality, and Cost](../../../../../learn/production-ai-engineering/production-ai/evaluation-and-release-gates/release-gates-safety-quality-and-cost.md) | `release-gates-safety-quality-and-cost` |
| 6 | [Reliability Is an Evidence System](../../../../../learn/production-ai-engineering/production-ai/evaluation-and-release-gates/reliability-is-an-evidence-system.md) | `reliability-is-an-evidence-system` |
| 7 | [Run a Readiness Review](../../../../../learn/production-ai-engineering/production-ai/evaluation-and-release-gates/run-a-readiness-review.md) | `run-a-readiness-review` |
| 8 | [Practise Evaluation and Release-Gate Interview Questions](../../../../../learn/production-ai-engineering/production-ai/evaluation-and-release-gates/practise-evaluation-and-release-gates.md) | `practise-evaluation-and-release-gates` |

## Sources

- `01_Concept_Tutorials/FDE_Handbook/04_Enterprise_RAG/07_Evaluation_Golden_Sets_Judges.md` (own material).
- `01_Concept_Tutorials/Agentic_System_Design_Book/ch12_validation_and_measurement.md`, Chapter 12 of *Cracking Agentic AI System Design Interviews* (third-party; its ideas are summarised in our own words, and every lesson here carries a credit line).
- `01_Concept_Tutorials/Production_and_Platform_Judgment/Cross_Cutting_System_Design_Quick_Reference_v2.md`, §8 "CI/CD Rigor for AI Systems" only (own material). Its rollout, rollback and A/B material belongs to T16.8 AgentOps.

The source files stay in the repository unchanged. The site no longer publishes the first two as separate lessons; old URLs redirect to the matching lesson here.

Two source conflicts are named in the lessons. The Handbook calibrates its judge on 6 labelled cases, while Chapter 12 asks for at least 100 (lesson 4). The quick reference promotes a canary on a 3-point gain from a 250-query arm, which Chapter 12's sample-size rule says is far too small (lesson 5).

Every claim, number and code idea in these lessons comes from the three sources. Each lesson ends with a Sources line naming the sections it used. Edit these files, not the generated copies under `site/content/learn/`, then run `npm run sync` from `site/`.

Lessons 6 and 7 (files `07` and `08`, added in November 2026) are written for this site to close gaps found against an outside course outline. Their worked-example figures are illustrative.
