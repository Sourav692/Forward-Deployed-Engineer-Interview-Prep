import 'server-only'

import { existsSync, readFileSync, readdirSync } from 'node:fs'
import { join } from 'node:path'
import { cache } from 'react'
import { marked } from 'marked'
import { getCheckpoint } from './checkpoints'
import { LESSONS, MODULES, TRACKS } from './curriculum'
import { INTERVIEW_TRACK, LISTED_ELSEWHERE, MODULE_HOMES, curriculumHref, isLearnTrack } from './curriculum-href'
import { groupHref, groupOfTrack } from './learn-stages'
import type {
  CurriculumLesson,
  CurriculumModule,
  CurriculumSection,
  CurriculumTrack,
  LessonKind,
  PublishDecision,
  Rights,
} from './curriculum-types'
import { parseReading, type ReadingDocument } from './reading'
import { parseExercise, type Exercise } from './exercise'
import { studyTime, type StudyTime } from './study-time'
import { CASEBOOK, CASE_STUDIES, CONCEPT_TUTORIALS, DELIVERY, INTERVIEW, LEARN, PRACTICE, START_HERE } from './repo-paths'
import type { ModuleInput } from '@/components/learn/progress-model'

/**
 * Server-only loaders for the Learn area (plan §8, task FE-04).
 *
 * The curriculum (`curriculum.ts`) says which tracks, sections, modules and lessons
 * exist. The Learn sync (`scripts/learn.mjs`) says which lessons were actually
 * published: it writes `content/learn/manifest.json` and one markdown file per
 * synced lesson. This module joins the two, so a page never links to a lesson that
 * was not published.
 *
 * `server-only` turns an accidental import from a client component into a clear
 * build error, because this file reads the disk.
 */

const LEARN_DIR = join(process.cwd(), 'content', 'learn')

/** One entry of `content/learn/manifest.json`, as written by `scripts/learn.mjs`. */
export type LearnLesson = {
  slug: string
  title: string
  /** Track slug of the home module. */
  track: string
  /** Home module slug. */
  module: string
  kind: LessonKind
  publish: Exclude<PublishDecision, 'pending' | 'excluded'>
  source: string
  credit?: string
  rights?: Rights
  estMinutes?: number
  /** Synced lessons: `YYYY-MM-DD` the source last changed, from git at sync time. */
  updated?: string
  /** `/learn/...` for synced lessons, the live page for `live` ones. */
  href: string
}

export const getLearnManifest = cache((): LearnLesson[] => {
  const file = join(LEARN_DIR, 'manifest.json')
  if (!existsSync(file)) {
    throw new Error('content/learn/manifest.json is missing. Run `npm run sync` before building.')
  }
  return (JSON.parse(readFileSync(file, 'utf8')) as { lessons: LearnLesson[] }).lessons
})

const publishedBySlug = cache(() => new Map(getLearnManifest().map((l) => [l.slug, l])))

/** Track and module URLs. Tracks in `AREA_TRACKS` are served by their own area, not /learn. */
export const learnHref = {
  index: () => '/learn',
  track: (track: string) => curriculumHref(track),
  module: (m: Pick<CurriculumModule, 'track' | 'slug'>) => curriculumHref(m.track, m.slug),
  /** A track's exercise page; `scripts/learn.mjs` (`exerciseHref`) writes the same URL. */
  exercise: (track: string) => `${curriculumHref(track)}/exercise`,
}

export { INTERVIEW_TRACK }

/**
 * A track's name. Codes stay off names and labels (ENH-20); a track's code shows only
 * as the small tag on its card and its page's eyebrow.
 */
export const trackLabel = (track: Pick<CurriculumTrack, 'title'>) =>
  track.title

/**
 * The breadcrumb trail above a track's own crumb: Learn and its topic group for a Learn
 * track, or just the area for a track served elsewhere (Interview has one track).
 */
export function groupTrail(track: CurriculumTrack): { label: string; href: string }[] {
  if (track.slug === INTERVIEW_TRACK) return [{ label: 'Interview', href: '/interview' }]
  const group = groupOfTrack(track.slug)
  return [{ label: 'Learn', href: learnHref.index() }, ...(group ? [{ label: group.title, href: groupHref(group.slug) }] : [])]
}

/** The breadcrumb trail above a module: the group trail, then the track for a Learn track. */
export function trackTrail(track: CurriculumTrack): { label: string; href: string }[] {
  if (track.slug === INTERVIEW_TRACK) return groupTrail(track)
  const trail = groupTrail(track)
  const label = trackLabel(track)
  // A group whose one track shares its name (AI System Design) would show the name twice.
  if (trail.at(-1)?.label === label) trail.pop()
  return [...trail, { label, href: learnHref.track(track.slug) }]
}

// ── Lookups ────────────────────────────────────────────────────────────────

export const getTracks = (): CurriculumTrack[] => TRACKS

/** The tracks listed and served under /learn (every track except the area-served ones). */
export const learnTracks = (): CurriculumTrack[] => TRACKS.filter((t) => isLearnTrack(t.slug))

export const getTrack = (slug: string): CurriculumTrack | undefined => TRACKS.find((t) => t.slug === slug)

export const getModuleBySlug = (slug: string): CurriculumModule | undefined => MODULES.find((m) => m.slug === slug)

/** The module, only when it belongs to that track (so `/learn/t2/<t3 module>` 404s). */
export function getModule(trackSlug: string, moduleSlug: string): CurriculumModule | undefined {
  const mod = getModuleBySlug(moduleSlug)
  return mod && mod.track === trackSlug ? mod : undefined
}

export function getSection(mod: CurriculumModule): CurriculumSection | undefined {
  return getTrack(mod.track)?.sections.find((s) => s.slug === mod.section)
}

export const trackModules = (track: CurriculumTrack): CurriculumModule[] =>
  track.sections.flatMap((s) => s.modules.map((slug) => getModuleBySlug(slug)).filter((m): m is CurriculumModule => !!m))

/**
 * A track's modules as previous and next see them: none listed elsewhere, and no Coming
 * soon or On hold module except the open one, so a sequence never leads to an empty page
 * (audit check PQ-17).
 */
export const sequenceModules = (track: CurriculumTrack, current: string): CurriculumModule[] =>
  trackModules(track).filter(
    (m) => !LISTED_ELSEWHERE.has(m.slug) && (m.slug === current || (m.status !== 'coming-soon' && m.status !== 'on-hold')),
  )

export const getCurriculumLesson = (slug: string): CurriculumLesson | undefined => LESSONS.find((l) => l.slug === slug)

/** The published (manifest) entry for a lesson slug, or undefined when it was not published. */
export const getPublishedLesson = (slug: string): LearnLesson | undefined => publishedBySlug().get(slug)

// ── Reading lists ──────────────────────────────────────────────────────────

export type ReadingList = {
  /** Published lessons whose home is this module, in teaching order. */
  home: LearnLesson[]
  /** Published lessons homed elsewhere that this module also uses. */
  seeAlso: LearnLesson[]
  /**
   * The list that counts for this module's progress and completion: the home
   * lessons, or the see-also lessons when the module owns none (T1.5; see
   * .website_spec/reference/2026-10-05-canonical-homes.md).
   */
  main: LearnLesson[]
  /** True when `main` is the see-also list. */
  seeAlsoIsMain: boolean
}

const published = (slugs: string[]) =>
  slugs.map((s) => getPublishedLesson(s)).filter((l): l is LearnLesson => !!l)

export function readingList(mod: CurriculumModule): ReadingList {
  // Gap modules publish nothing; never list their lessons, even if a stale manifest has them.
  if (mod.status === 'coming-soon' || mod.status === 'on-hold') {
    return { home: [], seeAlso: [], main: [], seeAlsoIsMain: false }
  }
  const home = published(mod.lessons)
  const seeAlso = published(mod.seeAlso)
  const seeAlsoIsMain = home.length === 0 && seeAlso.length > 0
  return { home, seeAlso, main: seeAlsoIsMain ? seeAlso : home, seeAlsoIsMain }
}

/** Lesson slug → minutes, for the progress islands (the curriculum carries no estimates). */
export function minutesFor(lessons: LearnLesson[]): Record<string, number> {
  const out: Record<string, number> = {}
  for (const l of lessons) if (l.estMinutes && l.estMinutes > 0) out[l.slug] = l.estMinutes
  return out
}

/** Minutes for every published lesson. Small enough to hand to the /learn overview island. */
export const allMinutes = cache(() => minutesFor(getLearnManifest()))

export const totalMinutes = (lessons: LearnLesson[]) => lessons.reduce((s, l) => s + (l.estMinutes ?? 0), 0)

/** A module's study time (ENH-22): its lessons' reading plus its practice allowance. */
export const moduleTime = (mod: CurriculumModule): StudyTime => studyTime(mod, allMinutes())

/**
 * Minutes that count towards a track or section total: a module with no material yet
 * (coming soon, on hold) keeps its own estimate on its card but adds nothing to the sum,
 * so a total is time you can actually spend (audit checks PQ-11, ON-04).
 */
export const countedMinutes = (modules: CurriculumModule[]): number =>
  modules.reduce((sum, m) => (m.status === 'coming-soon' || m.status === 'on-hold' ? sum : sum + moduleTime(m).total), 0)

/** A track's study minutes and hours: its modules' study time, summed. */
export const trackMinutes = (track: CurriculumTrack): number => countedMinutes(trackModules(track))
export const trackHours = (track: CurriculumTrack): number => Math.round(trackMinutes(track) / 60)

/** A notebook link's identity: `owner/repo/path`, so a GitHub link and its Colab twin count once. */
const NOTEBOOK = /([\w.-]+\/[\w.-]+)\/blob\/[^/\s]+\/([^)\s"'`#?]+\.ipynb)/g

/** One entry of the manifest's `exercises`: a track's exercise page, as written by `scripts/learn.mjs`. */
export type LearnExercise = {
  track: string
  slug: string
  title: string
  source: string
  href: string
  estMinutes: number
  updated?: string
}

export const getExercises = cache(
  (): LearnExercise[] => (JSON.parse(readFileSync(join(LEARN_DIR, 'manifest.json'), 'utf8')) as { exercises?: LearnExercise[] }).exercises ?? [],
)

/** Tracks with a synced exercise page. A manifest entry whose file is missing fails the build. */
export const exerciseParams = () =>
  getExercises()
    .filter((e) => isLearnTrack(e.track))
    .map((e) => {
      if (!existsSync(exerciseFile(e))) throw new Error(`Exercise file missing for ${e.href}: ${exerciseFile(e)}. Run \`npm run sync\`.`)
      return { trackSlug: e.track }
    })

const exerciseFile = (e: LearnExercise) => join(LEARN_DIR, e.track, 'exercise.md')

export type ExercisePage = { exercise: LearnExercise; track: CurriculumTrack; section: CurriculumSection; body: Exercise }

export const getExercisePage = cache((trackSlug: string): ExercisePage | null => {
  const exercise = getExercises().find((e) => e.track === trackSlug)
  const track = getTrack(trackSlug)
  const section = track?.sections.find((s) => s.exercisePage)
  if (!exercise || !track || !section) return null
  return { exercise, track, section, body: parseExercise(readFileSync(exerciseFile(exercise), 'utf8'), exerciseFile(exercise)) }
})

/**
 * The notebooks a track points to, each counted once: `.ipynb` links in its synced
 * lessons (`content/learn/<track>/`) plus its modules' notebook-only lessons.
 */
const notebooksByTrack = cache((): Map<string, Set<string>> => {
  const out = new Map<string, Set<string>>()
  const add = (track: string, text: string) => {
    const set = out.get(track) ?? new Set<string>()
    for (const m of text.matchAll(NOTEBOOK)) set.add(`${m[1]}/${m[2]}`)
    out.set(track, set)
  }
  for (const t of TRACKS) {
    const dir = join(LEARN_DIR, t.slug)
    if (!existsSync(dir)) continue
    for (const f of readdirSync(dir, { recursive: true, encoding: 'utf8' })) {
      if (f.endsWith('.md')) add(t.slug, readFileSync(join(dir, f), 'utf8'))
    }
  }
  for (const m of MODULES) {
    for (const l of m.notebookOnly ?? []) for (const n of l.notebooks) add(m.track, n.href)
  }
  return out
})

/** How many distinct notebooks a set of tracks points to (one shared notebook counts once). */
export const notebookCount = (tracks: CurriculumTrack[]): number =>
  new Set(tracks.flatMap((t) => [...(notebooksByTrack().get(t.slug) ?? [])])).size
export const trackNotebooks = (track: CurriculumTrack): number => notebookCount([track])

// ── Static params ──────────────────────────────────────────────────────────

export const trackParams = () => learnTracks().map((t) => ({ trackSlug: t.slug }))

export const moduleParams = () =>
  MODULES.filter((m) => isLearnTrack(m.track) && !(`${m.track}/${m.slug}` in MODULE_HOMES)).map((m) => ({
    trackSlug: m.track,
    moduleSlug: m.slug,
  }))

/** Module pages under /interview: the interview practice track's modules. */
/** Module pages under /interview. A module listed on another page (MODULE_HOMES) has none. */
export const interviewModuleParams = () =>
  MODULES.filter((m) => m.track === INTERVIEW_TRACK && !(`${m.track}/${m.slug}` in MODULE_HOMES)).map((m) => ({
    moduleSlug: m.slug,
  }))

/**
 * One route per synced, published lesson of a Learn track. `live` lessons have no
 * Learn page: they link to their existing case, worksheet or Story Bank page
 * instead. Lessons of area-served tracks get their routes from that area.
 *
 * A manifest entry whose markdown file is missing fails the build here, instead of
 * shipping an empty lesson page (plan §8, "Data fetching and errors").
 */
export function lessonParams() {
  return syncedLessonParams().filter((p) => isLearnTrack(p.trackSlug))
}

/** Lesson pages under /interview. */
export const interviewLessonParams = () =>
  syncedLessonParams()
    .filter((p) => p.trackSlug === INTERVIEW_TRACK)
    .map(({ moduleSlug, lessonSlug }) => ({ moduleSlug, lessonSlug }))

function syncedLessonParams() {
  return getLearnManifest()
    .filter((l) => l.kind === 'sync')
    .map((l) => {
      if (!existsSync(lessonFile(l))) {
        throw new Error(`Lesson file missing for ${l.href}: ${lessonFile(l)}. Run \`npm run sync\`.`)
      }
      return { trackSlug: l.track, moduleSlug: l.module, lessonSlug: l.slug }
    })
}

const lessonFile = (l: LearnLesson) => join(LEARN_DIR, l.track, l.module, `${l.slug}.md`)

// ── Lesson pages ───────────────────────────────────────────────────────────

export type LessonPage = {
  lesson: LearnLesson
  track: CurriculumTrack
  section: CurriculumSection | undefined
  module: CurriculumModule
  doc: ReadingDocument
  /** "From the FDE Handbook". Names the collection, never the repository path. */
  sourceNote: string
  /** Credit line as inline HTML (it may carry italics), when `publish` is `credited`. */
  creditHtml: string | null
  /** The module's home lessons in teaching order, for the lesson sidebar. */
  siblings: LearnLesson[]
  /** Siblings in the module's home list. */
  prev: LearnLesson | null
  next: LearnLesson | null
  index: number
  count: number
  /** Minutes per lesson in the module, for the progress island. */
  minutes: Record<string, number>
}

export const getLessonPage = cache((trackSlug: string, moduleSlug: string, lessonSlug: string): LessonPage | null => {
  const lesson = getPublishedLesson(lessonSlug)
  const mod = getModule(trackSlug, moduleSlug)
  const track = getTrack(trackSlug)
  if (!lesson || !mod || !track || lesson.kind !== 'sync' || lesson.module !== mod.slug) return null

  const file = lessonFile(lesson)
  if (!existsSync(file)) throw new Error(`Lesson file missing: ${file}. Run \`npm run sync\`.`)
  const doc = parseReading(readFileSync(file, 'utf8'), 'lesson')

  const siblings = readingList(mod).home
  const index = siblings.findIndex((l) => l.slug === lesson.slug)
  return {
    lesson,
    track,
    section: getSection(mod),
    module: mod,
    doc,
    sourceNote: sourceNote(lesson.source),
    creditHtml:
      lesson.publish === 'credited' && lesson.credit
        ? (marked.parseInline(lesson.credit, { async: false }) as string)
        : null,
    siblings,
    prev: index > 0 ? siblings[index - 1] : null,
    next: index >= 0 && index < siblings.length - 1 ? siblings[index + 1] : null,
    index,
    count: siblings.length,
    minutes: minutesFor(siblings),
  }
})

/**
 * Collection names for the source note. Longest prefix wins; the path itself is never shown.
 * Consolidated lessons are written for the site, so they get no note: the author line says it.
 */
const SOURCE_NOTES: [prefix: string, note: string][] = [
  [`${CONCEPT_TUTORIALS}/FDE_Handbook/`, 'From the FDE Handbook'],
  [`${CONCEPT_TUTORIALS}/RAG_and_Agent_Topic_Guides/`, 'From the RAG and Agent Topic Guides'],
  [`${CONCEPT_TUTORIALS}/Agentic_System_Design_Book/`, 'From the Agentic System Design Book'],
  [`${CONCEPT_TUTORIALS}/Production_and_Platform_Judgment/`, 'From the Production and Platform Judgement Guides'],
  [`${CONCEPT_TUTORIALS}/GenAI_Engineering_Modules/`, 'From the GenAI Engineering Modules'],
  [`${CONCEPT_TUTORIALS}/Cost_and_Latency_Optimization/`, 'From the Cost and Latency Optimisation Playbook'],
  [`${CONCEPT_TUTORIALS}/Consolidated_Lessons/`, ''],
  [`${CONCEPT_TUTORIALS}/RAG_Agents_Engineering/`, 'From the RAG & Agents Engineering course'],
  [`${CONCEPT_TUTORIALS}/AI_System_Design_Course/`, 'From the Staff AI System Design course'],
  [`${CONCEPT_TUTORIALS}/`, 'From the Concept Tutorials'],
  [`${CASE_STUDIES}/Classic_Design_Walkthroughs/`, 'From the Classic Design Walkthroughs'],
  [`${CASE_STUDIES}/`, 'From the System Design Case Studies'],
  [`${CASEBOOK}/`, 'From the System Design Case Studies'],
  // Consolidated lessons that moved to interview/: no source note, as before the move.
  [`${INTERVIEW}/mock-interviews/`, ''],
  // Start Here lessons, all consolidated before the move. A later Learn move that brings in a
  // source with a note (FDE Handbook, topic guides…) needs a more specific prefix here.
  [`${LEARN}/start-here/`, ''],
  [`${PRACTICE}/Problem_Decomposition_Bank/`, 'From the Problem Decomposition Bank'],
  [`${PRACTICE}/`, 'From the Practice Worksheets'],
  [`${DELIVERY}/Delivery_Framework/`, 'From the FDE Delivery Framework'],
  [`${DELIVERY}/`, 'From the FDE Delivery and Scoping Guides'],
  [`${START_HERE}/`, 'From the Start Here Guides'],
]

export function sourceNote(source: string): string {
  const match = SOURCE_NOTES.filter(([p]) => source.startsWith(p)).sort((a, b) => b[0].length - a[0].length)[0]
  return match ? match[1] : 'From the Forward Deployed library'
}

// ── Formatting ─────────────────────────────────────────────────────────────

export const REQUIREMENT_LABEL: Record<CurriculumTrack['required'], string> = {
  yes: 'Required',
  no: 'Optional',
  'fde-path': 'Required on the FDE path',
  candidates: 'Required for candidates',
}

/** Whether a track counts as required for the /learn filter. */
export const isRequired = (t: CurriculumTrack) => t.required !== 'no'

/** "1 h 30 min", "45 min", "3 h". */
export function formatMinutes(minutes: number): string {
  if (minutes < 60) return `${Math.max(1, Math.round(minutes))} min`
  const h = Math.floor(minutes / 60)
  const m = Math.round(minutes % 60)
  return m ? `${h} h ${m} min` : `${h} h`
}

/** Inline markdown (backticks, emphasis) in a curriculum field, as HTML. */
export const inlineHtml = (s: string) => marked.parseInline(capitalise(s), { async: false }) as string

/** Sentence-case first letter, for curriculum fields written in lower case. */
export const capitalise = (s: string) => (s ? s[0].toUpperCase() + s.slice(1) : s)

/**
 * Related modules. The curriculum has no explicit "related" field, so this derives
 * them, closest first: modules that share a lesson with this one (in either
 * direction), then the other modules in its section. Gap modules are left out, since
 * the point is to send the reader somewhere with material.
 */
export function relatedModules(mod: CurriculumModule, limit = 4): CurriculumModule[] {
  const out: CurriculumModule[] = []
  const add = (m: CurriculumModule | undefined) => {
    if (!m || m.slug === mod.slug || m.status === 'coming-soon' || m.status === 'on-hold') return
    if (!out.some((x) => x.slug === m.slug)) out.push(m)
  }
  for (const slug of mod.seeAlso) add(getModuleBySlug(getCurriculumLesson(slug)?.home ?? ''))
  for (const m of MODULES) if (m.seeAlso.some((s) => mod.lessons.includes(s))) add(m)
  for (const slug of getSection(mod)?.modules ?? []) add(getModuleBySlug(slug))
  return out.slice(0, limit)
}

// ── Island inputs ──────────────────────────────────────────────────────────

/** Everything a progress island needs about one module (see components/learn/progress-model.ts). */
export function moduleInput(mod: CurriculumModule): ModuleInput {
  const list = readingList(mod)
  return {
    slug: mod.slug,
    status: mod.status,
    reading: list.main.map((l) => l.slug),
    minutes: minutesFor(list.main),
    prereqs: mod.prerequisites
      .map((slug) => getModuleBySlug(slug))
      .filter((m): m is CurriculumModule => !!m)
      .map((m) => ({ slug: m.slug, reading: readingList(m).main.map((l) => l.slug) }))
      // A prerequisite with nothing to read (Coming soon, On hold) cannot be completed,
      // so it must not block anything.
      .filter((p) => p.reading.length > 0),
    checkpoint: !!getCheckpoint(mod.slug),
  }
}
