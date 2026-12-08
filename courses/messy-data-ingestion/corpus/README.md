# Fictional ingestion corpus

These files are authored teaching data. Preserve their bytes during experiments. Work on copies under ignored artifacts when changing a source requirement. The ingestion CLI never writes into its input directory.

[contract.json](contract.json) declares the file-to-source mapping, known aliases, ignored fields, required values, source timezone, ACL encoding, minimum content and missing-ID policy. Helpdesk and knowledge sources require durable IDs. Runbooks explicitly permit a content-derived fallback and have declared fictional ownership. Empty or missing ACL is not public access.

| File | Evidence |
| --- | --- |
| [tickets-a.csv](inbox/tickets-a.csv) | Quoted multiline description, separate tenant copy, blank physical line, short row, short content and ambiguous dates |
| [tickets-b.csv](inbox/tickets-b.csv) | Exact duplicate receipt, changed revision and another valid ticket |
| [kb.jsonl](inbox/kb.jsonl) | Valid object, blank line, malformed JSON, array, invalid UTF-8 line, alias conflict, naive time, missing ID and missing ACL |
| [kb-v2.jsonl](inbox/kb-v2.jsonl) | Renamed body field and changed ACL type, rejected by the original contract |
| [runbook.md](inbox/runbook.md) | CRLF, paragraph breaks, headings, trailing spaces and indentation |
| [damaged.csv](inbox/damaged.csv) | Two known records before an unterminated quoted remainder |
| [legacy.csv](inbox/legacy.csv) | Non-UTF-8 bytes, reported before CSV record parsing |
| [scan.pdf](inbox/scan.pdf) | Deliberately unsupported filename, not a PDF extraction exercise |

The reader observes eighteen parsed objects and four record errors, giving 22 known records. Normalisation accepts ten candidates before identity. Deduplication retains nine revisions and one duplicate receipt. The twelve final quarantines combine eight schema/data rejections and four parser errors. Two blank lines and three failed files/remainders remain separate. A damaged unknown remainder is not an invented rejected-record count.

With default 180-character size and 30-character overlap, the reference produces fifteen chunks. [Expected outputs](expected/) exclude operational ingestion timestamps, which may change between runs. Their values were generated from the reference, then checked alongside independent count, scope, coverage, identity and failure assertions. A golden comparison alone is not an independent proof of correctness.

The different [capstone fixture](../capstone/fixtures/inbox/) has seven known records, four accepted revisions, one duplicate and two quarantines. It is public acceptance data. A facilitator can supply an unseen variant for a separate independent attempt.
