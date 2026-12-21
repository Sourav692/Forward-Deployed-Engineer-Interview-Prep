# Stage 7 Verification

Scope: five-phase reliability/consistency lesson, local result/outbox/projection fault model and logical circuit breaker. Six D3 modules and mapped revisits are addressed; production failover and learner mastery remain unassessed.

Run `python3 10_AI_System_Design/stages/07-reliability-consistency/labs/test_reliability.py`. Twelve tests cover local atomic rollback, committed replay after a lost response, conflict/tenant scope, lag fallback, duplicate and out-of-order projection, authority/fallback unavailability, durable recreation, circuit cooldown/recovery, failed probes and a locked concurrent single probe. Computed answers are provided fixtures; no test proves exactly-once model generation.

Five independent JavaScript cases select caught-up/lagged history, current authority with/without lag and exhausted budget. Static checks verify full Markdown/HTML teaching parity, assigned first/revisit modules, five phases, two reveals, three SVGs, links and complete request-step fields. Browser checks every branch/step/case output, Reset/keyboard, answer reveals, mobile width, print and offline/no-JavaScript reading without HTTP(S) dependencies.

The cumulative ZIP preserves prerequisite guides/labs, decisions, snapshots, curriculum/coverage and licences. Clean extraction resolves declared artifacts and HTML/Markdown links and executes included Python suites sequentially. Authoring render/browser tooling is not needed to read the offline output or run the Python lab.

Unverified: network replication/partitions, leader election/consensus, real failover/promotion/restore, physical database durability, production circuit behaviour with arbitrary late result generations, hosted provider reconciliation, actual collectors/paging, measured SLOs/tails, screen-reader usability and learner mastery. Replica history is only a data leg and never bypasses current identity/policy/audit. Contiguous watermark assumptions exclude pruning/seed protocols, which are not implemented.

Executed result: twelve Python tests, five JavaScript cases and 245 teaching-block parity checks passed. All branch/step/case, Reset/keyboard, reveal, mobile, print and offline/no-JavaScript browser checks passed. Render lint reported zero failures/unresolved warnings, three documented layout exceptions, and a dismissed numeric warning for the explicitly hypothetical SLO arithmetic. Clean extraction passed declared-artifact/link checks and sequential prerequisite/current Python suites.

## Teaching Revision (21 December 2026)

The guide was rewritten for readability. Each part opens with a short "In this part" list, dense paragraphs became numbered steps, short lists and bold lead-ins, slash phrases and prose semicolons were removed, and jargon (primary, replica, projection, circuit breaker, linearizability, snapshot isolation, two-phase commit, saga, half-open, bulkhead, critical path, error budget, burn rate, runbook, fencing) is defined at or before its first use. "Go deeper" lines link to site lessons and one checked external page (Jepsen consistency models). The inherited-boundaries section now recaps what each earlier stage contributes, with links back to the stages of the seven revisited modules. Learner-facing bookkeeping sentences (curriculum, coverage, archive) were cut. Curly quotes became straight quotes.

Every heading, table row, worked number, diagram, checkpoint, interview question, recall question and exit gate was kept, and the six first-taught D3 modules keep their full teaching on the page. No part grew outside its "In this part" list and "Go deeper" lines.

Executed after the rewrite: `guide.html` was rebuilt from `guide.md` with `tools/render_stage.py` (the current renderer also changes some SVG layout compared with the older render); `tools/check_stage.py` passed (292 teaching blocks, five phases, coverage, links, three SVGs, complete flow data); `audit_stage.py --stage 7` passed its structural checks; all twelve Python tests passed. Every site link was checked against the published lesson list. The stage ZIP was not rebuilt.

An end-of-course review then corrected meaning drift, moved course rules out of Go deeper lines, simplified table cells and aligned shared formats across stages.
