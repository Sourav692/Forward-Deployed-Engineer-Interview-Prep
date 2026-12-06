---
name: fdp-lesson-page-builder
description: >
  Convert any lesson from forwarddeployedprep.com (or a lesson HTML/notebook
  the user provides) into the "Forward Deployed Prep" interview-guide page
  format: a single self-contained HTML file with the spec-sheet design system
  (indigo=plan-and-execute pattern, green=reflective pattern, amber=cost and
  limit numbers), numbered sections, SVG pipeline diagrams, sticky TOC, and a
  self-check accordion. Use when the user says "convert this lesson into the
  guide format", "make a lesson page like the planner one", "turn this course
  lesson into an interview guide page", or asks for another page in the same
  pattern for the AI Engineering tracks.
---

# FDP Lesson Page Builder

Turn a source lesson (site page, attached HTML, markdown, or notebook) into one
self-contained `index.html`-style page that matches the established
"Deep Research & Reflective Planners" design. The design contract is FIXED —
do not reinvent palette or layout per lesson. Your creativity goes into the
content map and the diagrams.

Canonical finished example: `examples/01_deep_research_and_reflective_planners.html`.
Start every build from `assets/template.html` (same page, kept as the blank-ish
starting point). Skim `examples/02_*` and `examples/03_*` for variants.

## In this repository (Forward-Deployed-Engineer-Interview-Prep)

These rules override the generic ones below.

- **Source**: the lesson's course page,
  `courses/rag-agents-engineering/<pNN>/<mNN>/<mandatory|optional>/theory/<NN_slug>/README.md`,
  plus the notebooks, `diagrams/` and `interactive/` it links. Not the live site page: the site
  copy is generated from this file. Map a site URL `/learn/<track>/<module>/<lesson>` to the
  course page with `RAG_COURSE_PAGES` in `site/src/lib/rag-tracks.ts` (key
  `learn/ai-engineering/<track>/<module>/<lesson>.md`).
- **Output**: `guide.html` in that same lesson folder. Never write into `site/public/guides/`:
  `npm run import:rag-theory` (from `site/`) copies it there, swaps the Google Fonts link for
  self-hosted fonts and adds the "Interview guide" card to the lesson. Commit the course change
  before importing (the import refuses uncommitted theory files).
- **Self-contained**: no external script, stylesheet, image or frame and no `url(http…)`; the
  import fails on any. The Google Fonts `<link>` is the only exception (it is swapped).
  `<a href>` links out are fine.
- **`<title>`**: `<Lesson title> — Forward Deployed Prep`. The text before the dash becomes the
  card title on the lesson.
- **Notebook links**: the "Run the notebooks" section uses the notebooks the README header names,
  as GitHub links `https://github.com/Sourav692/Forward-Deployed-Engineer-Interview-Prep/blob/main/courses/rag-agents-engineering/<path>`
  and Colab links `https://colab.research.google.com/github/Sourav692/Forward-Deployed-Engineer-Interview-Prep/blob/main/courses/rag-agents-engineering/<path>`.
  Check every path exists.
- **Breadcrumbs and codes**: use the site's names and codes (track T8, module T8.1, "lesson 3 of
  T8.1"), never the course's (M25, Lesson 25.3, Part VII). The site codes are in `rag-tracks.ts`.
- **Prose**: follow the `no-ai-slop` skill (em dashes at most twice in body text, no banned
  words, no "not just X but Y", no recap endings). British spelling. No Databricks or its
  products. No placeholder text (TODO, TBD, XXX).
- **Facts are quoted**: every number, setting, model name and threshold must appear in the
  README or a notebook it links. The `examples/` pages are style references only; their facts
  may be stale (the planner lesson was reworded on 6 December 2026 and dropped its "first
  version" framing).
- **Automated check**: from `site/`, `node ../.claude/skills/fdp-lesson-page-builder/scripts/check-guide.mjs .. <guide.html>...` must print PASS for every guide before the visual pass.
- **Width**: the page must not scroll sideways at 390px. Tables sit in `.scroll-x`; below 700px each `figure` scrolls sideways and its `svg.diagram` keeps a 640px minimum width so labels stay readable (template rule; keep it).


Ask for NOTHING up front. In priority order, use:
1. A local HTML/MD file the user names or attached to the conversation.
2. A live lesson page → fetch it with whatever web-fetch tool your host agent
   provides (curl + a reader, or your built-in page fetch). If the page comes
   back empty or bot-walled, retry with JS rendering if your host supports it.
3. Raw pasted text from the user.

If the source is a site lesson, also recover the real notebook links
(`grep -oE 'href="[^"]*(github|colab)[^"]*"' source.html`) — the
Run-the-notebooks section MUST carry the real GitHub/Colab URLs, never
placeholders.

## Design contract (fixed — copied from the approved page)

- **Tokens** (CSS custom props): paper `#F5F6F8`, card `#FFFFFF`, ink `#171A21`,
  graphite `#4A5060`, faint `#8A90A0`, hairline `#DCE0E8`.
  Semantic accents: **indigo `#2F4BD8` = plan-and-execute / fixed workflow /
  pattern A**, **green `#0B7A5C` = reflective / adaptive / pattern B**,
  **amber `#9A4A0A` = cost, limits, caps, warnings — used for NOTHING else.**
- **Type**: Space Grotesk (display), Source Serif 4 (body), IBM Plex Mono
  (labels, numbers, code). Google Fonts link, in `<head>`.
- **Page shell** (in order): sticky topbar with logo mark + mono breadcrumbs →
  hero (mono eyebrow → display h1 → standfirst → mono meta row → dark thesis
  callout "if you remember one thing") → 2-col grid: sticky mono TOC (01–09) +
  main with numbered `<section>`s (2px ink rule per section header) → dark
  takeaways panel → mono footer.
- **Section skeleton** — keep this 9-part map, renaming per lesson:
  1 the problem · 2 the two approaches (side-by-side `dcard`s + decision rule
  + comparison table) · 3 approach A (SVG pipeline figure + `steps` timeline)
  · 4 approach B (SVG figure + steps + safety callout) · 5 worked run +
  per-stage cost table + failure cards (Risk/Control/Verify grid) · 6 choices
  worth copying (✓ list) · 7 how to explain it in an interview (6 `beat` cards
  + topic table + honesty-guardrail callout) · 8 run the notebooks (real links)
  · 9 takeaways + `<details>` self-check.
- **Components available in template**: `.callout` (+`.blue`/`.green`),
  `.tbl` tables in `.scroll-x`, `.dcard`, `.steps`/`.step`, `.f-grid`/`.fcard`,
  `.choice`, `.beats`/`.beat`, `details/summary` self-check, `.takeaways`,
  `.nb-grid`/`.nb-card` notebook cards.
- **Signature pattern**: if the lesson has a quantitative budget formula
  (tokens, cost, latency), build the interactive calculator panel (`.calc`):
  range inputs × formula, preset buttons for "first version" vs "tightened",
  live output cells. Copy the JS pattern verbatim and swap the formula.

## SVG diagram rules (the part that breaks most often)

- Two diagrams max, one per approach. Hand-write SVG, classes `dg-node`,
  `dg-nodeA`, `dg-nodeB`, `dg-warn`, `dg-label`; viewBox ≈ 920 wide; every
  label middle-anchored on its box center.
- **Measure, never eyeball**: at 12px IBM Plex Mono a label of n characters
  needs a box ≥ `7.2 × n + 24` units wide, or split it across lines. This is
  not negotiable — SVG text does not clip to boxes.
- Amber `dg-warn` boxes are reserved for code-enforced caps/limits.

## Build steps

1. **Extract**: strip scripts/styles from the source, pull text, read it fully.
2. **Map**: list the lesson's concepts into the 9-part skeleton; decide the
   thesis line, the two approaches, the cost formula, the failure cases, and
   which numbers the calculator gets. If the lesson has no A/B contrast, adapt
   sections 2–4 to the lesson's own main split — keep the shell.
3. **Write**: start from `assets/template.html`. Replace content section by
   section; keep ALL CSS and the calculator JS wiring intact. Single file, no
   external assets except Google Fonts. Target under ~60 KB.
4. **Verify** (mandatory, in this order — run `scripts/verify.sh <page.html>`,
   then do the visual passes):
   a. `rg`-count every href — each notebook/GitHub link appears exactly once;
      no duplicate `id=` anchors.
   b. Render the page to a full-page screenshot and LOOK at it: hero, diagrams
      (label containment!), tables, cards. Use your host agent's browser/
      screenshot capability; if none, `npx -y playwright screenshot` works.
   c. Full-page captures truncate around 20,000px. If a section sits below the
      line, render that section + footer in isolation (same `<head>` CSS) and
      inspect it too. Never claim a section is verified without seeing it.
   d. If you find overflow/overlap, fix with the 7.2px rule and re-render.
      Interactivity (sliders, details) cannot be verified from a static image —
      say so plainly instead of claiming it.
5. **Deliver**: hand the user the single HTML file (path or your host's file
   delivery). Report per-section verification evidence and name anything left
   unverified.

## Voice rules for the rewrite

Preserve the lesson's facts, numbers, and settings exactly — they are quoted,
not improved. Interview-signal lines ("mention X before fan-out") stay in
amber/green callouts. Keep the honesty guardrail: distinguish what the source
lesson implements from what the candidate should propose as an extension.
