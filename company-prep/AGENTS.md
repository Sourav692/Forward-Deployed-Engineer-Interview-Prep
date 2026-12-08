# Company prep (`company-prep/`)

Company-specific interview packs. Only Blitzy exists. The repo-wide rules are in the root [AGENTS.md](../AGENTS.md).

## Blitzy / module 16

- Module 16 (Blitzy) is unpublished: `COMPANY_PREP_PUBLISHED = false` in `site/scripts/sync-content.mjs` and `status: 'planned'` in `site/src/lib/registry.ts`. `/modules/16-company-oriented-prep/*` 307s to `/company-prep`.
- `company-prep/blitzy/` stays committed as the canonical source. To republish, flip both switches back, run `npm run sync`, and list the packs on `/company-prep`.
- `site/scripts/company-prep.mjs` reads `company-prep/blitzy/` when available. With publishing on, clones without it keep the committed company-prep snapshot so Vercel builds still succeed. Do not create a substitute source folder.
- `company-prep/blitzy/01_Code_Review_Bug_Drills.md` is the source of truth; the `.ipynb` is a derived practice copy. Sync reads only the `.md`.

## Rules

- Company-specific content is deployed publicly once synced: confirm with the owner before wiring any new pack in.
