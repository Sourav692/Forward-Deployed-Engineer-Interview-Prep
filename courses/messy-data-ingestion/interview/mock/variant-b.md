# Messy Data Ingestion: mock variant B

Use the [60-minute schedule](../mock-interview.md). This is an authored assessment variant. Keep the other variant and reviewer material closed. Stop and retain unfinished work at the deadline.

## Mechanisms: 10 minutes

Answer I-Q02 and I-Q08 from [the existing bank](../questions.md). Explain logical CSV records with multiline fields. Trace revision and chunking policy into derived identity and inherited access metadata. Give a 60-second answer first, then work through the state changes. The reviewer asks one follow-up from the selected card without supplying its answer.

## Debugging: 20 minutes

Two documents belong to one tenant but have different ACLs. Equal text must not collapse their distinct document identities or access scopes.

Run the original probe and retain its failure. Exit 1 is intentional for the planted defect:

```bash
uv run --locked python courses/messy-data-ingestion/interview/mock/debug.py --variant b --check
```

Repair your saved Python file. Re-run that command with `--candidate` pointing to your repair, without weakening the check. Retain the before/after evidence and a regression. Explain the violated guarantee before editing. The [review brief](../code-review/README.md) defines permitted scope.

## Changed requirement: 20 minutes

Another approved migration renames text to content and acl to readers. Readers is a pipe-delimited string, with whitespace trimmed around each principal. Implement the [declared contract](../changed-requirement/README.md) in the selected starter. Preserve existing behaviour and record invalid/conflicting cases.

```bash
uv run --locked python courses/messy-data-ingestion/interview/changed-requirement/check.py --variant b
```

The untouched starter raises NotImplementedError. For a separate file, add `--candidate` with its path. Retain the candidate and actual check output. The supplied checkpoints are allowed inputs. This task's solution is not an allowed implementation source.

## Defence: 10 minutes

Give a two-minute walkthrough covering architecture, failure behaviour, tests and limits. Use your actual course project and current mock observations. Choose two questions from [the production discussion](../production-discussion.md). Explain alternatives and what you would test before deployment. Submit a diagram, short decision record, and evidence references with the blank scorecard.
