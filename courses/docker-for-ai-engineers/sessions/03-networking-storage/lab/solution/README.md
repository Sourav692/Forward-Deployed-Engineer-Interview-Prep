# D03 reference solution

Review after an independent attempt.

The reference reads service defaults and explicit environment overrides. The shared application checkpoint loads only the chosen variant. Its query path reads Redis, recomputes on a miss, and records every successful answer in PostgreSQL using parameterized SQL.

The real runtime check compares state before and after database-container recreation, uses a short test TTL for mounted-file staleness, and distinguishes process health from dependency readiness. The source's production limitations remain: per-operation database connections, no migrations, no cache fallback, and no document-version cache key. Connection/query timeouts and the non-root permission drill are additions.

Select the reference explicitly and rebuild before running its containers. Run the lab's same tests with `--variant solution`, then run `runtime.py start --variant solution --ttl 2` and `runtime.py verify`. The reference notebook requires that live solution checkpoint to be running. Stop preserves the named database volume.
