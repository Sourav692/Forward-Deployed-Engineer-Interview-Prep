<!-- BEGIN:nextjs-agent-rules -->

## This is NOT the Next.js you know

This version has breaking changes — APIs, conventions, and file structure may all differ from your training data. Read the relevant guide in `node_modules/next/dist/docs/` (resolved from this file's directory; in monorepos the `next` package may not be visible from the repo root) before writing any code. Heed deprecation notices.

This block is written and re-added by `next dev` — verify at `node_modules/next/dist/server/lib/generate-agent-files.js`. Removing it from a diff only re-creates the uncommitted change; committing it with your work keeps the tree clean.

<!-- END:nextjs-agent-rules -->

# Site rules (`site/`)

Rules for the Next.js app. The repo-wide rules are in the root [AGENTS.md](../AGENTS.md); how sync and the build fit together is in [ARCHITECTURE.md](../ARCHITECTURE.md).

## Next.js 16

- Next 16 APIs may differ from training data. Read `node_modules/next/dist/docs/` before using a Next API (see the block above).
- Browser code imports `src/lib/curriculum-index.ts`, never `curriculum.ts`: a client module that imports the full curriculum ships all of it on every page and breaks the bundle budgets. The index is generated: after editing `curriculum.ts`, run `node scripts/curriculum-index.ts` and commit the result (`prebuild` regenerates it; `check:curriculum` fails when it is stale).
- `src/lib/editorial.ts` and `glossary.ts` are imported by the `.mjs` sync scripts: keep them free of runtime imports.

## Deployment

- Active Vercel project: `forward-deployed`. Production: https://forwarddeployedprep.com/ (`www.forwarddeployedprep.com`, https://fdeprep.vercel.app/ and https://forward-deployed-sigma.vercel.app/ redirect to it). The former `site` project and `site-sourav-dbx.vercel.app` deployment were deleted.

## Site structure (groups)

The site is meant to be the single place for AI Engineering and Forward Deployed Engineering preparation. It is organised on two axes, decided on 30 October 2026. Plan: `.website_spec/status/on-hold/implementation_plan_site-groups-and-structure.md`. Research: `.website_spec/reference/2026-10-30-platform-review-and-site-groups.html`.

- **Learn by topic.** Learn tracks sit in nine topic groups, in this order:
  1. Start here
  2. AI Engineering
  3. Production AI Engineering (the `production-ai` track, T16, moved out of AI Engineering on 8 November 2026; its planned modules are Coming soon scaffolds)
  4. Harness Engineering
  5. Inference Engineering
  6. AI System Design
  7. Forward Deployed Engineering
  8. Coding
  9. Career
- **Groups are navigation only.** They are defined in `LEARN_STAGES` (`src/lib/learn-stages.ts`), and track ids, URLs and progress never depend on them. Every Learn track sits in exactly one group (`check:curriculum` enforces it).
- **Group cards and pages.**
  - `/learn` shows the nine groups as square, bordered cards (`components/learn/GroupCard.tsx`, `cb-group-card` in `editorial.css`). A card shows the group's number, title, summary, track count, hours and progress. It does not list track names.
  - A live group's card is one link to its page at `/learn/topics/<group>`, which lists its tracks with the requirement and progress filters.
  - A group with no tracks yet is a Coming soon card (dashed border, second paper). It shows its `planned` topics, has no link and no page (its URL is a 404), and stays out of the sitemap. Never promise a date.
  - Breadcrumbs on Learn track, module and lesson pages run Learn, group, track (`groupTrail` and `trackTrail` in `src/lib/learn.ts`).
  - No track may use the slug `topics`.
- **Interview by round.** The interview area follows the rounds of a real loop: recruiter screen, coding, AI-assisted coding, AI system design, decomposition or case study, customer scenario, behavioural, demo or take-home.
  - The rounds are `INTERVIEW_ROUNDS` in `src/lib/curriculum.ts`. Each lists, by slug, what it tests, the Learn modules to study, practice lessons in titled groups and its mock interviews; the page copies no content.
  - `/interview` shows the rounds as `cb-group-card` cards, the same piece as the Learn groups, then the final week. A live round opens `/interview/rounds/<round>` (helpers in `src/lib/interview-rounds.ts`). A round with no content sets `planned`: a Coming soon card with no link and no page.
  - A new interview page belongs to one round: add its slug there. `check:curriculum` fails on an unknown or unpublished slug and on a mock interview that is in no round.
  - The five old topic hubs became rounds. `/interview/hubs/<hub>` 308s to its round (`src/lib/redirects.ts`). No interview module may use the slug `rounds` or `hubs`.
- **Placing new content.** A new track goes in the group for its discipline. Behavioural, portfolio, resume and negotiation material goes in Career, not Forward Deployed Engineering. AI System Design stays in Learn.
- **Overlaps.** Before adding a Harness Engineering lesson, check the `agentic-systems` modules "Context and memory" and "Reliable workflows and coordination". Before adding an Inference Engineering lesson, check the `production-ai` module "Operations and performance". Give each topic one canonical home and cross-link from the other, so no topic is taught twice.
- **Out of scope:** ML research, classical data science, computer vision and diffusion, and classic MLOps.

## Interview and Company Prep areas

- The interview practice track (`interview-practice`: worksheets, mock interviews, final week) is not listed under `/learn`. Its pages live at `/interview/<module>/<lesson>`; `src/lib/curriculum-href.ts` (`AREA_TRACKS`) decides the URL and `next.config.ts` 308s the old `/learn/interview-practice/*` URLs. Track id and progress keys are unchanged.
- Company Prep lives at `/company-prep`, currently an empty "coming soon" page. It is left out of the nav, the homepage and the sitemap; the route stays so old module 16 URLs keep redirecting to it. The packs are private, in the gitignored `gitignored/company-prep/`: keep `COMPANY_PREP_PUBLISHED = false` in `scripts/sync-content.mjs`.

## Page layout (whole site)

Every page follows one layout, decided on 30 October 2026 after the casebook trial: a wide page with an Inter body, like a course site. Keep new pages and areas on it. Do not add per-area widths or fonts.

- **Shell.** The header, `<main id="main">` and footer cap at 90rem (`max-w-[90rem]` in `src/app/layout.tsx`) and centre, so the gutters grow on wider screens.
- **Fonts.**
  - Body text is Inter everywhere: the body rule in `src/app/globals.css` uses `--font-body`, which names `var(--font-inter)`.
  - Never use `var(--font-sans)` for this: Tailwind inlines it, so it is empty at runtime and the text falls back to the system font.
  - The condensed display face (Bricolage Grotesque, `--font-display`) is for text of 20px and above. Smaller headings, labels, navigation, buttons and table heads use Inter at 500 or 600.
  - A section heading is never smaller than the body text under it.
  - No serif body text. The one exception is the standalone interview guides in `public/guides/rag/`, which keep the `course-content` skill's fonts.
- **Reading column.**
  - Lessons (Learn and Interview), case pages, worksheets and the Last-Day guides read in a column up to 60rem wide, centred beside any sidebar.
  - The classes are `.lesson-reading` and the lesson page's content column, `.case-main`, and `.editorial-page .reading`.
  - Reading text is 16px on a 24px line.
- **Line length.** Paragraphs, lists and blockquotes inside `.reading` or `.prose` cap at 57ch, which holds 68 to 75 characters of Inter (a `ch` is the width of "0", wider than the average letter). Tables, code blocks and diagrams use the full column. Blockquotes and the "What you'll learn" block are roman, not italic.
- **Editorial theme (Hallmark).** Every page, the header and the footer use one theme.
  - The palette and its roles are in `:root` and `.dark` in `src/app/globals.css`: warm paper, ink, and one green for a tag, a finished state or focus. Links and buttons are ink. Every `--radius-*` is 0.
  - The root layout sets `.editorial-page` on `<body>` and loads the display face (`src/lib/editorial-fonts.ts`). `components/editorial/editorial.css` holds the rules and the `cb-*` classes. Those rules sit outside any cascade layer, so they beat Tailwind utilities on the same element.
  - Index pages list pages with `ContentsGroup` (contents rows) under an `EditorialSection` (heavy rule, condensed head). Page heads use `PageHead` (green tag, condensed title, ruled spec line). Learn and /interview share the module and lesson pages, and the lesson's tag names the area.
  - Keep new UI on those pieces: square corners, condensed heads, no middle-dot meta, no arrows glued to labels (keep a tested accessible name as an `aria-label`).
- **Labs.** A lesson's lab stays closed until the reader opens it: `LabFrame` mounts the iframe on the button press.
- **Titles, descriptions and share images.** Build metadata with `pageMetadata` (`src/lib/seo.ts`).
  - A page's title is its own name, and no two pages share one.
  - A lesson's description comes from its own text (`src/lib/describe.ts`).
  - The share image follows the first part of the path. The files in `public/share/` are drawn by `scripts/share-images.mjs`; run it again after changing a section's name or the palette.
  - `check:routes` fails when two pages share a title, or more than five a description.
- **New pages.** Reuse these classes instead of setting a new `max-width` or `font-family`. Check the page at 1440px and 390px: there must be no horizontal scroll on a phone.

## Content pipeline (site side)

- `content/` and `public/fde-last-day-prep/` are generated by `scripts/*.mjs` but committed. The sync dates each page from git history (`shallowClone()` in `sync-content.mjs`); CI's "Verify site" job syncs with full history and fails if the snapshot is stale.
- Sync does `rm -rf content/` and rewrites `generatedAt` in `manifest.json`, so every dev or build run dirties `manifest.json`. That change alone is expected noise.
- `learn.mjs` writes `content/learn/<track>/<module>/<lesson>.md` and `manifest.json` for every `kind: 'sync'` lesson with `publish` `own` or `credited` whose module is not `on-hold` or `coming-soon`; `kind: 'live'` lessons get only a manifest `href` to their existing page. It reads only its root-folder allow-list (`ALLOWED_ROOTS`; never `archive/` or `09_`), rewrites repo links (lesson to `/learn/...`, live page to its URL, anything else to GitHub) and strips `<script>`, `<iframe>`, `<style>` and `on*=` attributes.
- Mermaid diagrams are drawn to static SVG at sync (`public/diagrams/<key>-light|dark.svg` plus `index.json`, cached by content, rendered with Playwright Chromium). A new or changed ```mermaid fence needs a local `npm run sync` and the new SVGs committed, or `check:content` fails. Cutting a fence makes sync delete its SVGs: commit the deletions. They use the Editorial palette: `diagram-palette.mjs` recolours each SVG, and a change to the tokens redraws them all (`public/diagrams/theme.txt` records the theme they were drawn with). Course diagrams the course marks as animated arrive as ```animated fences (inline SVG, `AnimatedDiagram`) and have no static SVG.
- Not synced: any file `curriculum.ts` does not list, and anything in `archive/`.

## Adding a module, track or scenario

Adding content to the site touches several files. Work through every step; `npm run check:content` fails if one is missed.

1. **Source.** Add the Markdown under the right root folder (see that folder's `AGENTS.md`).
2. **Sync script.** Wire the source in `scripts/`: add to the `MODULES` array in `sync-content.mjs` (worksheet tracks) or add a sync function (like `casebook-rewrites.mjs`, `company-prep.mjs`) and call it from `main()` in `sync-content.mjs`. If the source folder may be absent in some clones, guard it (see `sourcesPresent()`), or sync breaks.
3. **`src/lib/registry.ts`.** Add a `MODULES` entry with `status: 'live'` (plus `kind: 'reading'` for tabbed reading modules). Only `live` modules get static params.
4. **`src/lib/editorial.ts`** (no runtime imports allowed):
   - `TRACKS[id]`: sync throws without it.
   - `FAMILY_META[id]` with every `REQUIRED_META_FIELDS` field filled.
   - New tab ids in `TABS` with matching labels; a `NAV` entry and `ContentMode` if needed.
   - Cite every new page in some `REVIEWS[].learnFirst/goDeeper`, or add an explicit exemption in `check-parse.ts`.
5. **`scripts/check-parse.ts`.** Worksheet tracks need an `EXPECTATIONS[trackId]` entry, otherwise the check fails.
6. **`src/lib/glossary.ts`.** Any all-caps token used on 3+ pages goes in `GLOSSARY` or `NOT_ACRONYMS`.
7. **Hardcoded ids in pages.** Check `src/app/(site)/page.tsx`, `src/app/(site)/modules/[module]/page.tsx` and `src/app/(site)/modules/[module]/[track]/[scenario]/page.tsx` (live routes sit in the `(site)` route group; `/demo` has its own root layout) for module-specific labels or branches that need the new module.
8. **Ids.** Track ids must be unique site-wide; never rename an existing track, tab or slug id.

Then: `npm run sync && npm run check:content && npm run lint`, and run `npm run dev` to look at the new pages.
