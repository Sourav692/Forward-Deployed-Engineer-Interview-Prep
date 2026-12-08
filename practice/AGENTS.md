# Practice sources (`practice/`)

Worksheets, answer keys and the story bank. The repo-wide rules are in the root [AGENTS.md](../AGENTS.md).

## What feeds the site

- `practice/discovery/` and `practice/system-design/` feed module 01; `practice/behavioural/` (worksheets and the story bank) feeds module 14.
- They are synced by the `MODULES` array in `site/scripts/sync-content.mjs`. Renaming a file or folder needs the matching path change there.

## Worksheet format

- File names: `NN_snake_name.md`, with its answer key `NN_snake_name_answer_key.md`.
- Sections are `## N. Title`. No frontmatter.
- Fillable regions are inferred from emptiness: an empty table cell, a bare `-` bullet, or `Label:` with nothing after it. Do not put placeholder text in a region meant to be filled.
- Metadata lives in `site/src/lib/editorial.ts`, and each worksheet track needs an `EXPECTATIONS[trackId]` entry in `site/scripts/check-parse.ts`.
- A new worksheet track follows "Adding a module, track or scenario" in [site/AGENTS.md](../site/AGENTS.md).
- Check with `npm run sync && npm run check:content` from `site/`.
