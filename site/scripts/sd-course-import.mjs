/**
 * Splits the AI System Design course (`SD_COURSE/stages/NN-<stage>/guide.md`, Stages 0
 * to 12) into site lessons in `SD_COURSE_LESSONS/` (repo-paths.ts; plan
 * .website_spec/status/in-progress/implementation_plan_ai-system-design-course.md, task SDC-02).
 * The course folder stays the place to edit them; this copy is regenerated, never edited.
 *
 *   npm run import:sd-course
 *
 * Every guide has the same five `## N. <part>` headings. Each part becomes one file,
 * `NN_<stage>/0K_<part>.md`, titled "<Stage title>: <part title>", with its headings promoted one
 * level so the site's `## ` sections work. The text before the first part opens part 1.
 * Transforms:
 *  - a link to a stage guide (`guide.md` or `guide.html`, this stage's or another's) becomes a
 *    relative link to the part file that holds the target, with the site's `lesson-…` id of the
 *    `## ` section around the target heading;
 *  - the stage's interactive parts (the request walkthrough, the lab experiment and Stage 0's
 *    architecture map, HTML-only anchors `#request-walkthrough`, `#lab`, `#target-map`) are cut from
 *    its `guide.html` into `site/public/labs/system-design/NN_<stage>/lab.html` (task SDC-03): the
 *    blocks, their JSON config and the inline script, on the site's lab tokens through
 *    `siteLab()`, which fails on any request. Framed in a lesson, a lab hides its own heading and
 *    reports its height (`{ labHeight }`) so LabFrame fits it. Links to those anchors go to the lab, and a ```lab
 *    fence follows the first paragraph that links it in each part;
 *  - a link to any other course file (labs, ADRs, validation, progress records) becomes a GitHub
 *    link, since learn.mjs turns a repository path into plain text;
 *  - the "Complete Stage Package" subsection and every sentence about the stage ZIP or its
 *    clean-extraction checks go: the site offers no ZIP (owner decision, 3 November 2026);
 *  - each stage with a Python lab gets a "Run the code lab" section before its test command
 *    (task SDC-04; owner decision, 3 November 2026: the reader runs the Python lab in their own
 *    terminal from their local clone). It lists the stage's `labs/*.py` files as GitHub links,
 *    replaces the guide's one-line run instruction with the site's, and adds `-v` so the run
 *    prints one line per tested behaviour. Python only: the guides' `node …test_simulator.cjs`
 *    lines go, and so does `verify_package.py`, which checks the stage ZIP;
 *  - a `;` in a Mermaid sequence-diagram message becomes the entity `#59;`, which renders as ";":
 *    the site's Mermaid reads a bare `;` there as the end of the statement;
 *  - prose takes British spelling (src/lib/spelling.ts, plus "artefact"; never code, link targets or
 *    diagrams), and stage and part titles take sentence case;
 *  - the course's own numbering becomes the site's (4 Nov 2026 audit, IA-08): "Stage N" becomes the
 *    module code T18.(N+1), the curriculum topic codes ("1.1", "13.1") leave table cells, and the depth
 *    tags D0 to D3 become words (awareness, explain, design, build depth);
 *  - course bookkeeping goes (PQ-07): links to the stage plan, state and validation records and to
 *    the progress maps leave their sentence, a sentence left with no link goes, and so do sentences
 *    about first-teaching coverage and the course's study-time estimates (PQ-04);
 *  - each lesson ends with Key Takeaways (PQ-06) from site/sd-course-pages/key-takeaways.md, a
 *    site-side file: the course has none, and the import fails on a lesson
 *    without an entry or an entry without a lesson;
 *  - a part over the site's page limit (WORD_LIMIT, as check:content counts words) splits before its
 *    first "Interview" heading into a further "staff interview practice" lesson, `0Kb_…md`.
 *  - each ADR in `architecture/decisions/` becomes a lesson, `architecture_decisions/adr_NNN_….md`,
 *    and links to an ADR point there instead of GitHub;
 * Last, every relative link and anchor across the generated files is checked against its target,
 * and every file must be a lesson in site/src/lib/sd-course.ts under the same title.
 * The import fails on a link or anchor that resolves to nothing, on a placeholder (TODO, TBD,
 * XXX, [FILL) and when the course stages have uncommitted changes, so `source.json` names the
 * exact commit. A second run on an unchanged course gives no diff.
 */
import { execFileSync } from 'node:child_process'
import { existsSync, mkdirSync, readdirSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs'
import { dirname, join, posix, relative, resolve, sep } from 'node:path'
import { githubSlug, headingAnchors, readingSlug } from './learn.mjs'
import { wordCount } from '../src/lib/editorial.ts'
import { SD_COURSE_PAGES, SD_LESSONS } from '../src/lib/sd-course.ts'
import { writeRepoIndexes } from './repo-indexes.mjs'
import { britishText, siteLab } from './rag-theory-import.mjs'
import { SD_COURSE, SD_COURSE_LESSONS } from '../src/lib/repo-paths.ts'

const SITE = resolve(import.meta.dirname, '..')
const REPO_ROOT = resolve(SITE, '..')
const COURSE = SD_COURSE
const OUT_REL = SD_COURSE_LESSONS
const LABS_REL = 'site/public/labs/system-design'
// The architecture decision records, one lesson each in the track's last module.
const ADR_REL = `${COURSE}/architecture/decisions`
const ADR_PATH = new RegExp(`^${ADR_REL}/(ADR-\\d{3}-[a-z0-9-]+)\\.md$`)
const adrFile = (name) => `architecture_decisions/${name.toLowerCase().replace(/-/g, '_')}.md`
// The Learn track the lessons publish in (task SDC-05: site/src/lib/sd-course.ts). Its module slugs
// are the stage folder names without their number, and each stage opens on part 1.
const TRACK = 'staff-ai-system-design'
const stageLessonUrl = (dir) => {
  const slug = dir.replace(/^\d{2}-/, '')
  return `/learn/${TRACK}/${slug}/${slug}-understand-the-problem`
}
const GITHUB = 'https://github.com/Sourav692/Forward-Deployed-Engineer-Interview-Prep/blob/main'
const HEADER = `<!-- Generated by site/scripts/sd-course-import.mjs from ${COURSE}. Edit the stage guide there. -->\n`
// The site's page limit (check-parse.ts, ENH-25).
const WORD_LIMIT = 2500
const PLACEHOLDER = /\[FILL\b|\bTODO\b|\bTBD\b|\bXXX\b/
const DROPPED_SECTIONS = ['Complete Stage Package']
// The course's interactive blocks, by the id its guide.html gives them, in lab-page order.
const LAB_ANCHORS = ['target-map', 'request-walkthrough', 'lab']
// Sentences about the stage ZIP and its clean-extraction checks; the site offers no ZIP.
const PACKAGE_SENTENCE = /\b(complete|full) (package|archive|ZIP)\b|\bclean[ -]extraction\b/i
const posixPath = (p) => p.split(sep).join('/')
// Course bookkeeping the site does not publish: the stage plan, state and validation records and the
// curriculum progress maps. TOOLING_LEFT must match nothing in the generated lessons.
const TOOLING_TARGET = /(?:^|\/)(?:stage-state\.json|stage-plan\.md|validation\.md)$|(?:^|\/)progress\//
const TOOLING_LEFT = /stage-state\.json|stage-plan\.md|validation\.md|coverage-status|curriculum-map|curriculum map/i
const BOOKKEEPING_SENTENCE = /first-teach|first-taught|completed coverage|study hours|\bAllow about \d/i
const TAKEAWAYS_REL = 'site/sd-course-pages/key-takeaways.md'
const DEPTH = ['awareness', 'explain', 'design', 'build']
const SENTENCE_SPLIT = /(?<=[.!?])\s+(?=[A-Z[`])/

// ------------------------------------------------------------------ text helpers

/** "Handle Overload and Fair Scheduling" → "Handle overload and fair scheduling"; acronyms stay. */
export function sentenceCase(title) {
  const lower = (word) => (/^[A-Z0-9]{2,}s?$/.test(word) ? word : word.toLowerCase())
  const text = title
    .split(' ')
    .map((word) => word.split('-').map(lower).join('-'))
    .join(' ')
  return britishText(text.charAt(0).toUpperCase() + text.slice(1))
}

/** The anchor python-markdown's toc extension gives a heading (the course renders its HTML with it). */
const tocSlug = (text) =>
  text
    .normalize('NFKD')
    .replace(/[^\x00-\x7f]/g, '')
    .replace(/[^\w\s-]/g, '')
    .trim()
    .toLowerCase()
    .replace(/[-\s]+/g, '-')

/** Calls `fn(line, index)` for each line outside fenced code blocks. */
function eachProseLine(lines, fn) {
  let fence = null
  lines.forEach((line, i) => {
    const marker = line.match(/^\s*(`{3,}|~{3,})/)
    if (fence) {
      if (marker && marker[1][0] === fence[0] && marker[1].length >= fence.length) fence = null
      return
    }
    if (marker) fence = marker[1]
    else fn(line, i)
  })
}

const HEADING = /^(#{1,6})\s+(.*?)\s*#*\s*$/

// ------------------------------------------------------------------ parse

/**
 * One stage: its folder, title, preamble and five parts. Each part keeps its lines (part heading
 * removed, sections in DROPPED_SECTIONS cut) and the original headings it holds.
 */
function parseStage(dir) {
  const rel = `${COURSE}/stages/${dir}`
  const lines = readFileSync(join(REPO_ROOT, rel, 'guide.md'), 'utf8').split('\n')
  const h1 = lines[0].match(/^# Stage (\d+): (.+)$/)
  if (!h1) throw new Error(`${rel}/guide.md: first line is not "# Stage N: <title>"`)
  const starts = []
  eachProseLine(lines, (line, i) => {
    const m = line.match(/^## (\d+)\. (.+)$/)
    if (m) starts.push({ i, n: Number(m[1]), title: m[2] })
  })
  if (starts.length !== 5 || starts.some((s, k) => s.n !== k + 1)) {
    throw new Error(`${rel}/guide.md: expected "## 1." to "## 5." part headings, found ${starts.map((s) => s.n).join(', ')}`)
  }
  const parts = starts.map((s, k) => {
    const body = dropSections(lines.slice(s.i + 1, starts[k + 1]?.i ?? lines.length))
    return { n: s.n, heading: `${s.n}. ${s.title}`, title: sentenceCase(s.title), lines: body, sections: sectionsOf(body) }
  })
  return {
    dir,
    rel,
    out: dir.replace(/-/g, '_'),
    title: sentenceCase(h1[2]),
    preamble: lines.slice(1, starts[0].i),
    parts,
  }
}

/** Cuts each heading in DROPPED_SECTIONS with everything under it. */
function dropSections(lines) {
  // `cut` is the level of the dropped heading while inside its section; fenced lines follow it.
  const prose = new Set()
  eachProseLine(lines, (_, i) => prose.add(i))
  let cut = null
  return lines.filter((line, i) => {
    const m = prose.has(i) && line.match(HEADING)
    if (m && cut && m[1].length <= cut) cut = null
    if (m && DROPPED_SECTIONS.includes(m[2])) cut = m[1].length
    return !cut
  })
}

/** Each original heading of a part body (### and deeper) with the `### ` section that holds it. */
function sectionsOf(lines) {
  const out = []
  let section = null
  eachProseLine(lines, (line) => {
    const m = line.match(HEADING)
    if (!m) return
    if (m[1].length === 3) section = m[2]
    out.push({ level: m[1].length, text: m[2], section })
  })
  return out
}

// ------------------------------------------------------------------ links

/** Where an anchor of stage `stage` lands: `{ part, section }`, section null for the part top. */
function findAnchor(stage, anchor) {
  for (const part of stage.parts) {
    if ([githubSlug(part.heading), tocSlug(part.heading)].includes(anchor)) return { part, section: null }
    for (const h of part.sections) {
      if ([githubSlug(h.text), tocSlug(h.text)].includes(anchor)) return { part, section: h.section }
    }
  }
  return null
}

/** "Build the MVP: think like a staff engineer": the file H1 and the curriculum lesson title. */
export const lessonTitle = (stage, part) => `${stage.title}: ${part.title.charAt(0).toLowerCase()}${part.title.slice(1)}`

/** Stage 0's architecture map gets a page of its own (map.html); the other blocks share lab.html. */
const labPage = (anchor) => (anchor === 'target-map' ? 'map' : 'lab')
const labHref = (stage, anchor) => `/labs/system-design/${stage.out}/${labPage(anchor)}.html`

const sectionId = (section) => (section ? `#lesson-${readingSlug(siteText(section)) || 'section'}` : '')
const partFile = (stage, part) => `${stage.out}/0${part.n}_${part.title.toLowerCase().replace(/[^a-z0-9]+/g, '_')}.md`

/** Rewrites every Markdown link of one part body. */
function rewriteLinks(lines, ctx) {
  // `base`: the course folder links resolve from; `where`: the source file, for errors;
  // `here`: the generated file the links are written into.
  const { base, where, here, stagesByDir } = ctx
  const out = [...lines]
  eachProseLine(lines, (line, i) => {
    out[i] = line.replace(/(!?)\[([^\]]*)\]\(([^)]+)\)/g, (all, bang, text, target) => {
      if (bang) throw new Error(`${where}: images are not supported: ${all}`)
      if (/^(https?:|mailto:)/.test(target)) return all
      if (/\s/.test(target)) throw new Error(`${where}: link target with a space: ${all}`)
      const [path, anchor] = target.split('#')
      const abs = resolve(REPO_ROOT, base, path || 'guide.md')
      const repoPath = posixPath(relative(REPO_ROOT, abs))
      const guide = repoPath.match(new RegExp(`^${COURSE}/stages/([^/]+)/guide\\.(md|html)$`))
      if (guide) {
        const dest = stagesByDir.get(guide[1])
        if (!dest) throw new Error(`${where}: link to unknown stage: ${all}`)
        if (LAB_ANCHORS.includes(anchor)) return `[${text}](${labHref(dest, anchor)}#${anchor})`
        const spot = anchor ? findAnchor(dest, anchor) : { part: dest.parts[0], section: null }
        if (!spot) throw new Error(`${where}: anchor #${anchor} not found in ${dest.rel}/guide.md: ${all}`)
        const file = partFile(dest, spot.part)
        const rel = file === here ? '' : posix.relative(posix.dirname(here), file)
        return `[${text}](${rel}${sectionId(spot.section)})`
      }
      if (!existsSync(abs) || !statSync(abs).isFile()) throw new Error(`${where}: link to a missing file: ${all}`)
      const adr = repoPath.match(ADR_PATH)
      if (adr) {
        if (anchor !== undefined) throw new Error(`${where}: anchors into ADRs are not supported: ${all}`)
        const file = adrFile(adr[1])
        return `[${text}](${file === here ? '' : posix.relative(posix.dirname(here), file)})`
      }
      if (anchor !== undefined) throw new Error(`${where}: anchors into non-guide files are not supported: ${all}`)
      return `[${text}](${GITHUB}/${repoPath})`
    })
  })
  return out
}

/** Promotes headings one level (### → ##) outside code fences. */
function promote(lines) {
  const out = [...lines]
  eachProseLine(lines, (line, i) => {
    if (/^#{3,6}\s/.test(line)) out[i] = line.slice(1)
  })
  return out
}

/** Drops PACKAGE_SENTENCE sentences from prose lines (not headings or table rows). */
function dropPackageSentences(lines) {
  const out = [...lines]
  eachProseLine(lines, (line, i) => {
    if (!PACKAGE_SENTENCE.test(line) || /^(#|\|)/.test(line)) return
    out[i] = line
      .split(/(?<=[.!?])\s+(?=[A-Z[`])/)
      .filter((sentence) => !PACKAGE_SENTENCE.test(sentence))
      .join(' ')
  })
  return out
}

/** The site code of course stage `n`: Stage 0 is T18.1 (task SDC-05). */
function stageCode(n) {
  const k = Number(n)
  if (k > 12) throw new Error(`no module for Stage ${n}`)
  return `T18.${k + 1}`
}

const capitalise = (word) => word.charAt(0).toUpperCase() + word.slice(1)

/** The site's numbering and spelling for one piece of prose (no code, link targets or tags). */
export function siteText(text) {
  return britishText(text)
    .replace(/\bartifact(s?)\b/g, 'artefact$1')
    .replace(/\bArtifact(s?)\b/g, 'Artefact$1')
    .replace(/\bLearning Contract(?: and Coverage)?\b/g, 'What This Module Covers')
    .replace(/\*\*Stage:\*\*\s*(\d+)/g, (_, n) => `**Module:** ${stageCode(n)}`)
    .replace(/\bStage: (\d+)/g, (_, n) => `Module: ${stageCode(n)}`)
    .replace(/\bnot a Stage 13\b/g, 'not another module')
    .replace(/\bStages? (\d+)((?:(?:\s+(?:and|to|or)\s+|\s*[–-]\s*)\d+\b)*)/g, (_, first, rest) => stageCode(first) + rest.replace(/\d+/g, stageCode))
    .replace(/\bD([0-3]):\s/g, (_, d) => `${capitalise(DEPTH[d])} depth: `)
    .replace(/(^|\|\s*|[.!?]\s+)D([0-3])\b/g, (_, before, d) => `${before}${capitalise(DEPTH[d])} depth`)
    .replace(/\bD([0-3])\b/g, (_, d) => `${DEPTH[d]} depth`)
}

/** Table rows: topic codes leave cells, and the coverage labels read as plain words. */
function siteTableRow(line) {
  return line
    .replace(/(\|\s*)\d{1,2}\.\d\s+(?=[A-Z])/g, '$1')
    .replace(/\| Taught at mapped depth \| Depth \|/, '| Topic | Depth |')
    .replace(/\bTaught at mapped depth\b/g, 'Taught here')
    .replace(/\bFirst-teaching stage and target depth\b/g, 'Where it is taught')
}

/**
 * Cuts course bookkeeping from prose lines (before links are rewritten, so targets are still course
 * paths): a link to a TOOLING_TARGET leaves its list; a sentence that loses its last link, or matches
 * BOOKKEEPING_SENTENCE, goes. In table rows such a link becomes its text.
 */
function cutTooling(lines) {
  const LINK = /\[([^\]]*)\]\(([^)]+)\)/g
  const isTool = (target) => TOOLING_TARGET.test(target.split('#')[0])
  const out = [...lines]
  eachProseLine(lines, (line, i) => {
    if (HEADING.test(line)) return
    if (/^\s*\|/.test(line)) {
      out[i] = line.replace(LINK, (all, text, target) => (isTool(target) ? text : all))
      return
    }
    out[i] = line
      .split(SENTENCE_SPLIT)
      .map((sentence) => {
        if (BOOKKEEPING_SENTENCE.test(sentence)) return null
        const tools = [...sentence.matchAll(LINK)].filter((m) => isTool(m[2]))
        if (!tools.length && !/`stage-state\.json`/.test(sentence)) return sentence
        let cut = sentence.replace(/\s+and\s+`stage-state\.json`/g, '')
        for (const [link] of tools) {
          const at = cut.indexOf(link)
          const before = cut.slice(0, at)
          const after = cut.slice(at + link.length)
          if (/,\s+(?:and\s+)?$/.test(before) || /\s+and\s+$/.test(before)) cut = before.replace(/(?:,\s+(?:and\s+)?|\s+and\s+)$/, '') + after
          else if (/^,\s+(?:and\s+)?/.test(after)) cut = before + after.replace(/^,\s+(?:and\s+)?/, '')
          else if (/^\s+and\s+/.test(after)) cut = before + after.replace(/^\s+and\s+/, '')
          else return null
        }
        // The list is shorter now: two links join with "and", and one link takes a singular verb.
        const left = [...cut.matchAll(LINK)].length
        if (!left) return null
        if (left === 2) return cut.replace(/(\]\([^)]+\)),\s+(?:and\s+)?((?:the |its )?\[)/, '$1 and $2')
        return left === 1 ? cut.replace(/(\]\([^)]+\)) (preserve|record)\b/, '$1 $2s') : cut
      })
      .filter((sentence) => sentence !== null)
      .join(' ')
  })
  return out
}

/** The Key Takeaways for each generated lesson, by its path under OUT_REL. */
function readTakeaways() {
  const map = new Map()
  const text = readFileSync(join(REPO_ROOT, TAKEAWAYS_REL), 'utf8')
  for (const section of text.split(/^## /m).slice(1)) {
    const [file, ...body] = section.split('\n')
    const bullets = body.join('\n').trim()
    if (!/^- /.test(bullets)) throw new Error(`${TAKEAWAYS_REL}: ${file} has no bullet list`)
    map.set(file.trim(), bullets)
  }
  return map
}

/** Adds the lesson's Key Takeaways before its References section, or at the end. */
function addTakeaways(markdown, file, takeaways) {
  const bullets = takeaways.get(file)
  if (!bullets) throw new Error(`${TAKEAWAYS_REL} has no entry for ${OUT_REL}/${file}`)
  const block = `## Key Takeaways\n\n${bullets}\n`
  const at = markdown.search(/^## References\b/m)
  return at === -1 ? `${markdown.trimEnd()}\n\n${block}` : `${markdown.slice(0, at)}${block}\n${markdown.slice(at)}`
}

// ------------------------------------------------------------------ labs

/** The element that starts at `start` (`<name …`), up to its matching close tag. */
function element(html, start, name, where) {
  const tags = new RegExp(`<${name}\\b|</${name}>`, 'g')
  tags.lastIndex = start
  let depth = 0
  for (let m; (m = tags.exec(html)); ) {
    depth += m[0][1] === '/' ? -1 : 1
    if (!depth) return html.slice(start, m.index + m[0].length)
  }
  throw new Error(`${where}: <${name}> at ${start} is never closed`)
}

const plainText = (html) => html.replace(/<[^>]*>/g, '').replace(/&amp;/g, '&').trim()
const escapeHtml = (text) => text.replace(/&/g, '&amp;').replace(/</g, '&lt;')

/** Maps the course's CSS variables to the site lab tokens (site/public/labs/_site-tokens.css). */
const LAB_STYLE = `:root{--paper:var(--color-paper);--surface:var(--color-paper-2);--ink:var(--color-ink);--muted:var(--color-muted);--line:var(--color-rule);--accent:var(--color-accent);--on-accent:var(--color-accent-ink);--focus:var(--color-focus);--font-code:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
body{margin:0;background:var(--paper);color:var(--ink);font-family:var(--font-body)}
main.lab{max-width:60rem;margin:0 auto;padding:2rem 1.25rem 4rem}
main.lab h1{font-family:var(--font-display);font-size:clamp(1.75rem,4vw,2.5rem);line-height:1.1;margin:0 0 .75rem}
main.lab>p{max-width:75ch;color:var(--muted)}
main.lab h2{font-family:var(--font-display);font-size:1.4rem;margin:2.5rem 0 1rem}
html.embedded main.lab{padding:0 0 1rem}
html.embedded main.lab>h1,html.embedded main.lab>p{display:none}
html.embedded main.lab section:first-of-type h2{margin-top:0}`

/** Framed in a lesson (LabFrame), the lab reports its height so the frame fits it (as RAG labs do). */
const LAB_HEIGHT_SCRIPT = `<script>
if (window.self !== window.top) new ResizeObserver(() => parent.postMessage({ labHeight: document.body.getBoundingClientRect().height + 2 }, '*')).observe(document.body)
</script>`

/**
 * A stage's lab pages: its interactive blocks cut from guide.html (each heading's following
 * element, or the Stage 0 map figure), the JSON config and inline script, on the site tokens.
 * One page per labPage() name, each `{ name, title, html, anchors }`; empty when the stage has none.
 */
function buildLab(stage) {
  const where = `${stage.rel}/guide.html`
  const html = readFileSync(join(REPO_ROOT, where), 'utf8')
  const blocks = []
  for (const anchor of LAB_ANCHORS) {
    const tag = html.match(new RegExp(`<(h[2-6]|figure)\\b[^>]*\\bid="${anchor}"[^>]*>`))
    if (!tag) continue
    if (tag[1] === 'figure') {
      blocks.push({ anchor, title: 'Architecture map', body: element(html, tag.index, 'figure', where) })
      continue
    }
    const close = html.indexOf(`</${tag[1]}>`, tag.index)
    const after = html.slice(close + tag[1].length + 3).match(/^\s*<div\b/)
    if (!after) throw new Error(`${where}: #${anchor} is not followed by its interactive <div>`)
    const start = close + tag[1].length + 3 + after[0].length - 4
    const title = plainText(html.slice(tag.index + tag[0].length, close))
    blocks.push({ anchor, title: title === 'Request Walkthrough' ? 'Request walkthrough' : title, body: element(html, start, 'div', where) })
  }
  if (!blocks.length) return []
  const style = html.match(/<style>([\s\S]*?)<\/style>/)[1].replace(/@font-face\s*\{[^}]*\}/g, '')
  const scripts = [...html.matchAll(/<script\b[^>]*>[\s\S]*?<\/script>/g)].map((m) => relink(m[0], where))
  for (const b of blocks) b.body = relink(b.body, where)
  // Every page keeps every block, because the course's one script expects all of their elements;
  // the blocks that belong to another page are hidden.
  const names = [...new Set(blocks.map((b) => labPage(b.anchor)))]
  return names.map((name) => {
    const own = blocks.filter((b) => labPage(b.anchor) === name)
    const what = name === 'map' ? 'architecture map' : own.some((b) => b.anchor === 'lab') ? 'request walkthrough and lab' : 'request walkthrough'
    const title = `${stage.title}: ${what}`
    const page = `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${escapeHtml(title)}</title>
<!-- Generated by site/scripts/sd-course-import.mjs from ${where}. Edit the course there. -->
<style>${style}</style>
<style>${LAB_STYLE}</style>
</head>
<body>
<main class="lab" id="content">
<h1>${escapeHtml(title)}</h1>
<p>Part of the Staff AI System Design course. Everything runs in your browser and makes no network requests. Every figure is illustrative.</p>
${blocks.map((b) => `<section aria-labelledby="${b.anchor}"${own.includes(b) ? '' : ' hidden'}>\n<h2 id="${b.anchor}">${escapeHtml(b.title)}</h2>\n${b.body}\n</section>`).join('\n')}
</main>
${scripts.join('\n')}
${LAB_HEIGHT_SCRIPT}
</body>
</html>
`
    return { name, title, html: siteLab(page, where), anchors: own.map((b) => b.anchor) }
  })
}

/** Stage 0's map links each stage guide (a static href and the paths in its JSON config). */
function relink(html, where) {
  const out = html.replace(/(?:\.\.\/)?(\d{2}-[a-z-]+)\/guide\.(?:html|md)/g, (_, dir) => stageLessonUrl(dir))
  const relative = out.match(/\shref="(?![/#]|https?:)[^"]*"/)
  if (relative) throw new Error(`${where}: lab keeps a relative link (${relative[0].trim()}), which breaks under /labs/`)
  return out
}

/** Adds a ```lab fence, for the page it links, after the first paragraph of a part that links a lab. */
function addLabFence(lines, stage, pages) {
  const href = new RegExp(`\\]\\(/labs/system-design/${stage.out}/([a-z]+)\\.html#`)
  let at = -1
  let page = null
  eachProseLine(lines, (line, i) => {
    const m = at === -1 && line.match(href)
    if (m) [at, page] = [i, pages.find((p) => p.name === m[1])]
  })
  if (at === -1) return lines
  let end = at
  while (end + 1 < lines.length && lines[end + 1].trim() !== '') end++
  const src = `/labs/system-design/${stage.out}/${page.name}.html`
  return [...lines.slice(0, end + 1), '', '```lab', `src: ${src}`, `title: ${page.title}`, '```', ...lines.slice(end + 1)]
}

// ------------------------------------------------------------------ code lab

const TOOLING = ['verify_package.py']
const TEST_COMMAND = new RegExp(`^python3 ${COURSE}/stages/[^/]+/labs/test_\\w+\\.py$`)

/** The stage's Python lab files, lab code first, then tests; empty when it has none. */
function labFiles(stage) {
  const dir = join(REPO_ROOT, stage.rel, 'labs')
  if (!existsSync(dir)) return []
  const files = readdirSync(dir).filter((f) => f.endsWith('.py') && !TOOLING.includes(f))
  return [...files.filter((f) => !f.startsWith('test_')).sort(), ...files.filter((f) => f.startsWith('test_')).sort()]
}

/**
 * Inserts the "Run the code lab" section at the stage's test command (lines before heading
 * promotion, so the section heading is written `### `). A one-line run instruction ending in ":"
 * right above the command is replaced; other prose above it stays. When the command sits directly
 * under a heading, that heading keeps the section and no new one is added. Returns null when this
 * part has no test command.
 */
function addCodeLab(lines, stage, files) {
  const at = lines.findIndex((line, i) => /^```(bash|sh)?$/.test(line.trim()) && TEST_COMMAND.test(lines[i + 1] ?? ''))
  if (at === -1) return null
  let start = at
  let above = at - 1
  while (above >= 0 && !lines[above].trim()) above--
  if (above >= 0 && lines[above].trim().endsWith(':') && !HEADING.test(lines[above]) && !lines[above - 1]?.trim()) start = above
  let before = start - 1
  while (before >= 0 && !lines[before].trim()) before--
  const underHeading = before >= 0 && HEADING.test(lines[before])
  const close = lines.indexOf('```', at + 1)
  const command = lines.slice(at, close + 1).map((line) => (TEST_COMMAND.test(line) ? `${line} -v` : line))
  const section = [
    ...(underHeading ? [] : ['### Run the code lab', '']),
    "Run this stage's Python lab in your terminal to see each idea in the stage hold. It needs Python 3.10 or later and nothing else: the standard library and SQLite only.",
    '',
    '| File | What it is |',
    '| --- | --- |',
    ...files.map((f) => `| [${f}](${GITHUB}/${stage.rel}/labs/${f}) | ${f.startsWith('test_') ? 'Tests: one test per behaviour this stage teaches' : 'Lab code: read this first'} |`),
    '',
    'From the root of your local clone of the repository, run:',
    '',
    ...command,
    '',
    '`-v` prints one line per test, and each test name states one behaviour. Read a test, change one value in the lab code, predict which test fails, and run it again.',
  ]
  return [...lines.slice(0, start), ...section, ...lines.slice(close + 1)]
}

/** Drops the course's Node simulator checks from command blocks: the site's labs are Python only. */
const dropNodeChecks = (lines) => lines.filter((line) => !new RegExp(`^node ${COURSE}/tools/test_simulator\\.cjs\\b`).test(line))

/** Escapes `;` in Mermaid sequence-diagram messages (the text after the arrow's `:`). */
function escapeSequenceSemicolons(lines) {
  const out = [...lines]
  let sequence = false
  let inMermaid = false
  lines.forEach((line, i) => {
    if (/^```mermaid\s*$/.test(line.trim())) [inMermaid, sequence] = [true, false]
    else if (inMermaid && line.trim() === '```') inMermaid = false
    else if (inMermaid && line.trim() === 'sequenceDiagram') sequence = true
    else if (inMermaid && sequence && /--?>>?|-[x)]/.test(line)) {
      const colon = line.indexOf(':')
      if (colon !== -1) out[i] = line.slice(0, colon + 1) + line.slice(colon + 1).replace(/;/g, '#59;')
    }
  })
  return out
}

/** British spelling for prose, leaving code spans, link targets, URLs and HTML tags alone. */
function britishProse(lines) {
  const out = [...lines]
  eachProseLine(lines, (line, i) => {
    out[i] = line
      .split(/(`[^`]*`|\]\([^)]*\)|<[^>]+>|https?:\/\/\S+)/)
      .map((piece, k) => (k % 2 ? piece : siteText(piece)))
      .join('')
    if (/^\s*\|/.test(out[i])) out[i] = siteTableRow(out[i])
  })
  return out
}

/** Every relative link and anchor of the generated files resolves, or the import fails. */
function checkLinks(files) {
  for (const [file, markdown] of files) {
    for (const [, target] of markdown.matchAll(/\]\(((?!https?:|\/)[^)]*)\)/g)) {
      const [path, anchor] = target.split('#')
      const dest = path ? posix.join(posix.dirname(file), path) : file
      if (!files.has(dest)) throw new Error(`${OUT_REL}/${file}: link to a missing lesson file: ${target}`)
      if (anchor && !headingAnchors(files.get(dest)).has(anchor)) throw new Error(`${OUT_REL}/${file}: anchor not found: ${target}`)
    }
  }
}

/** Trims blank lines at both ends and collapses runs of blank lines. */
const tidy = (lines) => lines.join('\n').replace(/\n{3,}/g, '\n\n').trim()

// ------------------------------------------------------------------ import

function courseCommit() {
  const git = (...args) => execFileSync('git', args, { cwd: REPO_ROOT, encoding: 'utf8' }).trim()
  const dirty = git('status', '--porcelain', '--', `${COURSE}/stages`)
  if (dirty) throw new Error(`${COURSE}/stages has uncommitted changes; commit them first so source.json names the exact commit:\n${dirty}`)
  return git('log', '-1', '--format=%H', '--', COURSE)
}

export function importCourse() {
  const commit = courseCommit()
  const dirs = readdirSync(join(REPO_ROOT, COURSE, 'stages'))
    .filter((d) => /^\d{2}-/.test(d) && existsSync(join(REPO_ROOT, COURSE, 'stages', d, 'guide.md')))
    .sort()
  const stages = dirs.map(parseStage)
  const stagesByDir = new Map(stages.map((s) => [s.dir, s]))

  const files = new Map()
  const labs = new Map()
  for (const stage of stages) {
    const pages = buildLab(stage)
    for (const page of pages) labs.set(`${stage.out}/${page.name}.html`, page.html)
    const anchors = pages.flatMap((page) => page.anchors)
    let linked = false
    const pyFiles = labFiles(stage)
    let codeLab = false
    for (const part of stage.parts) {
      const body = [...(part.n === 1 ? stage.preamble : []), ...part.lines]
      let lines = dropPackageSentences(rewriteLinks(cutTooling(body), { base: stage.rel, where: `${stage.rel}/guide.md`, here: partFile(stage, part), stagesByDir }))
      for (const [, anchor] of lines.join('\n').matchAll(new RegExp(`\\]\\(/labs/system-design/${stage.out}/[a-z]+\\.html#([a-z-]+)\\)`, 'g'))) {
        if (!anchors.includes(anchor)) throw new Error(`${stage.rel}/guide.md: links #${anchor}, which its guide.html has no interactive block for`)
        linked = true
      }
      if (pages.length) lines = addLabFence(lines, stage, pages)
      lines = dropNodeChecks(lines)
      const withLab = pyFiles.length && !codeLab ? addCodeLab(lines, stage, pyFiles) : null
      if (withLab) [lines, codeLab] = [withLab, true]
      const text = tidy(promote(escapeSequenceSemicolons(britishProse(lines))))
      const markdown = `${HEADER}# ${lessonTitle(stage, part)}\n\n${text}\n`
      const hit = markdown.match(PLACEHOLDER)
      if (hit) throw new Error(`${stage.rel}/guide.md, part ${part.n}: placeholder "${hit[0]}"`)
      if (wordCount(markdown) <= WORD_LIMIT) {
        files.set(partFile(stage, part), markdown)
        continue
      }
      const cut = text.search(/^## Interview\b/m)
      if (cut === -1) throw new Error(`${stage.rel}/guide.md, part ${part.n}: over ${WORD_LIMIT} words with no "Interview" heading to split at`)
      const extra = { n: `${part.n}b`, title: 'Staff interview practice' }
      files.set(partFile(stage, part), `${HEADER}# ${lessonTitle(stage, part)}\n\n${text.slice(0, cut).trim()}\n`)
      files.set(partFile(stage, extra), `${HEADER}# ${lessonTitle(stage, extra)}\n\n${text.slice(cut).trim()}\n`)
      stage.extra = { after: part.n, part: extra }
    }
    if (pyFiles.length && !codeLab) throw new Error(`${stage.rel}: labs/ has Python files but guide.md gives no \`python3 …/labs/test_*.py\` command`)
    if (pages.length && !linked) throw new Error(`${stage.rel}/guide.md: never links its lab, so no lesson would show it`)
  }

  // Each ADR becomes a lesson, titled "ADR-NNN: <title>" in sentence case.
  const decisions = []
  for (const name of readdirSync(join(REPO_ROOT, ADR_REL)).filter((f) => ADR_PATH.test(`${ADR_REL}/${f}`)).sort()) {
    const where = `${ADR_REL}/${name}`
    const [first, ...rest] = readFileSync(join(REPO_ROOT, where), 'utf8').split('\n')
    const h1 = first.match(/^# (ADR-\d{3}): (.+)$/)
    if (!h1) throw new Error(`${where}: first line is not "# ADR-NNN: <title>"`)
    const file = adrFile(name.replace(/\.md$/, ''))
    const title = `${h1[1]}: ${sentenceCase(h1[2])}`
    const text = tidy(britishProse(dropPackageSentences(rewriteLinks(cutTooling(rest), { base: ADR_REL, where, here: file, stagesByDir }))))
    const markdown = `<!-- Generated by site/scripts/sd-course-import.mjs from ${where}. Edit the ADR there. -->\n# ${title}\n\n${text}\n`
    const hit = markdown.match(PLACEHOLDER)
    if (hit) throw new Error(`${where}: placeholder "${hit[0]}"`)
    files.set(file, markdown)
    decisions.push({ file, title })
  }

  const takeaways = readTakeaways()
  for (const [file, markdown] of files) {
    const left = markdown.split('\n').find((line) => TOOLING_LEFT.test(line) || /\bStages? \d/.test(line.replace(/`[^`]*`/g, '')))
    if (left && !/^```|^\s*[A-Za-z]+\[|-->/.test(left)) throw new Error(`${OUT_REL}/${file}: course bookkeeping or numbering left: ${left.slice(0, 160)}`)
    files.set(file, addTakeaways(markdown, file, takeaways))
  }
  for (const file of takeaways.keys()) if (!files.has(file)) throw new Error(`${TAKEAWAYS_REL}: ${file} is not a generated lesson`)
  checkLinks(files)
  // The curriculum (site/src/lib/sd-course.ts) lists exactly these files, under these titles.
  const listed = new Map(SD_LESSONS.map((l) => [SD_COURSE_PAGES[l.source], l.title]))
  for (const [file, markdown] of files) {
    const h1 = markdown.split('\n')[1].slice(2)
    if (!listed.has(file)) throw new Error(`${OUT_REL}/${file} is not a lesson in sd-course.ts`)
    if (listed.get(file) !== h1) throw new Error(`${OUT_REL}/${file}: title "${h1}" but sd-course.ts says "${listed.get(file)}"`)
  }
  for (const file of listed.keys()) if (!files.has(file)) throw new Error(`sd-course.ts lists ${file}, which the import does not write`)
  for (const [file, markdown] of files) {
    if (wordCount(markdown) > WORD_LIMIT) throw new Error(`${OUT_REL}/${file}: ${wordCount(markdown)} words, over ${WORD_LIMIT}`)
  }

  // Write each file to its lesson's source, `<module>/<lesson slug>.md`, its links to the others too.
  const target = new Map(Object.entries(SD_COURSE_PAGES).map(([source, file]) => [file, source.slice(OUT_REL.length + 1)]))
  const out = join(REPO_ROOT, OUT_REL)
  rmSync(out, { recursive: true, force: true })
  for (const [file, markdown] of files) {
    const to = target.get(file)
    const relinked = markdown.replace(/\]\(((?!https?:|\/)[^)#]+)(#[^)]*)?\)/g, (_, path, anchor = '') =>
      `](${posix.relative(posix.dirname(to), target.get(posix.join(posix.dirname(file), path)))}${anchor})`)
    mkdirSync(dirname(join(out, to)), { recursive: true })
    writeFileSync(join(out, to), relinked)
  }
  const source = {
    course: COURSE,
    commit,
    stages: stages.map((s) => ({
      dir: s.dir,
      title: s.title,
      lessons: s.parts.flatMap((p) => [p, ...(s.extra?.after === p.n ? [s.extra.part] : [])]).map((p) => ({ file: target.get(partFile(s, p)), title: lessonTitle(s, p) })),
    })),
    decisions: decisions.map((d) => ({ ...d, file: target.get(d.file) })),
  }
  writeFileSync(join(out, 'source.json'), `${JSON.stringify(source, null, 2)}\n`)
  const labsOut = join(REPO_ROOT, LABS_REL)
  rmSync(labsOut, { recursive: true, force: true })
  for (const [file, html] of labs) {
    mkdirSync(dirname(join(labsOut, file)), { recursive: true })
    writeFileSync(join(labsOut, file), html)
  }
  // The folder is a track folder of learn/: put back the README indexes sync writes there.
  writeRepoIndexes(REPO_ROOT)
  return { stages: stages.length, lessons: files.size, labs: labs.size, commit }
}

if (import.meta.main) {
  const r = importCourse()
  console.log(`sd-course import: ${r.lessons} lessons and ${r.labs} labs from ${r.stages} stages at ${r.commit.slice(0, 8)} into ${OUT_REL}/ and ${LABS_REL}/`)
}
