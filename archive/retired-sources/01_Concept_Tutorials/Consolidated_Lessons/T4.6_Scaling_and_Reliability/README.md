# T16.11 Scaling and Reliability: Consolidated Lessons

These ten lessons are the site's teaching copy of module T16.11 "Scaling and reliability". Each concept is taught once, in the house tutorial format, drawing only on repository sources. The site publishes them at `/learn/production-ai/scaling-and-reliability`.

| # | Lesson | Site slug |
|---|---|---|
| 1 | [What Breaks at Twenty Million Documents](../../../../../learn/production-ai-engineering/production-ai/scaling-and-reliability/what-breaks-at-twenty-million-documents.md) | `what-breaks-at-twenty-million-documents` |
| 2 | [Scaling the Index and Access Control](../../../../../learn/production-ai-engineering/production-ai/scaling-and-reliability/scaling-the-index-and-access-control.md) | `scaling-the-index-and-access-control` |
| 3 | [Capacity, Latency, and Cost at Scale](../../../../../learn/production-ai-engineering/production-ai/scaling-and-reliability/capacity-latency-and-cost-at-scale.md) | `capacity-latency-and-cost-at-scale` |
| 4 | [Retries, Circuit Breakers, and Bulkheads](../../../../../learn/production-ai-engineering/production-ai/scaling-and-reliability/retries-circuit-breakers-and-bulkheads.md) | `retries-circuit-breakers-and-bulkheads` |
| 5 | [Failover, Graceful Degradation, and Kill Switches](../../../../../learn/production-ai-engineering/production-ai/scaling-and-reliability/failover-graceful-degradation-and-kill-switches.md) | `failover-graceful-degradation-and-kill-switches` |
| 6 | [Know Every Store You Run](../../../../../learn/production-ai-engineering/production-ai/scaling-and-reliability/know-every-store-you-run.md) | `know-every-store-you-run` |
| 7 | [What a Model Gateway Owns](../../../../../learn/production-ai-engineering/production-ai/scaling-and-reliability/what-a-model-gateway-owns.md) | `what-a-model-gateway-owns` |
| 8 | [Route From Evidence and Fall Back With Care](../../../../../learn/production-ai-engineering/production-ai/scaling-and-reliability/route-from-evidence-and-fall-back-with-care.md) | `route-from-evidence-and-fall-back-with-care` |
| 9 | [Direct Provider APIs or a Managed Platform](../../../../../learn/production-ai-engineering/production-ai/scaling-and-reliability/direct-provider-apis-or-a-managed-platform.md) | `direct-provider-apis-or-a-managed-platform` |
| 10 | [Practise Scaling and Reliability Interview Questions](../../../../../learn/production-ai-engineering/production-ai/scaling-and-reliability/practise-scaling-and-reliability.md) | `practise-scaling-and-reliability` |

## Sources

- `01_Concept_Tutorials/FDE_Handbook/06_Cross_Cutting_Concerns/06_Scaling_To_20M_Documents.md` (own material). Its §7 chunking by document type and §8 parent-child chunking belong to T6.2 Chunking and indexing and are not taught here.
- `01_Concept_Tutorials/FDE_Handbook/06_Cross_Cutting_Concerns/02_Observability_Standards_Failure_Patterns.md` and `01_Concept_Tutorials/Production_and_Platform_Judgment/02-observability-standards-and-failure-patterns.md`: failover, degradation, bulkhead and kill-switch sections (own material).
- `01_Concept_Tutorials/RAG_and_Agent_Topic_Guides/12_production_and_operations_INTERVIEW_TUTORIAL.md`: retry, fallback, degradation and circuit-breaker sections and the mock gateway design (own material; web-sourced interview answers not reused).
- `01_Concept_Tutorials/Cost_and_Latency_Optimization/CRAM_SHEET_FULL_PLAYBOOK.md` (notes on the third-party *GenAI FDE Cost and Latency Optimization Playbook*, summarised in our own words; lesson 3 carries a credit line) and `ADDITIONS_BEYOND_PLAYBOOK.md` (Little's Law).

The source files stay in the repository unchanged. The old lesson "Scaling to Twenty Million Documents" now redirects here. Edit these files, not the generated copies under `site/content/learn/`, then run `npm run sync` from `site/`.

Lesson 6 (file `07`, added in November 2026) is written for this site to close a gap found against an outside course outline. It links to the lessons whose mechanisms it relies on rather than repeating them.

The section "Rehearse Failure Before It Happens" in Failover, Graceful Degradation, and Kill Switches was added in November 2026, written for this site to close a gap found against an outside course outline. It does not come from the sources above.

Lessons 7 to 9 (files `08` to `10`, added in November 2026) are written for this site to close gaps found against an outside course outline. The plan first placed them in T16.12, but they sit here beside the gateway design and failover lessons they extend. Their worked-example figures are illustrative.
