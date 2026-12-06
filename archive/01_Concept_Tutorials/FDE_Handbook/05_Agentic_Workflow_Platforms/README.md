# Module 05 · Agentic Workflow Platforms

> **Level** 🟡 Building Production Systems · **Docs** 7 · **Time** ~3 h reading
> **Prerequisites:** Module 01 doc 3, Module 03
> **Implementation:** `Enterprise_Agentic_Workflow_Automation_Platform` in the pinned companion course

This module is the **Agent Platform** project taught as a course. The prompt: *design an AI agent platform for non-technical users to configure workflow automations across multiple channels.* The insight: the hard part is not running an agent, it is letting someone who cannot read code trust that an automation will only do what they meant — even when the model is wrong, the network retries, or the server crashes mid-run. The project contains no LLM at all; every safety property is proven with a deterministic test, including the negative cases.

## Reading order

| # | Doc | What you get | Time |
|---|---|---|---|
| 1 | [The Problem in Plain English](../../../retired-sources/01_Concept_Tutorials/FDE_Handbook/05_Agentic_Workflow_Platforms/01_The_Problem_In_Plain_English.md) | The prompt unpacked; "the hard part is trust"; the three layers; the six silent guarantees; why the three source projects share one shape | 30 min |
| 2 | [Canonical Events, Channels and Routing](../../../retired-sources/01_Concept_Tutorials/FDE_Handbook/05_Agentic_Workflow_Platforms/02_Canonical_Events_And_Channels.md) | Layer 1 — translate once at the edge; priority (design-time) vs the entity lock (run-time); why both | 25 min |
| 3 | [Determinism Over Free Text](../../../retired-sources/01_Concept_Tutorials/FDE_Handbook/05_Agentic_Workflow_Platforms/03_Determinism_Over_Free_Text.md) | The five determinism controls; the workflow as data the orchestrator walks; typed tools; the five non-technical-user constraints and which are built | 30 min |
| 4 | [Durability and Idempotency](../../../retired-sources/01_Concept_Tutorials/FDE_Handbook/05_Agentic_Workflow_Platforms/04_Durability_And_Idempotency.md) | Layer 2 — the checkpoint is `next_step_index`; one loop for run and resume; the key is on the action; two bugs about what idempotency must cover | 35 min |
| 5 | [Approvals, Spend Caps and Staged Rollout](../../../retired-sources/01_Concept_Tutorials/FDE_Handbook/05_Agentic_Workflow_Platforms/05_Approvals_Spend_Caps_Staged_Rollout.md) | Layer 3 — the five-rule guardrail; step budget vs spend cap; autonomous ≠ unlimited; the four gates and why four; separation of duties; the negative-control demo | 40 min |
| 6 | [Module Reference](../../../retired-sources/01_Concept_Tutorials/FDE_Handbook/05_Agentic_Workflow_Platforms/06_Module_Reference.md) | Every function in `src/agent_platform` | reference |
| 7 | [Coverage Map](../../../retired-sources/01_Concept_Tutorials/FDE_Handbook/05_Agentic_Workflow_Platforms/07_Coverage_Map.md) | What is proven vs cheat-sheet; what the no-LLM choice bought and cost | 20 min |

## Implementation reference

The companion project demonstrates rollout, routing conflicts, approvals, idempotent
retries, crash recovery, and guardrail denials. Here, practice explaining the state
transitions and authority boundaries without relying on a live demo.

## Checkpoint

You are ready for Level 3 when you can:

- Restate the problem in one breath and name the three layers.
- Draw the orchestrator loop and explain why resume and run share it.
- Say why the idempotency key is on the action and what "every side effect" includes.
- List the five guardrail rules and explain why autonomous does not mean unlimited.
- Name the four rollout gates, the question each answers, and who may promote.

**Next →** [Module 06 · Cross-Cutting Concerns](../06_Cross_Cutting_Concerns/README.md)
