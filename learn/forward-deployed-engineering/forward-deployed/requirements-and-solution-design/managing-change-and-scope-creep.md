---
title: "Managing change and scope creep"
subtitle: "Scope moves in every engagement. Keep logs of what you assumed, depend on and left out, price each change, and agree in advance what go and no-go mean."
track: Discovery, Scoping and Delivery
module_group: Discovery and scoping
module_code: T20.3
module_name: Requirements and solution design
lesson: 2
lessons: ["Requirements you can test", "Managing change and scope creep", "Technical readiness before you commit", "From requirements to architecture", "Decision records and design reviews", "Practise requirements and design"]
level: intermediate
reading_time: "14 min"
source: "Forward Deployed Engineering track"
author: Sourav Banerjee
last_updated: "21 November 2026"
tags: [scope, change control, assumptions, dependencies, go/no-go]
---

## Start with nine small requests

One change request may be cheap. Nine can make the delivery date untenable without any individual decision looking significant. Log added effort and raise the cumulative impact before it becomes a surprise.

> **What you'll learn**
>
> - Keep assumption, dependency and exclusion logs, and validate assumptions early.
> - Write a change-impact note for every request that moves scope.
> - Handle a request the customer says was "always implied".
> - Agree go and no-go criteria before the date arrives.

## Three logs that protect the scope

- **Assumptions log.** Record what you believe, who can confirm it, when they will check and what breaks if it is wrong.
- **Exclusions log.** Record what the first release omits and who agreed.
- **Change log.** Record requests, estimated impact, decisions and the cumulative cost against the plan.

| Log | What goes in it | Ellery example |
| --- | --- | --- |
| Assumptions | Things believed true but not yet checked, with an owner and a date to check by | Depot data arrives by 05:00 each day |
| Dependencies | Things another team or system must deliver, with the date needed | IT grants read access to the vehicle tracking feed by week 1 |
| Exclusions | Things deliberately left out, agreed with the sponsor | No mobile view, no second depot, no driver-facing screens |

*Table 1: The three logs. An unlogged assumption becomes a surprise. An unlogged exclusion becomes "always implied".*

## A change-impact note for every change

For every proposed change, write why it is needed, what it adds, what it displaces and who decides by when. Give the sponsor meaningful options such as a smaller scope, a later date or additional budget.

<div class="learning-widget evidence-switcher" id="change-switcher">
<p class="widget-intro">A depot manager asks for a spreadsheet export in week three. Compare saying yes in the corridor with writing a change-impact note.</p>
<div class="mode-controls" hidden role="group" aria-label="How the request is handled">
<button type="button" data-mode="corridor" aria-pressed="false" aria-controls="corridor-result">Corridor yes</button>
<button type="button" data-mode="note" aria-pressed="false" aria-controls="note-result">Change-impact note</button>
</div>
<section id="corridor-result" class="mode-panel" data-announcement="Corridor yes selected. Nine requests add three weeks unseen."><h4>Corridor yes</h4><ul><li>The developer agrees and builds the export in two days.</li><li>Eight more requests follow the same way.</li><li>In week five, the sponsor learns the date has slipped three weeks.</li></ul><p>Every request was reasonable. Nobody decided the trade.</p></section>
<section id="note-result" class="mode-panel" data-announcement="Change-impact note selected. The sponsor ranks the requests and keeps the date."><h4>Change-impact note</h4><ul><li>The export gets a note: 2 days, moves the date by 2 days or replaces the print layout.</li><li>The sponsor reviews all requests weekly and ranks them.</li><li>Three go in, six go to a second release, and the six-week date holds.</li></ul><p>The managers get the three features they valued most, on time.</p></section>
<p class="switch-status" aria-live="polite"></p>
</div>

> **Pitfall:** Absorbing small changes to look helpful. Each one is cheap, but the total is not, and the sponsor loses the chance to choose.

## "It was always implied"

When someone says a change was implied, check the agreement and ask which user task it affects. Offer a bounded version if it solves the need. Record the change even if you absorb its cost.

## Small must-haves that add up

Death by small must-haves is hard to spot from inside, because no single request looks like a problem. Watch the totals instead:

- **Track added effort weekly.** Sum the days added by all accepted changes, and show it on the status report.
- **Set a change budget.** For example, 10% of the build effort for small changes. Once it is spent, every further request trades against something already planned.
- **Watch the trend.** If added effort grows each week, the discovery missed something. Stop and ask what.

Figure 1 shows how requests move from arrival to decision.

```mermaid
flowchart LR
  R["New request"] --> Q1{"In agreed scope?"}
  Q1 -->|yes| B["Build it"]
  Q1 -->|no| N["Change-impact note"]
  N --> W["Weekly review with sponsor"]
  W -->|accept| T["Trade: date, feature or budget"]
  W -->|defer| L["Next-release list"]
  W -->|decline| X["Record and explain"]
```

*Figure 1: Every out-of-scope request gets a note and a decision. Nothing reaches the build without passing the sponsor.*

- When the requests arrive all at once, tied to a date someone else promised, [negotiating scope and deadlines](../../fde-in-the-field/stakeholder-communication/negotiating-scope-and-deadlines.md) shows how to size them against capacity and agree what ships first.

## Go and no-go criteria

A go-live decision made on the day is made under pressure. Agree the criteria at the start, when everyone is calm, and write them as checks someone can pass or fail:

- **Must pass:** the acceptance criteria for the core stories, the agreed performance targets at peak load, the security review, a tested rollback.
- **Must exist:** a named owner, a runbook, monitoring with alerts, trained users.
- **Can wait:** features on the next-release list, cosmetic issues with a workaround.

On the day, walk the list. If a must-pass item fails, the answer is no-go or a smaller go, such as one depot instead of five. A smaller go keeps momentum without shipping a known failure. The [role-gated stage gates](../delivery-stages-and-gates/role-gated-stage-gates.md) lesson covers the gates across a whole engagement.

## Limits of this lesson

- **Process can feel bureaucratic.** On a two-week prototype, one shared list and a daily check with the sponsor may be enough. Scale the logs to the engagement.
- **Contracts vary.** Fixed-price and time-and-materials engagements treat changes differently. Know which you are in.
- **Composite engagement.** Ellery Logistics and its figures are illustrative, not a real customer.

## Interview angle

Each answer is an outline to say in about two minutes. Open each question and try it aloud before reading.

<details>
<summary>Interview question 1. How do you keep track of assumptions, and validate them?</summary>

- **Answer:** Keep an assumption log with each item's owner and a date to check it by. Rank them by what breaks if they are wrong, and test the riskiest in the first week with a small, cheap check, such as watching when the data actually arrives. Move confirmed ones to facts and turn failed ones into changes or risks.
- **Trade-off:** Checking takes time early, when the team wants to build. An unchecked assumption fails late, when changing course costs most.
- **Follow-up to expect:** "Give an example." Data arriving by 05:00 for a morning dashboard, checked by logging arrival times for a week.

</details>

<details>
<summary>Interview question 2. What do you track besides the scope itself?</summary>

- **Answer:** Three logs: assumptions, dependencies with the date each is needed, and exclusions agreed with the sponsor. Plus a change log with a short impact note per request. The exclusions log prevents the most arguments, because it shows a request is a change without debate.
- **Trade-off:** Logs take a little time each week. Without them, every disagreement becomes one person's memory against another's.
- **Follow-up to expect:** "Who reads them?" The sponsor, weekly, as part of the status review.

</details>

<details>
<summary>Interview question 3. How do you handle scope creep and decide go or no-go?</summary>

- **Answer:** Every out-of-scope request gets a change-impact note: what, why, cost, what it moves, who decides. The sponsor reviews them weekly and trades each against date, features or budget. For go-live, I agree must-pass checks at the start. On the day, a failed check means no-go or a smaller go.
- **Trade-off:** Saying no to small requests can strain goodwill. Accepting all of them quietly moves the date without anyone choosing it.
- **Follow-up to expect:** "The sponsor wants everything and the date." Show the total added effort and ask which to defer.

</details>

<details>
<summary>Interview question 4. The customer says a feature you did not build was "always implied". What do you do?</summary>

- **Answer:** Check the record first: requirements, exclusions and notes. Then ask about the need behind it, because a smaller version often covers it. Treat it as a change with an impact note, even if we absorb the cost. If the record is silent, share the cost and add the gap to the exclusions log.
- **Trade-off:** Holding the line protects the plan but risks the relationship. Absorbing everything invites the next "implied" request.
- **Follow-up to expect:** "They threaten to escalate." Escalate it yourself first, with the record and options.

</details>

<details>
<summary>Interview question 5. Many small must-have requests are piling up. How do you stop them sinking the date?</summary>

- **Answer:** Track the total they add each week and show it on the status report. Set a change budget, such as 10% of build effort, and once it is spent every request trades against planned work. Review them together with the sponsor weekly so small items can be ranked side by side.
- **Trade-off:** A budget can feel rigid. Without one, each request looks too small to refuse.
- **Follow-up to expect:** "The requests keep growing." Stop and ask what discovery missed, because a rising trend means the scope was wrong.

</details>

## References

1. The site's [requirements you can test](requirements-you-can-test.md) lesson, for the requirements the scope rests on.
2. The site's [estimates people can trust](../scoping-an-fde-project/estimates-people-can-trust.md) lesson, for re-estimating when facts change.
3. The author's own field experience, the basis for the three logs, the change-impact note and the change budget.

## Key takeaways

- Keep assumption, dependency and exclusion logs, and test the riskiest assumptions in week one.
- Write a change-impact note for every out-of-scope request, and let the sponsor decide.
- Treat "always implied" requests as changes, and add the gap to the exclusions log.
- Watch the total added effort, not each request, and set a change budget.
- Agree must-pass go-live checks at the start. A failed check means no-go or a smaller go.

## Check yourself

<details>
<summary>1. Why did Ellery's sponsor not know the date had slipped until week five?</summary>

Each request was agreed informally with no note, so the total added effort was never reported or decided.

</details>

<details>
<summary>2. Which log most often settles a scope argument, and why?</summary>

The exclusions log. A request that matches an agreed exclusion is plainly a change, with no debate about memory.

</details>

<details>
<summary>3. What is a smaller go?</summary>

Going live with part of the scope, such as one site, when a must-pass check fails for the rest. It keeps momentum without shipping a known failure.

</details>
