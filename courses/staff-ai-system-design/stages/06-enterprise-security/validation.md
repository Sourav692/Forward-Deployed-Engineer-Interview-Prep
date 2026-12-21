# Stage 6 Verification

Scope: five-phase enterprise-security lesson, local signed-claim fixtures and audited retrieval integrated with actual Stage 3 Knowledge. No production identity/security certification or learner mastery is claimed.

Run `python3 10_AI_System_Design/stages/06-enterprise-security/labs/test_security.py`. Ten tests check spoofed headers, signed-payload tampering, issuer/audience/expiry/not-before, rotation and key retirement, cross-tenant citation resolution, revoked documents, membership freshness/epoch, worker capability/audience, audit failure/redaction and scoped provider/secret references. All signing keys are public demonstrations; this envelope is not JWT/OIDC.

Four independent JavaScript cases cover valid identity/current policy, invalid identity and policy age at/beyond the boundary. Static checks cover first/revisit modules, full Markdown/HTML teaching parity, five phases, two answer reveals, three SVGs, links and complete request-step fields. Browser checks all branch/step/case values, Reset/keyboard, reveals, mobile width, print, and offline/no-JavaScript reading without HTTP(S) dependencies. Authoring browser/render prerequisites are not runtime dependencies of the guide/Python slice.

Clean-extraction package checks resolve all declared artifacts and HTML/Markdown links and execute prerequisite/current Python suites sequentially. The bundle excludes credentials, databases, bytecode, render captures and itself.

Unverified: real OIDC/JWT library integration, corporate identity bootstrap/discovery, mTLS, private networking/firewall, RLS, KMS/secret retrieval, global immediate revocation, durable audit service failure modes, adversarial model robustness, load/SLOs, screen-reader usability and learner mastery. Fixture egress is a predicate, not a firewall. Audit proves a local decision boundary, not exactly-once external execution.

Executed result: ten Python tests, four JavaScript cases and 193 Markdown/HTML teaching blocks passed. All walkthrough branches/steps, experiment cases, Reset/keyboard, answer reveals, mobile, print and offline/no-JavaScript checks passed. Render lint found zero failures/warnings with three documented long-document layout exceptions. The completed package passed clean-extraction artifact/link checks and sequential prerequisite/current Python suites.

## Teaching Revision (21 December 2026)

The guide was rewritten for readability. "Preserve the Actual Platform" now opens as the recap of Stages 1 to 5, and the one revisited module (2.1 networking) gets a short reminder with a link back to Stage 1 and what changes now. Each part opens with a short "In this part" list, dense paragraphs became bold-led paragraphs, slash phrases and prose semicolons were removed, jargon (mTLS, RLS) is defined where it first appears, and "Go deeper" lines link to site lessons. Learner-facing bookkeeping prose about coverage records and the package was cut. Outside the "In this part" and "Go deeper" lines, every part is shorter than before (3,494 to 3,329 core words). Every heading, table row, worked number, diagram, checkpoint, interview question, self-test, memory card and exit gate was kept, and the five D3 modules this stage introduces (2.3, 8.3, 13.1, 13.2, 13.3) keep their full teaching on the page.

Executed after the rewrite: `guide.html` was rebuilt with `tools/render_stage.py`; `tools/check_stage.py` passed (226 teaching blocks matched Markdown and HTML); `audit_stage.py --stage 6` passed; all ten Python tests passed. Every site link was checked against the published lesson list, and each target lesson was skimmed for claims that conflict with this stage. The browser checks listed above were not repeated. The stage ZIP was not rebuilt.

An end-of-course review then corrected meaning drift, moved course rules out of Go deeper lines, simplified table cells and aligned shared formats across stages.
