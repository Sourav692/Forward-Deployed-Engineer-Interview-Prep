#!/usr/bin/env node
/**
 * The repository layout move (plan .website_spec/status/in-progress/implementation_plan_repo-mirrors-site.md,
 * task RMS-04). Computes, from the curriculum and the sync data, where every content file
 * belongs in the site-shaped tree (learn/<group>/<track>/<module>/, casebook/<slug>/,
 * practice/, interview/<module>/, courses/, archive/), one area at a time. Company packs are
 * private and live in the gitignored gitignored/company-prep/.
 *
 *   node scripts/repo-layout.mjs                      summary: counts per area, unplaced files, file counts
 *   node scripts/repo-layout.mjs --area <area>        the area's move table (old path → new path)
 *   node scripts/repo-layout.mjs --area <area> --apply
 *       git mv each file, rewrite curriculum source strings and every relative Markdown or
 *       HTML link that crosses the move (in moved and unmoved files), append the table to
 *       MOVED_PATHS.md. Does not commit: commit the result alone, with the trailer
 *       `Repo-Layout: move`, so page dates survive (gitDates in learn.mjs).
 *   node scripts/repo-layout.mjs --check              fail when a source sits outside its expected folder
 *   node scripts/repo-layout.mjs --self-test          assert-based checks of the link rewriter
 *
 * Placement rules (plan decisions 2, 3, 5, 6, 7):
 * - A published lesson's file goes to its module folder, named by its lesson slug
 *   (`<slug>.md`; a folder source becomes `<slug>/`). Files beside it with the same stem
 *   (`X.html` next to `X.md`) get the same new stem.
 * - A shared source lives with the first lesson that uses it in site order.
 * - Retired (`excluded`) sources keep their old path under archive/retired-sources/.
 * - Casebook, practice, company prep and the archive list keep their file names.
 * - Another file goes with the area that links to it (when it sits at or below the linking
 *   file's folder) or with the one module folder that took every source of its folder.
 *   Any other file beside an area's sources (an old folder README) goes to
 *   archive/retired-sources/<old path> with that area; a file beside none goes to
 *   archive/<old path> with the archive move (company-prep area).
 */
import { execFileSync } from 'node:child_process'
import { appendFileSync, existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs'
import { dirname, join, posix, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
import assert from 'node:assert/strict'
import { LESSONS, MODULES, RETIRED_MODULES, TRACKS } from '../src/lib/curriculum.ts'
import { LEARN_STAGES, groupOfTrack } from '../src/lib/learn-stages.ts'
import { AREA_TRACKS } from '../src/lib/curriculum-href.ts'
import {
  CASEBOOK_REWRITES,
  INTERVIEW_VIEW,
  REFERENCE_LIBRARY,
} from '../src/lib/repo-paths.ts'

const REPO = resolve(dirname(fileURLToPath(import.meta.url)), '..', '..')
/** Folders this script moved and no other script reads any more. */
const OLD_BEHAVIOURAL = '04_Behavioral_and_Leadership'
const OLD_PRACTICE = '03_Practice_Worksheets_and_Keys'
// The AI Engineering import's old output folder (RAG_THEORY in repo-paths.ts before step 16).
const RAG_THEORY = '01_Concept_Tutorials/RAG_Agents_Engineering'
// The Staff course and its import's output before step 17 (SD_COURSE, SD_COURSE_LESSONS).
const SD_COURSE = '10_AI_System_Design'
const SD_COURSE_LESSONS = '01_Concept_Tutorials/AI_System_Design_Course'
const OLD_COMPANY_PREP = '08_Company_Specific_Prep'

/** The content folders the move empties (plan Facts). */
const CONTENT_ROOTS = [
  '00_Start_Here', '01_Concept_Tutorials', '02_System_Design_Case_Studies', '03_Practice_Worksheets_and_Keys',
  '04_Behavioral_and_Leadership', '05_FDE_Delivery_and_Scoping', '06_Coding_Round_Prep', '07_Last_Day_Revision',
  '08_Company_Specific_Prep', '10_AI_System_Design', '99_Reference_Library', 'ai-system-design', 'test.md',
]
/** Folders of the new tree. A file already under one is never moved again. */
const NEW_ROOTS = ['learn/', 'casebook/', 'practice/', 'interview/', 'gitignored/company-prep/', 'archive/', 'courses/staff-ai-system-design/']
const RETIRED = 'archive/retired-sources'
const STAFF_TRACK = 'staff-ai-system-design'

/** Areas in claim order: an earlier area keeps a file a later one also wants. */
const AREAS = [
  'casebook', 'practice', 'company-prep', 'interview',
  ...LEARN_STAGES.filter((g) => g.tracks.length && g.slug !== 'ai-engineering').map((g) => g.slug),
  'ai-engineering', STAFF_TRACK,
]
/** The folder whose presence means an area has moved (`--check` enforces it from then on). */
const AREA_ROOT = (area) =>
  ({ casebook: 'casebook', practice: 'practice', 'company-prep': 'archive', interview: 'interview', [STAFF_TRACK]: `courses/${STAFF_TRACK}` })[area] ??
  `learn/${area}`
/** Areas whose sources come from an import script: steps 16 and 17 move them by re-running it. */
const IMPORTED = new Set(['ai-engineering', STAFF_TRACK])

const under = (path, dir) => path === dir || path.startsWith(`${dir}/`)
const isPlaced = (path) => NEW_ROOTS.some((root) => path.startsWith(root))
const stemOf = (name) => name.replace(/\.[^./]+$/, '')
const extOf = (name) => name.slice(stemOf(name).length)

/**
 * Where a leftover content file goes (owner's rules, 1 December 2026): one beside an area's
 * sources (an old folder README, or a folder its lessons split) is archived as a retired
 * source with that area; any other is archived under its old path with the archive move.
 * Returns [new path, area, reason].
 */
export const leftoverHome = (file, besideArea) =>
  besideArea
    ? [`${RETIRED}/${file}`, besideArea, 'old folder file, archived']
    : [`archive/${file}`, 'company-prep', 'unlisted file, archived']

// ------------------------------------------------------------------ link rewriting

const SKIP_HREF = /^([a-z][a-z0-9+.-]*:|#|\/|\{)/i

/** Splits Markdown into fenced code (left alone) and prose, and maps prose outside inline code. */
function mapProse(text, fn) {
  const out = []
  let fence = null
  let prose = []
  const flush = () => {
    if (prose.length) out.push(prose.join('\n').split(/(`+[^`\n]*?`+)/g).map((part, i) => (i % 2 ? part : fn(part))).join(''))
    prose = []
  }
  for (const line of text.split('\n')) {
    const marker = line.match(/^\s*(`{3,}|~{3,})/)
    if (fence) {
      out.push(line)
      if (marker && marker[1][0] === fence[0] && marker[1].length >= fence.length) fence = null
    } else if (marker) {
      flush()
      fence = marker[1]
      out.push(line)
    } else prose.push(line)
  }
  flush()
  return out.join('\n')
}

/** Calls `fn(href)` for every link target in `text` and puts back what it returns (null keeps it). */
function mapLinks(text, isMarkdown, fn) {
  const each = (part) =>
    part
      .replace(/\]\(\s*<?([^)\s>]+)>?(\s+"[^"]*")?\s*\)/g, (whole, href, title = '') => {
        const next = fn(href)
        return next === null ? whole : `](${next}${title})`
      })
      .replace(/^(\s{0,3}\[[^\]]+\]:\s*)<?([^\s>]+)>?(\s+.*)?$/gm, (whole, lead, href, rest = '') => {
        const next = fn(href)
        return next === null ? whole : `${lead}${next}${rest}`
      })
      .replace(/\b(href|src)=("|')([^"']+)\2/g, (whole, attr, quote, href) => {
        const next = fn(href)
        return next === null ? whole : `${attr}=${quote}${next}${quote}`
      })
  return isMarkdown ? mapProse(text, each) : each(text)
}

/** The repository path a relative href points to, with the href's suffix, or null to skip it. */
function resolveHref(href, fromFile) {
  if (SKIP_HREF.test(href)) return null
  const cut = href.search(/[?#]/)
  const pathPart = cut === -1 ? href : href.slice(0, cut)
  if (!pathPart) return null
  let decoded = pathPart
  try {
    decoded = decodeURI(pathPart)
  } catch {}
  const target = posix.normalize(posix.join(posix.dirname(fromFile), decoded)).replace(/\/$/, '')
  if (target.startsWith('..') || target === '.') return null
  return { target, suffix: cut === -1 ? '' : href.slice(cut), slash: pathPart.endsWith('/'), encoded: pathPart.includes('%') }
}

/**
 * Rewrites the relative links of one file that moves from `oldFile` to `newFile` (the same
 * path when it stays). `mapPath(old)` gives a target's new path, or null when it stays.
 * Anchors and query strings are kept; absolute URLs, site paths and code are left alone.
 */
export function rewriteLinks(text, oldFile, newFile, mapPath, isMarkdown = true) {
  return mapLinks(text, isMarkdown, (href) => {
    // A script's template literal (`href="${url}"`) is not a path: leave it alone.
    if (href.includes('${')) return null
    const hit = resolveHref(href, oldFile)
    if (!hit) return null
    const moved = mapPath(hit.target)
    if (!moved && oldFile === newFile) return null
    let rel = posix.relative(posix.dirname(newFile), moved ?? hit.target) || '.'
    if (hit.slash) rel += '/'
    if (hit.encoded) rel = encodeURI(rel)
    const next = rel + hit.suffix
    return next === href ? null : next
  })
}

// ------------------------------------------------------------------ the move table

function trackedFiles() {
  return execFileSync('git', ['ls-files', '-z'], { cwd: REPO, encoding: 'utf8', maxBuffer: 1 << 28 }).split('\0').filter(Boolean)
}

/** Site order of a lesson: group, track, module, then the lesson's place in its module. */
function siteOrder() {
  const trackRank = new Map()
  LEARN_STAGES.flatMap((g) => g.tracks).forEach((t, i) => trackRank.set(t, i))
  TRACKS.forEach((t, i) => trackRank.has(t.slug) || trackRank.set(t.slug, 1000 + i))
  const moduleRank = new Map()
  for (const t of TRACKS) t.sections.flatMap((s) => s.modules).forEach((m, i) => moduleRank.set(m, trackRank.get(t.slug) * 1000 + i))
  const lessonRank = new Map()
  for (const m of MODULES) m.lessons.forEach((l, i) => lessonRank.set(`${m.slug}/${l}`, i))
  return (lesson) => [moduleRank.get(lesson.home) ?? 1e9, lessonRank.get(`${lesson.home}/${lesson.slug}`) ?? 999]
}

export function buildTable(files = trackedFiles()) {
  const fileSet = new Set(files)
  const moduleBySlug = new Map(MODULES.map((m) => [m.slug, m]))
  const byDir = new Map()
  for (const f of files) {
    const d = posix.dirname(f)
    byDir.set(d, [...(byDir.get(d) ?? []), f])
  }
  const filesUnder = (dir) => files.filter((f) => under(f, dir))
  // A move PR leaves a stub README.md in each top-level folder it empties (plan step 3); it
  // stays where it is until Part D deletes it.
  const isStub = (f) => CONTENT_ROOTS.some((r) => f === `${r}/README.md` && filesUnder(r).length === 1)

  /** file → { to, area, why } */
  const moves = new Map()
  const conflicts = []
  /** Lesson-level entries for --check: { area, current, expected, what } */
  const sources = []
  /** Renamed lesson files: old file → new stem path, for stem siblings. */
  const renamed = new Map()

  const claim = (file, to, area, why) => {
    if (isPlaced(file) || isStub(file)) return
    const had = moves.get(file)
    if (had) {
      if (had.to !== to) conflicts.push(`${file}: ${had.area} puts it at ${had.to}; ${area} wanted ${to}`)
      return
    }
    moves.set(file, { to, area, why })
  }
  const claimTree = (from, to, area, why) => {
    for (const f of filesUnder(from)) claim(f, to + f.slice(from.length), area, why)
  }

  // Casebook: Casebook_Rewrites/<slug>/ and Interview_View/<slug>/ into casebook/<slug>/.
  for (const f of filesUnder(CASEBOOK_REWRITES)) claim(f, `casebook${f.slice(CASEBOOK_REWRITES.length)}`, 'casebook', 'case')
  for (const f of filesUnder(INTERVIEW_VIEW)) {
    const [first, ...rest] = f.slice(INTERVIEW_VIEW.length + 1).split('/')
    claim(f, rest.length ? `casebook/${first}/interview-view/${rest.join('/')}` : `casebook/interview-view/${first}`, 'casebook', 'interview view')
  }
  // Practice: the worksheet folders sync-content.mjs reads, and the story bank.
  claimTree(`${OLD_PRACTICE}/Customer_Discovery_Worksheets`, 'practice/discovery', 'practice', 'worksheet')
  claimTree(`${OLD_PRACTICE}/System_Design_Worksheets`, 'practice/system-design', 'practice', 'worksheet')
  claimTree(`${OLD_BEHAVIOURAL}/fde_competencies`, 'practice/behavioural', 'practice', 'worksheet')
  claimTree(`${OLD_BEHAVIOURAL}/story_bank.md`, 'practice/behavioural/story_bank.md', 'practice', 'story bank')
  // Company prep, then the archive list of decision 5.
  claimTree(`${OLD_COMPANY_PREP}/Blitzy`, 'gitignored/company-prep/blitzy', 'company-prep', 'company pack')
  for (const pack of ['OpenAI_Applied', 'OpenAI_Anthropic_Pack']) claimTree(`${OLD_COMPANY_PREP}/${pack}`, `gitignored/company-prep/${pack}`, 'company-prep', 'company pack')
  for (const dir of [REFERENCE_LIBRARY, '06_Coding_Round_Prep', 'ai-system-design', 'test.md']) {
    claimTree(dir, `archive/${dir}`, 'company-prep', 'archive (decision 5)')
  }

  // Lessons, in site order, published ones first so a shared source goes to a published home.
  const order = siteOrder()
  const areaOfModule = (slug) => {
    const mod = moduleBySlug.get(slug) ?? moduleBySlug.get(RETIRED_MODULES[slug])
    if (!mod) return null
    if (mod.track in AREA_TRACKS) return { area: AREA_TRACKS[mod.track].slice(1), dir: `${AREA_TRACKS[mod.track].slice(1)}/${mod.slug}` }
    const group = groupOfTrack(mod.track)?.slug
    if (!group) return null
    const area = mod.track === STAFF_TRACK ? STAFF_TRACK : group === 'ai-engineering' ? 'ai-engineering' : group
    return { area, dir: `learn/${group}/${mod.track}/${mod.slug}` }
  }
  const retiredFirst = (l) => (l.publish === 'excluded' ? 1 : 0)
  const lessons = [...LESSONS].sort((a, b) => {
    const [x, y] = [[retiredFirst(a), ...order(a)], [retiredFirst(b), ...order(b)]]
    return x[0] - y[0] || x[1] - y[1] || x[2] - y[2]
  })
  const homeOfSource = new Map()
  const unplacedLessons = []
  for (const lesson of lessons) {
    const src = lesson.source.replace(/\/$/, '')
    const isDir = !fileSet.has(src) && files.some((f) => under(f, src))
    const place = areaOfModule(lesson.home)
    if (!place) {
      unplacedLessons.push(`${lesson.slug}: home module ${lesson.home} is in no area (${lesson.source})`)
      continue
    }
    const what = `${lesson.home}/${lesson.slug}`
    if (homeOfSource.has(src)) {
      sources.push({ ...homeOfSource.get(src), current: src, what: `${what} (shared)` })
      continue
    }
    const owner = moves.get(isDir ? filesUnder(src)[0] : src)
    let expected
    let area = place.area
    if (owner && owner.area !== place.area && owner.why !== 'lesson') {
      area = owner.area
      // A live lesson's page, or an archived pack: the owning area places it.
      expected = isDir ? owner.to.slice(0, owner.to.length - (filesUnder(src)[0].length - src.length)) : owner.to
    } else if (isPlaced(src)) {
      expected = lesson.publish === 'excluded' || !src.startsWith('learn/') && !src.startsWith('interview/') ? src : `${place.dir}/${lesson.slug}${isDir ? '' : extOf(src)}`
    } else if (lesson.publish === 'excluded') {
      expected = `${RETIRED}/${src}`
      claimTree(src, expected, place.area, 'retired source')
    } else {
      expected = `${place.dir}/${lesson.slug}${isDir ? '' : extOf(src)}`
      if (isDir) claimTree(src, expected, place.area, 'lesson')
      else {
        claim(src, expected, place.area, 'lesson')
        renamed.set(src, `${place.dir}/${lesson.slug}`)
      }
    }
    homeOfSource.set(src, { area, expected })
    sources.push({ area, current: src, expected, what })
  }

  // Track exercise pages (AI Engineering): learn/ai-engineering/<track>/exercise.md.
  for (const t of TRACKS) {
    for (const ex of t.sections.map((s) => s.exercisePage).filter(Boolean)) {
      const expected = isPlaced(ex.source) ? ex.source : `learn/${groupOfTrack(t.slug).slug}/${t.slug}/exercise${extOf(ex.source)}`
      claim(ex.source, expected, 'ai-engineering', 'exercise')
      sources.push({ area: 'ai-engineering', current: ex.source, expected, what: `${t.slug}/exercise` })
    }
  }
  // The imported copies' provenance files, and the Staff course itself.
  for (const f of filesUnder(RAG_THEORY).filter((f) => posix.dirname(f) === RAG_THEORY)) claim(f, `learn/ai-engineering/${posix.basename(f)}`, 'ai-engineering', 'import provenance')
  for (const f of filesUnder(SD_COURSE_LESSONS).filter((f) => posix.dirname(f) === SD_COURSE_LESSONS)) claim(f, `learn/ai-system-design/${STAFF_TRACK}/${posix.basename(f)}`, STAFF_TRACK, 'import provenance')
  claimTree(SD_COURSE, `courses/${STAFF_TRACK}`, STAFF_TRACK, 'course source (decision 6)')

  // Files that are not sources: stem siblings, linked attachments, then whole-folder leftovers.
  const leftovers = () => files.filter((f) => CONTENT_ROOTS.some((r) => under(f, r)) && !moves.has(f) && !isStub(f))
  for (const f of leftovers()) {
    const stem = posix.join(posix.dirname(f), stemOf(posix.basename(f)))
    for (const [src, to] of renamed) {
      if (posix.join(posix.dirname(src), stemOf(posix.basename(src))) === stem) claim(f, to + extOf(f), moves.get(src).area, 'same stem as a lesson')
    }
  }
  for (let changed = true; changed; ) {
    changed = false
    for (const [from, { to, area }] of [...moves]) {
      if (!/\.(md|html?)$/i.test(from) || !existsSync(join(REPO, from))) continue
      const text = readFileSync(join(REPO, from), 'utf8')
      mapLinks(text, from.endsWith('.md'), (href) => {
        const hit = resolveHref(href, from)
        const rel = hit && posix.relative(posix.dirname(from), hit.target)
        if (hit && fileSet.has(hit.target) && !moves.has(hit.target) && !rel.startsWith('..') && !isPlaced(hit.target)
          && CONTENT_ROOTS.some((r) => under(hit.target, r))) {
          claim(hit.target, posix.join(posix.dirname(to), rel), area, 'linked from a moved file')
          changed = true
        }
        return null
      })
    }
  }
  const unplaced = []
  for (const f of leftovers()) {
    // The nearest folder above the file that held moved sources decides, when they all went to one folder.
    let dir = posix.dirname(f)
    let decided = false
    while (dir !== '.' && !decided) {
      const inDir = (byDir.get(dir) ?? []).filter((g) => moves.has(g) && moves.get(g).why === 'lesson')
      if (inDir.length) {
        const targets = new Set(inDir.map((g) => posix.dirname(moves.get(g).to)))
        const rel = posix.relative(dir, f)
        const name = posix.basename(f)
        if (targets.size === 1 && !/^readme\.md$/i.test(name)) claim(f, posix.join([...targets][0], rel), moves.get(inDir[0]).area, 'folder went whole to one module')
        else claim(f, ...leftoverHome(f, moves.get(inDir[0]).area))
        decided = true
      }
      dir = posix.dirname(dir)
    }
    if (!decided) claim(f, ...leftoverHome(f, null))
  }
  // Only a claim conflict can leave a content file behind now.
  for (const f of leftovers()) unplaced.push({ file: f, area: null, why: 'its archive path is taken' })

  // Clashes: two files with one destination.
  const seen = new Map()
  for (const [from, { to }] of moves) {
    if (seen.has(to)) conflicts.push(`${from} and ${seen.get(to)} both go to ${to}`)
    seen.set(to, from)
    if (fileSet.has(to) && !moves.has(to)) conflicts.push(`${from} would overwrite tracked ${to}`)
  }
  for (const [from, m] of moves) if (m.to === from) moves.delete(from)
  return { moves, sources, unplaced, unplacedLessons, conflicts, files }
}

// ------------------------------------------------------------------ apply

function apply(area, table) {
  // An imported area's generated copies move by re-running its importer with the new output
  // folder (plan steps 16 and 17). --apply moves the area's other files (retired sources, a
  // course) and still rewrites links, source strings and MOVED_PATHS.md for the copies.
  const generated = (f) => IMPORTED.has(area) && [RAG_THEORY, SD_COURSE_LESSONS].some((r) => under(f, r))
  const moves = [...table.moves].filter(([, m]) => m.area === area)
  if (!moves.length) return console.log(`${area}: nothing to move`)
  const dirty = execFileSync('git', ['status', '--porcelain', '--untracked-files=no'], { cwd: REPO, encoding: 'utf8' })
  if (dirty.trim()) throw new Error('commit or stash tracked changes first: the move commit must hold only the move')

  const mapped = new Map(moves.map(([from, m]) => [from, m.to]))
  const dirCache = new Map()
  /** A folder maps when every tracked file under it moves by one common prefix. */
  const mapDir = (dir) => {
    if (dirCache.has(dir)) return dirCache.get(dir)
    const inside = table.files.filter((f) => under(f, dir))
    let to = null
    if (inside.length && inside.every((f) => mapped.has(f))) {
      const prefixes = new Set(inside.map((f) => {
        const n = mapped.get(f)
        const tail = f.slice(dir.length)
        return n.endsWith(tail) ? n.slice(0, n.length - tail.length) : null
      }))
      if (prefixes.size === 1 && !prefixes.has(null)) to = [...prefixes][0]
    }
    dirCache.set(dir, to)
    return to
  }
  const mapPath = (p) => mapped.get(p) ?? mapDir(p)

  // Read every text file that may link across the move before anything moves.
  const SKIP = ['site/', '.claude/', '.agents/', '.github/']
  const texts = table.files.filter((f) => /\.(md|html?|ipynb)$/i.test(f) && !SKIP.some((s) => f.startsWith(s)))
  const rewritten = []
  for (const f of texts) {
    const abs = join(REPO, f)
    if (!existsSync(abs) || generated(f)) continue
    const before = readFileSync(abs, 'utf8')
    const after = rewriteLinks(before, f, mapped.get(f) ?? f, mapPath, f.endsWith('.md'))
    if (after !== before) rewritten.push([f, after])
  }
  for (const [from, to] of mapped) {
    if (generated(from)) continue
    mkdirSync(dirname(join(REPO, to)), { recursive: true })
    execFileSync('git', ['mv', from, to], { cwd: REPO })
  }
  for (const [f, text] of rewritten) writeFileSync(join(REPO, mapped.get(f) ?? f), text)

  // Path strings in the data files (lesson and exercise sources).
  let strings = 0
  for (const data of ['site/src/lib/curriculum.ts', 'site/src/lib/rag-tracks.ts']) {
    const abs = join(REPO, data)
    const before = readFileSync(abs, 'utf8')
    const after = before.replace(/(['"`])([0-9A-Za-z_][^'"`\n]*?)(\/?)\1/g, (whole, q, p, slash) => {
      // A bare word is an id, not a path: the round slug 'ai-system-design' shares its name
      // with an archived top-level folder.
      if (!p.includes('/') && !slash) return whole
      const to = mapPath(p)
      if (!to) return whole
      strings++
      return `${q}${to}${slash}${q}`
    })
    if (after !== before) writeFileSync(abs, after)
  }

  const movedPaths = join(REPO, 'MOVED_PATHS.md')
  if (!existsSync(movedPaths)) {
    writeFileSync(movedPaths, '# Moved paths\n\nThe repository was reorganised to mirror the site in December 2026. Each table lists the files one move moved, old path to new path.\n')
  }
  const rows = moves.map(([from, m]) => `| \`${from}\` | \`${m.to}\` |`).join('\n')
  appendFileSync(movedPaths, `\n## ${area}\n\n| Old path | New path |\n|---|---|\n${rows}\n`)
  execFileSync('git', ['add', 'MOVED_PATHS.md', ...rewritten.map(([f]) => mapped.get(f) ?? f), 'site/src/lib/curriculum.ts', 'site/src/lib/rag-tracks.ts'], { cwd: REPO })
  console.log(`${area}: moved ${moves.length} files, rewrote links in ${rewritten.length} files and ${strings} source strings.`)
  console.log('Commit this alone, with the trailer `Repo-Layout: move`, then update the scripts that read the old folders.')
}

// ------------------------------------------------------------------ check

function check(table) {
  const failures = []
  const pending = new Map()
  for (const s of table.sources) {
    if (s.current === s.expected) continue
    if (isPlaced(s.current)) failures.push(`${s.what}: ${s.current} should be at ${s.expected}`)
    else if (existsSync(join(REPO, AREA_ROOT(s.area)))) failures.push(`${s.what}: area ${s.area} has moved but ${s.current} has not (expected ${s.expected})`)
    else pending.set(s.area, (pending.get(s.area) ?? 0) + 1)
  }
  for (const [from, m] of table.moves) {
    if (m.why !== 'lesson' && m.why !== 'retired source' && existsSync(join(REPO, AREA_ROOT(m.area)))) failures.push(`${from}: area ${m.area} has moved but this file has not (expected ${m.to})`)
  }
  for (const [area, n] of pending) console.log(`  not moved yet: ${area} (${n} sources)`)
  for (const c of table.conflicts) failures.push(c)
  if (failures.length) {
    console.error(`repo-layout --check: ${failures.length} problems\n  ${failures.join('\n  ')}`)
    process.exit(1)
  }
  console.log('repo-layout --check: every source sits in its expected folder, or its area has not moved yet')
}

// ------------------------------------------------------------------ self-test

function selfTest() {
  const moved = new Map([
    ['a/x.md', 'learn/g/t/m1/x.md'],
    ['a/y.md', 'learn/g/t/m2/y.md'],
    ['a/z.md', 'learn/g/t/m1/z.md'],
    ['b/c/deep.md', 'interview/final/deep.md'],
  ])
  const map = (p) => moved.get(p) ?? null
  const fromX = (text) => rewriteLinks(text, 'a/x.md', 'learn/g/t/m1/x.md', map)
  // Same folder, still together.
  assert.equal(fromX('[z](z.md)'), '[z](z.md)')
  // Same folder before, split after.
  assert.equal(fromX('[y](y.md)'), '[y](../m2/y.md)')
  // Cross folder, with an anchor and a query string.
  assert.equal(fromX('[d](../b/c/deep.md#part-2)'), '[d](../../../../interview/final/deep.md#part-2)')
  assert.equal(fromX('[d](../b/c/deep.md?plain=1#L3)'), '[d](../../../../interview/final/deep.md?plain=1#L3)')
  // Into an unmoved file, and a folder link keeps its slash.
  assert.equal(fromX('[r](../README.md)'), '[r](../../../../README.md)')
  assert.equal(fromX('[s](../site/)'), '[s](../../../../site/)')
  // From an unmoved file into a moved one; an unmoved target stays untouched.
  assert.equal(rewriteLinks('[x](../a/x.md) [k](keep.md)', 'q/notes.md', 'q/notes.md', map), '[x](../learn/g/t/m1/x.md) [k](keep.md)')
  // Encoded paths stay encoded.
  assert.equal(rewriteLinks('[s](a%20b.md)', 'a/x.md', 'n/x.md', () => null), '[s](../a/a%20b.md)')
  // HTML attributes and reference definitions.
  assert.equal(fromX('<img src="y.md"> <a href=\'z.md\'>'), '<img src="../m2/y.md"> <a href=\'z.md\'>')
  assert.equal(fromX('[ref]: y.md "Title"'), '[ref]: ../m2/y.md "Title"')
  // Left alone: absolute URLs, site paths, anchors, code.
  for (const keep of ['[u](https://example.com/y.md)', '[p](/learn/x)', '[h](#top)', '`[y](y.md)`', '```\n[y](y.md)\n```']) assert.equal(fromX(keep), keep)
  // Leftover files: beside an area's sources, and beside none.
  assert.equal(rewriteLinks('<a href="${u}">', 'a/x.html', 'b/c/x.html', () => null, false), '<a href="${u}">')
  assert.deepEqual(leftoverHome('07_Last_Day_Revision/README.md', 'interview'), ['archive/retired-sources/07_Last_Day_Revision/README.md', 'interview', 'old folder file, archived'])
  assert.deepEqual(leftoverHome('00_Start_Here/CASE_STUDY_INDEX.xlsx', null), ['archive/00_Start_Here/CASE_STUDY_INDEX.xlsx', 'company-prep', 'unlisted file, archived'])
  // A stub README alone in an emptied folder stays put; beside other files it is archived.
  assert.equal(buildTable(['04_Behavioral_and_Leadership/README.md']).moves.has('04_Behavioral_and_Leadership/README.md'), false)
  assert.equal(buildTable(['06_Coding_Round_Prep/README.md']).moves.has('06_Coding_Round_Prep/README.md'), false)
  assert.equal(buildTable(['07_Last_Day_Revision/README.md', '07_Last_Day_Revision/x.md']).moves.has('07_Last_Day_Revision/README.md'), true)
  console.log('repo-layout self-test: 20 checks passed')
}

// ------------------------------------------------------------------ main

function printTable(area, table) {
  const moves = [...table.moves].filter(([, m]) => m.area === area)
  const unplaced = table.unplaced.filter((u) => u.area === area)
  console.log(`# ${area}: ${moves.length} files to move${IMPORTED.has(area) ? ' (generated copies: moved by re-running the importer)' : ''}\n`)
  for (const [from, m] of moves) console.log(`${from} -> ${m.to}`)
  console.log(`\n${unplaced.length} unplaced files beside this area's sources`)
  for (const u of unplaced) console.log(`  ${u.file}  (${u.why})`)
}

function summary(table) {
  console.log('Files to move, by area:')
  for (const area of AREAS) {
    const moves = [...table.moves].filter(([, m]) => m.area === area)
    const why = {}
    for (const [, m] of moves) why[m.why] = (why[m.why] ?? 0) + 1
    console.log(`  ${area.padEnd(30)} ${String(moves.length).padStart(5)}  ${Object.entries(why).map(([k, v]) => `${v} ${k}`).join(', ')}`)
  }
  const strays = table.unplaced.filter((u) => !u.area)
  const byFolder = {}
  for (const u of strays) {
    const key = u.file.split('/').slice(0, 2).join('/')
    byFolder[key] = (byFolder[key] ?? 0) + 1
  }
  console.log(`\nUnplaced files: ${table.unplaced.length} (${table.unplaced.length - strays.length} beside an area's sources, ${strays.length} beside none)`)
  for (const [k, v] of Object.entries(byFolder).sort()) console.log(`  ${k}: ${v}`)
  console.log(`Unplaced lesson sources: ${table.unplacedLessons.length}`)
  for (const l of table.unplacedLessons) console.log(`  ${l}`)
  console.log(`Conflicts: ${table.conflicts.length}`)
  for (const c of table.conflicts) console.log(`  ${c}`)

  // The plan's Facts, recounted.
  console.log('\nTracked files per content folder (git ls-files):')
  let total = 0
  for (const root of CONTENT_ROOTS) {
    const n = table.files.filter((f) => under(f, root)).length
    total += n
    console.log(`  ${root.padEnd(36)} ${n}`)
  }
  console.log(`  ${'total'.padEnd(36)} ${total}`)
  const count = (fn) => LESSONS.filter(fn).length
  const bySource = new Map()
  for (const l of LESSONS) bySource.set(l.source, (bySource.get(l.source) ?? 0) + 1)
  console.log(
    `Lessons: ${LESSONS.length}; synced own ${count((l) => l.kind === 'sync' && l.publish === 'own')}, ` +
      `synced credited ${count((l) => l.kind === 'sync' && l.publish === 'credited')}, live ${count((l) => l.kind === 'live')}, ` +
      `excluded ${count((l) => l.publish === 'excluded')}; unique sources ${bySource.size}, shared ${[...bySource.values()].filter((n) => n > 1).length}`,
  )
}

const args = process.argv.slice(2)
const areaArg = args.includes('--area') ? args[args.indexOf('--area') + 1] : null
if (args.includes('--self-test')) selfTest()
else {
  if (areaArg && !AREAS.includes(areaArg)) throw new Error(`unknown area ${areaArg}; one of: ${AREAS.join(', ')}`)
  const table = buildTable()
  if (args.includes('--check')) check(table)
  else if (areaArg && args.includes('--apply')) apply(areaArg, table)
  else if (areaArg) printTable(areaArg, table)
  else summary(table)
}
