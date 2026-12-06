# Module 04 · Enterprise RAG

> **Level** 🟡 Building Production Systems · **Docs** 10 · **Time** ~5.5 h reading
> **Prerequisites:** Module 01 (RAG concepts, LangGraph), Module 03 (robustness patterns)
> **Implementation:** `Enterprise_RAG_Platform` in the pinned companion course

This module is the **Meridian Assist** project taught as a course. It is an enterprise RAG platform built around the problem that actually makes enterprise RAG hard: *not everyone is allowed to read everything, so the same question has different correct answers for different people.* You will learn attribute-based access control enforced at two layers, a permission-aware ingestion pipeline, six swappable retrieval strategies, an eight-node LangGraph query pipeline, output guardrails, an evaluation harness with a zero-leak release gate, and full run tracing — and you will run every one of them.

## Reading order

| # | Doc | What you get | Time |
|---|---|---|---|
| 1 | [Why Enterprise Changes the Problem](../../../retired-sources/01_Concept_Tutorials/FDE_Handbook/04_Enterprise_RAG/01_Why_Enterprise_Changes_The_Problem.md) | The Meridian case; the three access-control patterns and why post-filtering fails twice; partition by tenant + pre-filter + post-check; "groups overlap" | 35 min |
| 2 | [Access Control with ABAC](../../../retired-sources/01_Concept_Tutorials/FDE_Handbook/04_Enterprise_RAG/02_Access_Control_ABAC.md) | Physical/logical vs Layer 1/Layer 2; every field; the seven checks in order with real output; obligations; the visibility matrix; four worked documents | 60 min |
| 3 | [The Ingestion Pipeline](../../../retired-sources/01_Concept_Tutorials/FDE_Handbook/04_Enterprise_RAG/03_Ingestion_Pipeline.md) | Content and permissions as two feeds; refuse-don't-default; the ACL catalog vs the index copy; second connector, incremental sync, DLQ; two real bugs | 35 min |
| 4 | [Retrieval — Hybrid, Expansion, Rerank](../../../retired-sources/01_Concept_Tutorials/FDE_Handbook/04_Enterprise_RAG/04_Retrieval_Hybrid_Rerank.md) | Six strategies behind one signature; BM25 over the authorised pool; the asymmetric enterprise strategy; rerank after enforce; reading the comparison table honestly | 35 min |
| 5 | [The Query Graph](../../../retired-sources/01_Concept_Tutorials/FDE_Handbook/04_Enterprise_RAG/05_The_Query_Graph.md) | Eight nodes and the ordering encoded in edges; the response-cache key; degradation everywhere; fail closed on authorisation | 40 min |
| 6 | [Output Guardrails](../../../retired-sources/01_Concept_Tutorials/FDE_Handbook/04_Enterprise_RAG/06_Output_Guardrails.md) | Sufficiency with a partial verdict; citations as disclosures; groundedness; refusal hygiene; why there is no injection check | 20 min |
| 7 | [Evaluation — Golden Sets, Judges and the Gate](../../../retired-sources/01_Concept_Tutorials/FDE_Handbook/04_Enterprise_RAG/07_Evaluation_Golden_Sets_Judges.md) | Three families kept separate; security as a gate not a metric; judge calibration; five war stories | 35 min |
| 8 | [Observability](../../../retired-sources/01_Concept_Tutorials/FDE_Handbook/04_Enterprise_RAG/08_Observability.md) | The `RunTrace`; three audiences, one artefact; cost by purpose; prompt version on every run | 20 min |
| 9 | [Module Reference](../../../retired-sources/01_Concept_Tutorials/FDE_Handbook/04_Enterprise_RAG/09_Module_Reference.md) | Every function in `src/enterprise_rag`, grouped by concept | reference |
| 10 | [Coverage Map](../../../retired-sources/01_Concept_Tutorials/FDE_Handbook/04_Enterprise_RAG/10_Coverage_Map.md) | What is proven in code vs what is cheat-sheet; what to say for each gap | 25 min |

## Implementation reference

The companion course contains the corpus, policy engine, ingestion path, retrieval
strategies, query graph, adversarial checks, evaluation harness, and observability
implementation. In this repository, treat them as functional components you must be
able to draw, order, and defend.

## Checkpoint

You are ready for Module 05 when you can:

- Explain the two failures of post-filtering and why the project's post-check is not post-filtering.
- Draw the seven ABAC checks in order and say which four things cannot be pushed into the index.
- Draw the eight-node graph and state the ordering property encoded in its edges.
- Say why security is a gate, not a metric, and tell the false-alarm story.
- Point at the file and function for any ✅ row of the coverage map.

**Next →** [Module 05 · Agentic Workflow Platforms](../05_Agentic_Workflow_Platforms/README.md)
