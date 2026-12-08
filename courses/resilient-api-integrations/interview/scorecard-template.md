# Resilient API Integrations: attempt record

Copy this file and [the blank JSON record](scorecard-template.json) into your ignored attempt directory. Nothing here records a learner result yet. Use [the rubric](rubric.md) and [shared assessment rules](../../crash-course-kit/assessment/README.md).

| Field | Observed value |
| --- | --- |
| Date, candidate and reviewer | |
| Commit, Python, OS and relevant service versions | |
| Variant and prior assessment exposure | |
| Study or independent, with declared allowed tools | |
| Start, finish and actual elapsed minutes | |
| Hints, generated code, interruptions or other assistance | |

| Dimension | Maximum | Points | Observation or retained evidence |
| --- | --- | --- | --- |
| Mechanism | 25 | | |
| Implementation | 30 | | |
| Debugging | 25 | | |
| Tradeoffs and communication | 20 | | |

Record each critical check separately in the JSON. Use pass only with evidence, fail for an observed violation, or not_assessed when unobserved. Save a diagnostic with weak objective IDs, the cause, and a different retest. Leave whole-course readiness unassessed until an observed independent mock satisfies the provisional gate.

Retain baseline, repair, regression, diagram, decision record and walkthrough paths. A reviewer reads the evidence before filling points. Record local observations separately from proposed production changes.
