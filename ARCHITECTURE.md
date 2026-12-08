# Architecture

How the repository's sources become forwarddeployedprep.com. The rules for each area are in that area's `AGENTS.md`; this file shows how the pieces connect.

```
root sources                     scripts (run from site/)              output (committed)
-------------------------------  ------------------------------------  ------------------------------------
courses/rag-agents-engineering/  import:rag-theory, export script  ->  learn/ai-engineering/, rag-tracks.ts,
                                                                       public/labs/rag/, public/guides/rag/
courses/staff-ai-system-design/  import:sd-course                  ->  learn/ai-system-design/staff-ai-system-design/,
                                                                       public/labs/system-design/
learn/, practice/, interview/,   sync (sync-content.mjs, learn.mjs, -> site/content/ (+ manifest.json),
casebook/, company-prep/         casebook and company-prep syncs)      public/diagrams/, public/fde-last-day-prep/
site/src/lib/curriculum.ts       curriculum-index.ts (prebuild)    ->  site/src/lib/curriculum-index.ts
site/content/ + site/src/        next build                        ->  Vercel deployment
```

## Stages

1. **Course imports.** The two courses are edited in `courses/`. Their imports copy lesson pages into `learn/` and labs, figures and interview guides into `site/public/`. Both are deterministic: an unchanged course gives no diff. Commit the course change first, because the import and the sync date pages from git.
2. **Sync.** `npm run sync` (runs before `dev` and `build`) deletes and rewrites `site/content/` from the root sources. `learn.mjs` reads only the files `curriculum.ts` lists, from an allow-list of root folders that never includes `archive/` or `09_Study_Plans/`. It rewrites repo links, strips scripts, iframes, styles and `on*=` attributes, and draws Mermaid fences to static SVG with Playwright Chromium.
3. **Build.** Next.js 16 builds the site from `site/content/` and `site/src/`; most pages are prerendered. Client code imports `curriculum-index.ts`, never `curriculum.ts`, to stay inside the bundle budgets.
4. **Deploy.** Vercel builds `main` for production and every other branch for a preview. Vercel clones shallowly, so it uses the committed snapshot instead of syncing again.

## The data model

- `site/src/lib/curriculum.ts`: every Learn and Interview track, module and lesson, each lesson's source path and publish state, and `INTERVIEW_ROUNDS`. `RENAMED` (built from `site/src/lib/consolidation/tN.ts`) turns retired lessons into 308 redirects in `next.config.ts`.
- `site/src/lib/learn-stages.ts`: the nine Learn topic groups. Navigation only.
- `site/src/lib/rag-tracks.ts` and `site/src/lib/sd-course.ts`: the two courses' tracks, generated from or checked against the course folders.
- `site/src/lib/registry.ts` and `site/src/lib/editorial.ts`: modules, tracks, tabs and their metadata. The `.mjs` sync scripts import `editorial.ts` and `glossary.ts`, so those two have no runtime imports.
- Progress lives in the browser's localStorage under `fd:v1:*`, keyed by track, tab and slug ids. That is why ids never change.

## Where the checks run

- Check scripts: `site/scripts/check-*.ts|mjs` and `repo-layout.mjs`, each an npm script in `site/package.json`.
- CI: `.github/workflows/ci.yml` on every PR to `main` (Verify site: import, sync, snapshot freshness, then the content, rules, import, store, curriculum, paths, layout and lint checks; then build, bundle budgets, routes and Playwright E2E tests in `site/e2e/`). `course.yml` runs the course's pytest suite. `uptime.yml` pings production.
- Locally: the untracked `.git/hooks/pre-push` re-syncs each pushed commit and runs `check:content`.
- Skill scripts check their own outputs: `check-guide.mjs` (interview guides), `finish_case.py` and `publish.py` (casebooks), `audit_stage.py` (Staff course stages).
