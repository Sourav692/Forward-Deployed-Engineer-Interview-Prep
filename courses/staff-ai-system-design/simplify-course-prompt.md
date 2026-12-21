# Prompt: simplify the Staff AI System Design course

Paste everything below the line into a new session started at the repository root.

---

Make the Staff AI System Design course (`courses/staff-ai-system-design/`, Learn track T18) much easier to read and follow without lowering its quality. Keep every topic. Explain each one briefly in plain words on its page, and link to a deeper treatment for readers who want more. Each stage must still read as one continuous story. Make every judgment call yourself, and stop to ask me only when a decision would change what the course teaches.

## Before you start

- Read the root `AGENTS.md`, `courses/staff-ai-system-design/AGENTS.md` and the course's authoring skill, `.claude/skills/architecture-driven-staff-ai-system-design/` (`SKILL.md`, then `references/curriculum-map.json`, `references/stage-contracts.md`, `references/lesson-quality-contract.md` and `templates/stage-lesson.md`). The skill wrote this course and still governs it. Where this prompt and the skill differ, follow the "How this prompt applies the skill" section below.
- Read every `stages/NN-*/guide.md` in full. Skim each stage's `guide.html`, `lesson-ui.json`, `stage-plan.md`, `stage-state.json`, `validation.md` and `labs/`, plus `architecture/current-system.md`, the ADRs in `architecture/decisions/`, `SD_COURSE_PAGES` and the lessons in `site/src/lib/sd-course.ts`, and `site/sd-course-pages/key-takeaways.md`.
- Build a baseline for each stage:
  - word count, per part and in total
  - the topic list: every concept the stage teaches, tagged with its module ID and D0 to D3 depth from the curriculum map, or "revisit" or "context only"
  - jargon used before it is defined
  - the places a first-time reader would get lost
- The topic list is the contract: every topic on it must still be there at the end.
- List what already exists elsewhere on the site that the course could link to for depth: `learn/` lessons, `casebook/` pages, the AI Engineering course in `courses/rag-agents-engineering/` and the glossary. These are the preferred deep-dive targets.
- Say what you could not read or check, including the web.

## Flow comes first: no splitting for word count

- Each stage keeps its five `## N.` parts. On the site, each part stays one continuous lesson, whatever its length. Never cut, reorder or split a part to meet a word limit.
- Two site rules work against this. Change both for T18 only:
  - The site's 2,500-word page check (`WORD_LIMIT` in `site/scripts/check-parse.ts`, audit rule PQ-12). Exempt T18 lessons from the page-length failure, with a comment that names this decision.
  - The importer's split of a long part before its first "Interview" heading (`site/scripts/sd-course-import.mjs`). Stop splitting long parts.
- Then delete the `0Kb_` "staff interview practice" lessons the split created, with their entries in `sd-course.ts` and `key-takeaways.md`.
- Make this change its own commit (`fix:` or `chore:`), separate from the content edits, and list it in the PR body. If T18 page-length rules turn up anywhere else in the code, ask me before you change them.
- Make long parts easy to move around in: numbered H3s, a three-to-five-line "In this part" summary at the top of each part, and short paragraphs. Never page breaks.

## What "simpler but same quality" means

- **Keep:**
  - every topic on the baseline list
  - every design decision and its trade-off
  - every worked number
  - every failure walkthrough
  - the labs and the request walkthrough
  - the Staff interview practice and the exit gates
  - the running Tenant A/B/C scenario that carries from stage to stage
- **Explain each topic briefly on the page.** Use the skill's "what, why, where, failure, trade-off" pattern:
  - what it is, in one plain line
  - why it matters in this design
  - how it works, in a few sentences or one example
  - the failure or trade-off to watch for
- **Then link out.** Add a "Go deeper" line with one to three links, each with a one-line reason to click it.
- **Make it simpler by:**
  - turning long derivations, vendor detail and edge-case catalogues into the brief explanation plus a link
  - explaining a shared idea once, in its first-teaching stage, and pointing back to it later
  - untangling nested caveats
  - cutting prose that restates a diagram
- **Main path test:** a reader who reads only the page, and opens no links, must understand every topic well enough to pass that stage's exit gates and defend the trade-off aloud in an interview.

## How this prompt applies the skill

- **Depth decides how brief.** The skill's lesson-quality contract says a reference link does not count as teaching. So the module's depth sets how much stays on the page:
  - **D3 and D2 modules in their first-teaching stage** keep their full minimum evidence on the page: mechanism, placement in the architecture, two alternatives, failure and signal, and the design task (plus the tested slice for D3). Make this teaching clearer and tighter, but do not move it behind a link.
  - **D1 modules** keep purpose, boundary, one realistic example and one limitation on the page. Move internals to "Go deeper".
  - **D0 modules, revisits and context-only mentions** get the brief explanation plus a link. A revisit gets the skill's two-to-five-sentence reminder, a link back to its first-teaching stage, and what changes now.
- **Required stage parts stay.** Keep the parts the skill requires in each stage (Stage 0 keeps its simpler orientation format):
  - the five learning phases
  - two or three answer-before-reveal checkpoints
  - the API contract where a request path changes
  - the request walkthrough
  - 4 to 6 interview questions with spoken answers
  - 3 to 5 self-tests
  - the 60-second memory card
  - the exit gates
  - the coverage table
  Shorten them, but do not remove any.
- **ADRs are immutable.** The skill allows only supersession metadata on accepted ADRs. Do not rewrite ADR bodies. If an ADR is hard to read, list the problem for me instead.
- **External links must be grounded.** The skill forbids invented source links. Open every external link before adding it, confirm that it covers the topic in more depth than the page, and record the date you checked.
- **Do all thirteen stages.** The skill normally stops after one stage. This prompt asks for every stage, with a pilot first (see deliverables).
- **Review mode.** After the content edits, run the skill's report-only content review: three independent reviewers for technical correctness, teaching quality and HTML/lab verification. Write it under the gitignored `.system_design_review/`. Run it on the pilot stage and once at the end across the whole course, not on every stage. Apply its fixes only if they keep this prompt's rules.

## Ground rules

- Never invent facts, numbers, benchmarks, prices or quotes. Keep each existing number with its source. If you cannot confirm a fact, mark it `[verify]` and list it.
- Choose deep-dive links in this order:
  1. pages on this site
  2. official docs (vendor docs, RFCs, papers)
  3. well-known engineering blogs
  Skip paywalled pages and links likely to break.
- Define each piece of jargon in one plain line where it first appears, then use the same word every time after that. Keep the skill's stable component names (`API Gateway`, `Model Gateway`, `Queue`, `Workers` and the rest).
- Follow `no-ai-slop`, the skill's anti-slop policy and the repo style guide: short sentences, active voice, no em dashes, no prose semicolons, no filler.
- Keep these as they are, because other pages and the import depend on them:
  - the five `## N.` parts and their numbered headings, which other pages link to
  - lesson titles matching `sd-course.ts`
  - every lesson's Key Takeaways entry
  - track, module and lesson ids, which must never change
- Never edit the generated copies in `learn/ai-system-design/staff-ai-system-design/` or `site/public/labs/system-design/`.
- `guide.md` is the source, so regenerate the HTML after each edit:
  - Stages 02 to 12: `uv run --with markdown python tools/render_stage.py stages/<stage>` (it also reads `lesson-ui.json`, so update that file when a walkthrough or lab text changes).
  - Stage 00: `uv run --with markdown python tools/render_overview.py`.
  - Stage 01 has no renderer. Edit its `guide.html` by hand to match.
- Then run `uv run --with markdown python tools/check_stage.py stages/<stage>` for Markdown and HTML parity.
- Change lab code only to fix a bug or make a comment clearer. Keep the labs' tests passing.
- Don't over-engineer: add no new components or page types. The only code change is the T18 page-length change above.

## The six deliverables

1. **Plan.** Write it first, to `.website_spec/status/todo/implementation_plan_sd-course-simplify.md`, as ordered steps only. It must include:
   - the baseline, with each stage's topic list and depth tags
   - for each topic, one of: keep as is, shorten with a link, or explain once and point back
   - the T18 page-length change as step 1
2. **Reader's map.** Add one short "How to read this course" section to the Stage 00 overview. It covers the route through the stages, the time each takes, how "Go deeper" links work, and what can wait for a second pass.
3. **Pilot stage.** Rewrite Stage 01 (MVP) end to end, then run the review on it. Show me:
   - the topic list before and after, which must be identical
   - the word count before and after
   - three sample passages side by side
   - the review's top findings
   Then continue without waiting, unless the pilot shows that the plan is wrong.
4. **Remaining stages.** Work in order from 00 to 12. Each stage gets:
   - the rewrite
   - a "Go deeper" line for each topic
   - a one-paragraph "What you need from earlier stages" recap that replaces re-explaining earlier stages
   - regenerated HTML
   - updated `validation.md` and `stage-state.json`
5. **Key Takeaways.** Update each lesson's entry in `key-takeaways.md` to match the new text.
6. **Link ledger.** A table of every deep-dive link, with the page, the topic it deepens, the source type and the date checked.

## How to work

- Follow the repo's git rules:
  - Branch from an up-to-date `main` as `content/sd-course-simplify`.
  - Commit the page-length change first, on its own.
  - Use conventional commits and open a PR to `main`.
- After each stage, run:
  - `tools/check_stage.py`
  - the skill's `scripts/audit_stage.py --workspace courses/staff-ai-system-design --stage N`
  - the stage's lab tests
- If the stage ZIP in `dist/` is part of the course record, rebuild and check it with the course tools (`tools/record_stage.py`, `tools/verify_archive.py`), and say what you ran.
- Commit the course change, because the import refuses uncommitted changes. Then, from `site/`, run `npm run import:sd-course`, `npm run sync` and `npm run check:content`. Fix every failure before you start the next stage.

## Output format

- **In chat:**
  - the baseline table
  - the pilot comparison
  - one line per stage with its words before and after, topics kept (n of n), and anything you flagged
- **In the PR body:**
  - a summary table: stage, words before, words after, topics kept, links added, flags
  - the page-length change
  - the link ledger
  - the `[verify]` items
  - the ADR readability notes
- Write stage by stage, so nothing is rushed or cut off.

## Final audit

- Run the whole check suite again:
  - `check_stage.py` and `audit_stage.py` for every stage
  - all lab tests
  - `import:sd-course` (a second run must give no diff)
  - `sync` and `check:content`
- Run the end-of-course review described above.
- Check each stage's topic list against its baseline. A missing topic fails the audit.
- Check every D2 and D3 module in its first-teaching stage against the lesson-quality contract's minimum evidence.
- Read each stage from start to end as a newcomer:
  - Does it flow as one story?
  - Is every topic explained well enough without opening a link?
  Fix any stage where the answer is no.
- Diff each guide's headings, numbers and decisions against `main`. Confirm that no decision, trade-off, worked number, lab or interview question was lost.
- On the Vercel preview, at mobile width, look at Stage 01, Stage 12 and one ADR lesson. Check that long pages are still easy to move around in, and fix broken layout or overflowing diagrams.
- Report any gap against this brief that you could not close.
- End with up to five questions I could answer to make the next pass sharper.
