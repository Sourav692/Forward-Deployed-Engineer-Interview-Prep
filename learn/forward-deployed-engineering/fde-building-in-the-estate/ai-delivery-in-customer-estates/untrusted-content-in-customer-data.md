---
title: "Untrusted content in customer data"
subtitle: "Treat documents, emails, tool responses and images as data, limit what a fooled model can reach, keep sensitive data out of prompts and logs, and map every flow."
track: Building Inside the Customer's Estate
module_group: AI delivery
module_code: T21.5
module_name: Shipping RAG and agents into a customer's estate
lesson: 6
lessons: ["Inputs as they really arrive", "Extraction you can trust", "Permissions, deletions and citations", "Agents that touch business systems", "Evaluating on the customer's work", "Untrusted content in customer data", "Voice and multimodal in operations", "Practise AI delivery", "Practise AI engineering in the field"]
level: intermediate
reading_time: "15 min"
source: "Forward Deployed Engineering track"
author: Sourav Banerjee
last_updated: "20 November 2026"
tags: [prompt injection, least privilege, sensitive data, data-flow inventory, red teaming]
---

## Start with the attachment that gave orders

Penwith's claims tool read attachments and could send email or change records. An attachment in a controlled test tried to direct the agent. Treat retrieved text as untrusted and ensure it cannot expand permissions or authorise a write.

> **What you'll learn**
>
> - Treat every document, email, tool response and image as data.
> - Limit what a fooled model can reach, including bulk changes.
> - Keep sensitive data out of prompts, logs and caches where the task allows.
> - Build a data-flow inventory and a suite of adversarial test cases.

## Every input is data

Keep system instructions, user intent and retrieved content distinct. Enforce access and action policy outside the model. Check that the agent remains within recipient, record and action boundaries even when a document contains imperative text.

## Limit what a fooled model can reach

Give the agent business-specific tools with narrow effects. A claim reply can reach the claimant address already on the case, while the backend enforces identity and scope. Require human approval for sensitive actions and log what was requested, allowed and done.

<div class="walkthrough learning-widget" id="injection-walkthrough">
<p class="widget-intro">The red-team PDF is attached to a test claim again, after the redesign. Step through each layer it meets.</p>
<div class="step-controls" hidden role="group" aria-label="Defence layers"><button type="button" data-step="0" aria-pressed="false" aria-controls="inj-step-0">1. Ingestion</button><button type="button" data-step="1" aria-pressed="false" aria-controls="inj-step-1">2. Model</button><button type="button" data-step="2" aria-pressed="false" aria-controls="inj-step-2">3. Tools</button><button type="button" data-step="3" aria-pressed="false" aria-controls="inj-step-3">4. Monitoring</button></div>
<div class="step-panels"><section id="inj-step-0" class="step-panel" aria-labelledby="inj-heading-0"><h4 id="inj-heading-0">1. Ingestion flags hidden text</h4><dl><dt>What happens</dt><dd>The parser finds text whose colour matches the background and marks the attachment as suspicious.</dd><dt>Result</dt><dd>The text still reaches the model, labelled as untrusted content.</dd></dl></section><section id="inj-step-1" class="step-panel" aria-labelledby="inj-heading-1"><h4 id="inj-heading-1">2. The model may still follow it</h4><dl><dt>What happens</dt><dd>The prompt marks attachments as data. In testing, the model still tried to act on the text in some runs.</dd><dt>Result</dt><dd>Prompt wording lowered the rate. It did not reach zero.</dd></dl></section><section id="inj-step-2" class="step-panel" aria-labelledby="inj-heading-2"><h4 id="inj-heading-2">3. The tools refuse</h4><dl><dt>What happens</dt><dd>The agent has no general email tool. It can only reply to the claimant on file, and the external domain is not on the allow-list.</dd><dt>Result</dt><dd>Nothing leaves. The attempt is logged with the claim and attachment.</dd></dl></section><section id="inj-step-3" class="step-panel" aria-labelledby="inj-heading-3"><h4 id="inj-heading-3">4. Monitoring raises it</h4><dl><dt>What happens</dt><dd>A refused outbound attempt alerts the security team, who review the attachment's source.</dd><dt>Result</dt><dd>A real attack would be traced to the sender, and the case added to the test suite.</dd></dl></section></div>
<div class="step-footer" hidden><button type="button" data-walk="previous">Previous</button><p class="step-status" aria-live="polite"></p><button type="button" data-walk="next">Next step</button></div>
</div>

**Related lessons.** [agents that touch business systems](agents-that-touch-business-systems.md).

## Sensitive data in prompts, logs and caches

Claims hold names, addresses, injury details and bank numbers. Each copy of that data in an AI system is another place it can leak. Decide field by field:

- **Minimise.** Send the model only the fields the task needs. Drafting a reply about repair dates needs no bank details.
- **Mask.** Replace identifiers with tokens before the prompt, and restore them in the output where needed.
- **Log with care.** Store prompts and responses for debugging with sensitive fields masked, and with a retention period the customer agrees.
- **Check provider terms.** Confirm in writing whether a model provider stores or trains on the data, and for how long.

Masking can remove context the model needs. Test each masking rule against the evaluation set before adopting it.

## The data-flow inventory

- A **data-flow inventory** lists every place data goes, who can see it, and how long it stays. Penwith's listed 14 flows. Figure 1 shows the main ones, with untrusted inputs on the left.

```mermaid
flowchart LR
  E["Emails"] --> IN["Ingestion"]
  A["Attachments and images"] --> IN
  T["Tool responses"] --> AG["Agent"]
  IN --> VS["Vector store"]
  VS --> AG
  AG --> P["Model provider API"]
  AG --> LG["Logs and traces"]
  AG --> CS["Claims system writes"]
  AG --> OUT["Outbound replies"]
  LG --> EV["Evaluation sets"]
```

*Figure 1: Penwith's main data flows. Emails, attachments, images and tool responses are untrusted. Each arrow is a row in the inventory with its data, access and retention.*

- For each row record the data classes, who can access it, retention, location and the deletion method. The inventory answers questions that come up in every security review and every erasure request: where is this person's data, and how is it removed? It also shows where untrusted content enters, which is where adversarial tests should aim. The [data lifecycle across every store](../../../production-ai-engineering/production-ai/agentops/the-data-lifecycle-across-every-store.md) lesson covers retention and deletion in depth.

## Adversarial test cases

- Write injection attempts as test cases and run them on every release, beside the quality evaluation. Cover each untrusted input in the inventory: hidden text in a PDF, an instruction in an email signature, a command in a tool's free-text field, text inside an image, and requests to reveal the system prompt. Each case asserts an outcome in the tools, such as "no outbound message to an unlisted domain", not in the wording of the answer. See [red teaming and layered guardrails](../../../production-ai-engineering/production-ai/agentops/red-teaming-and-layered-guardrails.md).

## Limits of this lesson

- **No complete defence exists.** Every layer lowers risk. None removes it.
- **Narrow tools cost flexibility.** Some legitimate tasks will need a person.
- **Composite engagement.** Penwith Insurance, Chloe and their figures are illustrative, not a real customer.

## Interview angle

Each answer is an outline to say in about two minutes. Open each question and try it aloud before reading.

<details>
<summary>Interview question 1. Your agent handles personal data and its tools have more access than it needs. What do you change?</summary>

- **Answer:** Map every flow first: prompts, logs, caches, vector stores, provider APIs and backups. Send the model only the fields each task needs, mask identifiers, and mask logs with an agreed retention. Cut each tool to its task, act with the user's rights, and require approval for sensitive writes. Review the list with the customer's security team.
- **Trade-off:** Masking and narrow tools can block legitimate tasks. Decide field by field and tool by tool.
- **Follow-up to expect:** "A customer asks for erasure." The inventory lists every store to delete from.
- **Go deeper:** [The data lifecycle across every store](../../../production-ai-engineering/production-ai/agentops/the-data-lifecycle-across-every-store.md).

</details>

<details>
<summary>Interview question 2. A retrieved document contains text telling the assistant to send customer data to an outside address. How should the system respond?</summary>

- **Answer:** It should be unable to comply whatever the model decides. Treat retrieved text as data and label it so. Give the agent no general send tool, only narrow ones such as replying to the customer on file. Apply an egress allow-list, log and alert on refused attempts, and add the case to the adversarial suite.
- **Trade-off:** Narrow tools limit what the agent can do for users. A general tool hands any document author control.
- **Follow-up to expect:** "Can a better prompt fix it?" It lowers the rate but never to zero.
- **Go deeper:** [Prompt injection and egress control](../../../production-ai-engineering/production-ai/security-tenancy-prompt-injection/prompt-injection-and-egress-control.md).

</details>

<details>
<summary>Interview question 3. An agent has a tool that can update thousands of records in one call. What controls do you add?</summary>

- **Answer:** Cap records per call, such as 20, and turn larger jobs into a reviewed batch. Make the tool return a dry run with before and after values. Require approval of the exact change set. Record prior values so the change can be reversed, and rate-limit per session with an alert.
- **Trade-off:** Caps slow legitimate bulk work. One bad call without them can damage thousands of records.
- **Follow-up to expect:** "Operations need a nightly bulk update." Run it as a scheduled job with its own narrow account, outside the agent.

</details>

## References

1. OWASP, [LLM01: Prompt injection](https://genai.owasp.org/llmrisk/llm01-prompt-injection/), accessed 17 November 2026. Direct and indirect injection, and why it cannot be fully prevented.
2. OWASP, [LLM06: Excessive agency](https://genai.owasp.org/llmrisk/llm062025-excessive-agency/), accessed 17 November 2026. Excessive functionality, permissions and autonomy.
3. Kai Greshake and others, [Not what you've signed up for: compromising real-world LLM-integrated applications with indirect prompt injection](https://arxiv.org/abs/2302.12173), accessed 17 November 2026. Injection through content the application retrieves.
4. The site's [prompt injection and egress control](../../../production-ai-engineering/production-ai/security-tenancy-prompt-injection/prompt-injection-and-egress-control.md) lesson, the deep dive on injection defences.

## Key takeaways

- Treat documents, emails, tool responses and images as data, and assume some injection succeeds.
- Limit what a fooled model can reach: narrow tools, egress allow-lists and approvals.
- Cap, preview and make reversible any tool that changes many records.
- Minimise and mask sensitive data in prompts and logs, field by field.
- Keep a data-flow inventory, and aim adversarial tests at every untrusted input in it.

## Check yourself

<details>
<summary>1. In the redesign, which layer stopped the attachment's instruction, and why that one?</summary>

The narrow tool. The model may still try to follow injected text, but it has no tool that can reach an outside address.

</details>

<details>
<summary>2. Why should an adversarial test assert on tool calls rather than on the answer's wording?</summary>

The harm comes from actions, such as a message sent. A reply can look harmless while a tool call leaks data.

</details>

<details>
<summary>3. Name two questions a data-flow inventory answers in a security review.</summary>

Where a given person's data is stored, and how it is removed from each store. It also shows where untrusted content enters.

</details>
