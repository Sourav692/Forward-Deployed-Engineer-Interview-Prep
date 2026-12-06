---
title: "Success Metrics and Evaluation Data"
subtitle: "Define pilot success, build an evaluation set, and make rollout decisions using evidence from the customer’s workflow."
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
last_updated: "6 December 2026"
tags: [success metrics, evaluation, golden set, regression, LLM-as-judge]
---

## Define success during discovery

<div class="fde-metrics-lesson">
<ul class="prose">
    <li><strong>Start with the workflow.</strong> In the illustrative Marlow Freight pilot, a shipment assistant scored well on a public benchmark. Dispatchers stopped using it because replies came too late for live calls and quoted stale tracking statuses.</li>
    <li><strong>Measure the application end to end.</strong> Test retrieval freshness, tool calls, business rules, and the user interaction. Track operational signals such as latency, cost, and errors alongside task completion.</li>
    <li><strong>Agree on the baseline, target, and measurement window before the pilot.</strong> If the current workflow has no baseline, measure it first. At Marlow, compare time to a usable reply and agreement with live carrier status. The stale answers traced back to an overnight index refresh.</li>
  </ul>
  <figure class="lesson-diagram" aria-labelledby="workflow-caption">
    <figcaption id="workflow-caption">What the benchmark sees and what the application must deliver</figcaption>
    <ol class="diagram-flow workflow-generation" aria-label="Generate the reply">
      <li class="diagram-node"><strong>User request</strong></li>
      <li class="diagram-node"><strong>Retrieval</strong><span>Fetch current carrier status</span></li>
      <li class="diagram-node diagram-emphasis"><strong>Model output</strong><span>The model-only metric scores this stage</span></li>
    </ol>
    <p class="workflow-connector">The model output continues through the workflow</p>
    <ol class="diagram-flow" start="4" aria-label="Complete the workflow">
      <li class="diagram-node"><strong>Tools</strong></li>
      <li class="diagram-node"><strong>Business rules</strong></li>
      <li class="diagram-node"><strong>User interaction</strong></li>
      <li class="diagram-node"><strong>Business outcome</strong><span>Query resolved</span></li>
    </ol>
    <p class="workflow-scope"><strong>Application evaluation spans every stage.</strong> Track latency, cost, and errors across the workflow.</p>
  </figure>
  <h3>Three pilot metrics for a sales brief assistant</h3>
  <ul class="prose">
    <li><strong>Quality.</strong> Share of sampled briefs that pass the accuracy rubric. Track citation coverage as a supporting signal.</li>
    <li><strong>Adoption.</strong> Share of eligible sellers who use the assistant each week.</li>
    <li><strong>Business outcome.</strong> Median preparation time saved per account versus the existing workflow. Meeting quality and conversion take longer to measure and have other causes.</li>
  </ul>
  <aside class="callout"><strong>Pair efficiency with a guardrail.</strong> For example, count a 20% reduction in handling time as a win only if the resolution rate stays at or above the agreed floor.</aside>
</div>

## Build the evaluation set before the pilot

<div class="fde-metrics-lesson">
<ul class="prose">
    <li><strong>Sample real work.</strong> Use representative production requests and deliberate samples of rare or high-risk cases. Add refusal tests and known failures to catch regressions.</li>
    <li><strong>Create labels where they’re missing.</strong> Ask domain experts to label examples and verify a set of trusted reference cases. Use rules for provisional labels and synthetic cases for targeted gaps. Send disputed cases to human review.</li>
    <li><strong>Grade against a task rubric.</strong> Automate objective checks and use humans for judgement calls. Measure human agreement and calibrate any LLM judge against expert labels before using its scores.</li>
    <li><strong>Grade open-ended outputs by dimension.</strong> For call summaries, check factual consistency, required fields, and action-item precision and recall. Track CRM update accuracy, user edits, and downstream task completion separately.</li>
    <li><strong>Keep measuring after launch.</strong> Run the fixed regression suite in CI/CD and monitor online metrics and user feedback. Report sample sizes and uncertainty for important segments.</li>
  </ul>
</div>

## Diagnose regressions by segment

<div class="fde-metrics-lesson">
<figure class="lesson-diagram" aria-labelledby="regression-caption">
    <figcaption id="regression-caption">How one metric can improve while a segment gets worse</figcaption>
    <div class="diagram-node diagram-root"><strong>Replay both versions</strong><span>Use the same evaluation cases</span></div>
    <ul class="diagram-branches">
      <li class="diagram-node"><strong>Overall score rises</strong><span>Gains on common tasks lift the average</span></li>
      <li class="diagram-node diagram-emphasis"><strong>One segment declines</strong><span>Long inputs may fail the output schema more often</span></li>
    </ul>
    <p class="diagram-note">Check the affected segment against its own release threshold.</p>
  </figure>
  <ol class="prose">
    <li><strong>Reproduce the complaint.</strong> Review before-and-after production examples and replay both versions on the same fixed evaluation set.</li>
    <li><strong>Find who was affected.</strong> Split results by task, language, customer, and input length. Check edge cases and verify that the offline set represents current traffic.</li>
    <li><strong>Compare the workflow.</strong> Inspect retrieval changes, prompt compatibility, schema compliance, latency, token usage, and task completion. Have humans review examples where the scores and user experience disagree.</li>
    <li><strong>Contain the regression.</strong> Pin or roll back to the known-good version if users are affected. A/B test the next upgrade and review the important segments before expanding it.</li>
  </ol>
</div>

## Worked example · Claims assistant rollout

<div class="fde-metrics-lesson">
<p class="prose">An insurer wants to use documents, emails, and historical claims to automate claims processing. How do you show that the assistant is ready for a production pilot?</p>
  <fieldset class="lesson-diagram claims-walkthrough" id="claims-walkthrough" aria-describedby="claims-instructions">
    <legend>From pilot scope to rollout</legend>
    <p id="claims-instructions" class="diagram-note">Select a step to see the decision and why it matters.</p>
    <div class="claims-steps">
      <label><input type="radio" id="claims-narrow" name="claims-stage" aria-controls="claims-narrow-panel" checked><span>1. Narrow</span></label>
      <label><input type="radio" id="claims-compare" name="claims-stage" aria-controls="claims-compare-panel"><span>2. Compare</span></label>
      <label><input type="radio" id="claims-threshold" name="claims-stage" aria-controls="claims-threshold-panel"><span>3. Threshold</span></label>
      <label><input type="radio" id="claims-expand" name="claims-stage" aria-controls="claims-expand-panel"><span>4. Roll out</span></label>
    </div>
    <div class="claims-panels">
      <div class="claims-panel" id="claims-narrow-panel" aria-labelledby="claims-narrow-title">
        <h3 id="claims-narrow-title">Narrow what the pilot needs to prove</h3>
        <ul class="prose">
          <li><strong>Decide.</strong> Start with extraction, triage, summaries, and missing-information detection.</li>
          <li><strong>Why.</strong> A narrower scope limits which errors can affect a claim and makes the evidence easier to collect.</li>
        </ul>
      </div>
      <div class="claims-panel" id="claims-compare-panel" aria-labelledby="claims-compare-title">
        <h3 id="claims-compare-title">Compare against past human decisions</h3>
        <ul class="prose">
          <li><strong>Decide.</strong> Replay real historical claims and measure agreement and important errors by claim type.</li>
          <li><strong>Why.</strong> Good results on simple claims can hide routing errors on more complex ones.</li>
        </ul>
      </div>
      <div class="claims-panel" id="claims-threshold-panel" aria-labelledby="claims-threshold-title">
        <h3 id="claims-threshold-title">Set review thresholds and keep an audit trail</h3>
        <ul class="prose">
          <li><strong>Decide.</strong> Validate routing thresholds against past human decisions. Record the evidence and routing rationale for each case.</li>
          <li><strong>Why.</strong> Reviewers need to see why a claim was routed, and uncertain cases need human judgement.</li>
        </ul>
        <figure class="claims-routing" aria-labelledby="claims-caption">
          <figcaption id="claims-caption">Where human review enters the pilot</figcaption>
          <div class="diagram-node diagram-root"><strong>Check claim type and confidence</strong></div>
          <ul class="diagram-branches">
            <li class="diagram-node"><strong>In scope and meets threshold</strong><span>Continue with extraction, summary, or triage</span></li>
            <li class="diagram-node diagram-emphasis"><strong>Out of scope or below threshold</strong><span>Send to a human reviewer</span></li>
          </ul>
        </figure>
      </div>
      <div class="claims-panel" id="claims-expand-panel" aria-labelledby="claims-expand-title">
        <h3 id="claims-expand-title">Roll out one claim type at a time</h3>
        <ul class="prose">
          <li><strong>Decide.</strong> Expand gradually as each claim type meets its agreed criteria. Consider automated adjudication only when the evidence and governance are in place.</li>
          <li><strong>Why.</strong> Each claim type has different failure modes and needs its own evidence.</li>
        </ul>
      </div>
    </div>
  </fieldset>
</div>

## Interview practice

<div class="fde-metrics-lesson">
<details>
    <summary>How would you define success for an assistant that prepares sales account briefs?</summary>
    <ul class="prose">
      <li><strong>Answer.</strong> Track brief accuracy, seller adoption, and prep time saved. Agree on a baseline before the pilot. Use citation coverage, meeting quality, and conversion as secondary measures.</li>
      <li><strong>Trade-off.</strong> Conversion moves slowly and has several causes. Accuracy gives faster feedback on output quality.</li>
      <li><strong>Follow-up.</strong> “Sellers say briefs are fine but do not use them.” Check when sellers prepare for meetings and whether the brief is available in their existing workflow.</li>
    </ul>
  </details>
  <details>
    <summary>The customer has no way to measure answer quality. What do you build?</summary>
    <ul class="prose">
      <li><strong>Answer.</strong> Sample production traffic, have experts label it, and grade it with task-specific rubrics. Calibrate any LLM judge against human labels. Add safety and regression tests by segment, then collect online metrics and feedback after launch.</li>
      <li><strong>Trade-off.</strong> Expert labelling takes time. The labels give you a baseline for judging whether changes helped.</li>
      <li><strong>Follow-up.</strong> “How many examples?” Size each important segment around the smallest change that would affect your decision and report uncertainty.</li>
    </ul>
  </details>
  <details>
    <summary>After a model upgrade the offline benchmark improved, but the customer says quality fell. Explain how both can be true.</summary>
    <ul class="prose">
      <li><strong>Answer.</strong> The evaluation set may differ from production, or the average may hide a weaker segment. Replay both versions on a fixed set and check retrieval, latency, structured output, and task completion by segment.</li>
      <li><strong>Trade-off.</strong> Pinning the old version protects the workflow while you investigate and delays the upgrade’s gains.</li>
      <li><strong>Follow-up.</strong> “How do you stop this next time?” A/B test the next upgrade and check the affected segments before expanding the rollout.</li>
    </ul>
  </details>
  <details>
    <summary>How would you prove an insurer's claims assistant is safe enough for production?</summary>
    <ul class="prose">
      <li><strong>Answer.</strong> Start with extraction, triage, summaries, and missing-information detection. Compare against past human decisions by claim type, set review thresholds, keep an audit trail, and expand one claim type at a time.</li>
      <li><strong>Trade-off.</strong> A gradual rollout delays savings on complex claims and limits the impact of routing errors.</li>
      <li><strong>Follow-up.</strong> “When can it adjudicate?” Consider automated adjudication once the evidence and required governance are in place for that claim type.</li>
    </ul>
  </details>
</div>

## Further reading

<div class="fde-metrics-lesson">
<ul class="prose">
    <li><a href="/learn/forward-deployed/customer-discovery/choosing-the-first-use-case">Choosing the First Use Case</a></li>
    <li><a href="https://arxiv.org/abs/2306.05685">Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena</a></li>
  </ul>
</div>
