---
title: "Onboarding a new customer integration"
subtitle: "Run each new customer's integration through a fixed sequence, call it live only when the backfill is finished, reconciliation is clean, alerts are wired and an owner is named, and write the promises down in a launch contract."
track: Discovery, Scoping and Delivery
module_group: Delivery and adoption
module_code: T20.5
module_name: "Delivery: six stages, gates, two-week launch"
lesson: 8
lessons: ["Telling a delivery story in six stages", "Delivery as a repeatable process", "Role-gated stage gates", "Risk checks and delivery metrics", "Securing the delivery process", "Cross-team ownership and cadence", "Pilots that predict production", "Onboarding a new customer integration", "Handover and ownership", "Practise the two-week delivery round", "Practise pilots and handover"]
level: intermediate
reading_time: "12 min"
source: "Forward Deployed Engineering track"
author: Sourav Banerjee
last_updated: "19 November 2026"
tags: [onboarding, integration, launch, reconciliation, ownership]
---

## Start with the launch with no finish line

Lydford switched on live repair sync when 60% of 10,200 open jobs had been backfilled. Contractors could not see the remaining 4,080 jobs. Use the readiness evidence to determine when the integration is live and who can declare it complete.

> **What you'll learn**
>
> - The onboarding sequence for a new customer integration.
> - The four completion criteria that decide when it is live.
> - What a launch contract holds, and why it is written before go-live.
> - How to make the second and tenth onboarding faster than the first.

## Onboarding is a sequence, not a date

Confirm access and scope, map and test data, backfill and reconcile, then switch on incremental sync and observe it before handover. Require useful output from each stage before proceeding.

<div class="walkthrough learning-widget" id="onboarding-walkthrough">
<p class="widget-intro">Lydford Housing connects its housing system to the contractors' scheduling platform. Each step shows the work and the evidence it leaves.</p>
<div class="step-controls" hidden role="group" aria-label="Onboarding steps"><button type="button" data-step="0" aria-pressed="false" aria-controls="onboard-step-0">1. Connect</button><button type="button" data-step="1" aria-pressed="false" aria-controls="onboard-step-1">2. Map</button><button type="button" data-step="2" aria-pressed="false" aria-controls="onboard-step-2">3. Backfill</button><button type="button" data-step="3" aria-pressed="false" aria-controls="onboard-step-3">4. Reconcile</button><button type="button" data-step="4" aria-pressed="false" aria-controls="onboard-step-4">5. Go live</button></div>
<div class="step-panels"><section id="onboard-step-0" class="step-panel" aria-labelledby="onboard-heading-0"><h4 id="onboard-heading-0">1. Connect with the right credential</h4><dl><dt>Work</dt><dd>Lydford's administrator grants access with the narrowest scopes. The team checks the granted scopes against what each feature needs.</dd><dt>Evidence</dt><dd>A connection record with granted scopes and an audit entry.</dd></dl></section><section id="onboard-step-1" class="step-panel" aria-labelledby="onboard-heading-1"><h4 id="onboard-heading-1">2. Map fields and identifiers</h4><dl><dt>Work</dt><dd>Agree which fields move in which direction, how job IDs map and what happens to records that fail validation.</dd><dt>Evidence</dt><dd>A signed field map and ten real records traced end to end in a test environment.</dd></dl></section><section id="onboard-step-2" class="step-panel" aria-labelledby="onboard-heading-2"><h4 id="onboard-heading-2">3. Backfill in its own lane</h4><dl><dt>Work</dt><dd>Load the 10,200 open jobs through the bulk lane, so a slow backfill cannot delay live traffic. Failed records go to a dead-letter queue with a reason.</dd><dt>Evidence</dt><dd>Count loaded plus count parked equals count in the source.</dd></dl></section><section id="onboard-step-3" class="step-panel" aria-labelledby="onboard-heading-3"><h4 id="onboard-heading-3">4. Reconcile both sides</h4><dl><dt>Work</dt><dd>Compare counts and checksums of open jobs per estate. Fix each parked record with Lydford, such as the missing postcodes.</dd><dt>Evidence</dt><dd>Drift under the agreed threshold on three consecutive days.</dd></dl></section><section id="onboard-step-4" class="step-panel" aria-labelledby="onboard-heading-4"><h4 id="onboard-heading-4">5. Go live and hand over</h4><dl><dt>Work</dt><dd>Wire the alerts to the owning rota and fire a test alert. Name the owners on both sides. Sign the launch contract.</dd><dt>Evidence</dt><dd>A received test alert, named owners and a signed contract.</dd></dl></section></div>
<div class="step-footer" hidden><button type="button" data-walk="previous">Previous</button><p class="step-status" aria-live="polite"></p><button type="button" data-walk="next">Next step</button></div>
</div>

## Four completion criteria

Treat completion as observable evidence. Check the backfill, live data movement, reconciliation and the receiving team's ability to support the integration. Capture the evidence and the authorised signer's decision.

| Criterion | Evidence | Who confirms it |
| --- | --- | --- |
| Backfill finished | Loaded plus parked equals source count, and every parked record has a reason and an owner | Integration engineer |
| Reconciliation clean | Drift below the agreed threshold for three consecutive daily runs | Customer's data owner |
| Alerts wired | The four integration alerts route to the owning rota, and a test alert was received and acknowledged | Owning team's on-call lead |
| Owner named | A named team and person on each side, with deputies, written in the launch contract | Customer sponsor and your delivery lead |

*Table 1: Completion criteria for a customer integration. Each row is checked with evidence, not asserted.*

```mermaid
flowchart LR
  C["Connect"] --> M["Map fields and IDs"]
  M --> B["Backfill in the bulk lane"]
  B --> R["Reconcile both sides"]
  R --> G{"Four criteria met?"}
  G -->|No| F["Fix parked records and drift"]
  F --> R
  G -->|Yes| L["Live: sign the launch contract"]
```

*Figure 1: The onboarding sequence. The loop between reconciliation and the criteria is where onboarding spends most of its time.*

## The launch contract

- A **launch contract** is a short document, one or two pages, that both sides sign when an integration goes live. It records the promises the integration makes and who keeps them. It is not the commercial contract. It sits under it and is written by the engineers and owners who run the integration.

| Section | What it says for Lydford |
| --- | --- |
| Scope | Repair jobs and completion notes, the fields in each direction, and what is out of scope |
| Freshness | New jobs reach contractors within 15 minutes during working hours |
| Volumes and limits | Expected 400 new jobs a day, the partner's rate limit and what happens above it |
| Errors | Which errors each side fixes, where parked records appear and the reply time for each |
| Owners and support | Named owners and deputies, support hours and the escalation path |
| Change notice | Notice periods for schema changes, credential rotation and maintenance |
| Exit | How to disconnect, and what happens to data already copied |

*Table 2: Sections of a launch contract, with Lydford's entries.*

- Writing it before go-live is the point. Each section is a question that otherwise gets answered during an incident, by whoever is awake.
- "Who fixes a job with no postcode?" is easy to agree in a meeting and hard to agree at 07:00 with tenants waiting.

- The trade-off is negotiation time. Agreeing freshness and error ownership can take a week with a large customer. Keep a template, so most sections start filled in and only the customer's specific numbers need agreement.

## Make the next onboarding faster

The first customer integration is a project. The tenth should be a routine. Three habits turn one into the other.

- **Keep a runbook per integration type.** The sequence, the queries for backfill counts and reconciliation, the alert definitions and the launch contract template.
- **Measure time to live.** Record the date each step finished for every customer. The step that takes longest is where to invest next, often field mapping or parked-record fixes.
- **Feed problems back to the product.** If every customer's backfill parks records for the same validation rule, change the rule or the product, not the runbook.

The [handover and ownership](handover-and-ownership.md) lesson covers handing the whole system to its operating team. Onboarding is the smaller, repeated version: handing one customer's integration to its owners.

## Limits of this lesson

- **One-way feeds are simpler.** An integration that only reads may not need a launch contract as long as this one, but it still needs the four criteria.
- **Thresholds are judgement.** The right drift threshold and number of clean days depend on what a mismatch costs the customer.
- **Composite engagement.** Lydford Housing, its systems and figures are illustrative, not a real customer.

## Interview angle

Each answer is an outline to say in about two minutes. Open the question and try it aloud before reading.

<details>
<summary>Interview question 1. How do you decide that a new customer's integration is ready to go live?</summary>

- **Answer:** Four criteria, each with evidence and a signer. The backfill is finished: loaded plus parked equals the source count, and every parked record has an owner. Reconciliation is clean: drift below the agreed threshold for three daily runs, confirmed by the customer's data owner. Alerts are wired: routed to the owning rota and proven with a test alert. Owners are named on both sides, with deputies. Until all four hold, the integration is in onboarding, whatever the date.
- **Trade-off:** Go-live can slip past the contract date. Agree the delay early, or go live for a subset that already meets the criteria.
- **Follow-up to expect:** "The sponsor insists on the date." Offer the subset, and write down which risks the sponsor accepts for the rest.
- **Go deeper:** [Role-gated stage gates](role-gated-stage-gates.md).

</details>

<details>
<summary>Interview question 2. What would you put in a launch contract for a two-way integration, and why write it before go-live?</summary>

- **Answer:** Scope and field directions, the freshness promise, expected volumes and rate limits, which side fixes which errors and where parked records appear, named owners and support hours, notice periods for schema changes and credential rotation, and how to exit. Writing it first turns questions that would otherwise be argued during an incident into decisions made calmly, by the people who own them.
- **Trade-off:** It can take a week with a large customer. A template keeps that to the customer-specific numbers.
- **Follow-up to expect:** "Is this the commercial contract?" No. It sits under it and is written by the people who run the integration.

</details>

## References

- [connecting a customer's account with OAuth](../../../production-ai-engineering/production-ai/security-tenancy-prompt-injection/connecting-a-customers-account-with-oauth.md)
- [capacity, latency and cost at scale](../../../production-ai-engineering/production-ai/scaling-and-reliability/capacity-latency-and-cost-at-scale.md)
- [production monitoring](../../../production-ai-engineering/production-ai/observability-and-diagnosis/production-monitoring-metrics-drift-and-slos.md)

1. Google, [Reliable product launches at scale](https://sre.google/sre-book/reliable-product-launches/), Site Reliability Engineering, accessed 18 November 2026. Launch checklists, and making launches repeatable.
2. Microsoft, [Priority Queue pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/priority-queue), Azure architecture guidance, accessed 18 November 2026. Keeping bulk work from delaying urgent work.
3. The author's own field experience, the basis for the four completion criteria and the launch contract.

## Key takeaways

- Onboard each customer integration through a fixed sequence: connect, map, backfill, reconcile, go live.
- An integration is live when the backfill is finished, reconciliation is clean, alerts are wired and owners are named.
- Each criterion needs evidence and a signer with the right role.
- A launch contract records scope, freshness, volumes, error ownership, owners, change notice and exit, and is signed before go-live.
- Keep a runbook and measure time to live, so the tenth onboarding is routine.

## Check yourself

<details>
<summary>1. Which of the four completion criteria would have caught Lydford's missing jobs first?</summary>

Backfill finished. Loaded plus parked would not have equalled the source count, because the backfill stopped on go-live morning. Reconciliation would have caught it too, a day later.

</details>

<details>
<summary>2. Why does the customer's data owner, not your delivery lead, confirm reconciliation?</summary>

The data owner knows what a correct record looks like and accepts the risk of any mismatch. The delivery lead has an interest in going live, so the confirmation would carry less weight.

</details>

<details>
<summary>3. The contract date arrives and reconciliation is still not clean. What are your options?</summary>

Agree a short delay, or go live for a subset whose reconciliation is clean and plan the rest. Either way, write down the decision and who accepted the risk.

</details>
