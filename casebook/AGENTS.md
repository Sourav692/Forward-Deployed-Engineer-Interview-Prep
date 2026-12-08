# Casebook rules (`casebook/`)

The 33 cases at `/design/<slug>` (module 15) are five-section casebooks: case brief, design walkthrough, technical deep dives, practice and quick review. They are authored here and nowhere else. The repo-wide rules are in the root [AGENTS.md](../AGENTS.md).

## Where a case lives

- `casebook/<slug>/`: edit `casebook.md` (the teaching text) and `case.json` (coverage, aliases, rubric).
- `source.json` and `source-assets/` are the captured original page and its hashed figures; never edit them.
- `reader.html` and `snapshot.json` are generated.
- This folder's `README.md` and `TRACKER.md` describe the rest.

## Workflow

- Use the `casebook-content` skill (`.claude/skills/casebook-content/`; the `.agents/skills/` copy is for Codex, kept identical with `rsync -a --delete`).
- From the repo root: `scripts/finish_case.py <slug>` builds and checks the case into `.casebook-build/<slug>/` (git-ignored), and `scripts/publish.py --slug <slug>` writes the reader snapshot. Then, from `site/`, run `npm run sync` and `npm run check:content`.
- Sync fails if `casebook.md`, `case.json` or `reader.html` no longer match `snapshot.json`.

## Ids and aliases

- Track, order and legacy tab ids come from `site/scripts/casebook-pages.json`, frozen from the retired tabbed pages.
- Saved progress is keyed `trackId/slug`, and the reader counts read state against those tab ids (`main`, `deep-dive`, `cheat-sheet`, `full-pack`…), which `case.json` `aliases` map onto the five sections. Never rename or drop one.
- A new case needs an entry in `casebook-pages.json` (with at least `main`, `deep-dive` and `cheat-sheet` tabs) and matching aliases. The sync fails until the folder and the entry agree.

## Interview view

- A case with a folder in `casebook/<slug>/interview-view/` (four condensed Markdown sections, case brief first, plus `widgets.json`) shows that view at `/design/<slug>`, with a toggle and a "go deeper" link to the full casebook, which moves to `/design/<slug>/full`. Hash links to the old reader's anchors go on to `/full`.
- `site/scripts/casebook-interview.mjs` syncs it into `site/content/casebook-interview/<slug>.json`; the widgets are `site/src/components/InterviewWidget.tsx`. `casebook/interview-view/README.md` has the workflow. Cases without a folder are unchanged.

## Scripts in `site/` that read this folder

- `site/scripts/casebook-rewrites.mjs` and `casebook-interview.mjs` (sync), and `check-casebook-rewrites.mjs` (run by `check:content`).

## Editorial rules

- No Databricks or its products, no case codes (`G01`…), and no executable or private-path HTML: `check-casebook-rewrites.mjs` checks the reader text.
- Source inconsistencies are settled in the casebook and recorded in `case.json`, never pointed out to the reader.
- Case text follows the `no-ai-slop` rules: em dashes at most twice per file, no banned words (leverage, utilize, robust, crucial…), no "not just X but Y", colon reveals, metadiscourse or recap endings.
- Keep bullets, bold row labels and the "Interview Pointer" callouts: they are the cram format.
