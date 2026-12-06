# T16.9 Observability and Production Diagnosis: Consolidated Lessons

These seven lessons are the site's teaching copy of module T16.9 "Observability and production diagnosis". Each concept is taught once, in the house tutorial format, drawing only on repository sources. The site publishes them at `/learn/production-ai/observability-and-diagnosis`.

| # | Lesson | Site slug |
|---|---|---|
| 1 | [Logs, Metrics, and Traces](../../../../../learn/production-ai-engineering/production-ai/observability-and-diagnosis/logs-metrics-and-traces.md) | `logs-metrics-and-traces` |
| 2 | [The Run Trace](../../../../../learn/production-ai-engineering/production-ai/observability-and-diagnosis/the-run-trace.md) | `the-run-trace` |
| 3 | [Standard Tracing and Customer-Facing Dashboards](../../../../../learn/production-ai-engineering/production-ai/observability-and-diagnosis/standard-tracing-and-customer-facing-dashboards.md) | `standard-tracing-and-customer-facing-dashboards` |
| 4 | [Production Monitoring: Metrics, Drift, and SLOs](../../../../../learn/production-ai-engineering/production-ai/observability-and-diagnosis/production-monitoring-metrics-drift-and-slos.md) | `production-monitoring-metrics-drift-and-slos` |
| 5 | [Diagnosing Production Incidents](../../../../../learn/production-ai-engineering/production-ai/observability-and-diagnosis/diagnosing-production-incidents.md) | `diagnosing-production-incidents` |
| 6 | [Define Working With SLIs and SLOs](../../../../../learn/production-ai-engineering/production-ai/observability-and-diagnosis/define-working-with-slis-and-slos.md) | `define-working-with-slis-and-slos` |
| 7 | [Practise Observability and Diagnosis Interview Questions](../../../../../learn/production-ai-engineering/production-ai/observability-and-diagnosis/practise-observability-and-diagnosis.md) | `practise-observability-and-diagnosis` |

## Sources

- `01_Concept_Tutorials/FDE_Handbook/04_Enterprise_RAG/08_Observability.md` (own material).
- `01_Concept_Tutorials/FDE_Handbook/06_Cross_Cutting_Concerns/02_Observability_Standards_Failure_Patterns.md` and its duplicate `01_Concept_Tutorials/Production_and_Platform_Judgment/02-observability-standards-and-failure-patterns.md` (own material; the failure-pattern sections are taught in T16.11).
- `01_Concept_Tutorials/RAG_and_Agent_Topic_Guides/12_production_and_operations_INTERVIEW_TUTORIAL.md` (own material; its web-sourced interview answers in §4 are not reused). Its caching, routing and budget sections are taught in T16.10, its resilience sections in T16.11, and its red-teaming and guardrail sections in T16.8.
- `01_Concept_Tutorials/Cost_and_Latency_Optimization/` notes on the third-party *GenAI FDE Cost and Latency Optimization Playbook* (summarised in our own words; lessons 2, 4, 5 and 6 carry a credit line).

The source files stay in the repository unchanged. The site no longer publishes the four old T16.9 lessons separately; old URLs redirect to the matching lesson here. Edit these files, not the generated copies under `site/content/learn/`, then run `npm run sync` from `site/`.

Lesson 6 (file `07`, added in November 2026) is written for this site to close a gap found against an outside course outline. It also carries the SLI and SLO content planned in the Production Engineering coverage plan's step 10. Its worked-example figures are illustrative.
