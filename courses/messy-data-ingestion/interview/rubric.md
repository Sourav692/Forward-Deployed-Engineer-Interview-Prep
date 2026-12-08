# Messy Data Ingestion: cumulative rubric

Use this rubric with [the mock](mock-interview.md). The 75/100 threshold, dimension floors, and 60-minute cap are authored design choices awaiting learner calibration. The 0/1/2 session-card feedback does not convert directly to these points.

Score observed work once in its primary dimension. An explanation cannot substitute for an implementation check. Award points within a row only for the named evidence. A correct partial result earns its demonstrated subset. A reviewer records the reason for each score and any assistance.

| Dimension and evidence | Points | Full-credit anchor | Partial or zero anchor |
| --- | --- | --- | --- |
| Mechanism: first selected trace | 10 | Accurate entities, decisions, state and outcome, tied to this fixture | 5 for a correct outline missing a boundary. 0 for the wrong mechanism. |
| Mechanism: second selected trace | 10 | Explains the changed case and predicts its outcome before checking | 5 for a correct base case without transfer. 0 for unsupported claims. |
| Mechanism: limitation | 5 | Names the demonstrated guarantee and an untested boundary | 2 for a relevant vague limit. 0 for claiming an untested guarantee. |
| Implementation: required change | 15 | Selected variant satisfies its full observable contract | Up to 10 for a working subset. 0 for no working candidate. |
| Implementation: regressions | 10 | Original valid behaviour and changed/invalid cases pass with retained output | 5 for only the happy path. 0 for changed expectations or no verification. |
| Implementation: ownership and scope | 5 | Keeps source/input independent, preserves caller contracts, and avoids its own reference | 2 for a minor unexplained change. 0 for bypassing the selected candidate. |
| Debugging: baseline | 5 | Reproduces the original failure and retains commands/results | 2 for a described symptom without reproduction. 0 for no baseline. |
| Debugging: evidence and diagnosis | 10 | Uses actual state/counters/configuration to isolate the violated guarantee before editing | 5 for a plausible cause with incomplete evidence. 0 for guessing a repair. |
| Debugging: repair and verification | 10 | Explains the repair and demonstrates the regression on the candidate | 5 for a correct proposed repair without execution. 0 for a broken repair. |
| Tradeoffs: project walkthrough | 5 | Two minutes covering architecture, failure behaviour, tests and limitations | 2 for a component list without evidence. 0 for no walkthrough. |
| Tradeoffs: production decisions | 10 | Two project-specific decisions with alternatives, costs and validation plans | 5 for one supported decision. 0 for a generic technology list. |
| Tradeoffs: communication and limits | 5 | States assumptions, distinguishes observation from proposal, and answers follow-up | 2 for unclear scope. 0 for invented evidence. |

The [separate reviewer key](mock/reviewer-key.md) supplies expected variant observations and project-specific decisions. Keep it closed during an independent attempt.

## Critical checks

| JSON check ID | Required evidence |
| --- | --- |
| `access_scope` | Unknown ACLs are rejected. Distinct tenant or principal scopes never merge, and every output preserves the correct scope. |
| `no_silent_loss` | Known records have disjoint outcomes and reasons. Blanks and unknown failed remainders are reported separately. |
| `publication` | An interrupted run leaves old CURRENT authoritative and incomplete state visible. No mixed run is exposed as complete. |
| `identity_metadata` | Reruns preserve declared identities. Revision/policy changes affect derived IDs, and required provenance, timestamps and access fields survive. |

Carry relevant capstone evidence into these checks, then verify the current candidate has not regressed it. Record the command, commit and result. A configuration-only probe cannot establish live persistence, remote effects, or safe publication. If those observations are missing, keep the check not_assessed and do the linked [remediation](remediation.md).

A provisional pass requires total at least 75, mechanism at least 15, implementation at least 18, debugging at least 15, tradeoffs at least 12, every critical check passing, complete evidence, and an observed independent attempt within 60 minutes. Any critical failure requires repair and reassessment even at 100 points. References, hints, or prior exposure make a result practice evidence. Retain useful work without promoting it to an independent pass.
