/**
 * Vendors the theory pages of the RAG & Agents Engineering course
 * (`courses/rag-agents-engineering/`, merged into this repository on 30 November 2026) into
 * `RAG_THEORY` (repo-paths.ts; AI Engineering integration, task FE-01).
 * The course folder stays the place to edit them; this copy is regenerated, never edited.
 *
 *   npm run import:rag-theory            (reads ../courses/rag-agents-engineering)
 *   npm run import:rag-theory -- --from <another checkout of the course folder>
 *
 * The pages to write are the `source` of every lesson in rag-tracks.ts (the course's export),
 * so export the curriculum first. Each copy is `learn/ai-engineering/<track>/<module>/<lesson
 * slug>.md`, and RAG_COURSE_PAGES names the course page it comes from. A module
 * `<part>/<module>/` in the course keeps its theory in `mandatory/theory/` and
 * `optional/theory/`:
 *  - its module page `mandatory/theory/README.md` splits into the overview lesson (everything
 *    but the Lessons table and the interview questions) and the interview questions lesson
 *    (`00_overview.md` and `99_interview_questions.md` in RAG_COURSE_PAGES); its meta line and
 *    footer go;
 *  - each lesson page `<tier>/theory/NN_<lesson>/README.md` becomes its lesson's copy, its header
 *    line reduced to the notebooks and its previous/next footer dropped (the site has its own).
 * Transforms, outside code:
 *  - links between theory pages become relative links between the vendored files, which
 *    `learn.mjs` turns into /learn URLs; a heading anchor becomes the site's `lesson-…` id
 *    of its `## ` section. Labs link to /labs/rag/<module>/, SVG figures to
 *    /learn-assets/rag/<module>/ (both copied into public/), anything else in the course
 *    folder to GitHub, in this repository. A GitHub or Colab link to the course folder, in this repository
 *    or in the old course repository (github.com/Sourav692/rag-agents-engineering/blob|tree/main/<path>), is read
 *    as <path> in the course folder. A link that resolves to nothing fails the import;
 *  - `<!-- lab: … -->` becomes a ```lab fence (src and title lines); a Mermaid diagram followed
 *    by `<!-- animated: … -->` becomes an ```animated fence holding that SVG figure (FE-12),
 *    which shows its finished frame without script, so the Mermaid version is not kept;
 *  - American spellings become British (src/lib/spelling.ts), except the names it allows
 *    and external link titles; "TL;DR" headings become "In short"; a bare "M13" becomes a
 *    link to that module's overview;
 *  - the course's own numbering becomes the site's (IA-08): "M13" becomes that module's site
 *    code (T6.2), "Lesson 13.2", "M13.2", "notebook 13.2" and a link labelled "13.2" become
 *    "lesson 2 of T6.2", and "Part VI" becomes that track's code (T7). The codes come from
 *    rag-tracks.ts, so export the curriculum before importing;
 *  - the lesson header's notebook links show readable titles, not file names (PQ-07).
 * Labs are rewritten for the site (Phase 2, FE-08): their Google Fonts links go (font-src 'self'
 * blocks them) and they load /labs/_site-tokens.css and /labs/_site-lab.js, which give them the
 * site's tokens, embedded mode and theme. A lab that would make a request (fetch, XHR, sockets,
 * dynamic import, an external src, href or url()) fails the import (SEC-02): labs run offline.
 * Interview guides: a lesson folder may hold a `guide.html` (course-content skill, guide step), a
 * standalone page copied to /guides/rag/<track>/<module>/<lesson>.html. Its Google Fonts links
 * become /guides/_fonts/guide-fonts.css (self-hosted, since font-src 'self' blocks Google's),
 * and the lesson gets a ```guide fence after its "What you'll learn" callout. A guide that would
 * load anything from another origin (a script, stylesheet, image or frame src, an external
 * url(), a request) fails the import; plain <a href> links out (GitHub, Colab) are fine.
 * An animated figure that could run script or make a request (a script, an event handler, an
 * src or href, an external url()) fails the import, as a lab does.
 * The import fails on a placeholder (TODO, TBD, XXX, [FILL), on an exported page with no course
 * page, and when the course folder has uncommitted theory changes, so `source.json` names
 * the exact commit (the last commit of this repository that touched the course folder).
 */
import { execFileSync } from 'node:child_process'
import { cpSync, existsSync, mkdirSync, readdirSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs'
import { basename, dirname, join, relative, resolve, sep } from 'node:path'
import { britishSpelling, SPELLING_ALLOWED } from '../src/lib/spelling.ts'
import { githubSlug, readingSlug } from './learn.mjs'
import { RAG_COURSE_PAGES, RAG_LESSONS, RAG_MODULES, RAG_TRACKS } from '../src/lib/rag-tracks.ts'
import { writeRepoIndexes } from './repo-indexes.mjs'
import { namesVendor, siteText } from './site-text-edits.mjs'
import { RAG_COURSE, RAG_THEORY } from '../src/lib/repo-paths.ts'

const REPO = 'Sourav692/Forward-Deployed-Engineer-Interview-Prep'
// The course's folder in REPO. GitHub and Colab links to it, in REPO or in its former repository, are read as course paths.
const COURSE_DIR = RAG_COURSE
const OLD_COURSE_URL = /^https:\/\/(?:github\.com|colab\.research\.google\.com\/github)\/Sourav692\/(?:rag-agents-engineering\/(?:blob|tree)\/main|Forward-Deployed-Engineer-Interview-Prep\/(?:blob|tree)\/main\/courses\/rag-agents-engineering)\/([^?#]*)(#.*)?$/
const SITE = resolve(import.meta.dirname, '..')
const OUT = join(SITE, '..', RAG_THEORY)
const ASSETS = join(SITE, 'public', 'learn-assets', 'rag')
const LABS = join(SITE, 'public', 'labs', 'rag')
const GUIDES = join(SITE, 'public', 'guides', 'rag')
const PLACEHOLDER = /\[FILL\b|\bTODO\b|\bTBD\b|\bXXX\b/
const HEADER = '<!-- Generated by site/scripts/rag-theory-import.mjs from rag-agents-engineering. Edit the source there. -->\n'
const posix = (p) => p.split(sep).join('/')
const TIERS = ['mandatory', 'optional']
// Course paths of the copied files: labs by module, and SVG figures by their path under `theory/`.
const LAB_PATH = /^p\d\d_[^/]+\/(m\d\d_[^/]+)\/(?:mandatory|optional)\/theory\/(?:.*\/)?interactive\/([^/]+\.html)$/
const SVG_PATH = /^p\d\d_[^/]+\/(m\d\d_[^/]+)\/(?:mandatory|optional)\/theory\/(.+\.svg)$/

// ------------------------------------------------------------------ text transforms

/** British spelling for every word of `text`, leaving allowed names, paths and identifiers. */
export function britishText(text) {
  const kept = []
  for (const [re] of SPELLING_ALLOWED) text = text.replace(re, (m) => `\u0000${kept.push(m) - 1}\u0000`)
  text = text.replace(/\S+/g, (tok) => (/[_/\\]/.test(tok) ? tok : tok.replace(/[A-Za-z]+/g, britishSpelling)))
  return text.replace(/\u0000(\d+)\u0000/g, (_, i) => kept[i])
}

/** A heading's text as the site shows it. */
const siteHeading = (text) => (text.trim() === 'TL;DR' ? 'In short' : britishText(text))

/**
 * Maps every line outside fenced code through `fn`, with inline code spans masked so a
 * link whose text is code (`[`a.ipynb`](…)`) still reaches `fn` whole. `raw` sees the
 * unmasked line first; `fenced(line, lang)` maps lines inside a fence (default: unchanged).
 */
function mapProseLines(md, fn, { raw = (l) => l, fenced = (l) => l } = {}) {
  let fence = null
  let lang = ''
  return md
    .split('\n')
    .map((line) => {
      const marker = line.match(/^\s*(`{3,}|~{3,})(\w*)/)
      if (fence) {
        if (marker && marker[1][0] === fence[0] && marker[1].length >= fence.length && !marker[2]) {
          fence = null
          return line
        }
        return fenced(line, lang)
      }
      if (marker) {
        fence = marker[1]
        lang = marker[2]
        return line
      }
      const code = []
      const masked = raw(line).replace(/`+[^`\n]*?`+/g, (m) => `\u0001${code.push(m) - 1}\u0001`)
      return fn(masked).replace(/\u0001(\d+)\u0001/g, (_, i) => code[i])
    })
    .join('\n')
}

/**
 * Course file names in prose as readable titles (PQ-07): a link whose text is a file name
 * (`[`deep_agent_overview.md`](…)`) and a numbered course file named in code
 * (`01a_AGENTIC_RAG_ARCHITECTURES.md`). Data files the lessons work with (`refunds.md`) stay.
 */
export function fileNamesAsTitles(line) {
  return line
    .replace(/\[`([^`\n]+\.(?:ipynb|md|py))`\]\(/g, (_, file) => `[${fileTitle(basename(file))}](`)
    .replace(/`(\d{2}[a-z]?_[\w-]+\.(?:ipynb|md))`/g, (_, file) => `*${fileTitle(file)}*`)
}

/**
 * Course numbers inside a diagram: every line of a Mermaid fence, and only the text between
 * tags in an animated SVG fence, so path data such as `M20 42` is never read as a module code.
 */
export function renumberDiagram(line, lang, renumber) {
  if (lang === 'mermaid') return renumber(line)
  if (lang === 'animated') return line.replace(/(^|>)([^<]+)(?=<|$)/g, (_, open, text) => open + renumber(text))
  return line
}

/**
 * One line of prose: link targets get `link(target)`, internal link text and plain text
 * get British spelling, and a bare module code outside headings and links gets `moduleLink(code)`.
 */
export function transformLine(line, { link, moduleLink, renumber = (t) => t }) {
  const heading = line.match(/^#{1,6}\s+/)?.[0] ?? ''
  if (heading && line.slice(heading.length).trim() === 'TL;DR') return `${heading}In short`
  return (
    heading +
    line
      .slice(heading.length)
      .split(/(!?\[[^\]]*\]\([^)\s]+\))/g)
      .map((part, i) => {
        if (i % 2 === 1) {
          const [, bang, label, target] = part.match(/^(!?)\[([^\]]*)\]\(([^)\s]+)\)$/)
          return `${bang}[${/^https?:/.test(target) ? label : renumber(britishText(label), true)}](${link(target)})`
        }
        const text = britishText(part)
        if (heading) return renumber(text)
        return text
          .split(/(?<![\w/[.])(M\d{2})(?![\d.]?\d)\b/g)
          .map((bit, j) => (j % 2 === 1 ? (moduleLink(bit) ?? renumber(bit)) : renumber(bit)))
          .join('')
      })
      .join('')
  )
}

// ------------------------------------------------------------------ labs

const REQUESTS = /\bfetch\s*\(|XMLHttpRequest|WebSocket|EventSource|sendBeacon|\bimport\s*\(|\b(?:src|href)=["']?https?:|url\(\s*["']?https?:/

/** A lab as the site serves it: no Google Fonts, the site's tokens and glue script, no requests. */
export function siteLab(html, name) {
  const out = html
    .replace(/[ \t]*<link[^>]+fonts\.(?:googleapis|gstatic)\.com[^>]*>\n?/g, '')
    .replace('</head>', '<link rel="stylesheet" href="/labs/_site-tokens.css">\n<script src="/labs/_site-lab.js"></script>\n</head>')
  if (!out.includes('/labs/_site-lab.js')) throw new Error(`${name}: no </head> to add the site tokens to`)
  const request = out.match(REQUESTS)
  if (request) throw new Error(`${name}: makes a request (${request[0]}); labs must run offline`)
  return out
}

const GUIDE_FONTS = '<link rel="stylesheet" href="/guides/_fonts/guide-fonts.css">'
// Anything a guide would load from another origin; <a href> links are not loads.
const GUIDE_LOADS = /<(?!a\b)\w+\b[^>]*\s(?:src|href|srcset|data)\s*=\s*["']?(?:https?:)?\/\/|url\(\s*["']?(?:https?:)?\/\/|@import|\bfetch\s*\(|XMLHttpRequest|WebSocket|EventSource|sendBeacon|\bimport\s*\(/i

/** An interview guide as the site serves it: self-hosted fonts, nothing loaded from elsewhere. */
export function siteGuide(html, name) {
  const out = html
    .replace(/[ \t]*<link[^>]+(?:rel="preconnect"[^>]+fonts\.(?:googleapis|gstatic)\.com|fonts\.googleapis\.com\/css)[^>]*>\n?/g, '')
    .replace('</title>', `</title>\n${GUIDE_FONTS}`)
  if (!out.includes(GUIDE_FONTS)) throw new Error(`${name}: no <title> to add the guide fonts after`)
  if (!/<title>[^<]+<\/title>/.test(out)) throw new Error(`${name}: no <title>`)
  const load = out.match(GUIDE_LOADS)
  if (load) throw new Error(`${name}: loads from another origin (${load[0].slice(0, 80)}); guides are self-contained`)
  return out
}

/** The ```guide fence goes after the "What you'll learn" callout, or before the first `## ` section after it. */
export function withGuideFence(md, src, title) {
  const fence = `\`\`\`guide\nsrc: ${src}\ntitle: ${title}\n\`\`\`\n`
  const callout = md.match(/^> \*\*What you'll learn\*\*\n(?:>.*\n)*/m)
  if (callout) return md.slice(0, callout.index + callout[0].length) + '\n' + fence + md.slice(callout.index + callout[0].length)
  const at = md.search(/^## /m)
  if (at < 0) throw new Error('no "What you\'ll learn" callout and no ## section to put the guide before')
  const next = md.slice(at + 3).search(/^## /m)
  const where = next < 0 ? md.length : at + 3 + next
  return md.slice(0, where) + fence + '\n' + md.slice(where)
}

/**
 * An animated diagram (`diagrams/*.anim.html`) as the ```animated fence body (FE-12): the figure
 * without the file's comments, its text in British spelling. Fails on anything that could run
 * script or make a request; the only url() allowed is a reference to the figure's own markers.
 */
export function siteAnimation(html, name) {
  const fig = html.replace(/\s*<!--[\s\S]*?-->/g, '').trim()
  if (!fig.startsWith('<figure class="anim')) throw new Error(`${name}: not an animated figure`)
  const bad = fig.match(/<(?:script|iframe|object|embed|foreignObject)\b|\son[a-z]+\s*=|\s(?:src|href|xlink:href)\s*=|url\(\s*["']?(?!#)|```/i)
  if (bad) throw new Error(`${name}: ${bad[0]} is not allowed in an animated diagram`)
  return fig
    .replace(/>([^<]+)</g, (_, text) => `>${britishText(text)}<`)
    .replace(/\saria-label="([^"]*)"/g, (_, text) => ` aria-label="${britishText(text)}"`)
}

// ------------------------------------------------------------------ course pages

/** The parts of a module page: its overview and its interview questions. */
export function splitModulePage(md) {
  const lines = md.replace(/\n---\n\*Previous:[\s\S]*$/, '\n').split('\n')
  const meta = lines.findIndex((l) => /^\*Part [IVX]+ · /.test(l))
  if (meta !== -1) lines.splice(meta, 1)
  const sections = lines.join('\n').split(/(?=^## )/m)
  const interview = sections.find((s) => s.startsWith('## Interview Spotlight'))
  const overview = sections
    .filter((s) => s !== interview && !s.startsWith('## Lessons\n'))
    .join('')
    .replace(/ Each idea has a page in the folder of the lesson that teaches it, listed under \[Lessons\]\([^)]*\)\. This page has the overview, the interview questions and the takeaways\./, '')
  if (!interview) throw new Error('no "## Interview Spotlight" section')
  const [heading, ...body] = interview.split('\n')
  return { overview, interview: `# Interview questions\n\n${body.join('\n').trim()}\n`, spotlight: heading.slice(3) }
}

// How a word in a notebook file name is spelled on the site, where its case matters. Keep in
// step with CASED in the course's scripts/export_site_curriculum.py.
const CASED = Object.fromEntries([
  ...['a2a', 'ai', 'api', 'aws', 'crag', 'ec2', 'gpt', 'hf', 'json', 'llm', 'mcp', 'pdf', 'rag', 'sql', 'sse', 'ui', 'url'].map((w) => [w, w.toUpperCase()]),
  ['apis', 'APIs'], ['llms', 'LLMs'], ['python', 'Python'], ['flask', 'Flask'], ['groq', 'Groq'], ['openai', 'OpenAI'],
  ['langchain', 'LangChain'], ['langgraph', 'LangGraph'], ['llamaindex', 'LlamaIndex'], ['hyde', 'HyDE'],
])

/** A readable title for a notebook file: `02a_creating_an_mcp_server.ipynb` is "Creating an MCP server". */
export function fileTitle(name) {
  const stem = name.replace(/\.[^.]+$/, '').replace(/^\d+[a-z]?_/, '')
  const words = stem.split(/[_\-\s]+/).filter(Boolean)
  // A name typed all in capitals (`01a_AGENTIC_RAG_ARCHITECTURES.md`) reads as normal words; in a mixed
  // name a capitalised word is an acronym (`LCEL_Introduction`) and stays.
  const shouting = words.every((w) => w === w.toUpperCase())
  const title = words.map((w) => CASED[w.toLowerCase()] ?? (shouting ? w.toLowerCase() : w)).join(' ')
  return britishText(title.charAt(0).toUpperCase() + title.slice(1))
}

/**
 * A lesson page without its header line and footer. Its notebooks move to a "Run the notebooks"
 * section before Key Takeaways, each with a GitHub and a Colab link (the Colab target is
 * `colab:<course path>`, which `link` resolves). A notebook that names a vendor platform stays in
 * the course and off the site (site-text-edits.mjs).
 */
export function trimLessonPage(md) {
  let section = ''
  const body = md
    .replace(/\n---\n\*Previous:[\s\S]*$/, '\n')
    .replace(/^\*\[M\d+ theory\]\([^)]*\) · Lesson [\d.]+ · (?:Notebooks: (.*?) · )?\[All theory pages\]\([^)]*\)\*\n?/m, (_, nbs) => {
      const kept = (nbs ?? '').split(/, (?=\[`)/).filter((nb) => nb && !namesVendor(nb))
      section = notebookSection(kept)
      return ''
    })
  if (!section) return body
  const at = body.indexOf('\n## Key Takeaways')
  if (at < 0) return body.trim() ? `${body.trimEnd()}\n\n${section}` : section
  return `${body.slice(0, at)}\n${section}${body.slice(at)}`
}

/** The "Run the notebooks" section for header entries such as "[`01b_tool_use.ipynb`](path) (optional)". */
function notebookSection(entries) {
  if (!entries.length) return ''
  const rows = entries.map((entry) => {
    const [, file, target, rest] = entry.match(/^\[`([^`]+)`\]\(([^)\s]+)\)(.*)$/)
    const optional = rest.includes('optional') ? ' (optional)' : ''
    const colab = file.endsWith('.ipynb') ? `[Open in Colab](colab:${target})` : 'Run locally'
    return `| ${fileTitle(file)}${optional} | [Open on GitHub](${target}) | ${colab} |`
  })
  return [
    '## Run the notebooks',
    '',
    'The code for this lesson is in these notebooks. Colab runs one in your browser: install the packages its first cell imports and set the API keys it reads. To run every notebook as written, clone the repository and use its uv environment.',
    '',
    '| Notebook | GitHub | Colab |',
    '|---|---|---|',
    ...rows,
    '',
  ].join('\n')
}

const ROMAN = { I: 1, V: 5, X: 10 }
const roman = (r) => [...r].reduce((n, c, i) => (ROMAN[c] < (ROMAN[r[i + 1]] ?? 0) ? n - ROMAN[c] : n + ROMAN[c]), 0)

/**
 * Rewrites the course's numbering into the site's: `moduleCode('13')` and `partCode(6)` give the
 * site codes (or null, leaving the text alone). `label` also maps a link whose whole text is "13.2".
 */
export function makeRenumber(moduleCode, partCode) {
  const lesson = (word, n, m) => {
    const code = moduleCode(n)
    return code ? `${word} ${Number(m)} of ${code}` : null
  }
  return (text, label = false) => {
    if (label && /^\d{1,2}\.\d{1,2}$/.test(text)) {
      const [n, m] = text.split('.')
      return lesson('lesson', n.padStart(2, '0'), m) ?? text
    }
    return text
      .replace(/\b([Ll]essons) (\d{1,2})\.(\d{1,2})( and | to | or |, )(\d{1,2})\.(\d{1,2})\b/g, (all, w, n1, m1, sep, n2, m2) => {
        const [a, b] = [moduleCode(n1.padStart(2, '0')), moduleCode(n2.padStart(2, '0'))]
        if (!a || !b) return all
        return a === b ? `${w} ${Number(m1)}${sep}${Number(m2)} of ${a}` : `${w.slice(0, -1)} ${Number(m1)} of ${a}${sep}lesson ${Number(m2)} of ${b}`
      })
      .replace(/\b(in|from) (\d{1,2})\.(\d{1,2})(?= (?:does|do|did|shows|showed|uses|used|builds|built)\b)/g, (all, w, n, m) => {
        const code = moduleCode(n.padStart(2, '0'))
        return code ? `${w} lesson ${Number(m)} of ${code}` : all
      })
      .replace(/\b([Ll]esson|[Nn]otebook) (\d{1,2})\.(\d{1,2})\b/g, (all, w, n, m) => lesson(w, n.padStart(2, '0'), m) ?? all)
      .replace(/(?<![\w/[.])M(\d{2})\.(\d{1,2})\b/g, (all, n, m) => lesson('lesson', n, m) ?? all)
      .replace(/(?<![\w/[.])M(\d{2})(?![\d.]?\d)\b/g, (all, n) => moduleCode(n) ?? all)
      .replace(/\bPart ([IVX]+)\b/g, (all, r) => partCode(roman(r)) ?? all)
  }
}

/** Site codes for the course's modules (by two-digit number) and parts (by number), from rag-tracks.ts. */
function siteCodes() {
  const modules = new Map()
  const parts = new Map()
  for (const lesson of RAG_LESSONS.filter((l) => coursePageOf(l.source).endsWith('/00_overview.md'))) {
    const [part, mod] = coursePageOf(lesson.source).split('/').slice(-3, -1)
    const home = RAG_MODULES.find((m) => m.slug === lesson.home)
    modules.set(mod.slice(1, 3), home.code)
    parts.set(Number(part.slice(1, 3)), RAG_TRACKS.find((t) => t.slug === home.track).code)
  }
  return makeRenumber((n) => modules.get(n) ?? null, (k) => parts.get(k) ?? null)
}

/** Headings outside fences, in order. */
function headingsOf(md) {
  const out = []
  let fence = false
  for (const line of md.split('\n')) {
    if (/^\s*(```|~~~)/.test(line)) fence = !fence
    const m = !fence && line.match(/^(#{1,6})\s+(.*?)\s*$/)
    if (m) out.push({ level: m[1].length, text: m[2] })
  }
  return out
}

/** GitHub anchor of each heading -> the site id of its `## ` section ('' above the first). */
function anchorIds(md) {
  const ids = new Map()
  let section = ''
  for (const h of headingsOf(md)) {
    if (h.level <= 2 && h.level > 1) section = `lesson-${readingSlug(siteHeading(h.text)) || 'section'}`
    ids.set(githubSlug(h.text), h.level === 1 ? '' : section)
  }
  return ids
}

// ------------------------------------------------------------------ import

function git(from, ...args) {
  return execFileSync('git', ['-C', from, ...args], { encoding: 'utf8' }).trim()
}

/**
 * The course page a vendored file comes from: `<part>/<module>/00_overview.md` and
 * `99_interview_questions.md` from the module page, `NN_<lesson>.md` from that lesson's page
 * in whichever tier folder holds it.
 */
/** The course page a vendored copy comes from, `<part>/<module>/<NN_page>.md`, as the export names it. */
function coursePageOf(source) {
  const page = RAG_COURSE_PAGES[source]
  if (!page) throw new Error(`${source}: not in RAG_COURSE_PAGES; re-export the curriculum`)
  return page
}

export function coursePage(from, vendored) {
  const [part, mod, file] = vendored.split('/').slice(-3)
  const stem = file.replace(/\.md$/, '')
  const theory = (tier) => join(from, part, mod, tier, 'theory')
  if (stem === '00_overview' || stem === '99_interview_questions') return join(theory('mandatory'), 'README.md')
  const hits = TIERS.map((tier) => join(theory(tier), stem, 'README.md')).filter((f) => existsSync(f))
  if (hits.length !== 1) throw new Error(`${vendored}: ${hits.length ? 'a lesson page in both tiers' : 'no lesson page'} in ${part}/${mod}`)
  return hits[0]
}

/** A part exercise page without its "Back to the part" footer: the site's breadcrumbs lead back. */
export const trimExercisePage = (md) => md.replace(/\n+Back to the part: \[[^\]]*\]\([^)]*\)\s*$/, '\n')

/** The `##` headings of a part exercise, in order: the exercise page renders from them. The course test checks the same list. */
export const EXERCISE_HEADINGS = ['Problem statement', 'What you will learn', 'Before you start', 'Experiment workflow', 'Implementation tasks', 'Record results', 'Done when', 'Common mistakes', 'Interview angle', 'Worked solution']

/**
 * A part exercise page as the site serves it: no footer, the ten headings checked, and the
 * run line's date cut ("Our run, 28 November 2026, x 1.0, offline." becomes "Our run: x 1.0,
 * offline."). The course README keeps the date, as its lab rules ask.
 */
export function siteExercisePage(md, name) {
  const headings = md.replace(/^```[\s\S]*?^```/gm, '').match(/^## .+$/gm)?.map((h) => h.slice(3)) ?? []
  const wrong = EXERCISE_HEADINGS.findIndex((h, i) => headings[i] !== h)
  if (wrong !== -1 || headings.length !== EXERCISE_HEADINGS.length) {
    const at = wrong === -1 ? EXERCISE_HEADINGS.length : wrong
    throw new Error(`${name}: heading ${at + 1} is "${headings[at] ?? '(none)'}", wants "${EXERCISE_HEADINGS[at] ?? '(no more headings)'}"`)
  }
  const run = /^Our run, \d{1,2} [A-Z][a-z]+ \d{4}, (.+), offline\.$/m
  if (!run.test(md)) throw new Error(`${name}: Worked solution has no "Our run, <date>, <versions>, offline." line`)
  return trimExercisePage(md.replace(run, 'Our run: $1, offline.'))
}

export function importTheory(from) {
  if (!existsSync(join(from, 'THEORY.md'))) throw new Error(`${from} is not a rag-agents-engineering checkout`)
  if (git(from, 'status', '--porcelain', '--', ':(glob)p[0-9][0-9]_*/m[0-9][0-9]_*/*/theory/**', ':(glob)p[0-9][0-9]_*/exercise/**'))
    throw new Error('the theory or exercise pages have uncommitted changes; commit them first')
  const commit = git(from, 'log', '-1', '--format=%H', '--', '.')

  // Every page the export names, its vendored path and its anchors.
  const pages = [] // { src, out, md, mod }
  const modules = new Map() // module folder -> { dir, readme, overview }
  const guides = new Map() // public file -> guide HTML
  const copyOf = new Map(Object.entries(RAG_COURSE_PAGES).map(([copy, page]) => [page, copy]))
  for (const lesson of RAG_LESSONS) {
    const out = join(SITE, '..', lesson.source)
    if (dirname(dirname(dirname(out))) !== OUT) throw new Error(`${lesson.source}: not a <track>/<module>/<lesson>.md under ${posix(relative(SITE, OUT))}`)
    const page = coursePageOf(lesson.source)
    const [part, mod] = page.split('/').slice(-3, -1)
    const src = coursePage(from, page)
    if (basename(page) === '00_overview.md') {
      const { overview, interview, spotlight } = splitModulePage(readFileSync(src, 'utf8'))
      const interviewCopy = copyOf.get(`${part}/${mod}/99_interview_questions.md`)
      if (!interviewCopy) throw new Error(`${part}/${mod}: no interview questions page in RAG_COURSE_PAGES`)
      modules.set(mod, { dir: join(from, part, mod), readme: src, overview: out })
      pages.push({ src, out, md: overview, mod })
      pages.push({ src, out: join(SITE, '..', interviewCopy), md: interview, mod, spotlight })
    } else if (basename(page) !== '99_interview_questions.md') {
      let md = trimLessonPage(readFileSync(src, 'utf8'))
      const guide = join(dirname(src), 'guide.html')
      if (existsSync(guide)) {
        const where = posix(relative(from, guide))
        const html = siteGuide(readFileSync(guide, 'utf8'), where)
        const dest = join(GUIDES, posix(relative(OUT, out)).replace(/\.md$/, '.html'))
        const title = html.match(/<title>([^<]+)<\/title>/)[1].replace(/\s+[—–|·-]\s+.*$/, '').trim()
        try {
          md = withGuideFence(md, `/guides/rag/${posix(relative(GUIDES, dest))}`, britishText(title))
        } catch (e) {
          throw new Error(`${where}: ${e.message}`)
        }
        guides.set(dest, html)
      }
      pages.push({ src, out, md, mod })
    }
  }
  // A part's exercise page, `<part>/exercise/README.md`, vendored as `<track>/exercise.md`.
  for (const ex of RAG_TRACKS.flatMap((t) => t.sections.map((s) => s.exercisePage).filter(Boolean))) {
    const out = join(SITE, '..', ex.source)
    if (dirname(dirname(out)) !== OUT || basename(out) !== 'exercise.md') throw new Error(`${ex.source}: not a <track>/exercise.md under ${posix(relative(SITE, OUT))}`)
    const src = join(from, dirname(coursePageOf(ex.source)), 'exercise', 'README.md')
    if (!existsSync(src)) throw new Error(`${ex.source}: the course has no ${posix(relative(from, src))}`)
    pages.push({ src, out, md: siteExercisePage(readFileSync(src, 'utf8'), posix(relative(from, src))), mod: null })
  }
  const moduleOf = new Map([...modules].map(([mod, m]) => [m.readme, mod]))
  // (source file, GitHub anchor) -> (vendored file, site id). A module page's anchors may
  // sit in either half, and a concept anchor on it may name a heading on a lesson page.
  const anchors = new Map()
  for (const p of pages) {
    const known = anchors.get(p.src) ?? new Map()
    for (const [gh, id] of anchorIds(p.md)) known.set(gh, { out: p.out, id })
    if (p.spotlight) known.set(githubSlug(p.spotlight), { out: p.out, id: '' })
    anchors.set(p.src, known)
  }
  const byNum = new Map([...modules].map(([mod, m]) => [mod.slice(1, 3), m]))
  const renumber = siteCodes()

  const errors = []
  const copies = new Map() // source file -> public file
  for (const p of pages) {
    const where = posix(relative(from, p.src))
    const rel = (target) => posix(relative(dirname(p.out), target))
    const findAnchor = (src, anchor) => {
      const hit =
        anchors.get(src)?.get(anchor) ??
        (moduleOf.has(src)
          ? pages.filter((q) => q.mod === moduleOf.get(src)).map((q) => anchors.get(q.src).get(anchor)).find(Boolean)
          : undefined)
      if (!hit) errors.push(`${where}: no heading for #${anchor} in ${posix(relative(from, src))}`)
      return hit
    }
    const link = (target) => {
      if (target.startsWith('colab:')) return link(target.slice(6)).replace(`https://github.com/${REPO}/blob/`, `https://colab.research.google.com/github/${REPO}/blob/`)
      const old = target.match(OLD_COURSE_URL)
      if (old && target.startsWith('https://colab.')) return link(`colab:${posix(relative(dirname(p.src), join(from, decodeURI(old[1]))))}`)
      if (!old && /^(https?:|mailto:)/.test(target)) return target
      const [path, anchor] = old ? [old[1], old[2]?.slice(1)] : target.split('#')
      const abs = old ? resolve(from, decodeURI(path)) : path ? resolve(dirname(p.src), decodeURI(path)) : p.src
      if (anchors.has(abs)) {
        const hit = anchor ? findAnchor(abs, anchor) : { out: pages.find((q) => q.src === abs).out, id: '' }
        if (!hit) return target
        const file = hit.out === p.out ? '' : rel(hit.out)
        return `${file}${hit.id ? `#${hit.id}` : ''}` || '#'
      }
      if (!existsSync(abs)) {
        errors.push(`${where}: broken link ${target}`)
        return target
      }
      const course = posix(relative(from, abs))
      const lab = course.match(LAB_PATH)
      if (lab) {
        copies.set(abs, join(LABS, lab[1], lab[2]))
        return `/labs/rag/${lab[1]}/${lab[2]}`
      }
      const svg = course.match(SVG_PATH)
      if (svg) {
        copies.set(abs, join(ASSETS, svg[1], svg[2]))
        return `/learn-assets/rag/${svg[1]}/${svg[2]}`
      }
      return `https://github.com/${REPO}/${statSync(abs).isDirectory() ? 'tree' : 'blob'}/main/${COURSE_DIR}/${course}${anchor ? `#${anchor}` : ''}`
    }
    const moduleLink = (code) => {
      const m = byNum.get(code.slice(1))
      return m && basename(m.dir) !== p.mod ? `[${renumber(code)}](${rel(m.overview)})` : null
    }
    let md = p.md
      .replace(/^```mermaid\n(?:(?!```)[\s\S])*```\n<!-- animated: (\S+) -->$/gm, (_, anim) => {
        const file = resolve(dirname(p.src), anim)
        if (!existsSync(file)) {
          errors.push(`${where}: animated diagram ${anim} is missing`)
          return ''
        }
        try {
          return `\`\`\`animated\n${siteAnimation(readFileSync(file, 'utf8'), posix(relative(from, file)))}\n\`\`\``
        } catch (e) {
          errors.push(`${where}: ${e.message}`)
          return ''
        }
      })
      .replace(/^<!-- lab: (\S+) -->$/gm, (_, lab) => {
        const file = resolve(dirname(p.src), lab)
        const title = existsSync(file) ? readFileSync(file, 'utf8').match(/<title>([\s\S]*?)<\/title>/)?.[1].trim() : null
        if (!title) errors.push(`${where}: lab ${lab} is missing or has no <title>`)
        return `\`\`\`lab\nsrc: ${link(lab)}\ntitle: ${title}\n\`\`\``
      })
    for (const [mark] of md.matchAll(/^<!-- animated: \S+ -->$/gm)) errors.push(`${where}: ${mark} does not follow a Mermaid diagram`)
    md = mapProseLines(md, (line) => transformLine(line, { link, moduleLink, renumber }), {
      raw: fileNamesAsTitles,
      fenced: (line, lang) => renumberDiagram(line, lang, renumber),
    })
    if (PLACEHOLDER.test(md)) errors.push(`${where}: placeholder ${md.match(PLACEHOLDER)[0]}`)
    md = siteText(posix(relative(join(SITE, '..'), p.out)), md)
    p.md = `${HEADER}${md.replace(/\n{3,}/g, '\n\n').trim()}\n`
  }
  if (errors.length) throw new Error(`${errors.length} problem(s):\n  ${errors.join('\n  ')}`)

  // Labs in a module are all copied, linked or not, so "Open full screen" never 404s.
  for (const [mod, m] of modules) {
    for (const tier of TIERS) {
      const theory = join(m.dir, tier, 'theory')
      for (const lesson of existsSync(theory) ? readdirSync(theory) : []) {
        const dir = join(theory, lesson, 'interactive')
        if (existsSync(dir)) for (const f of readdirSync(dir).filter((f) => f.endsWith('.html'))) copies.set(join(dir, f), join(LABS, mod, f))
      }
    }
  }
  for (const dir of [OUT, ASSETS, LABS, GUIDES]) rmSync(dir, { recursive: true, force: true })
  for (const p of pages) {
    mkdirSync(dirname(p.out), { recursive: true })
    writeFileSync(p.out, p.md)
  }
  for (const [src, dest] of copies) {
    mkdirSync(dirname(dest), { recursive: true })
    if (dest.endsWith('.html')) writeFileSync(dest, siteLab(readFileSync(src, 'utf8'), posix(relative(from, src))))
    else cpSync(src, dest)
  }
  for (const [dest, html] of guides) {
    mkdirSync(dirname(dest), { recursive: true })
    writeFileSync(dest, html)
  }
  writeFileSync(join(OUT, 'source.json'), `${JSON.stringify({ repo: REPO, path: COURSE_DIR, commit }, null, 2)}\n`)
  // The folder is the AI Engineering group of learn/: put back the README indexes that sync
  // writes there, which the clean start above removed.
  writeRepoIndexes(join(SITE, '..'))
  return { pages: pages.length, modules: modules.size, copies: copies.size, guides: guides.size, commit }
}

if (import.meta.main) {
  const at = process.argv.indexOf('--from')
  if (at !== -1 && !process.argv[at + 1]) {
    console.error('usage: node scripts/rag-theory-import.mjs [--from <path to the course folder>]')
    process.exit(2)
  }
  try {
    const r = importTheory(at === -1 ? join(SITE, '..', COURSE_DIR) : resolve(process.argv[at + 1]))
    console.log(`rag theory: ${r.pages} pages from ${r.modules} modules, ${r.copies} labs and figures, ${r.guides} guides, commit ${r.commit.slice(0, 7)}`)
  } catch (error) {
    console.error(`rag theory import failed: ${error.message}`)
    process.exit(1)
  }
}
