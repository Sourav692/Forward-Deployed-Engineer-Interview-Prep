import { Fragment, type ReactNode } from 'react'
import { Diagram } from '@/components/Diagram'
import { AnimatedDiagram } from '@/components/learn/AnimatedDiagram'
import { GuideCard } from '@/components/learn/GuideCard'
import { LabFrame } from '@/components/learn/LabFrame'
import { WidgetProse } from '@/components/learn/LearningWidgets'
import { formatMinutes, type LessonPage } from '@/lib/learn'
import { toPlainText, type ReadingChunk, type ReadingDocument, type ReadingSection } from '@/lib/reading'
import { TwinLinks } from '@/components/PageIntro'
import { LessonTabs } from '@/components/learn/LessonTabs'
import type { TwinLink } from '@/lib/twins'
import type { ExplorerData } from '@/lib/explorers/types'
import { PageFacts, PageHead, ReportLink } from '@/components/editorial/PageHead'
import { LessonExperience } from '@/components/explorers/LessonExperience'
import { SHOW_STUDY_TIME } from '@/lib/study-time'

/**
 * A final-week review's "One-Page Memory Card" H2 opens a second tab, Recall card (owner
 * decision, ENH-18), so the card reads as a page of its own. Its panel id `recall-card` is
 * where the retired memory-card pages redirect. Sections after the card (Sources) show
 * under both tabs.
 */
const RECALL_CARD = /^One-Page Memory Card\b/

/**
 * LessonReader (FE-07). A Server Component: the markdown was parsed at build time by
 * `parseReading` (the same `marked` pipeline as the live case-study pages), so the
 * HTML ships in the static page. Only ```mermaid fences become the client `Diagram`
 * island, which loads mermaid on demand, and prose holding a course learning widget becomes
 * `WidgetProse`, which wires its controls.
 *
 * Above the text: the area tag, the title and one spec line (`spec`: the module, the place
 * in it and the reader's progress). The source note ("From the FDE Handbook"), the author,
 * the last-updated date, the report link and, for third-party material
 * (`publish: 'credited'`), the credit line close the article.
 *
 * A lesson's interview guide card is lifted out of the text: the side nav links it on wide
 * screens, and it follows the first section on small ones.
 */
export function LessonReader({ page, twins = [], explorer, tag, spec }: { page: LessonPage; twins?: TwinLink[]; explorer?: ExplorerData | null; tag: string; spec: ReactNode }) {
  const { lesson, sourceNote, creditHtml } = page
  const guide = lessonGuide(page.doc)
  // The card can be all an untitled opening section holds, so a section left empty goes too.
  const sections = page.doc.sections.map((s) => ({ ...s, chunks: s.chunks.filter((c) => c.kind !== 'guide') })).filter((s) => s.title || s.chunks.length > 0)
  const doc = { ...page.doc, sections }
  const guideCard = guide && <div className="lg:hidden"><GuideCard src={guide.src} title={guide.title} /></div>
  const card = doc.sections.findIndex((s) => s.title && RECALL_CARD.test(s.title))
  const sourceLinks = { ...explorer?.readingLinks, ...Object.fromEntries(doc.sections.filter((s) => s.title).map((s) => [toPlainText(s.title!), `#${s.id}`])) }
  return (
    // `break-words` lets long unbroken tokens (file paths in inline code, URLs) wrap
    // instead of pushing the page sideways; tables and code blocks scroll in their own box.
    <article className={`lesson-reading break-words ${explorer ? 'max-w-none' : ''}`} aria-labelledby="lesson-title">
      <PageHead tag={tag} title={lesson.title} titleId="lesson-title">
        {spec}
      </PageHead>

      {explorer ? <LessonExperience data={explorer} sourceLinks={sourceLinks}><div className="max-w-[68ch]"><Sections sections={doc.sections} afterFirst={guideCard} /></div></LessonExperience> : <div className="mt-6">
        {card > 0 ? (
          <>
            <LessonTabs
              label="Review and recall card"
              tabs={[
                { id: 'review', label: 'Review', panel: <Sections sections={doc.sections.slice(0, card)} /> },
                { id: 'recall-card', label: 'Recall card', panel: <Sections sections={[doc.sections[card]]} /> },
              ]}
            />
            <div className="mt-8">
              <Sections sections={doc.sections.slice(card + 1)} />
            </div>
          </>
        ) : (
          <Sections sections={doc.sections} afterFirst={guideCard} />
        )}
      </div>}

      <footer className="mt-12">
        <PageFacts
          facts={[
            ...(SHOW_STUDY_TIME && lesson.estMinutes ? [{ term: 'Reading time', value: formatMinutes(lesson.estMinutes) }] : []),
            ...(sourceNote ? [{ term: 'Source', value: sourceNote }] : []),
          ]}
          updated={lesson.updated}
        />
        {creditHtml && (
          <p className="mt-3 text-sm text-muted">
            <span className="font-semibold text-text">Credit: </span>
            <span dangerouslySetInnerHTML={{ __html: creditHtml }} />
          </p>
        )}
        <TwinLinks links={twins} />
        <ReportLink report={{ title: lesson.title, path: lesson.href }} />
      </footer>
    </article>
  )
}

/** The lesson's interview guide, from the one ```guide fence it may hold. */
export function lessonGuide(doc: ReadingDocument) {
  return doc.sections.flatMap((s) => s.chunks).find((c) => c.kind === 'guide')
}

/** A run of reading chunks: prose, diagrams, labs and animated figures. */
export function Chunks({ chunks }: { chunks: ReadingChunk[] }) {
  return (
    <div className="space-y-4">
      {chunks.map((chunk, i) =>
        chunk.kind === 'diagram' ? (
          <Diagram key={i} code={chunk.code} />
        ) : chunk.kind === 'lab' ? (
          <LabFrame key={i} src={chunk.src} title={chunk.title} />
        ) : chunk.kind === 'guide' ? (
          <GuideCard key={i} src={chunk.src} title={chunk.title} />
        ) : chunk.kind === 'animated' ? (
          <AnimatedDiagram key={i} html={chunk.html} />
        ) : chunk.html.includes('learning-widget') ? (
          <WidgetProse key={i} className="prose reading" html={chunk.html} />
        ) : (
          <div key={i} className="prose reading" dangerouslySetInnerHTML={{ __html: chunk.html }} />
        ),
      )}
    </div>
  )
}

/** A reading document's sections, as a lesson draws them. The exercise page reuses it. */
export function Sections({ sections, afterFirst }: { sections: ReadingSection[]; afterFirst?: ReactNode }) {
  return (
    <div className="space-y-8">
      {sections.map((section, i) => (
        <Fragment key={section.id}>
          <section id={section.id} className="scroll-mt-24" aria-label={section.title ? undefined : 'Introduction'}>
            {section.title && <h2 className="mt-0" dangerouslySetInnerHTML={{ __html: section.title }} />}
            <Chunks chunks={section.chunks} />
          </section>
          {i === 0 && afterFirst}
        </Fragment>
      ))}
    </div>
  )
}
