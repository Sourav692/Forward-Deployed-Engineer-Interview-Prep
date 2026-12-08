# Exporter review key

The planted exporter groups only by body fingerprint. It collapses alpha/beta into one output row even though their scoped document identities differ. It also emits an empty ACL and omits revision, source/timestamp and policy evidence. The probe reports one output scope and incomplete metadata, then exits nonzero under --check.

The [reference repair](repair.py) derives chunks for every already validated scoped document using the reviewed chunker. Both scopes remain, with nonempty ACL and complete metadata. Run after your attempt:

```bash
uv run --locked python courses/messy-data-ingestion/interview/code-review/probe.py --candidate courses/messy-data-ingestion/interview/code-review/solution/repair.py --check
```

Expected evidence is two outputs, alpha and beta scopes and metadata_complete=true. Add a regression where a source revision or policy changes, while operational ingestion time alone does not change chunk identity. The repair preserves the declared toy contract. It does not prove external index deletion or production access enforcement.
