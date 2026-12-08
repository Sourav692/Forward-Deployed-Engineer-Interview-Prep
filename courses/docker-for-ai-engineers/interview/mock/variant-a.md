# Docker: mock variant A

Use the [60-minute schedule](../mock-interview.md). This is an authored assessment variant. Keep the other variant and reviewer material closed. Stop and retain unfinished work at the deadline.

## Mechanisms: 10 minutes

Answer D-Q05 and D-Q07 from [the existing bank](../questions.md). Trace a host request through the API namespace to PostgreSQL and Redis. Explain startup readiness separately from continuing dependency recovery. Give a 60-second answer first, then work through the state changes. The reviewer asks one follow-up from the selected card without supplying its answer.

## Debugging: 20 minutes

The API configuration points at loopback and a host-style database port. Its health probe only checks the process. Gather the resolved Compose model before changing it.

Run the original probe and retain its failure. Exit 1 is intentional for the planted defect:

```bash
uv run --locked --group docker python courses/docker-for-ai-engineers/interview/code-review/probe.py --variant a --check
```

Repair your saved Compose YAML. Re-run that command with `--candidate` pointing to your repair, without weakening the check. Retain the before/after evidence and a regression. Explain the violated guarantee before editing. The [review brief](../code-review/README.md) defines permitted scope.

## Changed requirement: 20 minutes

Operations needs a second local deployment on host port 18818, retaining API port 8000 and an explicitly named external history volume. Implement the [declared contract](../changed-requirement/README.md) in the selected starter. Preserve existing behaviour and record invalid/conflicting cases.

```bash
uv run --locked --group docker python courses/docker-for-ai-engineers/interview/changed-requirement/check.py --variant a --compose
```

The untouched starter raises NotImplementedError. For a separate file, add `--candidate` with its path. Retain the candidate and actual check output. The supplied checkpoints are allowed inputs. This task's solution is not an allowed implementation source.

## Defence: 10 minutes

Give a two-minute walkthrough covering architecture, failure behaviour, tests and limits. Use your actual course project and current mock observations. Choose two questions from [the production discussion](../production-discussion.md). Explain alternatives and what you would test before deployment. Submit a diagram, short decision record, and evidence references with the blank scorecard.
