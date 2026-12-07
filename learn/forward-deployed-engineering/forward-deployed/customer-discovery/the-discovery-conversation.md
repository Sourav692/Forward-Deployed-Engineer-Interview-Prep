---
title: "The Discovery Conversation"
subtitle: "Asking questions first feels slow in a 45-minute round, but an architecture drawn before the user and outcome are known solves a problem nobody confirmed."
track: Discovery, Scoping and Delivery
module_group: Discovery and scoping
module_code: T20.1
module_name: Customer discovery and problem decomposition
lesson: 1
lessons: ["The discovery conversation", "Observing the work", "Stakeholder and workflow maps", "Choosing the first use case", "Success metrics and evaluation data", "Decomposing a solution into workstreams", "Practise discovery questions", "Practise decomposition interview cases"]
level: intermediate
reading_time: "14 min"
source: "Forward Deployed Engineering track"
author: Sourav Banerjee
last_updated: "19 November 2026"
tags: [discovery, clarifying questions, decomposition round, framing, interview]
---

## Start with the diagram drawn at the kickoff

- **Kickoff.** An insurer asks for AI to improve customer support. The FDE sketches an agent, a retrieval index and three tools.
- **What breaks.** Three weeks later, the sponsor asks how they will judge the project. The team never agreed which tickets to improve or whether success meant faster handling, better resolution or fewer tickets.
- **Discovery output.** Name the user, workflow and measurable outcome before proposing a design.

> **What you'll learn**
>
> - Open any decomposition case with a short, reusable framing statement.
> - Ask the five families of questions that change the design: business, constraint, evaluation, architecture and rollout.
> - Name the signals an interviewer listens for.
> - Recognise the common mistakes that lose the round.

## Start from the prompt as given

> “A large enterprise wants to use AI to improve customer support. How would you approach it?”

1. **Identify the user and workflow.** Ask who handles tickets, where they wait and which cases consume the most effort.
2. **Define success and constraints.** Pick a target, a guardrail and the operational limits you need to respect.
3. **Propose the first version.** Name the workstreams, failure modes and evidence needed for a wider rollout.

The diagram expands this into the seven-step interview sequence.

```mermaid
flowchart TD
  subgraph Framing["Framing: before any component"]
    S1["1. Clarify the business objective and the user"] --> S2["2. Define the current workflow and its pain points"]
    S2 --> S3["3. Choose and prioritise the use case"]
    S3 --> S4["4. Define success metrics and evaluation data"]
  end
  subgraph Solution["Solution: checked against the framing"]
    S5["5. Decompose the solution into components"] --> S6["6. Discuss risks, trade-offs and failure modes"]
    S6 --> S7["7. Explain the MVP and the production rollout plan"]
  end
  S4 --> S5
```

*Figure 1: The seven steps of a decomposition round. The solution first appears at step five, after four framing steps that make it checkable.*

## Open with one framing sentence

> “I’ll clarify who does the work, where it breaks and how we’ll measure improvement. Then I’ll state my assumptions and walk through the first use case, integrations, evaluation and rollout.”

Use this opening to give the interviewer an early chance to steer.

## Ask the questions that change the design

Start with five questions whose answers could change scope or architecture. State assumptions for the rest.

| What is still unknown | Questions to ask |
|---|---|
| Who benefits, and from what? (business) | Who is the user? What decision or task should improve? What is the current process? What does the problem cost today? Is the aim automation, assistance, speed, quality or revenue? |
| What limits the design? (constraints) | What latency is acceptable? What volume and concurrency are expected? What data is available, and how fresh must it be? What privacy, security and regulatory rules apply? What may the system do on its own? |
| How will anyone know it works? (evaluation) | What counts as a correct answer or a successful task? Are there historical examples or labels? What is the human baseline? Which errors are tolerable, and which must escalate? |
| What has to be built? (architecture) | What are the inputs? What processing is needed? Where do retrieval, models, tools and business rules fit? What state must persist? How is the system monitored and rolled back? |
| How does it reach users safely? (rollout) | What is the lowest-risk MVP? Which users or workflows get the pilot? What gates must pass before expansion? How will adoption and business impact be measured? |

*Table 1: The five families of clarifying questions and the part of the design each one settles.*

> **Warning:** "I would use RAG and agents" is the most common losing opening. It names a technology before naming a user or an outcome. Every later choice then has nothing to be measured against, and the interviewer marks the answer as solution-first.

## Listen for what the interviewer is scoring

- **Frame the problem.** Find the real user and business outcome. State assumptions as the case changes.
- **Make the work testable.** Name distinct workstreams, failure modes, and a baseline with a guardrail.
- **Show delivery judgement.** Explain your trade-offs and how the pilot earns a production rollout.

## Avoid the ten common mistakes

- **Solution-first opening.** Asking for RAG before understanding the user or treating automation as the outcome.
- **Incomplete risk plan.** Skipping permissions, evaluation, failure paths, human escalation, latency or cost.
- **Missing delivery plan.** Presenting the prototype as production-ready or leaving business impact undefined.

## Worked example: opening the customer-support prompt

Compare two openings for the same support request. After the meeting, use [observing the work](observing-the-work.md) to test what you heard against real cases.

<div class="learning-widget evidence-switcher" id="opening-switcher">
<p class="widget-intro">The same customer-support prompt, opened two ways. Compare what each opening fixes before any component is drawn.</p>
<div class="mode-controls" hidden role="group" aria-label="Opening style">
<button type="button" data-mode="solution-first" aria-pressed="false" aria-controls="solution-first-result">Solution-first opening</button>
<button type="button" data-mode="framed" aria-pressed="false" aria-controls="framed-result">Framed opening</button>
</div>
<section id="solution-first-result" class="mode-panel" data-announcement="Solution-first opening selected. Nothing is fixed."><h4>Solution-first opening</h4><p>"I'd use RAG over the knowledge base with an agent that can call the ticketing and account tools."</p><ul><li>User: unknown.</li><li>Success measure: unknown.</li><li>Action boundary: unknown, so the agent may write to accounts.</li></ul><p>Result: every later component is a guess, and the interviewer cannot judge any of it.</p></section>
<section id="framed-result" class="mode-panel" data-announcement="Framed opening selected. User, measure and boundary are fixed."><h4>Framed opening</h4><p>"Before proposing anything, I'd like to pin down the outcome and the user. Who handles these tickets today, and which ticket types take the most time? Is the goal to deflect tickets, speed up agents, or improve quality? What data can a system read: a knowledge base, past tickets, account records? Can it act on accounts, or only draft replies? And how would we know in three months that it worked: handling time, resolution rate, satisfaction?"</p><p>For anything unanswered: "I'll assume agents stay in the loop and the system starts read-only."</p><p>Result: the user, the success measure and the action boundary are fixed, and each later component can be judged against them.</p></section>
<p class="switch-status" aria-live="polite"></p>
</div>

## Tell the decomposition round from the design round

- **Decomposition prompt.** “Our support team is overwhelmed. How could AI help?” Find the bottleneck, then propose a bounded pilot such as agent-approved drafts for delivery tickets. Measure handling time with resolution rate as the guardrail.
- **System design prompt.** “Design that support copilot for 5,000 agents.” Trace policy ingestion, permission-aware retrieval, order lookup and draft generation. Explain what happens when evidence is weak or tools fail, and how you meet latency, cost and release goals.
- **Prepare one level deeper.** Be ready to explain an API contract, data model or retrieval decision for any workstream you name. Use [the design framework](../../../ai-system-design/ai-systems-design/design-framework/the-twelve-part-design-framework.md) for the architecture round.

| | Decomposition round | AI system design round |
|---|---|---|
| Main question | What should we solve, and how do we break it down? | How should we build and operate it? |
| Typical starting point | A vague customer problem | A defined product or capability, often with a scale |
| Main focus | Users, workflows, outcome, available data, constraints, scope | Architecture, data flow, models, retrieval, tools, storage, serving |
| Decisions you explain | Which problem matters, whether AI helps at all, what the MVP holds | Retrieval or fine-tuning, fixed workflow or agent, how to meet quality, latency and cost targets |
| Expected output | A scoped first version, workstreams, an initial technical approach, success criteria | An end-to-end design, component contracts, trade-offs, failure handling, evaluation and rollout |
| Common weak answer | "Let's build a RAG chatbot" before the user is known | Boxes on a whiteboard with no behaviour, bottleneck or failure explained |

*Table 2: The two rounds compared. A design round still opens with requirements, and a decomposition round still needs technical depth.*

## Limits of this lesson

- **Interviews are not engagements.** A real discovery runs over days with many people. The round compresses it into minutes, so you state assumptions where a customer would give answers.
- **The question families are a starting set.** Regulated or physical-world customers add their own constraints.
- **Illustrative story.** The insurer in the opening is a composite of several engagements, not a real customer.

## Interview angle

Each answer is an outline to say in about two minutes. Open each question and try it aloud before reading.

<details>
<summary>Interview question 1. You are given a one-sentence prompt about using AI in customer support. What do you do in the first two minutes?</summary>

- **Answer:** Say the plan in one sentence: clarify the outcome, user, workflow, constraints and success measure, state assumptions, then decompose. Ask four or five questions that would change the design, such as who handles the tickets, which types take longest, whether the goal is deflection or speed, and whether the system may act on accounts. State an assumption for the rest.
- **Trade-off:** Questions cost minutes in a 45-minute round. Skipping them costs the whole design, because nothing can be checked.
- **Follow-up to expect:** "Skip the questions and give me an architecture." Give a sketch under stated assumptions, and name the one question that would change it most.

</details>

<details>
<summary>Interview question 2. The interviewer declines to answer your clarifying question. How do you continue?</summary>

- **Answer:** Replace the question with a stated assumption and carry on, for example "I'll assume the system starts read-only and agents stay in the loop." Say what would change if the assumption were wrong, so the interviewer sees the decision point.
- **Trade-off:** Assumptions keep momentum but can lock in a wrong path. Naming the reversal point keeps the design open.
- **Follow-up to expect:** "Now assume it can write to accounts." Add approval gates and per-user permissions before any write.

</details>

<details>
<summary>Interview question 3. You may only ask five clarifying questions. How do you choose them?</summary>

- **Answer:** Take one from each family where the answer moves the design: the user and the cost of the problem, what the system may do on its own, the human baseline, what state must persist, and which users get the pilot. Drop any question whose answer would not change a component.
- **Trade-off:** One per family gives breadth. A case dominated by one risk, such as regulation, may deserve two constraint questions.
- **Follow-up to expect:** "Which one matters most?" The user and outcome, because every other answer is judged against it.

</details>

<details>
<summary>Interview question 4. What do you think the interviewer is scoring in a decomposition round?</summary>

- **Answer:** Mostly judgement and communication. Clarifying before solving, finding the user and outcome, splitting into clean workstreams, explicit assumptions, measurable success, risks, trade-offs, the path from prototype to production, and clear communication as the problem shifts. Only one of those is the architecture itself.
- **Trade-off:** Over-investing in framing can leave too little time for the design. Keep framing to the first ten minutes.
- **Follow-up to expect:** "What loses the round?" An impressive technical answer with no link to business impact.

</details>

<details>
<summary>Interview question 5. How does a decomposition round differ from an AI system design round on the same problem?</summary>

- **Answer:** Decomposition starts from a vague problem and ends with a scoped first version: the user, the outcome, the workstreams and the success measure. System design starts from that defined product, often with a scale such as 5,000 agents, and ends with an end-to-end architecture: data flow, retrieval, model and context, failure handling, cost and latency, evaluation and release. Open each differently: decomposition with whose workflow is failing, design with requirements and scale.
- **Trade-off:** Treating a design round as decomposition spends the time on questions the prompt already answered. Treating decomposition as design builds a system for a problem nobody confirmed.
- **Follow-up to expect:** "In decomposition, how would the retrieval work?" Go one level down: the sources, the permission filter and how you would test retrieval on its own.

</details>

## References

1. *FDE Problem Decomposition Question Bank* (the author's own question bank): "How the Round Typically Feels", "What the Interviewer Is Evaluating", "Reusable Answer Template" and "Biggest Mistakes to Avoid".
2. The site's [observing the work](observing-the-work.md) lesson, for what interviews miss once a real engagement starts.
3. The author's own field experience, the basis for the opening story.

## Key takeaways

- Decomposition rounds score the order of work: four framing steps come before any component.
- One framing sentence tells the interviewer the plan and buys time to think.
- Ask business, constraint, evaluation, architecture and rollout questions, and only the ones whose answers change the design.
- Most interviewer signals are about judgement and communication, not architecture.
- The common mistakes each skip a framing, risk or rollout step.
- Decomposition fixes the problem and a buildable first version. System design shows how that version behaves at scale and when it fails.

## Check yourself

<details>
<summary>1. Why is "I would use RAG and agents" a weak opening even when RAG is the right answer?</summary>

It names a technology before a user or an outcome exists. Nothing later can be judged against a goal, so the answer reads as solution-first.

</details>

<details>
<summary>2. Name one question from each of the five families.</summary>

Business: who is the user? Constraint: what may the system do on its own? Evaluation: what is the human baseline? Architecture: what state must persist? Rollout: which users get the pilot?

</details>

<details>
<summary>3. What should happen to a clarifying question the interviewer declines to answer?</summary>

Replace it with a stated assumption, such as "I'll assume the system starts read-only", and carry on.

</details>
