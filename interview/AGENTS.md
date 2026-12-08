# Interview sources (`interview/`)

The mock interviews (`mock-interviews/`) and the final-week review (`final-week/`). The repo-wide rules are in the root [AGENTS.md](../AGENTS.md).

## What feeds the site

- These files are lessons of the `interview-practice` track in `site/src/lib/curriculum.ts`. They publish at `/interview/<module>/<lesson>`, not under `/learn`; `site/src/lib/curriculum-href.ts` (`AREA_TRACKS`) decides the URL.
- Every interview page belongs to exactly one round in `INTERVIEW_ROUNDS` (`site/src/lib/curriculum.ts`): add a new page's slug there. `check:curriculum` fails on an unknown or unpublished slug and on a mock interview that is in no round.
- The round pages list content by slug and copy none of it. The round rules are in "Site structure (groups)" in [site/AGENTS.md](../site/AGENTS.md).
- Renaming a file needs the matching path change in `curriculum.ts`, and a `RENAMED` entry if the lesson was published.
