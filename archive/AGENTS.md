# Archive (`archive/`)

Files no site page uses, kept under their old paths. The repo-wide rules are in the root [AGENTS.md](../AGENTS.md).

## What is here and why

- `retired-sources/`: lesson sources retired by consolidation. `site/src/lib/curriculum.ts` still lists them with `publish: 'excluded'`, pages link into them, and `site/scripts/repo-layout.mjs` moves retired files here. Do not delete or move them without updating `curriculum.ts`.
- `08_Company_Specific_Prep/OpenAI_*`: the OpenAI packs, named as `source:` entries in `curriculum.ts` and cited by `site/src/lib/paths.ts` and `CASE_STUDY_INDEX.md`.
- `06_Coding_Round_Prep/`: the coding problems and the AI-assisted coding-round kit.
- `01_Concept_Tutorials/`: three items with no copy elsewhere (a technical-interview chapter, an interview Q&A log and the multi-agent platform diagram sources).

## Rules

- Nothing here is synced: `learn.mjs` never reads `archive/`. Some files reference the purchased library in `09_Study_Plans/` (`LIBRARY_MAP.md`, `ROADMAP_7_DAY.md`, the condensed-plan spreadsheet); strip those references before wiring any of them into the public site.
- Do not add third-party PDFs or other material the repo has no right to share: the repo is public.
- Before deleting a file, `git grep` for its path outside `archive/` and run `check:content`, `check:curriculum` and `repo:layout -- --check` from `site/`.
