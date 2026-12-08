# Review an unfamiliar exporter

Attempt this after I06. Keep the separate solution and session key closed. The proposed 15-minute review is additional practice outside the initial capstone block unless a facilitator includes it explicitly.

[bad_export.py](bad_export.py) receives canonical documents and prepares index rows. Its fixture contains identical body text in two different tenants with different ACLs. Reproduce the evidence before changing the code:

```bash
uv run --locked python courses/messy-data-ingestion/interview/code-review/probe.py
uv run --locked python courses/messy-data-ingestion/interview/code-review/probe.py --check
```

The check must fail on the planted implementation. Identify the trigger, lost output and access/metadata requirements. Repair the exporter or provide another file exposing prepare_rows. Use `--candidate path/to/your-file.py --check` and keep the original evidence.

Retain a failing regression, repaired output and a two-minute explanation. Extend the regression with changed revision/policy and verify the metadata handoff. Do not treat matching text as business identity or default a missing ACL to public access.

After the attempt, read [the separate key](solution/README.md).
