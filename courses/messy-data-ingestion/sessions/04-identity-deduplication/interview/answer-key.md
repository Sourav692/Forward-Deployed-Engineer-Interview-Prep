# I04 session answer key

Keep this closed during the attempt. For each prompt, score 0 for an incorrect or unsupported answer, 1 for a partial mechanism, and 2 for an accurate answer tied to evidence and a stated limit. This is session feedback, not the final course readiness rubric.

## I-Q05

A durable scoped key stays attached to the business record. Title/text changes create another revision, while timestamp-only changes do not under this explicit policy. The content hash describes normalized text and cannot replace the business key.

Transfer evidence: Title changes revision ID but leaves document ID and text hash unchanged. Timestamp-only changes none under the declared policy.

Remediation: Compare each identity tuple component separately.

Misconception: A content hash is a durable business ID and timestamp-only changes always create revisions.

## I-Q12

A text-only ID conflates content equality with identity. Keep tenant, principal membership, source, and durable business ID in the document key. Reject unknown ACL and use separate fixtures proving each boundary.

Transfer evidence: No. The new identity prevents merging across the scopes. Downstream replacement/removal must handle obsolete entries and authorization.

Remediation: Revisit access propagation limits. Do not claim hashing enforces access.

Misconception: Text equality is sufficient to merge records across tenant and principal boundaries.

## I-Q18

The pilot retains all distinct revisions rather than inferring latest from input order. A content-derived fallback is stable for unchanged notes but cannot establish continuity after edits. Similarity generates review evidence within the permitted scope, never automatic authorization to merge.

Transfer evidence: Yes. The input-position tie-break can choose a different canonical receipt. IDs remain stable and the duplicate mapping must retain the other receipt’s metadata. No latest-version claim follows.

Remediation: Distinguish stable business/revision IDs from canonical receipt selection.

Misconception: Input order or similarity proves which business revision is latest or safe to delete.

## I-Q23

Use a sorted distinct principal set for equality, retain membership differences, and preserve the duplicate receipt location and metadata in a mapping to canonical IDs. Verify reruns, a reversed input order, and another Python process.

Transfer evidence: One additional duplicate receipt leaves the canonical revision count unchanged. Inspect canonical plus duplicate metadata, use distinct source URIs to control selection, and test nested deep-copy independence.

Remediation: Create a fresh two-receipt fixture, compare counts/IDs, then mutate only returned metadata.

Misconception: ACL ordering and ACL membership are the same distinction for scope identity.
