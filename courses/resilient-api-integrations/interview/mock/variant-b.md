# Resilient API Integrations: mock variant B

Use the [60-minute schedule](../mock-interview.md). This is an authored assessment variant. Keep the other variant and reviewer material closed. Stop and retain unfinished work at the deadline.

## Mechanisms: 10 minutes

Answer R-Q04 and R-Q05 from [the existing bank](../questions.md). Calculate capped full-jitter bounds and explain how Retry-After interacts with remaining budget and shared quota scope. Give a 60-second answer first, then work through the state changes. The reviewer asks one follow-up from the selected card without supplying its answer.

## Debugging: 20 minutes

A sender returns 401 and advances a fake clock by 0.25 seconds. The caller permits up to two transient attempts in 0.7 seconds, but this permanent outcome must stop after one call.

Run the original probe and retain its failure. Exit 1 is intentional for the planted defect:

```bash
uv run --locked --group integrations python courses/resilient-api-integrations/interview/mock/debug.py --variant b --check
```

Repair your saved Python file. Re-run that command with `--candidate` pointing to your repair, without weakening the check. Retain the before/after evidence and a regression. Explain the violated guarantee before editing. The [review brief](../code-review/README.md) defines permitted scope.

## Changed requirement: 20 minutes

Another explicitly selected version returns a result envelope containing case_id, subject, and status. Keep the same canonical caller contract. Implement the [declared contract](../changed-requirement/README.md) in the selected starter. Preserve existing behaviour and record invalid/conflicting cases.

```bash
uv run --locked --group integrations python courses/resilient-api-integrations/interview/changed-requirement/check.py --variant b
```

The untouched starter raises NotImplementedError. For a separate file, add `--candidate` with its path. Retain the candidate and actual check output. The supplied checkpoints are allowed inputs. This task's solution is not an allowed implementation source.

## Defence: 10 minutes

Give a two-minute walkthrough covering architecture, failure behaviour, tests and limits. Use your actual course project and current mock observations. Choose two questions from [the production discussion](../production-discussion.md). Explain alternatives and what you would test before deployment. Submit a diagram, short decision record, and evidence references with the blank scorecard.
