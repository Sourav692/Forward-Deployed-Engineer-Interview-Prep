# Learn sources (`learn/`)

Lesson sources for `/learn`, under `learn/<group>/<track>/<module>/`. The repo-wide rules are in the root [AGENTS.md](../AGENTS.md); the Learn pages themselves are built in `site/` ([site/AGENTS.md](../site/AGENTS.md)).

## What feeds the site

- `/learn` lessons come from the files `site/src/lib/curriculum.ts` lists, synced by `site/scripts/learn.mjs`. A file `curriculum.ts` does not list is not published.
- A published lesson whose `<module>/<lesson>` disappears fails sync and `check:content` unless `RENAMED` in `curriculum.ts` maps it.
- Renaming or moving a lesson needs the matching path change in `curriculum.ts` or `site/scripts/*.mjs`.

## Generated folders: never edit

- `learn/ai-engineering/` is vendored from `courses/rag-agents-engineering/` by `npm run import:rag-theory` (`learn/ai-engineering/source.json` names the course commit). Edit the course: see [courses/rag-agents-engineering/AGENTS.md](../courses/rag-agents-engineering/AGENTS.md).
- `learn/ai-system-design/staff-ai-system-design/` is written by `npm run import:sd-course`. Edit the course: see [courses/staff-ai-system-design/AGENTS.md](../courses/staff-ai-system-design/AGENTS.md).

## Consolidated lessons

- Consolidated lessons live in their module folder (method: `.website_spec/reference/2026-10-05-consolidation-playbook.md`, local only). The retired source files stay in the repo as references (`publish: 'excluded'`), under `archive/retired-sources/`.
- `RENAMED` is assembled from one file per track in `site/src/lib/consolidation/tN.ts`; `next.config.ts` turns each entry into a 308 redirect, and `check:curriculum` fails on chains, on values that are not published lessons and on keys that are still published.

## Codes and ids

- Track, tab and slug ids never change (URLs and `fd:v1:*` progress key on them); labels may change.
- Track and module codes are labels, not ids: grouped tracks run `T0`, `T1`… in `LEARN_STAGES` order and each track's modules run `.1`, `.2`… in section order. Adding or moving a track renumbers the codes after it; `check:curriculum` fails on a code out of order.
- After editing `curriculum.ts`, run `node scripts/curriculum-index.ts` from `site/` and commit the result.

## Moving source files

- From `site/`, run `node scripts/repo-layout.mjs --area <area> --apply`. It runs `git mv`, rewrites curriculum paths and the links that cross the move, and appends the table to `MOVED_PATHS.md`.
- Commit the move alone with the trailer `Repo-Layout: move`; without it, every moved page takes the move commit's date (`gitDates` in `learn.mjs`).

## Forward Deployed Engineering track

- Before any change to the FDE lessons (`learn/forward-deployed-engineering/`), read the standing rules and decision log in `.website_spec/reference/fde/decisions.md` (local only). Key rules: lessons stay crisp and never stretch one topic over several lessons; every one of the 604 kit questions stays answered; a teaching lesson with a real on-the-job moment opens with a short composite enterprise scene; teach a topic once and link to its home elsewhere.
- Lessons outside the FDE track fail `check:content` over 2,500 synced words; FDE lessons have no word limit.
