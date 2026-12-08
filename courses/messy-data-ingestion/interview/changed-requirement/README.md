# Migrate explicit text and access aliases

This task reuses I-Q11/I-Q22/I-Q24 and objectives I03-B, I04-B, I06-A/B, and X-02. Allow 20 minutes in the mock. A source owner approved the following two independent versions. Implement adapt(record, *, variant) before full canonical validation. The input is a source record object whose other fields are already supplied. Return a deep independent canonical record.

| Variant | Text alias | Access alias | Declared access encoding |
| --- | --- | --- | --- |
| a | body | access_groups | Nonempty list of nonblank principal strings |
| b | content | readers | Pipe-delimited string, trimming whitespace around each principal |

The selected text alias is required and contains nonblank text. Preserve its exact characters. The selected access alias is required. Empty access, empty pipe members, wrong types and missing access raise ValueError. Canonical ACL membership is a sorted distinct list. Principal spelling is case-sensitive. For A, preserve principal characters, including any surrounding whitespace in a nonblank principal. For B, trim surrounding whitespace as explicitly approved. This is a source-specific policy, not a guess for other exports.

If text and its alias both exist, require exact equality. If acl and its alias both exist, require equivalent principal membership after the declared canonicalisation. Reject conflicts. Remove the consumed aliases, set text/acl, and preserve all other fields, including tenant, provenance, timestamps and identity. Never default unknown access to public or merge records by equal text.

The checker supplies validated fictional documents, migrates them into the selected source shape, then passes your output to the explicit reviewed identity/chunk checkpoint from I04/I06. Your own adapter solution is never loaded as a fallback. The adapter does not replace full schema/tenant validation, recompute an inconsistent identity, publish a run, or enforce downstream access. Invalid canonical input still needs the earlier validation stages.

From the repository root:

```bash
uv run --locked python courses/messy-data-ingestion/interview/changed-requirement/check.py --variant a
```

Use --variant b for pipe-delimited readers. Add --candidate for another Python file in this checkout. Keep source bytes/objects unchanged. Demonstrate conflicts, unknown access, unchanged IDs for equivalent canonical data, two separate scopes, and complete inherited chunk metadata. Retain your diff and results. Open [the separate reviewer key](../mock/reviewer-key.md) after submission.
