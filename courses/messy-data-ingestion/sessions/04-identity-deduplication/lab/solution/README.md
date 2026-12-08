# I04 reference solution

Review after an independent attempt.

The reference derives scoped document IDs, then title/text revision IDs, and retains every distinct revision. Deterministic JSON serialization and SHA-256 keep persisted IDs stable across processes. Canonical receipt selection is ordered by document/revision/source location, and duplicate mappings retain their original metadata.

The nine-record fixture yields seven retained revisions and two duplicate receipts. Equal text under a different business ID remains a separate record and can become a content-match review candidate. Similarity candidates never merge records automatically or cross the source/access boundary. Missing ACL fails the validated-input checkpoint rather than assuming public access.

Run the same test path with `--variant solution` and inspect `lab/run.py --variant solution`. The notebook imports that same module. This in-memory pairwise implementation does not establish bounded memory, current-version selection, deletion propagation, or durable quarantine output.
