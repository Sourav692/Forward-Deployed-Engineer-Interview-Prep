# Stage 8 Verification

Scope: five-phase evaluation/release lesson, executed deterministic scoring over precomputed outputs and a trusted local release pointer. No model benchmark, production approval or learner mastery is claimed.

Run `python3 10_AI_System_Design/stages/08-evaluation-releases/labs/test_releases.py`. Fourteen tests cover good/slice scores, quality regression, known safety under relaxed aggregate, synthetic latency/cost, missing/duplicate/non-finite coverage, dataset/report binding, stale CAS, sticky eligibility, rollback preserving an actual Stage 7 saved result, constrained shadow policy, telemetry redaction, refusal labels hiding text, weakened gates and canary withdrawal retaining current stable. The JSON dataset and evaluator/gate identities are included.

Five independent JavaScript vectors verify good, wrong-rule, leak, slow and costly fixture scenarios. Static checks cover all assigned first/revisit modules, complete teaching parity, five phases, two reveals, three SVGs, local links and complete request-step data. Browser checks every branch/step/case output, Reset/keyboard, reveals, mobile width, print and offline/no-JavaScript reading without HTTP(S) dependencies.

The complete archive preserves prerequisites, fixtures, transaction helper, local references/licences and all declared artifacts. Clean extraction resolves HTML/Markdown links and executes Python suites sequentially. Authoring render/browser tools are optional to consume the standalone output.

Unverified: real inference/judge evaluation, representative statistical sample/calibration, production gate governance/attestation, control-plane identity, live shadow/canary/rollback deployment, real latency/usage/cost, collectors/dashboard/paging, screen-reader usability and learner mastery. The eight-case rubric cannot establish arbitrary semantic quality, entailment or adversarial robustness. Release control assumes trusted pipeline reports and does not replace runtime access/egress/budget gates.

Executed result: fourteen Python tests, five JavaScript cases and 211 teaching-block parity checks passed. Every walkthrough branch/step, experiment case, Reset/keyboard, answer reveal, mobile, print and offline/no-JavaScript check passed. Render lint found zero failures/warnings with three documented long-document layout exceptions. The clean cumulative archive passed supporting-artifact/link checks and sequential prerequisite/current Python suites.

## Teaching Revision (21 December 2026)

The guide was rewritten for readability. Each part opens with a short "In this part" list, dense paragraphs became short lists and bold lead-ins, slash phrases and prose semicolons were removed, and jargon (slices, release bundle, digest, release gate, nearest-rank p95, model judge, canary, shadow call, compare-and-swap, cardinality) is defined at or before its first use. "Go deeper" lines link to site lessons. The inherited-platform section now recaps what each earlier stage contributes, with links back to the stages of the five revisited modules. Learner-facing bookkeeping sentences (curriculum, coverage, archive) were cut. Curly quotes became straight quotes.

Every heading, table row, worked number, diagram, checkpoint, interview question, recall question and exit gate was kept, and the three first-taught D3 modules keep their full teaching on the page. No part grew outside its "In this part" list and "Go deeper" lines.

Executed after the rewrite: `guide.html` was rebuilt from `guide.md` with `tools/render_stage.py`; `tools/check_stage.py` passed (247 teaching blocks, five phases, coverage, links, three SVGs, complete flow data); `audit_stage.py --stage 8` passed its structural checks; all fourteen Python tests passed. Every site link was checked against the published lesson list. The stage ZIP was not rebuilt.

An end-of-course review then corrected meaning drift, moved course rules out of Go deeper lines, simplified table cells and aligned shared formats across stages.
