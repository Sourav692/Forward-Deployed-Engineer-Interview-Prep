import { notFound } from 'next/navigation'
import type { Metadata } from 'next'
import { getAllScenarios, getCaseStudy } from '@/lib/content'
import { CASEBOOK_MODULE, qualifiedTitle, scenarioHref } from '@/lib/scenario'
import { pageMetadata } from '@/lib/seo'
import { CaseStudyPage, caseDescription } from '@/components/CaseStudyPage'
import { fullCasebookHref, getCasebookInterview, interviewSlugs } from '@/lib/casebook-interview'

/**
 * /design/<case-slug>/full: the complete five-section casebook for a case whose main page
 * is its interview view. Only those cases have this route; every other case keeps the
 * full casebook at /design/<slug>. Saved reading progress keys on `<theme>/<slug>`, so it
 * carries over unchanged.
 */

type Params = { caseSlug: string }

export const dynamicParams = false

async function load(caseSlug: string) {
  const ref = (await getAllScenarios()).find((s) => s.moduleId === CASEBOOK_MODULE && s.slug === caseSlug)
  return ref ? getCaseStudy(CASEBOOK_MODULE, ref.trackId, ref.slug) : null
}

export async function generateStaticParams(): Promise<Params[]> {
  const cases = new Set((await getAllScenarios()).filter((s) => s.moduleId === CASEBOOK_MODULE).map((s) => s.slug))
  return (await interviewSlugs()).filter((slug) => cases.has(slug)).map((caseSlug) => ({ caseSlug }))
}

export async function generateMetadata({ params }: { params: Promise<Params> }): Promise<Metadata> {
  const study = await load((await params).caseSlug)
  return study
    ? pageMetadata({
        path: fullCasebookHref(scenarioHref(study.ref)),
        title: `${qualifiedTitle(study.ref)}: full casebook`,
        description: caseDescription(study),
      })
    : {}
}

export default async function FullCasePage({ params }: { params: Promise<Params> }) {
  const study = await load((await params).caseSlug)
  if (!study) notFound()
  const interview = await getCasebookInterview(study.ref.slug)
  if (!interview) notFound()
  return (
    <CaseStudyPage
      study={study}
      interview={interview}
      view="full"
      crumbs={[
        { label: 'Casebook', href: '/design' },
        { label: study.ref.trackTitle, href: `/design#${study.ref.trackId}` },
        { label: qualifiedTitle(study.ref), href: scenarioHref(study.ref) },
        { label: 'Full casebook' },
      ]}
      partOf={{ name: 'Casebook', path: '/design' }}
    />
  )
}
