# Adapt a new ticket envelope

This task reuses R-Q20/R-Q24 and objectives R02-A, R06-A/B, and X-02. Allow 20 minutes in the mock. Implement decode_ticket(payload, *, variant). Return exactly the canonical id, title, and status fields for the explicitly selected version. Do not mutate the raw response.

| Variant | Envelope object | Identifier field | Title field | Status field |
| --- | --- | --- | --- | --- |
| a | ticket | ticket_id | title | status |
| b | result | case_id | subject | status |

The top-level value and selected envelope must be objects. The new identifier/title are required nonblank strings. Status remains exactly open or closed. Unknown optional fields are ignored. A supplied old id is accepted only when it equals the new identifier. Reject conflicts, missing fields, wrong types, arrays/null and invalid status as the existing common.LegacyBadResponse with a safe generic message. Never put raw response content in that message. Do not guess a different version or coerce numbers into IDs.

The course common.py is an explicit supplied checkpoint, including the canonical validator and stable error type. You may use it. It is not this task's implementation. The checker exercises only the selected decoder and never retries or calls the network. It does not claim the new decoder has been wired into the entire client.

From the repository root:

```bash
uv run --locked --group integrations python courses/resilient-api-integrations/interview/changed-requirement/check.py --variant a
```

Use --variant b for the alternate provider envelope. Add --candidate with your Python path for a separate file inside this checkout. The untouched starter raises NotImplementedError. Retain original-valid, changed-valid, invalid/conflicting and input-immutability evidence. Discuss how one canonical decoder would be used by both single reads and paginated items without nesting retries.

Do not read solution/exercise.py or [the reviewer key](../mock/reviewer-key.md) until submission. A full client migration or a live service deployment is outside this 20-minute boundary exercise.
