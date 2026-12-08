# I04: scoped identity and deduplication lab

Read [theory](../theory/README.md) or [offline HTML](../theory/lesson.html). This session covers I04-A and I04-B using a supplied normalized-record checkpoint. Allow 90 minutes provisionally, with theory, implementation/debugging, and spoken practice. Personal timing remains deferred. Add actual numbers later using the [measurement instructions](../../../MEASUREMENTS.md).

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

## Return shapes and canonical selection

`identity(record)` returns `(doc_id, revision_id, content_hash)` as three strings. Use the supplied `fingerprint` helper over these exact structures so notebook, tests and terminal output agree:

- Document key: a dictionary with `tenant`, canonical `acl`, and `source` (the source-system value), plus `source_id` when supplied. Otherwise add `fallback` containing normalized title and normalized text in that order.
- Revision key: a list containing document ID, normalized title and content hash in that order.
- Content hash: SHA-256 of normalized text encoded as UTF-8. Normalize titles with Unicode NFC and strip their outer whitespace. A supplied source ID must be a nonempty string. Omit it or use `None` for the fallback.

`deduplicate` returns a dictionary with `documents`, `duplicates`, `review_candidates` and `summary`. Preserve input objects. Retained documents contain the original fields plus `doc_id`, `revision_id`, and `content_hash`. Store normalized text and a sorted distinct ACL. Choose the canonical receipt by sorting document ID, revision ID, source URI, then original zero-based input position. Return retained documents ordered by document ID then revision ID. If identical source URIs tie, canonical receipt metadata may follow input order. The IDs remain stable. This is not a trusted latest-version policy.

Each duplicate mapping contains `input_index`, `source_uri`, `canonical_doc_id`, `canonical_revision_id`, `canonical_source_uri` and `input_metadata`. The last field retains every original field except text, including custom metadata and original ACL order. Metadata on a suppressed receipt must remain recoverable even when it differs from the canonical receipt.

Each review candidate contains `left_revision_id`, `right_revision_id`, `similarity` and `reason` (`content_match` or `near_duplicate`). Compare lowercase Unicode word-token sets using Jaccard similarity; two empty sets score zero unless the exact content hashes match, which scores one. The default threshold is 0.8 and supported thresholds are numeric values from zero to one inclusive. Skip known revisions of the same document and pairs outside the same source/access scope. Candidate ordering has no semantic meaning.

The summary contains `read`, `accepted` and `duplicate` counts. `read == accepted + duplicate`. Validate the whole batch before returning output. The input checkpoint consists of JSON-compatible record dictionaries, including arbitrary JSON-compatible receipt metadata.

## Reproduce a cross-scope failure

Compare `identity` for a support record and its administrator-only or other-tenant counterpart. The supplied text-only starter assigns them the same identity. The fixed implementation must distinguish them. Run the focused boundary test before and after the repair, and preserve the failing fixture as regression evidence.

Then remove ACL from one input. Confirm an explicit `ContractError` prevents output. A default empty list would conceal the missing access contract and could turn unknown scope into an unsafe merge.

## Change the requirement and rerun

Add an audit principal to a fixture record and reverse the principal order in a matching receipt. Equivalent sets should preserve identity. A changed principal membership should remain separate from the support-only record. Add another source export URI for the same revision and verify that lineage grows while the canonical revision count does not.

Reverse all input rows and compare the retained IDs. Start another Python process and compare an ID again. These checks distinguish deterministic persisted identifiers from in-process hashes. Change the title or text under a durable source ID and verify that the document remains the same but its revision changes.

Use [hints](hints.md) before the [reference solution](solution/README.md). Complete the [interview prompts](../interview/questions.md) before reading their [answer key](../interview/answer-key.md).

## Reload Python changes in the notebook

After editing `starter/exercise.py`, restart the notebook kernel and run all cells from the top. An existing `exercise` variable still refers to the previously loaded module until the loading cell runs again. Check the printed selected path before interpreting results. Run the terminal tests with `--variant starter`. Successful notebook execution alone does not complete the independent task.

## Completion and limits

- [ ] Preserve scope/business identity while recognizing repeated revisions.
- [ ] Reconcile nine inputs to seven retained revisions and two duplicate mappings.
- [ ] Preserve source lineage, revision history, and input objects.
- [ ] Produce review-only candidates within permitted boundaries.
- [ ] Reject missing access contracts and demonstrate cross-process stability.
- [ ] Explain fallback-ID update limits and pairwise comparison growth.

No service needs cleanup. Result files and executed notebook copies belong under ignored artifacts. This checkpoint does not implement deletion propagation, latest-version selection, quarantine writing, or bounded-memory deduplication.
