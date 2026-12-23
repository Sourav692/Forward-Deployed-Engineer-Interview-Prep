import type { ReactNode } from 'react'
import { AUTHOR, formatDate, reportHref } from '@/lib/editorial'
import { TwinLinks } from '@/components/PageIntro'
import type { TwinLink } from '@/lib/twins'

export type PageFact = { term: string; value: ReactNode }
type Report = { title: string; path: string }

/** The ruled spec line: the page's facts, then the author and last-updated date. `check:routes` reads it. */
export function PageFacts({ facts, updated }: { facts: PageFact[]; updated?: string | null }) {
  const all: PageFact[] = [
    ...facts,
    { term: 'By', value: AUTHOR },
    ...(updated ? [{ term: 'Last updated', value: formatDate(updated) }] : []),
  ]
  return (
    <dl className="cb-facts">
      {all.map((f) => (
        <div key={f.term}>
          <dt>{f.term}</dt>
          <dd>{f.value}</dd>
        </div>
      ))}
    </dl>
  )
}

export function ReportLink({ report }: { report: Report }) {
  return (
    <p className="cb-label mt-3 text-[0.875rem]">
      <a href={reportHref(report)} className="underline">
        Report an issue
      </a>
    </p>
  )
}

/** A long "Topic: detail" title, split at its first colon. A short lead ("Part 2") stays in one piece. */
function splitTitle(title: string): [string, string?] {
  const at = title.indexOf(': ')
  return title.length > 55 && at > 8 ? [title.slice(0, at), title.slice(at + 2)] : [title]
}

/**
 * The head of a casebook, practice or interview page (Hallmark, Editorial theme): the area as the
 * one green tag, the title as a condensed head, an optional standfirst, then the facts
 * as a ruled spec line with the author and last-updated date, never a dot-joined meta
 * string. `children` (Before you start, a note, a status badge) sit under the report link.
 * Styles are in editorial.css (`cb-case-head`, `cb-facts`, `cb-tag`).
 */
export function PageHead({
  tag,
  title,
  titleId,
  standfirst,
  facts,
  updated,
  twins = [],
  report,
  children,
}: {
  tag?: string
  title: string
  /** The h1's id, when a wrapper is labelled by it (a lesson's article). */
  titleId?: string
  standfirst?: ReactNode
  /** The spec line, with the author and date. Utility pages leave it out. */
  facts?: PageFact[]
  updated?: string | null
  twins?: TwinLink[]
  /** The page the report is about: its title and path go in the email subject. Index pages have none. */
  report?: Report
  children?: ReactNode
}) {
  const [head, detail] = splitTitle(title)
  return (
    <header className="cb-case-head">
      {tag && <span className="cb-tag">{tag}</span>}
      {/* The label keeps the full title as the accessible name when the detail sits on its own line. */}
      <h1 id={titleId} className={tag ? 'mt-4' : undefined} aria-label={detail && title}>
        {head}
        {detail && <span className="cb-h1-detail">{detail}</span>}
      </h1>
      {standfirst && <p className="cb-purpose-text mt-4 max-w-[40rem]">{standfirst}</p>}
      {facts && <PageFacts facts={facts} updated={updated} />}
      <TwinLinks links={twins} />
      {report && <ReportLink report={report} />}
      {children}
    </header>
  )
}
