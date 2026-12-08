# Resilient API Integrations: mock variant A

Use the [60-minute schedule](../mock-interview.md). This is an authored assessment variant. Keep the other variant and reviewer material closed. Stop and retain unfinished work at the deadline.

## Mechanisms: 10 minutes

Answer R-Q03 and R-Q06 from [the existing bank](../questions.md). Trace one shared operation budget across request duration, retry delay, and decoding. Explain the uncertain outcome of a post-commit write timeout. Give a 60-second answer first, then work through the state changes. The reviewer asks one follow-up from the selected card without supplying its answer.

## Debugging: 20 minutes

An always-503 sender advances a fake clock by 0.4 seconds per call. The caller permits three calls and one 1.3-second operation budget. Reproduce the wrapper before repairing it.

Run the original probe and retain its failure. Exit 1 is intentional for the planted defect:

```bash
uv run --locked --group integrations python courses/resilient-api-integrations/interview/mock/debug.py --variant a --check
```

Repair your saved Python file. Re-run that command with `--candidate` pointing to your repair, without weakening the check. Retain the before/after evidence and a regression. Explain the violated guarantee before editing. The [review brief](../code-review/README.md) defines permitted scope.

## Changed requirement: 20 minutes

A new explicitly selected provider version returns a ticket envelope containing ticket_id, title, and status. Existing callers must still receive id, title, and status. Implement the [declared contract](../changed-requirement/README.md) in the selected starter. Preserve existing behaviour and record invalid/conflicting cases.

```bash
uv run --locked --group integrations python courses/resilient-api-integrations/interview/changed-requirement/check.py --variant a
```

The untouched starter raises NotImplementedError. For a separate file, add `--candidate` with its path. Retain the candidate and actual check output. The supplied checkpoints are allowed inputs. This task's solution is not an allowed implementation source.

## Defence: 10 minutes

Give a two-minute walkthrough covering architecture, failure behaviour, tests and limits. Use your actual course project and current mock observations. Choose two questions from [the production discussion](../production-discussion.md). Explain alternatives and what you would test before deployment. Submit a diagram, short decision record, and evidence references with the blank scorecard.
