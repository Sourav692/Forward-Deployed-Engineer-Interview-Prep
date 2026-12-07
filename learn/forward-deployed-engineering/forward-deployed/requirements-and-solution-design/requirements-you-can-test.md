---
title: "Requirements you can test"
subtitle: "A requirement is useful when someone can check whether it was met. Turn wishes into user stories, acceptance criteria and numbers, including for the cases that go wrong."
track: Discovery, Scoping and Delivery
module_group: Discovery and scoping
module_code: T20.3
module_name: Requirements and solution design
lesson: 1
lessons: ["Requirements you can test", "Managing change and scope creep", "Technical readiness before you commit", "From requirements to architecture", "Decision records and design reviews", "Practise requirements and design"]
level: intermediate
reading_time: "15 min"
source: "Forward Deployed Engineering track"
author: Sourav Banerjee
last_updated: "19 November 2026"
tags: [requirements, user stories, acceptance criteria, non-functional requirements, SLO]
---

## Start with three words nobody could test

Corran asked for a claims form that was “fast, secure and always available”. A four-second upload, missing malware checks and a nightly outage revealed three different interpretations. Turn each quality claim into a pass/fail test.

> **What you'll learn**
>
> - Separate functional from non-functional requirements.
> - Write user stories with acceptance criteria, including partial failures and duplicates.
> - Turn quality words into numbers someone can measure.
> - Handle a target that an upstream system cannot meet.

## Two kinds of requirement

- **Functional.** What a user can do, such as submit a claim with up to ten photos.
- **Non-functional.** How it must behave under a stated workload, including latency, availability and security.
- **Acceptance.** Define the condition, action and expected result so another person can run the check.

## User stories and acceptance criteria

Write each story around the user's goal, then test the happy path and failures. Include partial uploads, duplicate submissions and a downstream outage. State what the customer sees and what the system keeps or retries.

| Case | Given | When | Then |
| --- | --- | --- | --- |
| Happy path | A valid policy and ten photos | The user submits | A claim reference appears within 3 seconds and an email follows |
| Partial upload | Seven of ten photos uploaded | The connection drops | The draft keeps the seven photos for 7 days and the user can resume |
| Duplicate | A claim was submitted for this policy and incident date | The user submits again within 24 hours | No second claim is created, and the user sees the first reference |
| Downstream down | The policy system is unavailable | The user submits | The claim is accepted and queued, and the user is told checks will follow |
| Invalid policy | The policy number does not exist | The user submits | The form explains the problem and no claim is created |

*Table 1: Acceptance criteria for one story. Four of the five rows describe things going wrong.*

> **Pitfall:** Acceptance criteria that repeat the story. "The user can submit a claim" is the story again. A criterion names a state, an action and a result someone can observe.

## Turning quality words into numbers

- Each quality word needs a measure, a target, a load and a way to check it.
- Google's SRE book frames this as **service level indicators**, the thing you measure, and **service level objectives**, the target for it over a period. The same discipline works for any requirement.

| Word | Measured as | Corran target | Checked by |
| --- | --- | --- | --- |
| Fast | Time from submit to claim reference | 95% within 3 seconds at 200 submissions an hour | Load test before launch, monitoring after |
| Always available | Successful submissions over attempts | 99.5% each month, including the nightly window | Monitoring of failed submissions |
| Secure | Named controls | Photos malware-scanned, data encrypted in transit and at rest, access logged | Security review checklist |
| Scalable | Peak load handled | 2,000 submissions an hour after a storm, for 6 hours | Load test at the peak |

*Table 2: Quality words with measures. Each row names how it will be checked. Passing is not a matter of opinion.*

Three habits make the numbers useful:

- **Use percentiles, not averages.** "95% within 3 seconds" says what most users feel. An average hides the slow tail.
- **State the load.** A response time without a load is meaningless.
- **Ask what failure costs.** 99.9% availability allows about 43 minutes of failure a month. 99.5% allows about 3.6 hours. Each extra nine costs more. Let the sponsor choose with the cost in front of them.

"Secure" rarely becomes one number. Turn it into named controls the security team agrees to, each one checkable.

## When the upstream cannot meet the target

Corran's policy lookup took 2.5 seconds at the 95th percentile and went offline from 01:00 to 03:00. Put that lookup behind a queue, issue the claim reference immediately and route failed checks to a handler within an hour. If deferral is unacceptable, renegotiate the target and state the dependency.

```mermaid
flowchart TD
  T["Target: 95% in 3 s, available all night"] --> Q{"Can the upstream meet it?"}
  Q -->|yes| B["Build directly on it"]
  Q -->|no| D["Change the design"]
  Q -->|no| R["Change the target with the sponsor"]
  D --> D1["Accept and queue, check the policy afterwards"]
  D --> D2["Cache policy data refreshed nightly"]
  R --> R1["Agree a lower target or a maintenance window"]
```

*Figure 1: Options when an upstream system cannot meet a requirement. Either the design stops depending on the live call, or the target changes by agreement.*

## Checking a requirement before you accept it

Run every requirement through four questions before it enters the plan:

1. **Can someone else test it?** If two people would disagree on whether it passed, rewrite it.
2. **Does it state the conditions?** Load, time of day, user type, data size.
3. **Who asked for it, and why?** The reason decides how much the target can flex.
4. **What does it depend on?** Other systems, teams or data. Record each one.

The next lesson, on [managing change and scope creep](managing-change-and-scope-creep.md), covers what to do when requirements move after they are agreed.

## Limits of this lesson

- **Not every requirement needs a number on day one.** Early discovery can use ranges. Fix the numbers before the build plan depends on them.
- **Targets cost money.** Higher availability and lower latency need more engineering and more infrastructure. The sponsor must see that cost.
- **Composite engagement.** Corran Insurance and its figures are illustrative, not a real customer.

## Interview angle

Each answer is an outline to say in about two minutes. Open each question and try it aloud before reading.

<details>
<summary>Interview question 1. What is the difference between functional and non-functional requirements, and why do the second kind matter more for design?</summary>

- **Answer:** Functional requirements say what the system does. Non-functional ones say how well: latency, availability, scale, security. They shape the architecture more, because a need such as working through an upstream outage forces a queue whatever the features are. Customers also forget to state them. I ask operations, security and the sponsor for them directly.
- **Trade-off:** Gathering non-functional requirements takes extra meetings. Finding them at go-live costs a redesign.
- **Follow-up to expect:** "Which one is most often missed?" Behaviour when a dependency is down.

</details>

<details>
<summary>Interview question 2. How do you write a user story and acceptance criteria a team can build and test?</summary>

- **Answer:** The story names the user, the need and the reason. The criteria are concrete cases with a starting state, an action and an observable result. I cover the happy path, then partial failure, duplicates, invalid input and downstream failure, because those cause the incidents.
- **Trade-off:** Detailed criteria take longer to write. Missing ones become arguments in the demo.
- **Follow-up to expect:** "Who decides what counts as a duplicate?" The business owner. The system then implements it with an idempotency key.

</details>

<details>
<summary>Interview question 3. How do you make latency, availability, scale and security requirements measurable?</summary>

- **Answer:** For each, name the measure, the target, the load and how it is checked. Latency as a percentile at a stated load. Availability as successful requests over attempts per month. Scale as the peak load to sustain and for how long. Security as named controls the security team agrees to.
- **Trade-off:** Strict targets cost engineering and infrastructure. I show the sponsor the cost of each extra nine before they choose.
- **Follow-up to expect:** "Why percentiles?" An average hides the slow tail that users complain about.

</details>

<details>
<summary>Interview question 4. The customer says the system must be "fast, secure and always available". What do you do?</summary>

- **Answer:** Ask what each word means for their users and business: how fast for which action at what load, available during which hours and what an outage costs, secure against which threats and which controls they need. Write a number or a named control for each, with how it will be checked, and get the sponsor to sign them.
- **Trade-off:** Pinning numbers early can feel premature. Leaving the words vague guarantees a dispute at acceptance.
- **Follow-up to expect:** "They want 100% availability." Show what each extra nine costs and allows, and agree one they will pay for.

</details>

<details>
<summary>Interview question 5. Your latency target cannot be met because an upstream system is too slow. What do you do?</summary>

- **Answer:** Measure the upstream first to make the gap a fact. Then offer two routes: change the design so the user does not wait on it, such as accepting and queueing or caching, or change the target with the sponsor's agreement. Write the dependency into the requirement either way.
- **Trade-off:** Queueing moves failures out of the user's sight, so someone must handle them later. A lower target is simpler but may disappoint.
- **Follow-up to expect:** "Can the upstream team speed up?" Ask, with the numbers, but do not plan on it.

</details>

## References

1. Google, [Service level objectives](https://sre.google/sre-book/service-level-objectives/), *Site Reliability Engineering*, accessed 17 November 2026. Indicators, objectives and percentiles.
2. Atlassian, [User stories with examples and a template](https://www.atlassian.com/agile/project-management/user-stories), accessed 17 November 2026. Story format and acceptance criteria.
3. The site's [problem, goal and definition of done](../scoping-an-fde-project/problem-goal-and-definition-of-done.md) lesson, for the outcome a requirement serves.
4. The author's own field experience, the basis for the failure-case criteria and the upstream options.

## Key takeaways

- A requirement is ready when someone else could test it and agree whether it passed.
- Non-functional requirements shape the architecture most and are asked about least.
- Write acceptance criteria for partial failures, duplicates, invalid input and downstream failure.
- Give each quality word a measure, a target, a load and a check.
- When an upstream cannot meet a target, change the design or the target, and record the dependency.

## Check yourself

<details>
<summary>1. Why did Corran's form "do exactly what the document said" and still fail the demo?</summary>

The document's quality words had no measures. Every stakeholder judged the form against their own unstated expectation.

</details>

<details>
<summary>2. Why is "the user can submit a claim" not an acceptance criterion?</summary>

It restates the story. A criterion names a starting state, an action and a result someone can observe.

</details>

<details>
<summary>3. How did Corran keep its 3-second target despite the slow policy system?</summary>

It accepted the claim at once and ran the policy check from a queue afterwards. The user no longer waited on the slow call.

</details>
