---
title: "Stakeholder and workflow maps"
subtitle: "Before changing a process, map who decides, who does the work, which system holds the truth and which steps exist because a rule requires them."
track: Discovery, Scoping and Delivery
module_group: Discovery and scoping
module_code: T20.1
module_name: Customer discovery and problem decomposition
lesson: 3
lessons: ["The discovery conversation", "Observing the work", "Stakeholder and workflow maps", "Choosing the first use case", "Success metrics and evaluation data", "Decomposing a solution into workstreams", "Practise discovery questions", "Practise decomposition interview cases"]
level: intermediate
reading_time: "15 min"
source: "Forward Deployed Engineering track"
author: Sourav Banerjee
last_updated: "19 November 2026"
tags: [discovery, stakeholders, workflow maps, ownership, source of truth]
---

## Start with the step that looked redundant

- **Proposed change.** Halden Council planned to remove legal review for grants above £25,000 after 200 reviews passed without changes.
- **Missed dependency.** The funding scheme required the review. Finance blocked go-live two days before release.
- **Discovery check.** Map who owns the workflow and who can change each control.

> **What you'll learn**
>
> - Map stakeholders by role and by what they can decide.
> - Draw current and proposed workflows with handoffs, exceptions and controls.
> - Give every step one owner across teams.
> - Decide which system is the source of truth when two disagree.
> - Handle conflicting requirements and approval steps that look redundant.

## Who is in the room, and what they decide

- **Ask what each person can approve or block.** Include users, sponsors, system owners, control owners and affected teams outside the meeting.
- **Name one accountable person per decision.** Use RACI as a checklist. Ask each contact who else needs to agree.

| Role | Typical person at Halden | What they decide or know |
| --- | --- | --- |
| Sponsor | Director of economic development | Budget, priorities, what counts as success |
| Process owner | Grants manager | How the grants process runs day to day |
| Users | Grants officers | How the work is done, including workarounds |
| Control owners | Legal, finance, audit | Which steps the rules require, and what evidence they need |
| System owners | IT, the CRM administrator | Changes to the systems, access, data |
| Affected groups | Applicants, the funding scheme | Whether the result is acceptable from outside |

*Table 1: A stakeholder map by role. The control owners row is the one teams most often leave empty.*

## Current and proposed workflow maps

- **Current state.** Draw one swimlane per team. Mark handoffs, exception frequency, required controls and systems of record. A simple sketch can carry the same information as a formal BPMN model.
- **Proposed state.** Keep the same lanes and highlight changes. Halden retained legal review, prepared the evidence pack in advance and agreed a five-day service level.

```mermaid
flowchart LR
  subgraph Applicant
    A1["Submits application"]
  end
  subgraph Grants["Grants team"]
    G1["Checks eligibility in CRM"] --> G2{"Over £25,000?"}
  end
  subgraph Legal
    L1["Legal check: funder condition"]
  end
  subgraph Finance
    F1["Raises payment in ledger"]
  end
  A1 --> G1
  G2 -->|yes| L1 --> F1
  G2 -->|no| F1
  G1 -.->|missing documents| A1
```

*Figure 1: Halden's current grants workflow. The dotted line is the most common exception: an application sent back for missing documents. The legal step is a control, labelled with its rule.*

## One owner per step, across teams

- **Assign a handoff owner.** Name who notices stalled cases and acts when they cross lanes.
- **Escalate gaps to the sponsor.** Propose an interim owner for the pilot and settle permanent ownership during handover.

The walkthrough shows when to identify the funding condition and who to involve.

<div class="walkthrough learning-widget" id="map-walkthrough">
<p class="widget-intro">Build Halden's map before proposing any change. Each step shows the session, who joins and what it catches.</p>
<div class="step-controls" hidden role="group" aria-label="Mapping sessions"><button type="button" data-step="0" aria-pressed="false" aria-controls="map-step-0">1. Roles</button><button type="button" data-step="1" aria-pressed="false" aria-controls="map-step-1">2. Trace</button><button type="button" data-step="2" aria-pressed="false" aria-controls="map-step-2">3. Controls</button><button type="button" data-step="3" aria-pressed="false" aria-controls="map-step-3">4. Owners</button></div>
<div class="step-panels"><section id="map-step-0" class="step-panel" aria-labelledby="map-heading-0"><h4 id="map-heading-0">1. List the roles</h4><dl><dt>Session</dt><dd>Ask the sponsor and grants manager who can approve, block or change the process.</dd><dt>Who joins</dt><dd>Sponsor, grants manager.</dd><dt>Catches</dt><dd>Roles held by people outside the team, such as finance and the funder.</dd></dl></section><section id="map-step-1" class="step-panel" aria-labelledby="map-heading-1"><h4 id="map-heading-1">2. Trace three real cases</h4><dl><dt>Session</dt><dd>Follow one simple, one large and one returned application from start to payment.</dd><dt>Who joins</dt><dd>Two grants officers.</dd><dt>Catches</dt><dd>Handoffs, the missing-documents loop and how long each wait lasts.</dd></dl></section><section id="map-step-2" class="step-panel" aria-labelledby="map-heading-2"><h4 id="map-heading-2">3. Name the rule behind each check</h4><dl><dt>Session</dt><dd>For every approval or check, ask which rule requires it and who owns that rule.</dd><dt>Who joins</dt><dd>Legal, finance, audit.</dd><dt>Catches</dt><dd>The funder's condition behind the legal check, before anyone proposes removing it.</dd></dl></section><section id="map-step-3" class="step-panel" aria-labelledby="map-heading-3"><h4 id="map-heading-3">4. Agree an owner per step</h4><dl><dt>Session</dt><dd>Walk the map and confirm one owner for every step and handoff.</dd><dt>Who joins</dt><dd>All leads, with the sponsor deciding any disputes.</dd><dt>Catches</dt><dd>Handoffs nobody owns, such as chasing missing documents.</dd></dl></section></div>
<div class="step-footer" hidden><button type="button" data-walk="previous">Previous</button><p class="step-status" aria-live="polite"></p><button type="button" data-walk="next">Next step</button></div>
</div>

## When two systems disagree

Halden's CRM meant “sent to finance” by paid. The ledger meant the funds had moved.

1. **Assign authority per field.** Payment status comes from the ledger. Applicant details come from the CRM.
2. **Copy in one direction.** Other systems read the authoritative value.
3. **Agree and reconcile.** Document ownership with both teams and route mismatches to a named owner.

## Conflicting requirements

1. **Trace each request to its reason.** Identify whether it comes from law, contract, policy or preference.
2. **Settle the decisions at the right level.** Take unresolved trade-offs, with their costs, to whoever can decide.
3. **Change the workflow within the constraint.** Halden met its two-week target by reducing missing documents and making legal review faster.

## An approval that looks redundant

- **Confirm the control.** Ask who owns it, which rule requires it and what evidence the reviewer checks.
- **Simplify how it runs.** Prefill evidence, batch reviews or agree a service level.
- **Bring any removal proposal to the control owner.** Their approval determines whether the workflow can change.

## Limits of this lesson

- **Maps age.** A process changes after go-live. Keep the map with the runbook and update it.
- **Politics is real.** A map that shows a team causing delays can feel like blame. Show waits as system facts, not personal ones.
- **Composite engagement.** Halden Council and its figures are illustrative, not a real customer.

## Interview angle

Each answer is an outline to say in about two minutes. Open each question and try it aloud before reading.

<details>
<summary>Interview question 1. How do you work out who the stakeholders are on a new engagement?</summary>

- **Answer:** Map them by role: sponsor, process owner, users, control owners such as legal and audit, system owners and affected groups outside. For each, ask what they can approve or block. Ask everyone, "Who else needs to agree to a change here?", because some owners sit outside the team.
- **Trade-off:** A wide map takes more meetings. A narrow one finds the missing owner at go-live.
- **Follow-up to expect:** "Which role is most often missed?" Control owners, because their authority comes from rules, not the org chart.

</details>

<details>
<summary>Interview question 2. How do you map a current workflow and propose a new one?</summary>

- **Answer:** Trace real cases through swimlanes, one per team, and mark handoffs, exceptions with their frequency, controls with their rule and the system of record per step. Draw the proposed map on the same lanes showing only what changes, and walk each lane's owner through their part.
- **Trade-off:** Detailed maps take time and age fast. Keep them at the level where decisions are made.
- **Follow-up to expect:** "What do you look at first?" The handoffs, because waits and lost cases cluster there.

</details>

<details>
<summary>Interview question 3. Two stakeholders give you requirements that cannot both be met. What do you do?</summary>

- **Answer:** Trace each to its reason: law, contract, policy or preference. Fixed constraints win. For the rest, put options with their costs to the person who can decide, usually the sponsor, and record the decision.
- **Trade-off:** Escalating feels slower than splitting the difference. A quiet compromise often satisfies nobody and hides a broken constraint.
- **Follow-up to expect:** "Both say theirs is a legal requirement." Ask for the rule and get the control owner to confirm it.

</details>

<details>
<summary>Interview question 4. A workflow crosses four teams and work keeps getting stuck between them. How do you fix ownership?</summary>

- **Answer:** Map the handoffs and confirm one named owner for every step and handoff, agreed with all the leads. Where nobody owns the process end to end, raise it with the sponsor, propose an interim owner for the engagement and make a permanent owner part of the handover.
- **Trade-off:** Assigning owners can feel like extra work to the teams. Unowned handoffs cost more in waiting.
- **Follow-up to expect:** "Two teams refuse a handoff." The sponsor decides. One owner per step is the point.

</details>

<details>
<summary>Interview question 5. Two systems both claim to hold the true value of a field. How do you decide?</summary>

- **Answer:** Decide per field, by which system records the real event. Payment status belongs to the ledger that moves the money. Other systems read from it, nobody edits copies, and a regular reconciliation sends mismatches to an owner. Agree it in writing with both system owners.
- **Trade-off:** Moving a field's home changes someone's daily work. Leaving it ambiguous moves the disagreement into your integration.
- **Follow-up to expect:** "The true system is hard to integrate with." Integrate with it anyway, or read a governed copy, not the convenient system.

</details>

## References

1. Object Management Group, [Business Process Model and Notation 2.0.2](https://www.omg.org/spec/BPMN/2.0.2/), accessed 17 November 2026. Lanes and pools for process maps.
2. Atlassian, [RACI chart](https://www.atlassian.com/work-management/project-management/raci-chart), accessed 17 November 2026. Responsible, accountable, consulted and informed roles.
3. The site's [observing the work](observing-the-work.md) lesson, for tracing real cases.
4. The author's own field experience, the basis for the mapping sessions and the source-of-truth rules.

## Key takeaways

- Map stakeholders by what they can decide. Control owners are the role most often missed.
- Draw workflows in swimlanes and mark handoffs, exceptions, controls with their rule, and systems of record.
- Give every step and handoff one owner. Raise a missing process owner with the sponsor.
- Decide the source of truth per field, by which system records the real event.
- Before removing an approval, find its rule. If the rule is real, make the step cheaper instead.

## Check yourself

<details>
<summary>1. Why did the grants manager agree to remove a step they did not have the authority to remove?</summary>

They owned the process but not the funder's rule behind the legal check, and nobody had mapped who owned that rule.

</details>

<details>
<summary>2. At Halden, which system should hold payment status, and why?</summary>

The finance ledger, because it records the money moving. The CRM's "paid" flag recorded only that a request had been sent.

</details>

<details>
<summary>3. Why draw the proposed map on the same lanes as the current one?</summary>

So each owner can see exactly what changes in their lane, and agree to it, instead of reading a new diagram from scratch.

</details>
