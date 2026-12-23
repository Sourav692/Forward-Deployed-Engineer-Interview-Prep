import 'server-only'

import { getContentSearchEntries, SEARCH_TEXT_CAP } from './content'
import { isLearnTrack } from './curriculum-href'
import { getLearnManifest, getLessonPage, getModule, getTrack, getTracks, learnHref, trackLabel, trackModules } from './learn'
import { readingText, toPlainText } from './reading'
import type { SearchEntry } from './scenario'
import type { SearchArea } from './search-areas'

/**
 * Keeps the first result for the life of a production process. React's `cache` memoises
 * only while a component renders; this index is read by a route handler, where every
 * `/search/*.json` file rebuilt all of it. On Vercel's one build worker the files came to
 * about 60 seconds together, Next's limit for a page. `next dev` recomputes, so an edited
 * page shows up in search.
 */
function once<T>(make: () => T): () => T {
  let made: { value: T } | undefined
  return () => (process.env.NODE_ENV === 'production' ? (made ??= { value: make() }).value : make())
}

/** Characters of lesson opening text kept as the excerpt. */
const EXCERPT_CAP = 240

/**
 * Learn search entries: one per track, module and synced lesson. Lessons are indexed as
 * a whole (title, module and track context, an excerpt and their headings) rather than
 * section by section, which keeps the area file small.
 */
const getLearnSearchEntries = once((): SearchEntry[] => {
  const entries: SearchEntry[] = []

  for (const track of getTracks()) {
    entries.push({
      title: isLearnTrack(track.slug) ? 'Learn' : 'Interview',
      section: track.title,
      kind: 'Track',
      href: learnHref.track(track.slug),
      text: `${track.code} ${track.title} ${track.objective} ${track.forWhom} ${track.exitCompetencies.join(' ')}`,
    })
    for (const mod of trackModules(track)) {
      entries.push({
        title: trackLabel(track),
        section: mod.title,
        kind: 'Module',
        href: learnHref.module(mod),
        text: `${mod.code} ${mod.title} ${mod.objective} ${mod.deliverable}`,
      })
    }
  }

  for (const lesson of getLearnManifest()) {
    if (lesson.kind !== 'sync') continue
    const track = getTrack(lesson.track)
    const mod = getModule(lesson.track, lesson.module)
    const page = getLessonPage(lesson.track, lesson.module, lesson.slug)
    if (!track || !mod || !page) continue
    const sections = page.doc.sections
    const lead = sections.map((s) => readingText(s)).find((t) => t.trim() !== '') ?? ''
    const headings = sections.flatMap((s) => (s.title ? [toPlainText(s.title)] : []))
    entries.push({
      title: `${mod.title} · ${track.title}`,
      section: lesson.title,
      kind: 'Lesson',
      href: lesson.href,
      text: `${lesson.title} ${lead.slice(0, EXCERPT_CAP)} ${headings.join(' ')}`.slice(0, SEARCH_TEXT_CAP * 2),
    })
  }

  return entries
})

/**
 * The case studies and the Learn lessons are each too large for one file, so each is dealt
 * into two: whole pages alternate between the halves (`design-1` and `design-2`,
 * `learn-1` and `learn-2`), keeping each page's sections together.
 */
function splitByPage(entries: SearchEntry[]): [SearchEntry[], SearchEntry[]] {
  const halves: [SearchEntry[], SearchEntry[]] = [[], []]
  const caseIndex = new Map<string, number>()
  for (const entry of entries) {
    const page = entry.href.split('#')[0]
    if (!caseIndex.has(page)) caseIndex.set(page, caseIndex.size)
    halves[caseIndex.get(page)! % 2].push(entry)
  }
  return halves
}

const contentEntries = once(getContentSearchEntries)

/** The entries for one `/search/{area}.json` file. */
export async function getSearchArea(area: SearchArea): Promise<SearchEntry[]> {
  if (area === 'learn-1') return splitByPage(getLearnSearchEntries())[0]
  if (area === 'learn-2') return splitByPage(getLearnSearchEntries())[1]
  const content = await contentEntries()
  if (area === 'design-1') return splitByPage(content.design)[0]
  if (area === 'design-2') return splitByPage(content.design)[1]
  return content[area]
}
