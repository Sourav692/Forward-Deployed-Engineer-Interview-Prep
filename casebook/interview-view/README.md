# Casebook interview view

Condensed, interview-prep versions of the casebooks. A case with a folder here is served at `/design/<slug>` as its interview view; its full casebook (from `Casebook_Rewrites/<slug>/`) moves to `/design/<slug>/full`. Cases without a folder keep the full casebook at `/design/<slug>`.

Each case folder holds:

- `case-brief.md`, `walkthrough.md`, `deep-dives.md`, `quick-review.md`: the four condensed sections, shown as tabs in that order. The case brief opens first. Bullets, tables, definitions and lines to say aloud. Every number, table row, caveat and interviewer question from the full casebook is kept.
- `widgets.json`: data for the interactive diagrams (`flow`, `sequence` or `flashcards`): one each for the walkthrough, deep dives and quick review. The case brief has none unless a case needs one. A section places its diagram with a `<!-- DIAGRAM:<key> START -->` … `<!-- DIAGRAM:<key> END -->` block; the block's Mermaid or note is the offline fallback.

Workflow (the `casebook-interview-view` skill describes the format in full):

1. Write the four Markdown files and `widgets.json` from the case's `casebook.md`. Never edit the full casebook for this.
2. `python3 build_interview_html.py <slug>` builds standalone HTML pages for review (not committed).
3. `python3 check_interview.py <slug>` checks heading coverage, numbers, table rows and the widgets in a browser.
4. Update `tracker.json`.
5. From `site/`: `npm run sync` (writes `content/casebook-interview/<slug>.json` via `scripts/casebook-interview.mjs`), then `npm run check:content`.
