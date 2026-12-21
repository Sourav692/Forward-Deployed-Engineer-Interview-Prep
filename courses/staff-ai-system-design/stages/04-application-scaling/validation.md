# Stage 4 Verification

Scope: educational capacity/caching lesson and local invariants, not deployed scale-out. First-taught coverage is 6.2 at D2 and 12.1 at D3. Revisits apply the changed scale constraint to 1.1, 1.2, 2.2, 7.1, and 8.2 without repeating their full earlier tutorials. Five phases, two intermediate reveals, complete diagrams/static walkthrough, and learner exit gates remain explicit.

Run `python3 10_AI_System_Design/stages/04-application-scaling/labs/test_scaling.py`. Eight Python tests use the actual Stage 1 App and Stage 3 Knowledge code to check shared history/key replay, policy on warm hits, revocation, version changes, deletion, tenant key separation, TTL/LRU/cache bypass, and budget arithmetic. Shared local SQLite objects test correctness, not network replicas or PostgreSQL performance.

Four JavaScript cases model application, database, cache improvement, and provider ceilings. The fixed CPU/query-budget assumptions and unit conversions are documented. Static parity, full branch/step/case browser checks, Reset, keyboard selection, reveals, mobile width, print, and offline/no-JavaScript reading run before acceptance. Authoring tooling is optional for consuming the offline output.

`tools/verify_archive.py` extracts a complete package, resolves HTML/Markdown links and state artifacts, and executes all included Python suites sequentially. Previous-stage snapshots/ADRs and relative links remain available. Caches, databases, render evidence, and archives are excluded from the package.

Unverified: managed DB migration, network load balancing, real replica/process replacement, readiness/connection draining, actual cache stampede controls, autoscaler dynamics, provider/token quotas, deployment/load/p95, identity/TLS, backups, screen-reader usability, and learner mastery. No modelled query budget is labelled a benchmark.

Executed result: eight Python tests and four JavaScript cases passed; 207 teaching blocks matched Markdown/HTML. All walkthrough/case outputs, Reset, keyboard, reveal, mobile, print and offline/no-JavaScript browser checks passed. Render lint finished with zero failures/warnings and three documented long-document exceptions. The clean archive verified supporting links/artifacts and ran the included prior/current Python suites sequentially.

## Teaching Revision (21 December 2026)

The guide was rewritten for readability. "Preserve the Retrieval Contract" now opens as the recap of Stages 1 to 3, with a short note on what changes for each revisited module (1.1, 1.2, 2.2, 7.1, 8.2). Each part opens with a short "In this part" list, dense paragraphs became bold-led paragraphs, steps and lists, slash phrases and prose semicolons were removed, jargon (sticky routing, dual writes, readiness, liveness, RPS, FTS, HPA, cache stampede, single-flight) is defined where it first appears, and "Go deeper" lines link to site lessons. Learner-facing bookkeeping prose about coverage records and the package was cut. Outside the "In this part" and "Go deeper" lines, every part is shorter than before (3,771 to 3,542 core words). Every heading, table row, worked number, diagram, checkpoint, interview question, self-test, memory card and exit gate was kept, and caching (6.2, D2) and scaling (12.1, D3) keep their full teaching on the page.

Executed after the rewrite: `guide.html` was rebuilt with `tools/render_stage.py`; `tools/check_stage.py` passed (252 teaching blocks matched Markdown and HTML); `audit_stage.py --stage 4` passed; all eight Python tests passed. Every site link was checked against the published lesson list, and each target lesson was skimmed for claims that conflict with this stage. The browser checks listed above were not repeated. The stage ZIP was not rebuilt.

An end-of-course review then corrected meaning drift, moved course rules out of Go deeper lines, simplified table cells and aligned shared formats across stages.
