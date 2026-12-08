# I06: separate answer key

Use after attempting the prompts. Award 0 for an incorrect/unsupported answer, 1 for a partial mechanism and 2 for an accurate explanation with evidence and a stated limit. This is session feedback, not final readiness scoring.

## I-Q08

Objectives: I06-A.

Preserve parent document/revision/access/provenance metadata. Fingerprint revision plus complete policy/index/text for chunk identity and hash the slice separately.

Follow-up evidence: Chunk IDs remain stable because operational time is excluded. Source revision or policy changes must create distinct derived identities.

Critical failure: silently losing input, merging access scopes, inventing source meaning or claiming unsupported publication/readiness guarantees. Give partial credit when the mechanism is correct but its evidence or limits are missing.

Remediation: revisit [theory](../theory/README.md) and [lab checks](../lab/README.md), reproduce the boundary and explain the observed result.

Misconception: A chunk only needs text and a document ID, independent of revision or chunking policy.

## I-Q14

Objectives: I06-B.

The planted body-only grouping loses one scoped record. It also drops revision/provenance/timestamps/policy and emits an empty ACL. Preserve each validated scope and all required fields.

Follow-up evidence: Row count alone is insufficient. Assert nonempty correct ACL and full metadata as well as two scopes.

Critical failure: silently losing input, merging access scopes, inventing source meaning or claiming unsupported publication/readiness guarantees. Give partial credit when the mechanism is correct but its evidence or limits are missing.

Remediation: revisit [theory](../theory/README.md) and [lab checks](../lab/README.md), reproduce the boundary and explain the observed result.

Misconception: Two output rows alone prove correct ACLs, provenance and chunk identity.

## I-Q20

Objectives: I06-A/B.

New revision/policy produces different derived IDs. Define upsert/replacement/deletion intent and access scope rather than assuming old chunks disappear. Test the consuming index separately.

Follow-up evidence: Absence does not establish deletion. Require a complete scoped snapshot or explicit deletion contract before emitting destructive intent.

Critical failure: silently losing input, merging access scopes, inventing source meaning or claiming unsupported publication/readiness guarantees. Give partial credit when the mechanism is correct but its evidence or limits are missing.

Remediation: revisit [theory](../theory/README.md) and [lab checks](../lab/README.md), reproduce the boundary and explain the observed result.

Misconception: Absence from a partial export proves that old index entries should be deleted.

## I-Q24

Objectives: I06-A/B.

Focused answer: `policy_id` fingerprints the policy name, `size` and `overlap`, and each `chunk_id` fingerprints the revision, `policy_id`, chunk index and chunk text. Chunk the same document twice with different `size` or `overlap`. Every chunk ID differs, even where a chunk's text is identical, while `doc_id`, `revision_id`, access fields, `source_uri` and offsets remain present and correct. A repeat run with the same policy reproduces identical IDs. Changing only the policy name also changes IDs, which is intended.

Full I06 evidence, kept separately: Verify bounds/coverage/metadata/identity, disjoint counts, source hashes, caller exit status and complete CURRENT publication. Submit a diagram, decision note and explanation.

Follow-up evidence: Old CURRENT remains on failure. A successful rerun preserves content/chunk identity under unchanged source/policy, while operational time may change.

Critical failure: silently losing input, merging access scopes, inventing source meaning or claiming unsupported publication/readiness guarantees. Give partial credit when the mechanism is correct but its evidence or limits are missing.

Remediation: revisit [theory](../theory/README.md) and [lab checks](../lab/README.md), reproduce the boundary and explain the observed result.

Misconception: A successful CLI exit or complete marker alone proves clean data and downstream authorisation.
