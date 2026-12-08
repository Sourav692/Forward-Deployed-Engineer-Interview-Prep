# Mock interview rubric template

Use the agreed 60-minute structure: 10 minutes of theory, 20 minutes of debugging, 20 minutes of implementation or design change, and 10 minutes of project defense. Supply an alternate unseen variant for reassessment.

| Dimension | Maximum | Course-specific scoring anchors to author |
|---|---|---|
| Mechanism and explanation | 25 | Describe accurate, partial, and incorrect explanations for the chosen question. |
| Implementation | 30 | Define which acceptance checks earn credit and how incomplete behavior is scored. |
| Debugging | 25 | Identify evidence gathering, causal diagnosis, repair, and regression verification. |
| Tradeoffs and communication | 20 | Identify required assumptions, alternatives, and limitations. |

The proposed gate is 75/100 overall, at least 60% of each dimension, and all applicable critical checks passing. Define the course's critical failures explicitly. A high total cannot offset secret leakage, blind duplicate writes, silent loss, cross-scope merging, or unmarked destructive cleanup where applicable. Record actual evidence and a targeted remediation task, then reassess on a different variant. Calibrate time and thresholds during learner pilots.
