# Combined project: reference notes

Read this after your attempt.

- `decode_detail` keeps the canonical ticket fields exactly as the R06 decoder validated them. It adds only text detail fields and omits any that are absent. A non-text value raises `ValueError`, which the bridge turns into `LegacyBadResponse`. That marks the ticket as rejected in the export report; nothing is silently skipped.
- `to_source_record` copies the policy ACL list instead of sharing it. It also omits `None` values, so an absent field reaches ingestion as missing and is not stored as a null string. An unmapped visibility leaves `acl` out entirely. The quarantine reason `missing_required` is the observable proof that no default scope was applied.
- `derive_corpus` flattens whitespace because the assistant treats each line as one fact. It removes repeated lines left by chunk overlap. It filters on both tenant and scope, because a shared scope name such as `support` in a second tenant is a different audience.

Alternatives worth defending:

- Fetching details is an N+1 pattern. A provider bulk-detail endpoint, or a list response with the extra fields, removes it. That needs a changed list contract and a new decoder in R04.
- Quarantining unmapped access is stricter than rejecting the whole export. It keeps the other tickets flowing and still produces evidence for the source owner.
- A per-caller filter at query time replaces the single-scope corpus once callers are authenticated. That filter must have a denial test.
