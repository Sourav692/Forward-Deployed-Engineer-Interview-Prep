---
title: "Reusable need or one-off"
subtitle: "Tell a need many customers share from one customer's preference, gather evidence product teams can act on, and turn recurring complaints into a product requirement proposal."
track: The FDE Role and Leading in the Field
module_group: Leading in the field
module_code: T19.3
module_name: From one customer to many
lesson: 1
lessons: ["Reusable need or one-off", "Configure, template or custom", "Capacity and cross-team delivery", "Practise from one customer to many"]
level: intermediate
reading_time: "14 min"
source: "Forward Deployed Engineering track"
author: Sourav Banerjee
last_updated: "21 November 2026"
tags: [product feedback, product requirements, evidence, customisation, prioritisation]
---

## Start with the same script written twice

Wenlow supervisors spent about ten hours a week moving 300 work orders. A script solved one customer’s problem, but the product ticket gave no evidence other customers shared it. Record the job, frequency, cost and workaround before asking product to invest.

> **What you'll learn**
>
> - Separate what a customer asks for from the need behind it.
> - Test whether a need is reusable or one customer's case.
> - Gather evidence a product team will act on.
> - Write a product requirement proposal from recurring complaints.

## The request and the need behind it

Translate a feature request into the job people are trying to finish. Validate the job with more than one customer or workflow. Preserve the intake evidence separately from your proposed interface.

## Three tests for a reusable need

Check spread, product fit and the cost of maintenance. Tilford found five customers with the reassignment need and two scripts that needed retesting at each of four yearly releases. Preserve a customer-specific route when reuse is weak or the product investment cannot yet be justified.

| Test | Points to one-off | Points to reusable |
| --- | --- | --- |
| Spread | One customer, however loud | Several unrelated customers, counted as customers, not tickets |
| Cause | Comes from that customer's own process or policy | Comes from how the platform works, so others will meet it |
| Cost of staying custom | Cheap to carry, rarely touched | Scripts that break on upgrades, repeated FDE time, deals at risk |

*Table 1: Three tests for a reusable need. Count customers, not tickets, because one customer can file many.*

## Evidence a product team will act on

- Product teams weigh many requests against a fixed amount of engineering time. A one-line ticket asks them to trust you. Evidence lets them compare your request with the others.
- The switcher shows the same need filed two ways.

<div class="learning-widget evidence-switcher" id="reassign-evidence-switcher">
<p class="widget-intro">The same reassign need, as the product team at Tilford would receive it.</p>
<div class="mode-controls" hidden role="group" aria-label="How the need was filed">
<button type="button" data-mode="ticket" aria-pressed="false" aria-controls="ticket-result">One-line ticket</button>
<button type="button" data-mode="proposal" aria-pressed="false" aria-controls="proposal-result">Proposal with evidence</button>
</div>
<section id="ticket-result" class="mode-panel" data-announcement="One-line ticket selected. Product closes it as a single-customer request."><h4>One-line ticket</h4><ul><li>"Wenlow wants bulk reassign. Urgent."</li><li>Names one customer and a feature, with no problem, size or cost.</li><li>Product cannot compare it with other work and closes it.</li></ul><p>The second script gets written two months later.</p></section>
<section id="proposal-result" class="mode-panel" data-announcement="Proposal selected. Product scopes it for next quarter."><h4>Proposal with evidence</h4><ul><li>Need: supervisors move work one order at a time when a crew is unavailable.</li><li>Spread: 11 tickets from five customers in six months, plus two FDE-built scripts.</li><li>Cost: about ten supervisor hours a week at Wenlow, and eight engineer-days a year retesting the two scripts.</li></ul><p>Product scopes a bulk action for next quarter and asks the FDEs for test data.</p></section>
<p class="switch-status" aria-live="polite"></p>
</div>

- The engineer-days come from the release count: two scripts, four releases a year and one day of retesting each is eight days.

Strong evidence has these features:

- **Counted customers and tickets**, with the period they cover.
- **The customer's own words**, quoted briefly, kept apart from your interpretation.
- **The workaround and its cost**, in hours, errors or money.
- **The commercial stake**, if any: a renewal, an expansion or a deal blocked by the gap.
- **What you do not know**, such as whether smaller customers have the same need.

Keep a shared field log so evidence accumulates across FDEs. A need noticed by one FDE is an anecdote. The same need tagged by four FDEs over a quarter is a pattern.

## Writing the product requirement proposal

- A **product requirement proposal** is a short document that asks the product team to consider a need. It is not a full product requirements document, which product writes once it commits. Keep it to one page.
- Atlassian's guidance on requirements documents covers the longer form.

| Section | What it holds | Tilford example |
| --- | --- | --- |
| Problem | The need, in one or two sentences | Supervisors cannot move many work orders at once |
| Who has it | Customers, roles, counts and period | Five customers, 11 tickets, six months |
| Evidence | Quotes, workarounds, costs | Ten hours a week at Wenlow, two scripts |
| What good looks like | Testable outcome, not a design | Move 50 orders to another crew in under a minute |
| Out of scope | What you are not asking for | Automatic reassignment by rules |
| Options | What you considered, including staying custom | Template script, platform feature, do nothing |
| The ask | The decision you want and by when | A yes or no for next quarter's planning |

*Table 2: A one-page product requirement proposal. Describe the outcome and leave the design to the product team.*

- Figure 1 shows how complaints become a proposal and what the product team can decide.

```mermaid
flowchart LR
  T["Tickets and FDE notes"] --> L["Field log, tagged by need"]
  L --> R{"Monthly review: passes the three tests?"}
  R -->|no| C["Stays custom, with an owner"]
  R -->|yes| P["Product requirement proposal"]
  P --> D{"Product decision"}
  D --> B["Build in the platform"]
  D --> M["Ship as a template"]
  D --> C
```

*Figure 1: From complaints to a product decision. Every path ends with an owner, including "stays custom".*

## When it stays custom

Often the answer is no, or not yet. That is a valid outcome if the custom work is kept honest:

- **Write it down.** Record the decision, the reason and the date to look again.
- **Isolate it.** Keep the custom code outside the core product, behind a documented interface, so upgrades do not break it silently.
- **Name an owner.** Someone at Tilford or the customer maintains it after the FDE moves on.
- **Tell the customer.** Explain what product decided and what they get meanwhile. Do not promise the feature is coming.

The long-term cost of work built for one customer is covered in the site's [judgement under uncertainty](../fde-role-and-boundaries/judgement-under-uncertainty.md) lesson. This lesson covers the step before it: deciding whether the work belongs to one customer at all. When the same gap turns up across many deployments and needs costing against a product roadmap, the staff-level version is [platform investment from field evidence](../staff-fde-leadership/platform-investment-from-field-evidence.md).

## Limits of this lesson

- **Three tests are a judgement aid.** They do not replace the product team's own prioritisation, which weighs strategy you may not see.
- **Evidence can be gamed.** Counting tickets rewards customers who file many. Count customers.
- **Composite engagement.** Tilford Software, Wenlow Water, Craven Council and their figures are illustrative, not a real customer.

## Interview angle

Each answer is an outline to say in about two minutes. Open each question and try it aloud before reading.

<details>
<summary>Interview question 1. A customer asks for a feature they say is essential. How do you decide whether it is a reusable need or a one-off?</summary>

- **Answer:** First find the need behind the request: who is trying to do what, and what stops them. Then test three things. Spread: do other unrelated customers have the same need, counted as customers? Cause: does it come from how our platform works or from this customer's own process? Cost: what does carrying it as custom work cost us over time? If it passes all three, it goes to product. If not, it stays custom, written down and owned.
- **Trade-off:** Taking every request to product floods the backlog. Taking none hides real patterns.
- **Follow-up to expect:** "Only one customer has it, but they are your largest." That is a commercial decision for the account team, not a pattern.

</details>

<details>
<summary>Interview question 2. You believe a field problem should become product work. What evidence do you bring to the product team?</summary>

- **Answer:** The need stated as a problem, not a feature. How many customers have it and over what period. Short quotes in their words, kept separate from my reading. The current workaround and its cost in hours, errors or maintenance. Any commercial stake, such as a renewal. And what I do not know yet. I put it on one page with a clear ask and a date, so product can compare it with everything else.
- **Trade-off:** Gathering evidence takes days. A one-line ticket is quick but is usually closed.
- **Follow-up to expect:** "Product still says no." Accept it, record the reason and keep counting. Bring it back if the evidence grows.

</details>

## References

1. Martin Fowler, [Yagni](https://martinfowler.com/bliki/Yagni.html), accessed 17 November 2026. The cost of carrying features built before they are needed.
2. Atlassian, [What is a product requirements document (PRD)?](https://www.atlassian.com/agile/product-management/requirements), accessed 17 November 2026. The longer document product writes after it commits.
3. The site's [judgement under uncertainty](../fde-role-and-boundaries/judgement-under-uncertainty.md) lesson, for the cost of work built for one customer.
4. The author's own field experience, the basis for the three tests and the one-page proposal.

## Key takeaways

- Record the request, the need behind it and the workaround's cost.
- Group feedback by need, so patterns across customers become visible.
- Test spread, cause and the cost of staying custom before going to product.
- Bring counted customers, quotes and costs, not a one-line ticket.
- Every outcome needs an owner, including "stays custom".

## Check yourself

<details>
<summary>1. Why did the product team close Wenlow's first ticket?</summary>

It named one customer and a feature, with no problem, size or cost. Product could not compare it with other work.

</details>

<details>
<summary>2. Why count customers rather than tickets?</summary>

One customer can file many tickets about the same thing. Spread across unrelated customers is what shows a reusable need.

</details>

<details>
<summary>3. A need fails the spread test but one large customer's renewal depends on it. What do you do?</summary>

Treat it as a commercial decision and take it to the account team, named plainly as one customer's need.

</details>
