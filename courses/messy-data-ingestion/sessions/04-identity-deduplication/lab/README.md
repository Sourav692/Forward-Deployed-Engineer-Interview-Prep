# I04: scoped identity and deduplication lab

Read [theory](../theory/README.md) or [offline HTML](../theory/lesson.html). This pilot covers I04-A and I04-B using a supplied normalized-record checkpoint. Allow 90 minutes provisionally, with theory, implementation/debugging, and spoken practice. CC-04 will measure learner timing.

Run commands from the repository root with the shared environment. This session uses Python's standard library in addition to the root notebook/test tools.

```bash
uv sync --locked
uv run --locked pytest -q courses/messy-data-ingestion/sessions/04-identity-deduplication/lab/tests --variant starter -m smoke
uv run --locked python courses/messy-data-ingestion/sessions/04-identity-deduplication/lab/run.py --variant starter
```

The untouched starter preserves all nine inputs and does no deduplication. Its identity function uses text alone, which is intentionally inadequate. `walkthrough.ipynb` inspects tenant, ACL, business ID, revision, and source-location differences before implementing the fix. The fixture is fictional and contains two repeated receipts, one changed revision, different business IDs with matching text, and separate access scopes.

## Build the scoped identity first

Inspect the supplied `scope`, `normalize_text`, and `fingerprint` helpers. Trace the first record's source system, durable ID, tenant, and principal set into the document key. Keep the text fingerprint separate, then derive the revision from the document key and normalized title/text. This is the guided build before the independent duplicate-report task.

```bash
uv run --locked pytest -q courses/messy-data-ingestion/sessions/04-identity-deduplication/lab/tests --variant starter -k tenant_acl_source
```

Make the boundary case pass without changing the fixture. Explain why changing a principal's membership differs from reordering the same principal set. Then work on the duplicate, lineage, and review outputs using the full contract below.

## Implement duplicate handling independently

Complete `identity` and `deduplicate` in `starter/exercise.py`. The supplied normalization, serialization helper, and strict scope validator are the earlier checkpoint. Call the scope validator rather than assuming missing access metadata is public.

For a durable source ID, derive document identity from source system, tenant, canonical principal set, and source ID. Without a source ID, derive a declared fallback from source/scope, normalized title, and text. Derive content hash from normalized text, and revision ID from document ID, normalized title, and content hash. Timestamps alone do not change identity under this policy.

Retain every distinct revision. Merge only identical revision identities. Preserve a mapping from each duplicate receipt to its canonical document/revision/source location, with the original receipt's available metadata. Produce review candidates for sufficiently similar records in the same source/access scope. Different business IDs with equal text remain separate and receive a content-match candidate. Use token-set Jaccard similarity with the declared threshold for other review candidates, and never delete a candidate automatically.

The input checkpoint requires explicit nonempty tenant, principal list, usable text, source system, and source URI. Missing or empty ACL fails the batch before output. This session does not silently quarantine bad rows; I05 implements that separate policy.

```bash
uv run --locked pytest -q courses/messy-data-ingestion/sessions/04-identity-deduplication/lab/tests --variant starter
uv run --locked python courses/messy-data-ingestion/sessions/04-identity-deduplication/lab/run.py --variant starter --output .crash-course-artifacts/deduplication/result.json
```

The reference has 16 checks including smoke. Expected fixture counts are read 9, accepted revisions 7, and duplicate receipts 2. Review candidates are retained records, not another disjoint terminal count. Inspect their pairs and access metadata rather than treating a score as permission to merge.

## Reproduce a cross-scope failure

Compare `identity` for a support record and its administrator-only or other-tenant counterpart. The supplied text-only starter assigns them the same identity. The fixed implementation must distinguish them. Run the focused boundary test before and after the repair, and preserve the failing fixture as regression evidence.

Then remove ACL from one input. Confirm an explicit `ContractError` prevents output. A default empty list would conceal the missing access contract and could turn unknown scope into an unsafe merge.

## Change the requirement and rerun

Add an audit principal to a fixture record and reverse the principal order in a matching receipt. Equivalent sets should preserve identity. A changed principal membership should remain separate from the support-only record. Add another source export URI for the same revision and verify that lineage grows while the canonical revision count does not.

Reverse all input rows and compare the retained IDs. Start another Python process and compare an ID again. These checks distinguish deterministic persisted identifiers from in-process hashes. Change the title or text under a durable source ID and verify that the document remains the same but its revision changes.

Use [hints](hints.md) before the [reference solution](solution/README.md). Complete the [interview prompts](../interview/questions.md) before reading their [answer key](../interview/answer-key.md).

## Completion and limits

- [ ] Preserve scope/business identity while recognizing repeated revisions.
- [ ] Reconcile nine inputs to seven retained revisions and two duplicate mappings.
- [ ] Preserve source lineage, revision history, and input objects.
- [ ] Produce review-only candidates within permitted boundaries.
- [ ] Reject missing access contracts and demonstrate cross-process stability.
- [ ] Explain fallback-ID update limits and pairwise comparison growth.

No service needs cleanup. Result files and executed notebook copies belong under ignored artifacts. This checkpoint does not implement deletion propagation, latest-version selection, quarantine writing, or bounded-memory deduplication.
