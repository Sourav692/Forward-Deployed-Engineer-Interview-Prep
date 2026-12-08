# Recording a cumulative mock

Each crash course has one 60-minute mock with A and B variants. The split is 10 minutes of mechanisms, 20 minutes of debugging, 20 minutes of implementation or a changed requirement, and 10 minutes of project defence. Setup and dependency installation happen before the timer. Retain an unfinished submission at the deadline instead of filling it from a reference.

These exercises and thresholds are authored course criteria. They have not been calibrated with independent learners and make no claim about questions used by an employer. Passing local code checks establishes the tested behaviour. A reviewer must assess explanations, decisions, and independence separately.

## Choose the attempt honestly

A study attempt may use the keys, hints, walkthroughs, and references. An independent attempt uses a selected variant whose prompt, fixture/failure sequence, key, and repair have not previously been read. Earlier course study, the 24 session cards, and the supplied prerequisite checkpoints are expected. Exposure here means the selected cumulative assessment case or repair. Record exposure to this assessment, assistance, and the tools used. A hint, generated repair, or supplied answer makes the attempt study evidence. Syntax lookup in official documentation may be allowed if declared before starting and recorded.

A and B are public, deterministic practice variants. They are unseen only for someone who has not opened them. After exposure to both, retain them as practice. A new independent assessment needs a separately prepared, reviewed variant. Do not relabel the same fixture as unseen. The repository cannot enforce who has read a file.

## Prepare and retain evidence

From the repository root, install the existing locked environment with `uv sync --locked --group docker --group integrations`. Complete the relevant course setup and capstone first. Docker also needs a working local engine and Compose. No external API account is needed. No new notebooks or per-session environments are required for the mock: edit the Python/configuration candidate and retain terminal output. Existing notebooks remain useful during remediation.

Copy the course's `scorecard-template.json` into a new ignored attempt directory under `.crash-course-artifacts/assessment/`. Keep its Markdown companion for observations. Retain the original failing trace/configuration, your candidate diff, a regression result, one architecture diagram (`.mmd` or `.svg`), a short decision record (`.md`), and a two-minute walkthrough transcript or recording. Use the course's decision and diagnostic templates. Record commands, actual outcomes, commit, environment, help, and elapsed minutes. Never paste credentials or raw sensitive payloads into evidence.

## Apply the provisional gate

The maximum scores are mechanism 25, implementation 30, debugging 25, and tradeoffs/communication 20. Require at least 75/100 overall, at least 15/25, 18/30, 15/25 and 12/20 respectively, and all course critical checks passing. Each course rubric supplies concrete scoring anchors. Missing or unobserved critical evidence remains not_assessed. A high total cannot cancel a critical failure.

The timed independent attempt is capped at 60 minutes. Preserve overruns as study or reassessment evidence. If a critical issue occurs, stop unsafe work, preserve the evidence, repair it, and repeat the affected assessment with an unused variant. Repeat the full timed mock when recording a new whole-mock gate result. A focused retest records only the repaired objective.

Run the record checker after a reviewer supplies observations and points:

```bash
uv run --locked python courses/crash-course-kit/assessment/evaluate.py .crash-course-artifacts/assessment/docker/attempt-01/scorecard.json
```

Use your actual saved path for another course. The checker never awards points or fills blank evidence. It reports incomplete, practice_only, reassess, or meets_provisional_gate. Exit 0 means the supplied record meets the provisional gate. Exit 1 means it does not. Exit 2 means malformed input or usage. This is consistency checking, not an automated judgement of authorship or readiness. Test-only synthetic score records are not learner results.
