# AGENTS.md

Instructions for every agent working in this repository: Claude Code, Codex, OpenCode or any other harness. Each `CLAUDE.md` in the repo is the single line `@AGENTS.md`, so Claude Code reads this same file. Edit `AGENTS.md` only; `npm run check:agent-docs` fails if a `CLAUDE.md` holds anything else.

This file holds the rules that apply everywhere. Each area has its own `AGENTS.md` with the rules for that folder (table under Layout), and [ARCHITECTURE.md](ARCHITECTURE.md) shows how sources become the site. Read the area file before working in an area, including when a script in `site/` touches that area's files.

## Context management

- Every session loads and follows the Caveman skill from the first turn and keeps it on all session. Claude Code: invoke `caveman:caveman` with the Skill tool. Codex and OpenCode: load the installed `caveman` skill or its rule file. If a harness has no such skill, follow its rules anyway: answer first, no ceremony, one idea per sentence, code, paths and errors verbatim.
- The repo has very large Markdown sources and generated content. Read only the file range you need, search before reading, delegate broad searches to subagents, and never dump generated files (`site/content/`, `manifest.json`) into context.
- Caveman applies to chat only. Files, commits, PR bodies and content written to the repo stay in normal prose and follow the style guide.

## Layout

- Root folders mirror the site. `MOVED_PATHS.md` maps every old numbered `00_`–`10_` and `99_` path to its new one; `09_Study_Plans/` is now the local-only `gitignored/Study_Plans/`. Put new material in the folder matching its kind, not its source. Leave `CASE_STUDY_INDEX.md` and `rag-exercise-restructured.html` at the root as they are.

| Folder | What it holds | Area file |
|---|---|---|
| `site/` | The only JS project: Next.js 16 App Router, React 19, Tailwind v4, npm. Run every npm command from here. | [site/AGENTS.md](site/AGENTS.md) |
| `learn/` | Lesson sources for `/learn`, by group, track and module | [learn/AGENTS.md](learn/AGENTS.md) |
| `casebook/` | The 33 casebooks at `/design/<slug>` | [casebook/AGENTS.md](casebook/AGENTS.md) |
| `practice/` | Worksheets, answer keys and the story bank | [practice/AGENTS.md](practice/AGENTS.md) |
| `interview/` | Mock interviews and the final-week review | [interview/AGENTS.md](interview/AGENTS.md) |
| `courses/rag-agents-engineering/` | The RAG & Agents Engineering course, published as the AI Engineering topic | [courses/rag-agents-engineering/AGENTS.md](courses/rag-agents-engineering/AGENTS.md) |
| `courses/staff-ai-system-design/` | The Staff AI System Design course (Learn track T18) | [courses/staff-ai-system-design/AGENTS.md](courses/staff-ai-system-design/AGENTS.md) |
| `archive/` | Files no page uses, and retired lesson sources | [archive/AGENTS.md](archive/AGENTS.md) |

- `crash_courses/` holds drafts for a planned Crash Courses section of courses finished in 5 to 6 days; nothing reads it yet.
- Skills: Claude Code gets the Sourav692 skills from the `sourav-skills` plugin; `.claude/skills/` holds only this repo's own skills (`casebook-content`, `course-content`, `technical-content-review`, `architecture-driven-staff-ai-system-design`). Each has a Codex copy in `.agents/skills/`; after editing one, copy it with `rsync -a --delete .claude/skills/<name>/ .agents/skills/<name>/` (the architecture skill's `templates/repository-tree.md` names its own folder, so leave that line different). Codex skills are npx installs in `.agents/skills/` (tracked in `skills-lock.json`). Update them with `.agents/update-skills.sh`, never `npx skills update`: it re-adds `.claude/skills` symlinks. Add one with `npx skills@latest add <owner/repo> -s <name> -a codex -y`.
- Platform plan: `archive/retired-sources/00_Start_Here/Platform_Blueprint.html` (source brief `.website_spec/reference/website_prompt.md`, local only).

## Commands (from `site/`)

- `npm run sync`: regenerate `site/content/` from root sources. Runs automatically before `dev` and `build`.
- `npm run check:content`: the de facto test suite (no test runner exists). Validates worksheet structure, editorial metadata, internal links, glossary acronyms, placeholders and the agent docs, and runs `check:repo-links`. Run it after any content, `editorial.ts`, `glossary.ts`, sync-script or agent-doc change.
- `npm run lint`, `npx tsc --noEmit` (no typecheck script; `tsconfig.json` excludes `scripts/`).
- Other checks: `check:curriculum` (curriculum model, groups, rounds, redirects, track and module codes, a stale curriculum index), `check:paths` (learning-path hours), `check:bundle` (per-route client JS budgets, after `npm run build`), `check:routes` (`BASE_URL=http://localhost:3307` against `next start -p 3307`), `check:rules`, `check:store` (progress), `check:rag-import`, `check:repo-links` (every GitHub, raw or Colab link into this repo must name a tracked path), `check:agent-docs` and `repo:layout -- --check` (CI fails when a source file sits outside the folder the layout expects).
- The `.ts` scripts run as plain `node` via native TS type-stripping: they need Node 24 (`engines` in `package.json`).
- CI (`.github/workflows/ci.yml`) runs on every pull request to `main` and by hand (`gh workflow run ci.yml`), not on pushes. `course.yml` runs the course tests when `courses/rag-agents-engineering/` changes; `uptime.yml` checks production every 15 minutes. A local, untracked `.git/hooks/pre-push` re-runs sync on each pushed commit in a temporary worktree and blocks the push when the committed snapshot is stale or `check:content` fails. "generated content is out of date" means: run `npm run sync`, commit the snapshot, push again.

## Rules that apply everywhere

- **Generated files are never edited by hand.** `site/content/`, `site/public/fde-last-day-prep/`, `site/public/guides/rag/`, `site/public/diagrams/`, `learn/ai-engineering/`, `learn/ai-system-design/staff-ai-system-design/` and `site/src/lib/curriculum-index.ts` are written by scripts. Edit the source, then run the script. [ARCHITECTURE.md](ARCHITECTURE.md) lists which script writes which.
- **Generated output is committed.** Builds in a shallow clone (Vercel, CI's e2e job) use the committed snapshot, because sync dates each page from git history. Commit a source change before syncing, or its page gets today's date.
- **Ids never change.** Track, tab, scenario and lesson slug ids back URLs and the `fd:v1:*` localStorage progress keys. Labels may change. Track ids are unique site-wide.
- **Company prep is private.** Company packs live only in `gitignored/company-prep/`, which is gitignored. Never commit one, sync one to the site or add the folder to `ALLOWED_ROOTS` in `site/src/lib/repo-paths.ts`. Some clones do not have the folder; do not create a substitute.
- **Third-party and company content needs the owner's yes.** Synced output is committed and deployed publicly. If content is company-specific, references the purchased library in `gitignored/Study_Plans/` (`LIBRARY_MAP.md`, `ROADMAP_7_DAY.md`, the condensed-plan spreadsheet) or derives from third-party material, stop and confirm with the user before wiring it in.
- **A moved or renamed source needs the matching path change** in `site/scripts/*.mjs` or `site/src/lib/curriculum.ts` in the same change. Move files with `repo-layout.mjs` (see [learn/AGENTS.md](learn/AGENTS.md)).
- **All-caps tokens:** one used on 3+ pages goes in `GLOSSARY` or `NOT_ACRONYMS` in `site/src/lib/glossary.ts`, or `check:content` fails.
- **Prose:** content follows the `no-ai-slop` rules and the style guide `.website_spec/reference/2026-09-27-content-architecture-and-editorial-style.md` (local only).

## Website docs (`.website_spec/`)

- Every website-related design doc, spec, audit, plan, task board and QA report lives in `.website_spec/` at the repository root. Put new ones there, never in `site/` or another committed folder. It is gitignored: it exists only in the owner's clone and never reaches CI, Vercel or PRs, so nothing the build or checks need may live there. If it is absent in a clone, report that instead of claiming you updated it.
- Layout: `status/` holds the plans by state, `tasks/` the task boards and cards (`phase-N/`, `backlog/`, one folder per plan), `reference/` the docs whose rules still apply and the finished inputs (style guide, design tokens, Learn UX, canonical homes, consolidation playbook, the site catalogue, the FDE track decisions in `reference/fde/`, the Phase 1 QA report and the original briefs `website_prompt.md`, `prototype_prompt.md`, `curriculum_plan.md` and `module_source_audit.md`); consolidation notes sit in `consolidation/`. Put a new reference doc in `reference/`, a new plan in `status/todo/`. The production plan is `.website_spec/status/in-progress/2026-10-05-production-implementation-plan.md`; its board is `.website_spec/tasks/README.md`.
- Plan status: [`.website_spec/status/README.md`](.website_spec/status/README.md) lists every website plan as Done, In progress, To do or On hold. Read it before starting plan work. When a plan changes state, move its files to the new folder under `status/`, fix the links to them and move its row on the page, in the same task.
- Site catalogue: [Site Topics and Module Catalogue](.website_spec/reference/2026-10-27-site-topics-and-modules.md) and its [HTML companion](.website_spec/reference/2026-10-27-site-topics-and-modules.html). Keep both current in the same task whenever a change affects topics, tracks, modules, lessons, cases, worksheets, revision material, learning paths, glossary coverage, routes or publication status: update entries, links, counts, availability labels and the inventory date against the curriculum and the published manifests after syncing.
- Code comments may point at these files by their `.website_spec/` path. Files moved out of `site/specs/` on 10 October 2026; git history before that commit still has them.

## Planning workflow

- When asked to plan something, write the plan to `.plan/implementation_plan_<slug>.md` (`<slug>` is short kebab-case). Create `.plan/` if missing; it is gitignored.
- Exception: a plan for the website (`site/`) goes to `.website_spec/status/todo/implementation_plan_<slug>.md` (moved to `in-progress/` when work starts, `done/` when its last task merges; list it on the status page), with its cards in `.website_spec/tasks/<slug>/`. Production-plan phases keep using `.website_spec/tasks/` and its board.
- The plan file holds ordered, step-by-step implementation steps only. No task cards, task IDs or task tables in it.
- When work on the plan starts, run the `site-plan-to-tasks` skill on that plan file first. Its cards go to `.plan/tasks/`, or `.website_spec/tasks/<slug>/` for a website plan. Its `check_plan.py` expects task tables, so for a step-only plan skip the script and review the steps by judgment.
- Then build each task on its own branch (see Git and deploy). One task per branch.

## Git and deploy

- The Vercel project is `forward-deployed`; production is https://forwarddeployedprep.com/. Vercel deploys `main` to production on push; other branches get preview URLs. Verify site changes on the preview before merging.
- Never push to `main` directly: work on a branch, open a PR, merge.
- Whenever you fix something, work on a plan or work on a task, first create a new branch from an up-to-date `main`. One task per branch: do not mix unrelated changes or reuse a branch from an earlier task. If you are already on the branch created for this task, keep using it.
- Branch names are `<type>/<short-kebab-description>`, with the type matching the commit prefix: `feat/`, `fix/`, `content/`, `docs/`, `refactor/`, `chore/`. A task from a plan or board puts its ID in the name: `feat/FE-04-search-index`.
- Commit messages use conventional prefixes: `feat:`, `content:`, `fix:`, `docs:`, `refactor:`, `chore:`.
- Uncommitted changes from other work stay out of the task's commits: stage only the task's files.
