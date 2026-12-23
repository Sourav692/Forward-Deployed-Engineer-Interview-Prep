# Optional combined project: tickets to answers

Do this after the three capstones.

The integrations course now teaches the client in [seven core notebooks](../resilient-api-integrations/README.md). This combined project retains its supplied, importable R06 checkpoint and persistent-resume interface. Finish [optional notebook 08](../resilient-api-integrations/notebooks/08_resumable_checkpoints.ipynb) to study that persistence contract before this project. You do not need to convert your personal notebook into Python files to run the supplied combined checkpoint.

It connects work you have already completed:

- the integrations course's ticket client (R06);
- the ingestion course's pipeline (I06);
- the Docker course's document assistant (D04).

These run as one Compose project. Allow two to three hours. That figure is an authored estimate, not a measured time.

The application code of all three courses is supplied as reviewed checkpoints. Your work is the glue in `lab/starter/exercise.py`: three functions where the courses meet. Running the stack, failure drills and the explanation of what the stack does and does not guarantee are also your work. Keep `lab/solution/` closed until you have attempted it.

## What runs

| Service | Image and command | Role |
| --- | --- | --- |
| `tickets` | Integrations simulator on the internal network | Fictional ticket API. The first list call returns 429 with `Retry-After: 1`. The first detail call returns 503. |
| `export` | `bridge.py export`, one-shot | Lists ticket IDs through the R06 client, with its checkpoint, budget and retries. Fetches each ticket's detail and writes `inbox/tickets-export.jsonl` plus a request report. |
| `ingest` | `bridge.py ingest`, one-shot | Runs the I06 pipeline on the inbox and refuses an unreconciled run. Writes the assistant corpus for one tenant and ACL scope. |
| `api` | D04 assistant (FastAPI) | Answers by keyword match over the corpus. Records history in PostgreSQL and caches answers in Redis. Published only on `127.0.0.1:18809`. |
| `postgres`, `redis` | Official images, internal only | Query history on a named volume. Redis runs as a disposable cache with persistence turned off. |

`depends_on` orders the start. The API starts only after both jobs complete successfully and both dependencies are healthy. All six services share one image built from `Dockerfile`.

## Interfaces

Each boundary is a file with a declared shape, so each side can be tested without the other.

1. **Client to export.** The R06 paged collector returns the canonical ticket (`id`, `title`, `status`) and nothing else. Detail fields come from `get_ticket`, using a decoder that extends the canonical contract and does not loosen it: `decode_detail`.
2. **Export to ingestion.** `to_source_record` writes the `tickets` source fields declared in `fixtures/contract.json`. Tenant and access come from `fixtures/export-policy.json`, never from guesses. A visibility the policy does not map gets no `acl`, so ingestion quarantines the record.
3. **Ingestion to assistant.** The assistant reads one fact per line and knows nothing about callers. The corpus file is therefore the access boundary. `derive_corpus` keeps only chunks for tenant `alpha` whose ACL includes `support`.

Preserving ACL metadata in the export does not enforce authorisation. Here the boundary is a single-scope corpus. A multi-user extension would need to:

- authenticate each caller;
- filter retrieval by that caller's scope;
- test that a denied caller gets nothing, before showing any result.

## Scenarios the evaluator runs

| Scenario | Expected evidence |
| --- | --- |
| 429 then 503 during export | Exactly one retry for each failure (11 requests in total). The export takes at least the one-second `Retry-After` wait. |
| Malformed record (`updated: "next Tuesday"`) | Quarantined as `invalid_timestamp`. It is not dropped and not repaired. |
| Unmapped visibility (`board-only`) | Quarantined as `missing_required`. No default access is applied. |
| Restricted ticket (`finance`) | Ingested with its ACL, absent from the support corpus, and unanswerable through the API. |
| Reconciliation | 6 read = 4 accepted + 0 duplicate + 2 quarantined, with no failed files. |
| Duplicate export | A redelivered export resumes from the completed list checkpoint with no list calls. The rerun reports 4 duplicates, 0 new and 4 unchanged, and the corpus is unchanged. |
| Database restart | During the outage `/ask` and `/ready` return 503. After the restart, history recorded before the outage is still there. |
| Cache restart | The next ask recomputes (`cache_hit: false`) and returns the same answer. |

## Commands

Your glue first, without Docker:

```bash
uv run --locked pytest -q courses/combined-project/lab/tests --variant starter
```

Then the whole stack. The untouched starter stops before Docker starts:

```bash
uv run --locked --group docker --group integrations python courses/combined-project/verify.py --variant starter
```

The evaluator removes and recreates only the `cc09-combined` project's containers, network and volumes. Evidence is written to `.crash-course-artifacts/cc09/`. Pass `--keep` to leave the stack running, then use `docker compose -f courses/combined-project/compose.yaml logs export ingest` and `curl http://127.0.0.1:18809/history` to inspect it. Remove it afterwards with `docker compose -f courses/combined-project/compose.yaml down --volumes`.

## What to retain

Keep the following:

- your glue diff;
- the first failing output;
- the export and ingestion reports;
- a diagram of the three interfaces;
- a two-minute explanation covering architecture, failure behaviour, tests and limits.

Then add one changed requirement and show which single interface it touches. Good candidates are:

- a second reader scope;
- a new visibility value;
- a page size of three.

Record any help or reference exposure.

## Limits

- Exercised only on macOS arm64 with Docker Desktop (Linux arm64 containers). Linux and Windows/WSL hosts are unverified.
- The simulator, its idempotency store and its checkpoint semantics are local and process-scoped. A restarted ticket service keeps the same snapshot only because its fixture does not change.
- Each `ingest` run publishes a new snapshot with a single writer. Concurrent jobs, durable storage and deleting obsolete chunks from a search index are not handled.
- Retrieval is keyword overlap. No model is called and answer quality is not evaluated.
- Credentials are fixed, local-only demo values. Secrets management, TLS, image provenance, backups and monitoring remain the production proposals from each course's production discussion.
