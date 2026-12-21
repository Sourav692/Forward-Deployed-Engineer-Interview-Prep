# Stage 3 Verification

Scope: five-phase retrieval lesson, offline interactions, and SQLite FTS5/versioned ingestion slice. Production integrations and learner mastery are unassessed. The local atomic metadata/index boundary is distinguished from a real distributed object/search publication.

Run `python3 10_AI_System_Design/stages/03-enterprise-knowledge/labs/test_knowledge.py` from the directory containing the workspace. Ten tests cover scoped relevance/citations, replay, replacement, tombstone ordering, revocation during retrieval, stale/forged hits, partial publication/orphans, immutable conflicts, query syntax, and ingestion through the actual Stage 2 durable job store. Python needs SQLite FTS5 and JSON support; no paid service is used.

Four JavaScript cases verify allowed, revoked, deleted, and stale context. Static parity/coverage/link checks, offline browser branch/step/case checks, Reset/keyboard, answer reveals, mobile width, print, and no-JavaScript reading run before acceptance. Authoring tools and prerequisites are in `tools/`; neither Markdown rendering dependencies nor the browser harness are runtime dependencies of the HTML/Python exercise.

The complete ZIP preserves prerequisite guides/labs, architecture/ADRs, current and per-stage snapshots, curriculum/coverage, and licences. `tools/verify_archive.py` extracts it into a clean directory, resolves artifacts and local links, and runs Python suites sequentially.

Unverified: real source connectors/cursors, PDF/file parsing, object/search services, embeddings/hosted generation, immediate upstream revocation, physical erasure/backups, production identity/TLS, deployment/load/SLOs, screen-reader usability, and model-answer entailment. The citation fixture verifies provenance and authorised context, not model truthfulness. Pass evidence is added only after execution.

Executed result: ten Python tests and four JavaScript cases passed; 193 Markdown teaching blocks matched the offline HTML. Every walkthrough branch/step, simulator case, Reset, keyboard, reveal, mobile, print, and offline/no-JavaScript browser check passed. Render lint reported zero failures/warnings and three retained document-layout exceptions. The clean archive check passed prerequisite and current Python suites and all declared local artifacts/links.

## Teaching Revision (21 December 2026)

The guide was rewritten for readability. Each part opens with an "In this part" list, "Inherit the Real System" became the recap of earlier stages, dense paragraphs became steps and short lists, and terms such as FTS5, embedding, connector, cursor, orphan object, index generation, lexical search, BM25, semantic search and top-k are defined before use. The messaging revisit (4.2) now has an explicit reminder that links back to Stage 2, and document ingestion (8.1) now compares per-passage publication with whole-version publication, using facts already on the page. The 60-second card became a numbered list. Every heading, table row, worked number, diagram, checkpoint, interview question and exit gate was kept.

Executed after the rewrite: `guide.html` was rebuilt with `tools/render_stage.py`; `check_stage.py` passed with 253 teaching blocks; `audit_stage.py --stage 3` passed; all ten lab tests passed. Every site link was checked against the published lesson list, and each linked lesson was skimmed for claims that contradict this stage; where a lesson retries after an unknown outcome or claims an exactly-once effect, the Go deeper line says how this course differs. The stage ZIP was not rebuilt.

An end-of-course review then corrected meaning drift, moved course rules out of Go deeper lines, simplified table cells and aligned shared formats across stages.
