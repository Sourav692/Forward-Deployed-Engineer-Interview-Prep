# Sources and declared course contracts

The original [six-day integrations outline](../../crash_courses/resilient_integrations_crash_course.html) is preserved. R01 through R06 expand its six sessions, incomplete client/backoff fragments, quick reference, typed outcomes and safety caveats. Its 60 to 90-minute suggested days remain provisional 90-minute study blocks here. The root environment uses Python 3.12 and the integrations group in the committed uv lock.

Primary references checked 8 December 2026 include [HTTP semantics](https://www.rfc-editor.org/rfc/rfc9110.html), [HTTPX clients](https://www.python-httpx.org/advanced/clients/), [timeout phases](https://www.python-httpx.org/advanced/timeouts/), [transport testing](https://www.python-httpx.org/advanced/transports/) and [Python replacement behavior](https://docs.python.org/3.12/library/os.html#os.replace). Library signatures were also exercised against the installed locked HTTPX version.

Auth reasons, five-ticket immutable snapshots, page-size-independent cursors, scoped JSON checkpoints, payload/key conflict behavior, version-two field mapping, notebooks, diagnostic sentinel tests and interview exercises are authored additions. They demonstrate explicit teaching contracts. HTTP itself does not give POST a durable idempotency-key guarantee. The simulator's in-memory state disappears on restart.

The synchronous budget bounds scheduling and rejects late results. It does not forcibly cancel every in-flight call. Atomic local checkpoint replacement covers a single writer and process interruption, not power-loss durability or distributed transactions. Diagnostic request IDs must be chosen as non-secret values. Local sleeping does not coordinate shared quotas across workers.
