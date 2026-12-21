# Staff AI System Design course (`courses/staff-ai-system-design/`)

The course behind Learn track T18 (`staff-ai-system-design`, in the AI System Design group), moved here from `10_AI_System_Design/` on 6 December 2026. The repo-wide rules are in the root [AGENTS.md](../../AGENTS.md).

## What to edit

- Stage guides `stages/NN-<stage>/guide.md` and their `guide.html`, the Python labs, and the ADRs in `architecture/decisions/`.
- The course's own tooling, index and stage ZIPs (`dist/`, `tools/`, `progress/`) stay offline; the site does not use them.
- Use the `architecture-driven-staff-ai-system-design` skill for stage work; its `audit_stage.py` checks a stage.

## How it reaches the site

- From `site/`, `npm run import:sd-course` (`scripts/sd-course-import.mjs`) splits each guide's five `## N.` parts into lessons in `learn/ai-system-design/staff-ai-system-design/<module>/<lesson>.md`. `SD_COURSE_PAGES` in `site/src/lib/sd-course.ts` maps each to the file name the import builds. Each part stays one lesson whatever its length: T18 is exempt from the site's 2,500-word page limit (owner decision, 21 December 2026).
- It cuts each `guide.html`'s interactive blocks into `site/public/labs/system-design/`, and adds a "Run the code lab" section: Python only, with GitHub links to `labs/*.py` and the repo-root `test_*.py -v` command; no ZIPs, Codespaces or JavaScript.
- Each ADR becomes a lesson of the track's last module, Architecture decision records (T18.14), and links to an ADR point there.
- The import maps the course's own numbering to site codes ("Stage N" becomes T18.(N+1), topic codes and D0 to D3 depth tags become words), and cuts links to the course's bookkeeping files (stage plan, state, validation, progress maps).
- It appends each lesson's Key Takeaways from `site/sd-course-pages/key-takeaways.md`, a site-side file edited there; the import fails on a lesson without an entry.
- The track, modules and lessons are `site/src/lib/sd-course.ts`; the import fails unless every generated file is a lesson there under the same title.
- Never edit the generated copies in `learn/` or `site/public/labs/system-design/`.

## Refresh

1. Commit the course change.
2. From `site/`: `npm run import:sd-course`, `npm run sync`, `npm run check:content`.
3. Commit the lessons, labs and diagrams in the same PR as the course change.

The import fails on uncommitted course changes, a broken link or anchor or a placeholder, and a second run gives no diff. `check:content` allows GitHub links into `courses/staff-ai-system-design/` only.
