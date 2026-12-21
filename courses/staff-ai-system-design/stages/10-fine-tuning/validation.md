# Stage 10 Validation

Executed on 2026-11-02. Content verification is separate from learner mastery. All numerical workloads, scores, rates, costs, timeboxes, and recovery targets are illustrative inputs.

## Executed Checks

- Python 3 standard-library suite: 8 tests passed. Dataset immutability and supplier split/consent checks; scoped job idempotency/conflicts; checkpoint ordering; report identity/count bounds; safety blocking; trusted approver and generation checks; candidate creation without a live route change.
- JavaScript worksheet: four explicit expected cases passed using `node 10_AI_System_Design/tools/test_simulator.cjs 10_AI_System_Design/stages/10-fine-tuning`. No model, cloud, or business work executes.
- `uv run --with markdown python 10_AI_System_Design/tools/check_stage.py 10_AI_System_Design/stages/10-fine-tuning`: 168 teaching blocks match HTML, five phases, mapped first/revisit IDs, three offline SVG diagrams, local links, anchors, answer reveals and complete walkthrough fields passed.
- Browser automation: every branch/step field and worksheet case, direct selection, Previous/Next, Reset, keyboard Enter, answer reveals, 375-pixel layout, print layout, no-JavaScript static teaching and offline reading passed. No HTTP(S) dependency or browser exception occurred.
- Hallmark render review uses the existing Grid document layout and embedded fonts. The first sweep found six wrapping ADR links in Stage 12; those links now stay together. Stages 10 and 11 had zero failures, reflex findings, or warnings. Final Stage 12 render confirmation passed with zero failures, reflex findings, and warnings. Three inherited reading-document layout exceptions apply per guide. In-thread visual review checked the header, reading hierarchy, walkthrough and responsive tables; no independent usability or screen-reader assessment is claimed.
- Repository validation ran from `site/` in the required order: sync, content checks, ESLint, TypeScript, and production build all passed. These stages are standalone learning-workspace artifacts and are not newly published site routes.

## Distribution Check

The stage ZIP preserves workspace-relative paths with this lesson, required predecessor guides/labs, stage state/plan/snapshot, applicable ADRs, curriculum/coverage, embedded-font licences, and existing validation tools. Later stages, caches, databases, credentials, render captures, and archives are excluded. Clean extraction checks every declared artifact, local Markdown/HTML link and HTML anchor, then runs all included Python suites sequentially. The acceptance record sets `clean_package_checked` only after that extraction succeeds; the final archive is rebuilt and verified again with the recorded result. SHA-256 accompanies each ZIP.

Authoring-only HTML generation uses Python's `markdown` package; browser checks use Puppeteer Core and Chrome. Neither is required to read the offline HTML or run its standard-library Python exercises. The JavaScript source is embedded in HTML and its Node worksheet tests are runnable from the package root.

## Teaching Revision (21 December 2026)

The guide was rewritten for readability, with a cut pass first. Each part opens with a short "In this part" list, and dense paragraphs became steps, short lists and bold-led paragraphs. Text that repeated a table or diagram was cut, along with learner-facing bookkeeping sentences, slash phrases and semicolon chains. The job API's status codes became a table, the 60-second card a list, and "Go deeper" lines link to site lessons and a casebook. The opening section is now the "What you need from earlier stages" recap. Revisited modules (4.3, 6.3, 10.1, 10.3, 14.1, 14.2, 16.1) get a short reminder linking back to the stage that first taught them. Spoken answers use straight quotes and only their semicolons changed.

Every heading, table row, worked number, diagram, checkpoint, interview question and exit gate was kept. The first-taught modules keep their teaching on the page: 11.1 (D2) and 14.3 (D2) with mechanism, placement, alternatives, failure, signal and checkpoint or self-test, 11.2 (D1) with its boundaries, and 11.3 (D0) as its six-sentence orientation. No part grew outside its "In this part" and "Go deeper" lines.

Executed after the rewrite: `render_stage.py` rebuilt `guide.html`; `check_stage.py` passed (242 teaching blocks, five phases, coverage, links, three SVGs, complete flow data); `audit_stage.py --stage 10` passed its structural checks; the Python suite passed (8 tests) and the JavaScript worksheet passed its four cases. Every site link was checked against the published lesson list. The stage ZIP was not rebuilt.

An end-of-course review then corrected meaning drift, moved course rules out of Go deeper lines, simplified table cells and aligned shared formats across stages.

## Unchecked Boundaries

Actual training or inference, checkpoint/optimiser/random-state restore, durable jobs/storage, provider budget enforcement, real approval identity, registry attestation, deletion of learned parameters, and Stage 8/9 runtime integration. Prior stage integration/deployment limits remain. Trusted fixture metadata and eligibility booleans stand in for production services; successful local checks do not establish their truth in deployment. Load testing, real identity, security review, screen-reader usability and learner mastery remain unassessed. See the guide and ADR for stopping boundaries and deferred specialisations.
