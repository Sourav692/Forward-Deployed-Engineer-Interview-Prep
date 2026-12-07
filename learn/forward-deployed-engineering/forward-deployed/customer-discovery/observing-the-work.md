---
title: "Observing the work"
subtitle: "Interviews tell you how people believe the work runs. Watching them do it shows the waiting, the rework and the rare cases that cost the most."
track: Discovery, Scoping and Delivery
module_group: Discovery and scoping
module_code: T20.1
module_name: Customer discovery and problem decomposition
lesson: 2
lessons: ["The discovery conversation", "Observing the work", "Stakeholder and workflow maps", "Choosing the first use case", "Success metrics and evaluation data", "Decomposing a solution into workstreams", "Practise discovery questions", "Practise decomposition interview cases"]
level: intermediate
reading_time: "14 min"
source: "Forward Deployed Engineering track"
author: Sourav Banerjee
last_updated: "19 November 2026"
tags: [discovery, observation, workflow, exceptions, bottlenecks]
---

## Start with the invoices nobody was waiting on

- **Stated problem.** Redfern Health keys 3,000 supplier invoices a month and pays late fees.
- **Observed workflow.** An invoice takes two minutes to enter and ten days to clear. The elapsed time comes mostly from waiting.
- **Decision.** Trace the causes of the late fees before funding faster data entry.

> **What you'll learn**
>
> - Explain what watching people work shows that interviews miss.
> - Run a short observation session and record what you see.
> - Reach frontline users when you are only offered managers.
> - Split elapsed time into active work, waiting, rework and exceptions.
> - Find the rare exceptions that cause most of the losses.

## What interviews miss

**Contextual inquiry** means watching someone do real work and asking about decisions as they happen. Look for three signals you rarely get from a process description.

- **Workarounds.** Side spreadsheets, messages and personal checklists.
- **Waiting.** Queues and pauses between teams or approvals.
- **Exceptions.** Cases that leave the normal path, even when staff describe them as unusual.

## Running an observation session

1. **Get permission and observe a live queue.** Spend two or three hours with at least one person in each role.
2. **Record the case timeline.** Note starts, waits, handoffs, rework and cases set aside. Ask what each person needs to move the case forward.
3. **Collect the working artefacts.** Ask for the checklists, templates and spreadsheets staff rely on. Save proposed fixes for after the session.
4. **Validate the pattern.** Compare the observed cases with system timestamps across a larger sample.

> **Pitfall:** Treating one morning as the whole picture. Observation tells you what to measure. The system data tells you how often it happens.

## When you are only offered managers

- **Ask for a bounded session.** Explain the risk of automating the wrong step and request two hours with two staff. Offer to include the manager if it helps secure access.
- **Use available evidence.** A permitted recording, anonymous survey or ticket history can reveal part of the workflow. Record what you still cannot verify.
- **Respect access rules.** Follow any union or works-council process. If access is refused, capture the evidence gap as a scope risk.

## Where the time goes

Distinguish active work, waiting, handoff and rework. Each points to a different fix. In Redfern's illustrative sample, approval delays account for most of the ten days. Use a value-stream map to check where elapsed time accumulates before choosing what to automate.

| Kind | What it looks like at Redfern | Usual fix |
| --- | --- | --- |
| Active work | Keying the invoice, checking the purchase order | Automation, better tools |
| Waiting | The invoice sits in a budget holder's approval queue | Change the rule, add reminders, delegate authority |
| Rework | An invoice keyed with the wrong cost code is sent back | Validate at entry, fix the source data |
| Exceptions | Price or quantity does not match the purchase order | A dedicated path with an owner and a deadline |

*Table 1: The four kinds of elapsed time. AI mostly helps with active work, which is often the smallest share.*

```mermaid
pie showData
  title Where an invoice's elapsed time goes at Redfern
  "Waiting for approval" : 70
  "Exceptions being settled" : 18
  "Rework" : 8
  "Active work" : 4
```

*Figure 1: Share of elapsed time by kind, in per cent. Active work, the only part invoice-reading AI would speed up, is the smallest slice.*

## The rare exceptions that cost the most

- **Frequency.** About 6% of Redfern invoices have a price or quantity mismatch, around 180 each month.
- **Cost.** At 25 minutes each, exceptions consume 75 staff hours per month versus roughly 100 for all keying. Exceptions also caused nearly all late fees.
- **Decision.** Prioritise exceptions by frequency × impact. Invoice-line matching may help once the team understands where the exception sits and who can resolve it.

<div class="learning-widget evidence-switcher" id="observation-switcher">
<p class="widget-intro">Redfern asked for invoice-reading AI. Compare the problem as described in meetings with the problem seen at the desk.</p>
<div class="mode-controls" hidden role="group" aria-label="Source of the problem statement">
<button type="button" data-mode="told" aria-pressed="false" aria-controls="told-result">What we were told</button>
<button type="button" data-mode="seen" aria-pressed="false" aria-controls="seen-result">What we saw</button>
</div>
<section id="told-result" class="mode-panel" data-announcement="What we were told selected. Keying is the problem."><h4>What we were told</h4><ul><li>Keying 3,000 invoices a month is slow and tedious.</li><li>Late payments cause penalty fees.</li><li>Proposed fix: AI that reads invoices.</li></ul><p>Expected result: faster keying. Penalties barely change, because keying was never what delayed payment.</p></section>
<section id="seen-result" class="mode-panel" data-announcement="What we saw selected. Approval waits and mismatches are the problem."><h4>What we saw</h4><ul><li>Invoices wait about seven days for budget-holder approval.</li><li>180 mismatched invoices a month take 75 hours and cause nearly all penalties.</li><li>Proposed fix: auto-approve matched invoices under a set value, and route mismatches to one owner with a due-date alert.</li></ul><p>Expected result: fewer penalties within a month, with no AI in the first release.</p></section>
<p class="switch-status" aria-live="polite"></p>
</div>

## Choosing which bottleneck to solve

Rank each bottleneck by **frequency, cost per case, ability to change it and baseline quality**. Use observed cases to identify the mechanism and system records to estimate its scale. Then use [Choosing the First Use Case](choosing-the-first-use-case.md) to compare possible fixes.

## Limits of this lesson

- **Observation changes behaviour.** People work more carefully when watched. Check what you saw against the system records.
- **A morning is a sample.** Month-end, holidays and seasonal peaks look different. Ask what a bad week looks like.
- **Composite engagement.** Redfern Health and its figures are illustrative, not a real customer.

## Interview angle

Each answer is an outline to say in about two minutes. Open each question and try it aloud before reading.

<details>
<summary>Interview question 1. Why would you observe users at work when you can interview them?</summary>

- **Answer:** Interviews give the process as people believe it runs. Watching shows the workarounds, waiting and exceptions they no longer notice. I sit with each role for a couple of hours on their live queue, note when work starts, waits and moves, and ask what they are waiting for. Then I check the system records to see how often it happens.
- **Trade-off:** Observation costs the customer staff time and can feel intrusive. Skipping it risks automating a step that was never the problem.
- **Follow-up to expect:** "What did observation change for you once?" Give a case where the stated pain was not the costly one.

</details>

<details>
<summary>Interview question 2. How do you find the bottlenecks, manual work and exceptions worth solving?</summary>

- **Answer:** Split elapsed time into active work, waiting, rework and exceptions, using observation to find them and system timestamps to size them. Then rank candidates by frequency, cost per occurrence, whether we can change them and whether we can measure them.
- **Trade-off:** Ranking takes a week of data work. Picking the loudest complaint is faster and often wrong.
- **Follow-up to expect:** "Which kind does AI help with?" Mostly active work and some exceptions. Waiting usually needs a rule or ownership change.

</details>

<details>
<summary>Interview question 3. Users describe one pain, but what you observe is different. Whose version do you build for?</summary>

- **Answer:** Neither, until the data settles it. Show both versions to the sponsor with the evidence: what was said, what was seen and what the records show. Build for the pain that costs the most and that we can change, and tell the users why their pain comes second, with a plan for it.
- **Trade-off:** Overriding the stated pain risks the users feeling unheard. Building only for it risks no measurable result.
- **Follow-up to expect:** "The sponsor insists on the stated pain." Agree a small version of it alongside the observed fix, with a metric for each.

</details>

<details>
<summary>Interview question 4. An exception affects 5% of cases. Why might it deserve the first release?</summary>

- **Answer:** Because cost matters more than frequency. If each exception takes ten times the effort of a normal case, or causes penalties or customer harm, 5% of cases can hold most of the loss. I multiply frequency by cost per case for each candidate before deciding.
- **Trade-off:** An exception path helps fewer users and looks less impressive in a demo. It can still return more value than speeding up the common case.
- **Follow-up to expect:** "How do you measure the cost?" Staff time from observation, money from finance records, harm from complaints or audit findings.

</details>

<details>
<summary>Interview question 5. The customer only lets you speak to managers. What do you do?</summary>

- **Answer:** Explain the risk to the sponsor: a design built from the manager view may automate the wrong step. Ask for something small, such as two hours with two staff, with the manager present if needed, or a screen recording or ticket history. If access is still refused, record the gap as a risk in the scope.
- **Trade-off:** Pushing for access uses goodwill. Building blind uses budget.
- **Follow-up to expect:** "A union agreement prevents it." Go through the agreed channel, and use system data meanwhile.

</details>

## References

1. Nielsen Norman Group, [Contextual inquiry](https://www.nngroup.com/articles/contextual-inquiry/), accessed 17 November 2026. Observing and asking about work in its real setting.
2. Lean Enterprise Institute, [Value-stream mapping](https://www.lean.org/lexicon-terms/value-stream-mapping/), accessed 17 November 2026. Recording process time and waiting between steps.
3. The site's [discovery conversation](the-discovery-conversation.md) lesson, for the interview questions that come before observation.
4. The author's own field experience, the basis for the session plan and the access tactics.

## Key takeaways

- Interviews give the process as believed. Observation shows the workarounds, waiting and exceptions.
- Watch each role on live work, note times and waits, and do not fix anything during the session.
- When you only get managers, ask small, offer other channels and record the gap if refused.
- Split elapsed time into active work, waiting, rework and exceptions. Each has a different fix.
- Rank exceptions by frequency times cost. Rare cases can hold most of the loss.

## Check yourself

<details>
<summary>1. At Redfern, why would invoice-reading AI have left the penalties almost unchanged?</summary>

The penalties came from approval waits and mismatched invoices. Reading invoices faster sped up active work, which was the smallest share of elapsed time.

</details>

<details>
<summary>2. Why check observation notes against the system records?</summary>

A session is a small sample and people work differently when watched. The records show how often each pattern happens across all cases.

</details>

<details>
<summary>3. Which kind of elapsed time does a rule change usually fix best?</summary>

Waiting. Approval thresholds, delegated authority and reminders shorten queues that no amount of faster active work can.

</details>
