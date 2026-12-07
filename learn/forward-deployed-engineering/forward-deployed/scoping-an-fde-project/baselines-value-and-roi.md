---
title: "Baselines, value and ROI"
subtitle: "Measure the work before you change it, keep time, quality, throughput and cost apart, and show which assumptions the return depends on."
track: Discovery, Scoping and Delivery
module_group: Discovery and scoping
module_code: T20.2
module_name: Scoping an FDE project
lesson: 2
lessons: ["Problem, goal and definition of done", "Baselines, value and ROI", "Build, buy, configure or no AI", "Sizing the work a demo hides", "Shrinking to a first release", "Estimates people can trust", "From estimate to build plan", "Scoping in practice", "Practise scoping and value questions"]
level: intermediate
reading_time: "15 min"
source: "Forward Deployed Engineering track"
author: Sourav Banerjee
last_updated: "19 November 2026"
tags: [scoping, baseline, value, ROI, payback, sensitivity]
---

## Start with the savings nobody could find

- **The claim.** Wexford expected four minutes saved on each of 20,000 returns a month, 80,000 minutes, or about 1,333 hours valued at £26,000.
- **The finance question.** Nobody had timed the work, and the same salaried team would still handle it. Name the budget line that actually falls before counting cash.

> **What you'll learn**
>
> - Build a baseline when nobody measures the work today.
> - Keep time, quality, throughput and cost as separate kinds of value.
> - Explain when saved minutes become saved money.
> - Calculate ROI and payback with the assumptions stated.
> - Show how the return changes with volume, and find the break-even point.

## Building a baseline when nobody measures

- Use ticket timestamps for elapsed time and timed samples across a normal week for staff effort. Sample 30–50 real cases across types and shifts.
- Capture rework, error rates and volume. Read the same signals with the same method after the change. Report the median and spread. Wexford’s measured median went from six minutes to three, so the observed saving was three minutes per return.

> **Pitfall:** Measuring the baseline after the pilot starts. The announcement alone changes behaviour, and you lose the before picture.

## Four kinds of value

Use separate measures for time, quality, throughput and cost. A time saving can coexist with more costly errors, so compare each measure against the baseline.

| Lens | What it measures | Wexford example | Reaches the business as |
| --- | --- | --- | --- |
| Time | Effort per case | Six minutes per return, down to three | Capacity, which may or may not become money |
| Quality | Errors, rework, harm | Wrong refunds, 2% of returns | Lower losses, fewer complaints |
| Throughput | Cases handled per period | Peak-season backlog of 4,000 returns | Faster service, less overtime |
| Cost | Cash spent | Agency contractors at £22 per hour | Lower spend on a named budget line |

*Table 1: Four lenses on the same change. Converting quality or throughput into minutes hides how each one pays.*

## When saved minutes become money

Wexford spent on about 1,000 agency hours each month. Finance assumed it could cut 40% of the hours freed by the assistant. Ask the budget owner to commit to a specific action. Report the rest as capacity.

```mermaid
flowchart LR
  S["Minutes saved per case"] --> C["Freed capacity"]
  C --> R["Spend reduced: fewer contractors, less overtime"]
  C --> G["Growth absorbed: no new hires as volume rises"]
  C --> Q["Effort moved to quality or other work"]
  C --> N["Absorbed into slack: no measurable change"]
```

*Figure 1: Where freed capacity goes. Only the first path lowers spend this year. The second avoids future spend. The last path, the default, returns nothing.*

## ROI with stated assumptions

**Return on investment** compares net benefit with cost. **Payback** is the time until cumulative net benefit covers the upfront cost. Both depend on assumptions. State each one beside the result.

The Wexford calculation:

| Item | Value | Source |
| --- | --- | --- |
| Returns per month | 20,000 | Order system, last 12 months |
| Minutes saved per return | 3 | Timed samples, before and during trial |
| Hours freed per month | 1,000 | 20,000 × 3 ÷ 60 |
| Share removable from contractor spend | 40% | Finance team estimate |
| Contractor rate | £22 per hour | Agency contract |
| Monthly saving | £8,800 | 400 hours × £22 |
| Running cost | £1,500 a month plus £0.125 per return | Vendor quote and model usage |
| Monthly net benefit | £4,300 | £8,800 − £4,000 − £500 support |
| Upfront build cost | £60,000 | Engagement estimate |
| Payback | about 14 months | £60,000 ÷ £4,300 |

*Table 2: Wexford's payback calculation. Every row names where its number came from.*

- The running cost at 20,000 returns is £1,500 + £2,500 = £4,000, and £500 a month covers support for the assistant. The 40% share is the weakest assumption, because it rests on one team's judgement.
- Say so when you present it.

## How the return changes with volume

- A single ROI figure hides how fragile it is. **Sensitivity analysis** changes one assumption at a time and shows how the result moves.
- The UK Treasury's Green Book, the government's guide to appraising spending, asks for this, along with the **switching value**: the value of an assumption at which the decision would change.

- The switcher shows Wexford's payback at three monthly volumes, with every other assumption fixed.

<div class="learning-widget evidence-switcher" id="volume-switcher">
<p class="widget-intro">Change the monthly return volume and see how Wexford's payback moves. All other assumptions stay as in Table 2.</p>
<div class="mode-controls" hidden role="group" aria-label="Monthly return volume">
<button type="button" data-mode="low" aria-pressed="false" aria-controls="low-result">14,000 returns</button>
<button type="button" data-mode="expected" aria-pressed="false" aria-controls="expected-result">20,000 returns</button>
<button type="button" data-mode="high" aria-pressed="false" aria-controls="high-result">28,000 returns</button>
</div>
<section id="low-result" class="mode-panel" data-announcement="14,000 returns selected. Payback about 25 months."><h4>14,000 returns a month</h4><ul><li>Saving: 280 contractor hours × £22 = £6,160.</li><li>Running cost £3,250, support £500.</li><li>Net benefit £2,410 a month.</li></ul><p>Payback about 25 months, just past the customer's two-year limit.</p></section>
<section id="expected-result" class="mode-panel" data-announcement="20,000 returns selected. Payback about 14 months."><h4>20,000 returns a month</h4><ul><li>Saving: 400 contractor hours × £22 = £8,800.</li><li>Running cost £4,000, support £500.</li><li>Net benefit £4,300 a month.</li></ul><p>Payback about 14 months.</p></section>
<section id="high-result" class="mode-panel" data-announcement="28,000 returns selected. Payback about 9 months."><h4>28,000 returns a month</h4><ul><li>Saving: 560 contractor hours × £22 = £12,320.</li><li>Running cost £5,000, support £500.</li><li>Net benefit £6,820 a month.</li></ul><p>Payback about 9 months.</p></section>
<p class="switch-status" aria-live="polite"></p>
</div>

- Each extra return adds £0.44 of saving (3 minutes × 40% ÷ 60 × £22) and £0.125 of running cost, a net £0.315.
- To pay back £60,000 within 24 months, the assistant needs £2,500 of net benefit a month, plus the £2,000 of fixed running and support costs. That is £4,500 ÷ £0.315, about 14,300 returns a month. That is the switching value for volume: below it, the project misses the two-year limit.

## When the return depends on growth

Some business cases work only if volume grows. Present those honestly:

- **Show the case at today's volume first.** If it fails there, say so.
- **Name the growth it needs** as a switching value, as above, and compare it with the customer's own forecast.
- **Shrink the bet.** A smaller first release with lower upfront cost lowers the volume needed to pay back.
- **Set a checkpoint.** Agree a date to compare real volume with the forecast, and what happens if it falls short.

## Limits of this lesson

- **Payback ignores timing and risk.** Finance teams may prefer a discounted measure such as net present value. Ask which they use.
- **Some value resists money.** Fewer errors in a safety process matter even when the cash case is weak. Report them in their own unit.
- **Composite engagement.** Wexford Retail and its figures are illustrative, not a real customer.

## Interview angle

Each answer is an outline to say in about two minutes. Open each question and try it aloud before reading.

<details>
<summary>Interview question 1. The customer has never measured the process. How do you build a baseline?</summary>

- **Answer:** Combine what exists: system timestamps for elapsed time across all cases, a week of timed samples for effort per case, and error or rework records. Report the median and spread, use the same method after the change, and agree the numbers with the customer before the pilot is announced.
- **Trade-off:** A careful baseline costs a week. Without it, nobody can prove the pilot worked.
- **Follow-up to expect:** "There is no time for a week." Take a smaller sample and state the uncertainty.

</details>

<details>
<summary>Interview question 2. How do you describe the value of an AI project?</summary>

- **Answer:** On four separate lenses: time per case, quality, throughput and cost. Each reaches the business by a different route. I report each in its own unit rather than converting everything to minutes or money. A change can help one lens and hurt another, so I report all four.
- **Trade-off:** Four numbers are harder to present than one. One number hides the trade-offs.
- **Follow-up to expect:** "The CFO wants one number." Give the cash figure, and show the others beside it.

</details>

<details>
<summary>Interview question 3. Walk me through an ROI calculation for an automation project.</summary>

- **Answer:** Start from the baseline volume and measured minutes saved, then ask how freed hours become money: cut contractor spend, avoid hires, or nothing. Subtract running and support cost to get monthly net benefit, divide upfront cost by it for payback, and put the source of each assumption beside it.
- **Trade-off:** Stating assumptions exposes weak ones. That is the point: the customer can check them.
- **Follow-up to expect:** "Which assumption would you test first?" The share of freed time that becomes money.

</details>

<details>
<summary>Interview question 4. A stakeholder claims the tool will save 1,000 hours a month. How do you respond?</summary>

- **Answer:** Ask where the minutes per case came from and which budget line goes down. Then measure: time a sample now and during a trial. Report the measured saving, and count money only for the hours that will leave a budget, such as contractor or overtime spend.
- **Trade-off:** Challenging a sponsor's number can feel awkward. An unmeasured claim that fails at the first review is worse.
- **Follow-up to expect:** "The hours are real but the team stays." Then the value is capacity, so name what the team will do with it.

</details>

<details>
<summary>Interview question 5. The ROI only works if transaction volume doubles. What do you tell the customer?</summary>

- **Answer:** Show the case at today's volume first, then the switching value: the volume where payback meets their limit. Compare it with their own forecast. Offer a smaller first release that pays back at lower volume, and agree a checkpoint to compare real volume with the forecast.
- **Trade-off:** Honesty may slow the sale. A case built on hoped-for growth damages trust when growth stalls.
- **Follow-up to expect:** "Sales already promised the ROI." Raise it internally before the customer finds out.

</details>

## References

1. HM Treasury, [The Green Book (2026)](https://www.gov.uk/government/publications/the-green-book--2/the-green-book-2026), accessed 17 November 2026. Sensitivity analysis, switching values and optimism bias in appraisals.
2. The site's [success metrics and evaluation data](../customer-discovery/success-metrics-and-evaluation-data.md) lesson, for metrics the customer recognises.
3. The site's [observing the work](../customer-discovery/observing-the-work.md) lesson, for timed samples.
4. The author's own field experience, the basis for the baseline methods and the paths from capacity to money.

## Key takeaways

- Measure the baseline before the change is announced, with the method you will use afterwards.
- Report time, quality, throughput and cost separately, in their own units.
- Saved minutes become money only when spend goes down or future spend is avoided.
- Put the source of every assumption beside the ROI, and name the weakest one.
- Show sensitivity to volume and the switching value where the decision changes.

## Check yourself

<details>
<summary>1. Why was Wexford's original £26,000 a month a phantom saving?</summary>

The minutes were guessed, and the salaried team would not shrink. No budget line went down. The figure described time, not money.

</details>

<details>
<summary>2. Which Wexford assumption is weakest, and why?</summary>

The 40% share of freed hours removable from contractor spend. It rests on one team's judgement, while volume and minutes saved come from records and timed samples.

</details>

<details>
<summary>3. What is a switching value?</summary>

The value of one assumption at which the decision changes. For Wexford, about 14,300 returns a month is the volume below which payback misses two years.

</details>
