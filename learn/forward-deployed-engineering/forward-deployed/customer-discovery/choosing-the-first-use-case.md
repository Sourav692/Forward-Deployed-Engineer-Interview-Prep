---
title: "Choosing the First Use Case"
subtitle: "The most valuable use case is often the riskiest, and the first build has to earn trust without giving up the value that justified the project."
track: Discovery, Scoping and Delivery
module_group: Discovery and scoping
module_code: T20.1
module_name: Customer discovery and problem decomposition
lesson: 4
lessons: ["The discovery conversation", "Observing the work", "Stakeholder and workflow maps", "Choosing the first use case", "Success metrics and evaluation data", "Decomposing a solution into workstreams", "Practise discovery questions", "Practise decomposition interview cases"]
level: intermediate
reading_time: "12 min"
source: "Forward Deployed Engineering track"
author: Sourav Banerjee
last_updated: "19 November 2026"
tags: [use case selection, prioritisation, risk, autonomy, data readiness]
---

## Start with the demo that never shipped

- **Winning demo.** Penhallow Bank's agent read a complaint, chose compensation and paid it out.
- **Why it stalled.** Risk needed evidence for money-moving decisions, legal needed an audit trail and about a third of past complaints had no recorded outcome.
- **Pilot decision.** Keep the complaint workflow and narrow what the agent can decide or execute.

> **What you'll learn**
>
> - Rank candidate use cases on value, feasibility and risk rather than on demo appeal.
> - Narrow a risky, high-value use case instead of rejecting it.
> - Climb an autonomy ladder from read-only help to limited action.
> - Check whether the data can support a measurable improvement before choosing a model.

## Rank use cases on more than value

Score the shortlist on ten dimensions.

- **Customer value.** Business value, user pain, time to value, adoption likelihood and reusability.
- **Delivery.** Feasibility, data availability and integration complexity.
- **Risk and evidence.** Exposure from errors and evaluation difficulty.

Choose a candidate with a usable baseline, reachable users and a credible path to evaluation. Define its pilot measures in [Success Metrics and Evaluation Data](success-metrics-and-evaluation-data.md).

## Narrow the risky use case instead of dropping it

- **Limit exposure.** Narrow the workflow or users. Start read-only, with decision support, or in shadow mode.
- **Keep a human approval step** for high-risk decisions. Set go/no-go thresholds before increasing autonomy.
- **Preserve governance.** Use synthetic or masked data where appropriate and get security and legal approval before production exposure.

> **Warning:** "We'll add governance after the MVP" is how sensitive data reaches production unreviewed. Narrow the MVP until the review is cheap enough to do now. Never skip the review to protect the date.

## Climb the autonomy ladder one rung at a time

Move up the ladder using evidence from the previous stage. For incident response, restrict autonomous restarts to services and actions you have shown to be low-risk and reversible. For claims, start with extraction and triage. Use evidence at each rung to challenge unsupported automation targets.

```mermaid
flowchart TD
  R1["1. Read-only investigation"] -->|"evidence the reads are reliable"| R2["2. Suggested remediation"]
  R2 -->|"suggestions match what engineers would do"| R3["3. Human-approved execution"]
  R3 -->|"approved actions succeed and can be undone"| R4["4. Limited autonomous action: low-risk, reversible operations only"]
```

*Figure 1: The autonomy ladder. Each rung is reached only with evidence from the rung below, and the top rung covers only low-risk, reversible operations.*

## Check whether the data can support the outcome

- **Profile the available data.** Identify owners and measure missingness, duplicates, schema drift, stale records and label quality.
- **Decide if a pilot is measurable.** Consider a narrower scope, data contracts or human correction. A workflow improvement may be possible without AI.

## Worked example: re-ranking Penhallow's shortlist

Compare the three surviving candidates. Check which can run first, which needs a constrained pilot and which lacks the evidence to start.

<div class="learning-widget evidence-switcher" id="candidate-switcher">
<p class="widget-intro">Three candidates survive the first pass. Compare how each scores on the matrix and what the decision is.</p>
<div class="mode-controls" hidden role="group" aria-label="Candidate use case">
<button type="button" data-mode="refund" aria-pressed="false" aria-controls="refund-result">Complaint-compensation agent</button>
<button type="button" data-mode="brief" aria-pressed="false" aria-controls="brief-result">Complaint-history summariser</button>
<button type="button" data-mode="incident" aria-pressed="false" aria-controls="incident-result">Incident-diagnosis assistant</button>
</div>
<section id="refund-result" class="mode-panel" data-announcement="Compensation agent selected. Narrowed, not dropped."><h4>Complaint-compensation agent</h4><ul><li>Value: high.</li><li>Risk: high, because it pays money out.</li><li>Data: a third of past complaints have no recorded outcome to evaluate against.</li></ul><p>Decision: not dropped. Narrowed to suggesting compensation for a handler to approve, on one complaint type, in shadow mode, with a go/no-go gate before it acts.</p></section>
<section id="brief-result" class="mode-panel" data-announcement="Complaint-history summariser selected. Goes first."><h4>Complaint-history summariser</h4><ul><li>Data: reads the complaint record, call notes and past letters, all already stored.</li><li>Metrics: clear, such as handler preparation time and summary accuracy.</li><li>Risk: a handler reads every summary before acting.</li></ul><p>Decision: goes first. Measurable outcome, available data, manageable risk and a person in the loop. It could be live in weeks.</p></section>
<section id="incident-result" class="mode-panel" data-announcement="Incident assistant selected. Strong value, heavy integration."><h4>Incident-diagnosis assistant</h4><ul><li>Value: strong.</li><li>Integration: needs logs, traces and topology joined across many systems.</li></ul><p>Decision: not first. The integration path is the longest of the three.</p></section>
<p class="switch-status" aria-live="polite"></p>
</div>

## Limits of this lesson

- **Scores are judgements.** A matrix makes the reasoning visible. It does not make it objective, so record who scored each column.
- **Priorities move.** A new regulation or a failed integration can reorder the list. Re-score at each gate.
- **Composite engagement.** Penhallow Bank is illustrative, not a real customer.

## Interview angle

Each answer is an outline to say in about two minutes. Open each question and try it aloud before reading.

<details>
<summary>Interview question 1. An executive gives you 30 AI ideas and asks which to build first. How do you decide?</summary>

- **Answer:** Score each on a ten-column matrix: business value, user pain, feasibility, data availability, integration complexity, risk, time to value, adoption likelihood, reusability and evaluation difficulty. Pick the one with a measurable outcome, an adoption path, manageable risk, available data, a practical integration path and a credible evaluation, not the best demo.
- **Trade-off:** Scoring 30 ideas takes days. A quick first pass on data and risk cuts the list to a few.
- **Follow-up to expect:** "The CEO prefers another one." Show the scores and offer it as the second release.

</details>

<details>
<summary>Interview question 2. The most valuable use case is also the riskiest. What do you recommend?</summary>

- **Answer:** Keep it, but narrow it. Limit the scope and the users, add human approval, start with decision support, run in shadow mode, and set go/no-go gates. Expand only after measured evidence. Each lever cuts the cost of a mistake without changing what the system is for.
- **Trade-off:** Narrowing delays the full value. Dropping the use case gives it up altogether.
- **Follow-up to expect:** "How long in shadow mode?" Until the agreed metrics hold over enough cases to pass the gate.

</details>

<details>
<summary>Interview question 3. A regulated client wants to skip the governance review to hit the MVP date. What do you say?</summary>

- **Answer:** Keep the review and make it cheap. Narrow the scope, use synthetic or masked data, start read-only or assistive, define approval gates, and get security and legal review before any production exposure.
- **Trade-off:** A narrower MVP shows less. An unreviewed one can put sensitive data in production.
- **Follow-up to expect:** "The review takes two months." Ask what makes it long, and cut the MVP until the review covers less.

</details>

<details>
<summary>Interview question 4. The customer wants 80% of support requests resolved autonomously within six months. How do you respond?</summary>

- **Answer:** Use the autonomy ladder to challenge the target. Start read-only, then suggest resolutions, then execute with approval, and allow autonomy only for low-risk, reversible actions once evidence supports it. Offer a target per rung and a measured automation rate, weighed against customer-impact risk.
- **Trade-off:** A slower climb delays savings. Skipping rungs turns model errors into customer harm.
- **Follow-up to expect:** "Which requests could be autonomous first?" Low-value, reversible ones with clear policy.

</details>

<details>
<summary>Interview question 5. The customer's data is incomplete and poorly documented. Which use case do you start with?</summary>

- **Answer:** None yet. First test whether the data can support a measurable improvement: profile quality, find owners, measure missingness and duplicates, and check schemas, labels and staleness. Then consider data contracts, human correction and a narrower use case, and keep open that AI may not fit.
- **Trade-off:** A data investigation delays the visible build. Skipping it builds on data that cannot be evaluated.
- **Follow-up to expect:** "The sponsor wants a model this quarter." Offer a narrow use case on the cleanest data source.

</details>

## References

1. *FDE Problem Decomposition Question Bank* (the author's own question bank): cases 2 "Customer-Support Agent" (trade-offs and the 80% follow-up), 3 "Claims-Processing Assistant", 4 "AI-Powered Sales or Account-Research Assistant", 12 "Deploying AI in a Highly Regulated Industry", 14 "AI-Powered Operations or Incident-Response Assistant", 16 on prioritising AI use cases for a large enterprise, and 18 "Build an AI System When the Customer's Data Is Poor".
2. NIST, [AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework), accessed 17 November 2026. A voluntary framework for managing AI risk across design, development and use.
3. The site's [observing the work](observing-the-work.md) lesson, for ranking bottlenecks by frequency, cost and reach.

## Key takeaways

- Rank use cases on a ten-column matrix. Value is one column, and the most impressive demo is a trap.
- Narrow a risky, high-value use case with approval, decision support, limited users, shadow mode and gates.
- Earn autonomy rung by rung, from read-only help to limited reversible action.
- With poor data, test whether the data can support a measurable improvement before choosing any model.

## Check yourself

<details>
<summary>1. What six properties should the first use case have?</summary>

A measurable outcome, a realistic adoption path, manageable risk, available data, a practical integration path and a credible evaluation strategy.

</details>

<details>
<summary>2. The business wants to skip the governance review for the MVP. What do you propose?</summary>

Narrow the scope, use synthetic or masked data, start read-only or assistive, define approval gates, and get security and legal review before production exposure.

</details>

<details>
<summary>3. Should an operations agent restart production services on its own?</summary>

Not at first. Move from read-only investigation to suggested remediation to human-approved execution. Allow autonomy only for low-risk, reversible operations, and only after evidence.

</details>
