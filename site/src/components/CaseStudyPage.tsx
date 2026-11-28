import { familyMeta, getRelated } from '@/lib/content'
import { MODES, itemLevel } from '@/lib/editorial'
import { documentsOf, hasChapters, scenarioHref, type CaseDocument, type CaseStudy } from '@/lib/scenario'
import { learningResourceJsonLd } from '@/lib/seo'
import { JsonLd } from '@/components/JsonLd'
import { CaseStudyView } from '@/components/CaseStudyView'
import { CasebookReader } from '@/components/CasebookReader'
import { getCasebookRewrite } from '@/lib/casebook-content'
import { CasebookInterview, type InterviewPayload } from '@/components/CasebookInterview'
import { fullCasebookHref } from '@/lib/casebook-interview'
import './casebook-interview.css'
import { CASEBOOK_MODULE } from '@/lib/scenario'
import { Breadcrumbs, type Crumb } from '@/components/learn/Breadcrumbs'
import { BeforeYouStart, Fact, WhereNext } from '@/components/PageIntro'
import { PageHead } from '@/components/editorial/PageHead'
import { pageTwins } from '@/lib/twins'
import { SHOW_STUDY_TIME } from '@/lib/study-time'

export const caseDescription = (study: CaseStudy) =>
  study.ref.moduleId === '16-company-oriented-prep'
    ? `Company-oriented interview preparation: ${study.title}.`
    : study.subtitle
      ? `FDE case study: ${study.title}. ${study.subtitle}`
      : `FDE case study: ${study.title} — ${documentsOf(study).filter((d) => d.tab !== 'intro').map((d) => d.label.toLowerCase()).join(', ')}.`

/**
 * A reading page: the casebook designs at /design/<slug> (ENH-16), and the company prep
 * guides under /modules/16-… when they are published. The route decides the trail.
 */
export async function CaseStudyPage({
  study,
  crumbs,
  partOf,
  interview = null,
  view = 'interview',
}: {
  study: CaseStudy
  crumbs: Crumb[]
  partOf: { name: string; path: string }
  /** The case's interview view, when it has one: /design/<slug> shows it, /full the reader. */
  interview?: InterviewPayload | null
  view?: 'interview' | 'full'
}) {
  const rewrite = study.ref.moduleId === CASEBOOK_MODULE ? await getCasebookRewrite(study.ref.slug) : null
  const meta = familyMeta(study.ref.trackId)
  const [related, twins] = await Promise.all([getRelated(study.ref), pageTwins(study.ref)])
  // The Introduction is the case's landing page, not one of its documents.
  const documents = documentsOf(study).filter((d) => d.tab !== 'intro')
  const minutes = rewrite ? (study.ref.minutes ?? 0) : documents.reduce((sum, d) => sum + d.minutes, 0)
  const caseHref = scenarioHref(study.ref)
  const showInterview = Boolean(interview) && view === 'interview'
  const pagePath = interview && view === 'full' ? fullCasebookHref(caseHref) : caseHref

  return (
    <div className={rewrite ? "casebook-rewrite-page pb-20 pt-8" : "pb-20 pt-8"}>
      <JsonLd
        data={learningResourceJsonLd({
          name: study.title,
          description: caseDescription(study),
          path: pagePath,
          minutes,
          partOf,
          type: 'Case study',
        })}
      />
      <Breadcrumbs items={crumbs} />

      <PageHead
        tag={rewrite ? undefined : study.ref.trackTitle}
        standfirst={rewrite?.subtitle}
        title={study.title}
        facts={[
          { term: 'Kind', value: MODES[meta.mode].label },
          { term: 'Level', value: itemLevel(`${study.ref.trackId}/${study.ref.slug}`, meta.difficulty) },
          ...(showInterview ? [{ term: 'View', value: 'Interview prep' }] : []),
          ...(rewrite ? [{ term: 'Sections', value: showInterview && interview ? String(interview.sections.length) : '5' }] : SHOW_STUDY_TIME
            ? [{ term: 'Reading time', value: documents.length > 1 ? `${documents.length} documents, ${minutes} min in total` : `${minutes} min` }]
            : documents.length > 1
              ? [{ term: 'Documents', value: String(documents.length) }]
              : []),
        ]}
        updated={rewrite?.updated ?? study.ref.updated}
        twins={twins}
        report={{ title: study.title, path: pagePath }}
      >
        {/* A chapters case says all of this on its Introduction page instead. */}
        {!rewrite && !hasChapters(study) && (
          <BeforeYouStart meta={meta}>
            <ReadingOrder study={study} documents={documents} />
          </BeforeYouStart>
        )}
      </PageHead>

      {interview && <ViewToggle caseHref={caseHref} view={view} />}

      {showInterview && interview ? (
        <>
          <div className="iv-intro">
            <p>
              <strong>Interview view.</strong> The case brief, design walkthrough, technical deep dives and quick review,
              condensed into bullets, tables and lines to say out loud, with interactive diagrams to step through.
            </p>
            <p>
              Want to go deep? The <a href={fullCasebookHref(caseHref)}>full casebook</a> has the complete reasoning in
              prose, the original diagrams, practice questions with worked answers and the sources.
            </p>
          </div>
          <CasebookInterview payload={interview} fullHref={fullCasebookHref(caseHref)} />
        </>
      ) : rewrite ? <>
        <CasebookReader payload={rewrite} progressId={`${study.ref.trackId}/${study.ref.slug}`} legacyTabs={(study.ref.tabs ?? []).map(tab => tab.id)} />
      </> : <CaseStudyView study={study} />}

      <WhereNext reviews={related.reviews} counterpart={related.counterpart} next={null} />
    </div>
  )
}

/**
 * The tabs in the order worth reading them, with time per tab, plus where the sources
 * live and any superseded versions — so every tab can reach the provenance without
 * repeating it.
 */
function ReadingOrder({ study, documents }: { study: CaseStudy; documents: CaseDocument[] }) {
  return (
    <>
      {documents.length > 1 && (
        <Fact term="Reading order">
          <ol className="list-decimal space-y-0.5 pl-4 marker:text-subtle">
            {documents.map((d) => (
              <li key={d.tab}>
                <DocumentLink document={d} />
              </li>
            ))}
          </ol>
        </Fact>
      )}
      <Fact term="Sources">
        {study.sources ? (
          <>
            The references for every tab are in{' '}
            <a href={`#${study.sources.anchor}`} className="whitespace-nowrap text-accent underline underline-offset-2 hover:text-accent-hover">
              {study.sources.label}, {study.sources.title}
            </a>
            .
          </>
        ) : (
          'This case does not cite external sources; treat vendor-specific details as illustrative.'
        )}
      </Fact>
    </>
  )
}

function DocumentLink({ document: d }: { document: CaseDocument }) {
  return (
    <>
      <a href={`#${d.tab}`} className="text-accent underline underline-offset-2 hover:text-accent-hover">
        {d.label}
      </a>{' '}
      {(SHOW_STUDY_TIME || d.parts.length > 1) && (
        <span className="text-subtle">
          ({[...(SHOW_STUDY_TIME ? [`${d.minutes} min`] : []), ...(d.parts.length > 1 ? [`${d.parts.length} parts`] : [])].join(', ')})
        </span>
      )}
    </>
  )
}

/** Interview view (the case's main page) and the full casebook, as two linked pages. */
function ViewToggle({ caseHref, view }: { caseHref: string; view: 'interview' | 'full' }) {
  return (
    <nav className="iv-toggle" aria-label="Casebook view">
      <span className="iv-toggle-links">
        <a href={caseHref} aria-current={view === 'interview' ? 'page' : undefined}>Interview view</a>
        <a href={fullCasebookHref(caseHref)} aria-current={view === 'full' ? 'page' : undefined}>Full casebook</a>
      </span>
      <p className="iv-toggle-note">
        {view === 'interview'
          ? 'Condensed for interview prep. Switch to the full casebook to go deep.'
          : 'The complete case in five sections. Switch to the interview view for the condensed version.'}
      </p>
    </nav>
  )
}
