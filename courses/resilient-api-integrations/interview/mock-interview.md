# Resilient API Integrations: 60-minute mock

Finish the course and [capstone](../capstone/README.md) before this assessment. Use the [shared attempt rules](../../crash-course-kit/assessment/README.md), [rubric](rubric.md), [blank record](scorecard-template.md), and [remediation map](remediation.md). Prerequisite checkpoints are supplied. Your own review repair and changed-requirement implementation remain independent work.

A reviewer selects [variant A](mock/variant-a.md) or [variant B](mock/variant-b.md) before the timer. Open only the selected candidate prompt. Keep mock keys, code-review solutions, and changed-requirement solutions closed. If you have read both variants or their repairs, use this as a study walkthrough. Public fixtures cannot guarantee unseen performance.

| Time | Work | Scoring dimension |
| --- | --- | --- |
| 0 to 10 minutes | Explain two mechanisms and predict a changed case | Mechanism, 25 |
| 10 to 30 minutes | Reproduce unfamiliar-code/configuration failure, diagnose, repair, and verify | Debugging, 25 |
| 30 to 50 minutes | Implement the selected changed requirement and preserve regressions | Implementation, 30 |
| 50 to 60 minutes | Two-minute project walkthrough, production decisions and follow-ups | Tradeoffs and communication, 20 |

Preparation is outside the timer: install dependencies, confirm Python and any required Docker engine/Compose are available, create an ignored evidence directory, and preserve a clean baseline. Do not run the repair or read alternate prompts as a setup test. Infrastructure interruptions invalidate the timed comparison. Record them and reschedule rather than inventing elapsed time.

Work from the repository root. Copy the planted review input to your ignored attempt directory or edit it in a dedicated task branch, retaining the original trace. Pass your candidate path explicitly to the probe. Implement the change in `changed-requirement/starter/exercise.py` or a separate file in this checkout. The checker never selects a missing implementation's reference. Save the exact selected files/diff.

End with the [production discussion](production-discussion.md). Retain the failing baseline, repair, regression, diagram, decision record, and walkthrough. The reviewer uses [their separate key](mock/reviewer-key.md) only after submission, then fills the scorecard. A gate result is provisional course evidence, not a guarantee of interview success.
