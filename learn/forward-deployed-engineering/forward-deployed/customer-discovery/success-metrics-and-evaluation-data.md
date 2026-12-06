---
title: "Success Metrics and Evaluation Data"
subtitle: "A model benchmark is easy to quote, but the customer judges the whole workflow, so success has to be defined on the application before anything is built."
track: Discovery, Scoping and Delivery
module_group: Discovery and scoping
module_code: T20.1
module_name: Customer discovery and problem decomposition
lesson: 5
lessons: ["The discovery conversation", "Observing the work", "Stakeholder and workflow maps", "Choosing the first use case", "Success metrics and evaluation data", "Decomposing a solution into workstreams", "Practise discovery questions", "Practise decomposition interview cases"]
level: intermediate
reading_time: "12 min"
source: "Forward Deployed Engineering track"
author: Sourav Banerjee
last_updated: "19 November 2026"
tags: [success metrics, evaluation, golden set, regression, LLM-as-judge]
---

## Start with the score nobody felt

- **Pilot:** Marlow Freight used an assistant to draft answers to shipment queries.
- **What went wrong:** Dispatchers stopped using it after six weeks. Replies were too slow for live calls, and the tracking index refreshed only overnight.
- **What the benchmark missed:** Dispatchers needed a timely reply with the carrier’s current tracking status.

> **What you'll learn**
>
> - Choose success metrics that measure a business outcome, not only model output.
> - Build an evaluation strategy when the customer has no way to measure quality.
> - Explain why an offline improvement can still feel like a regression to the customer.
> - Turn "safe enough for production" into measured comparisons.

## Measure the application, not the model

- **Define success during discovery.** Once you choose [the first use case](choosing-the-first-use-case.md), agree on the measures, baseline, targets, and measurement window.
- **Test the complete workflow.** Include retrieval freshness, tool calls, business rules, and the user interaction. Track latency, cost, errors, and task completion.
- **Use measures the customer recognises.** At Marlow, measure time to a usable reply and the share of quoted statuses that match the carrier’s live status.

```mermaid
flowchart LR
  Q["User request"] --> R["Retrieval"]
  R --> M["Model output"]
  M --> T["Tools"]
  T --> B["Business rules"]
  B --> U["User interaction"]
  U --> O["Business outcome"]
  P["Operational performance: latency, cost, errors"] -.-> U
  X["Model-only metric"] -. "sees only this" .-> M
  Y["Application evaluation"] -. "covers every stage" .-> O
```

*Figure 1. The model-only metric checks model output. Application evaluation follows the request through to the business outcome.*

## Pick metrics the customer would recognise

For a sales account-research assistant, agree on one metric per dimension:

- **Quality.** Share of sampled briefs that meet the accuracy rubric. Track citation coverage as a supporting signal.
- **Adoption.** Share of eligible sellers who use the assistant each week.
- **Business outcome.** Preparation time saved per brief against the existing workflow. Track meeting quality and conversion as slower outcomes with several causes.
- **Guardrail.** Count a 20% reduction in handling time as a win only if the resolution rate stays above the agreed floor.

## Build the evaluation set before the pilot

- **Sample real work.** Build a representative set of production examples. Deliberately include rare failures, safety and refusal cases, and important customer segments.
- **Make trusted reference examples.** Have domain experts label a subset. Use rules for provisional labels and synthetic examples for targeted gaps. Send disputed cases to human review.
- **Use a task rubric.** Automate objective checks. Use humans for judgement calls, report human agreement, and calibrate any LLM judge against expert labels before relying on its scores.
- **Grade open-ended outputs by dimension.** For call summaries, check factual consistency, required fields, and action-item precision and recall. Track CRM update accuracy, user edits, and downstream completion separately.
- **Measure after launch.** Run regression checks in CI/CD, collect online feedback and metrics, and report sample sizes and uncertainty by segment.

## Read a regression by segment

An offline benchmark can improve while a key customer segment gets worse.

1. **Replay both versions.** Collect before-and-after production examples and compare them on a fixed evaluation set. Check whether the set represents current traffic.
2. **Find the affected segment.** Split by task, language, customer, and input size. Check edge cases separately from the overall average.
3. **Inspect the workflow.** Check retrieval, prompt compatibility, structured outputs, latency, token usage, and task completion. Have humans review examples where a score and the customer’s experience disagree.
4. **Contain the regression.** Pin or roll back the version when users are affected. A/B test future upgrades and review high-risk segments before rollout.

## Worked example: proving a claims assistant is safe enough

An insurer wants to automate claims processing from documents, emails and historical claims. Use the steps to decide what the pilot can safely handle.

<div class="walkthrough learning-widget" data-stepper id="claims-walkthrough">
<p class="widget-intro">Turn "safe enough" into evidence for the claims assistant. Each step shows what you decide and why.</p>
<div class="step-controls" hidden role="group" aria-label="Steps to prove the claims assistant safe"><button type="button" data-step="0" aria-pressed="false" aria-controls="claims-step-0">1. Narrow</button><button type="button" data-step="1" aria-pressed="false" aria-controls="claims-step-1">2. Compare</button><button type="button" data-step="2" aria-pressed="false" aria-controls="claims-step-2">3. Threshold</button><button type="button" data-step="3" aria-pressed="false" aria-controls="claims-step-3">4. Roll out</button></div>
<div class="step-panels"><section id="claims-step-0" class="step-panel" aria-labelledby="claims-heading-0"><h4 id="claims-heading-0">1. Narrow what is being proved</h4><dl><dt>Decide</dt><dd>Do not promise full automation. Begin with extraction, triage, summarisation and missing-information detection.</dd><dt>Why</dt><dd>A narrower claim needs less evidence and puts less at risk.</dd></dl></section><section id="claims-step-1" class="step-panel" aria-labelledby="claims-heading-1"><h4 id="claims-heading-1">2. Compare with past human decisions</h4><dl><dt>Decide</dt><dd>Evaluate against past human decisions on real claims, and report results by claim type.</dd><dt>Why</dt><dd>A model that is safe for simple claims may not be safe for complex ones.</dd></dl></section><section id="claims-step-2" class="step-panel" aria-labelledby="claims-heading-2"><h4 id="claims-heading-2">3. Set thresholds and keep the trail</h4><dl><dt>Decide</dt><dd>Set human review thresholds on confidence. Keep explainability and an audit trail.</dd><dt>Why</dt><dd>Regulators will ask why a claim was routed, and low-confidence cases need a person.</dd></dl></section><section id="claims-step-3" class="step-panel" aria-labelledby="claims-heading-3"><h4 id="claims-heading-3">4. Roll out by claim type</h4><dl><dt>Decide</dt><dd>Roll out gradually, one claim type at a time.</dd><dt>Why</dt><dd>Automated adjudication comes later, only after the evidence and governance exist.</dd></dl></section></div>
<div class="step-footer" hidden><button type="button" data-walk="previous">Previous</button><p class="step-status" aria-live="polite"></p><button type="button" data-walk="next">Next step</button></div>
</div>

## Limits of this lesson

- **Metrics need a baseline.** If the customer never measured the current process, the first work is measuring it.
- **Graders disagree.** Human labels carry noise too. Report agreement alongside scores.
- **Composite engagement.** Marlow Freight is illustrative, not a real customer.

## Interview angle

Each answer is an outline to say in about two minutes. Open each question and try it aloud before reading.

<details>
<summary>Interview question 1. How would you define success for an assistant that prepares sales account briefs?</summary>

- **Answer:** Pick three metrics the customer already cares about, one each for quality, adoption and outcome: brief accuracy, seller adoption and preparation time saved. Keep citation coverage, conversion and meeting quality as secondary measures. Agree the baseline before the pilot.
- **Trade-off:** Outcome metrics such as conversion move slowly and have many causes. Quality metrics move fast but do not prove value.
- **Follow-up to expect:** "Sellers say briefs are fine but do not use them." Adoption is the failing metric, so investigate the workflow.

</details>

<details>
<summary>Interview question 2. The customer has no way to measure answer quality. What do you build?</summary>

- **Answer:** An evaluation strategy before a model. Sample production traffic, have experts label it, write task rubrics, add synthetic cases carefully, and calibrate any LLM judge against the human labels. Add safety, regression and slice tests, then online metrics and user feedback after launch.
- **Trade-off:** Expert labelling costs time from busy people. Skipping it means no one can say whether a change helped.
- **Follow-up to expect:** "How many examples?" Enough per important segment to show a difference with statistical confidence, not one total for the whole set.

</details>

<details>
<summary>Interview question 3. After a model upgrade the offline benchmark improved, but the customer says quality fell. Explain how both can be true.</summary>

- **Answer:** The benchmark may not match production traffic, or one segment regressed while the average rose. Retrieval may have changed, responses may be slower, structured output may be less reliable, or users may judge task completion. I replay a fixed set, segment the results and pin the old version while investigating.
- **Trade-off:** Pinning the old model keeps users happy but delays the upgrade's gains.
- **Follow-up to expect:** "How do you stop this next time?" A/B test upgrades on segmented evaluation before release.

</details>

<details>
<summary>Interview question 4. How would you prove an insurer's claims assistant is safe enough for production?</summary>

- **Answer:** Narrow the claim to extraction, triage, summarisation and missing-information detection. Compare outputs with past human decisions per claim type. Set confidence thresholds for human review, keep an audit trail, and roll out one claim type at a time.
- **Trade-off:** Gradual rollout delays savings on complex claims. Full automation on day one risks regulatory findings.
- **Follow-up to expect:** "When can it adjudicate?" Only once the per-segment evidence and governance exist.

</details>

## References

1. *FDE Problem Decomposition Question Bank* (the author's own question bank): cases 3 "Claims-Processing Assistant", 4 "AI-Powered Sales or Account-Research Assistant", 8 "The Model Got Worse After an Upgrade", 11 "Build an Evaluation Strategy for an AI Application" and 15 "AI Assistant for Sales or Customer-Service Calls", and "Recommended Preparation Plan".
2. Zheng et al., [Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena](https://arxiv.org/abs/2306.05685), arXiv 2306.05685, accessed 17 November 2026. Measuring how often an LLM judge agrees with human preferences, and the biases it shows.
3. The site's [choosing the first use case](choosing-the-first-use-case.md) lesson, which picks the use case these metrics measure.

## Key takeaways

- Model quality is not application quality. Evaluate retrieval, tools, rules, interaction, operations and outcomes.
- Choose success metrics the customer already cares about, balancing quality, adoption and business outcome.
- Build the evaluation set before the pilot, and create labels when none exist.
- Read regressions by segment, because an improved average can hide a worse slice.

## Check yourself

<details>
<summary>1. A team reports high answer accuracy on a benchmark. Why is that not yet a success metric?</summary>

It measures the model's output only. It says nothing about retrieval, tools, business rules, speed, adoption or whether the business outcome moved.

</details>

<details>
<summary>2. The customer has no labelled data. Name three ways to build an evaluation set.</summary>

Sample production traffic and have experts label it, use weak supervision, and add synthetic examples carefully. Measure grader agreement and send hard cases to human review.

</details>

<details>
<summary>3. The offline benchmark improved after a model upgrade, yet users say it got worse. Give two explanations.</summary>

The benchmark does not represent production traffic, or one segment regressed while the average rose. Slower responses or less reliable structured output are other candidates.

</details>
