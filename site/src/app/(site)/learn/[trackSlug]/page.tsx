import type { Metadata } from 'next'
import Link from 'next/link'
import { notFound } from 'next/navigation'
import { breadcrumbJsonLd, courseJsonLd, pageMetadata } from '@/lib/seo'
import { JsonLd } from '@/components/JsonLd'
import {
  REQUIREMENT_LABEL,
  countedMinutes,
  formatMinutes,
  getModuleBySlug,
  getTrack,
  groupTrail,
  learnHref,
  trackMinutes,
  trackNotebooks,
  trackParams,
} from '@/lib/learn'
import type { CurriculumModule, CurriculumSection } from '@/lib/curriculum-types'
import { isFlatTrack } from '@/lib/learn-stages'
import { Breadcrumbs } from '@/components/learn/Breadcrumbs'
import { ModuleCard } from '@/components/learn/ModuleCard'
import { StorageNotice } from '@/components/learn/ProgressIslands'
import { SectionAccordion } from '@/components/learn/SectionAccordion'
import { DiagnosticText } from '@/components/learn/DiagnosticText'
import { trackTag } from '@/lib/curriculum-href'
import { TextLink } from '@/components/areas/Area'
import { PageHead } from '@/components/editorial/PageHead'
import { cx, focusRing } from '@/components/ui'
import { SHOW_STUDY_TIME } from '@/lib/study-time'

/**
 * Track page (FE-06). Every track is prerendered at build time: `generateStaticParams`
 * lists the slugs, and `dynamicParams = false` makes any other slug a 404 instead of
 * an on-demand render.
 */

type Params = { trackSlug: string }

export const dynamicParams = false

export function generateStaticParams(): Params[] {
  return trackParams()
}

export async function generateMetadata({ params }: { params: Promise<Params> }): Promise<Metadata> {
  const track = getTrack((await params).trackSlug)
  if (!track) return {}
  return pageMetadata({
    path: learnHref.track(track.slug),
    title: track.title,
    description: track.objective,
  })
}

export default async function TrackPage({ params }: { params: Promise<Params> }) {
  const track = getTrack((await params).trackSlug)
  if (!track) notFound()

  // `check:curriculum` rejects unknown and repeated prerequisites.
  const prereqTracks = track.prerequisites.map((s) => getTrack(s)).filter((t) => !!t)

  return (
    <>
      <JsonLd
        data={[
          breadcrumbJsonLd([
            ...groupTrail(track).map((c) => ({ name: c.label, path: c.href })),
            { name: track.title, path: learnHref.track(track.slug) },
          ]),
          courseJsonLd({
            name: track.title,
            description: track.objective,
            code: track.code,
            path: learnHref.track(track.slug),
          }),
        ]}
      />
      <Breadcrumbs items={[...groupTrail(track), { label: track.title }]} />
      {/* No sidebar: the module cards below are the track's map. Module pages keep theirs. */}
      <div className="min-w-0">
        <PageHead
          tag={trackTag(track) ?? undefined}
          title={track.title}
          standfirst={`${track.objective}.`}
          facts={[
            { term: 'Requirement', value: REQUIREMENT_LABEL[track.required] },
            { term: 'For whom', value: track.forWhom },
            ...(trackNotebooks(track) ? [{ term: 'Notebooks', value: String(trackNotebooks(track)) }] : []),
            ...(SHOW_STUDY_TIME ? [{ term: 'Time', value: formatMinutes(trackMinutes(track)) }] : []),
            {
              term: 'Before this track',
              value: (
                <>
                  {prereqTracks.length === 0 && !track.prerequisiteNote && 'Nothing; start here'}
                  {prereqTracks.map((t, i) => (
                    <span key={t.slug}>
                      {i > 0 && ', '}
                      <Link href={learnHref.track(t.slug)} className="underline underline-offset-2">
                        {t.title}
                      </Link>
                    </span>
                  ))}
                  {track.prerequisiteNote && `${prereqTracks.length ? '; ' : ''}${track.prerequisiteNote}`}
                </>
              ),
            },
          ]}
        />

        <section aria-labelledby="exit" className="mt-6">
          <h2 id="exit" className="text-sm font-semibold">
            Objectives
          </h2>
          <ul className="mt-2 list-disc space-y-1 pl-5 text-sm text-text marker:text-subtle">
            {track.exitCompetencies.map((c) => (
              <li key={c}>{c[0].toUpperCase() + c.slice(1)}</li>
            ))}
          </ul>
        </section>

        {track.slug === 'ai-systems-design' && (
          <aside aria-label="Worked design cases" className="mt-6 max-w-3xl rounded-lg border border-border bg-surface p-4 text-sm sm:p-5">
            <p className="text-muted">
              Start here to learn the design framework, whiteboard timing and reusable patterns. The classic design
              lessons are short walkthroughs for recognising those patterns. For complete architectures, deeper
              trade-offs and interview follow-ups, open the worked cases in Casebook.
            </p>
            <div className="mt-3">
              <TextLink href="/design">Explore worked design cases</TextLink>
            </div>
          </aside>
        )}

        {track.slug === 'staff-ai-system-design' && (
          <aside aria-label="How to read this course" className="mt-6 max-w-3xl rounded-lg border border-border bg-surface p-4 text-sm sm:p-5">
            <p className="text-muted">
              New here? Start with the short reading guide at the top of Stage 0. It shows the route through the
              twelve stages, the time each takes, how the optional &quot;Go deeper&quot; links work and what can
              wait for a second pass.
            </p>
            <div className="mt-3">
              <TextLink
                href={`${learnHref.track(track.slug)}/enterprise-overview/enterprise-overview-understand-the-problem#lesson-how-to-read-this-course`}
              >
                How to read this course
              </TextLink>
            </div>
          </aside>
        )}

        <StorageNotice />

        {isFlatTrack(track) ? (
          // A flat track's only section repeats the track title, so its modules list directly.
          <section aria-labelledby="modules" className="mt-8">
            <h2 id="modules" className="text-xl font-semibold">
              Modules
            </h2>
            <div className="mt-3">
              <SectionBody section={track.sections[0]} trackSlug={track.slug} />
            </div>
          </section>
        ) : (
          <div className="mt-8 space-y-4">
            {track.sections.map((s) => {
              const modules = sectionModules(s)
              const minutes = countedMinutes(modules)
              return (
                <SectionAccordion
                  key={s.slug}
                  id={s.slug}
                  title={s.title}
                  meta={`${modules.length} ${modules.length === 1 ? 'module' : 'modules'}${minutes > 0 ? (SHOW_STUDY_TIME ? `, ${formatMinutes(minutes)}` : '') : ', coming soon'}`}
                >
                  <SectionBody section={s} trackSlug={track.slug} />
                </SectionAccordion>
              )
            })}
          </div>
        )}
      </div>
    </>
  )
}

const sectionModules = (s: CurriculumSection) =>
  s.modules.map((slug) => getModuleBySlug(slug)).filter((m): m is CurriculumModule => !!m)

/** A section's why-it-matters line, module cards, and exercise facts. */
function SectionBody({ section: s, trackSlug }: { section: CurriculumSection; trackSlug: string }) {
  return (
    <>
      {s.whyItMatters && <p className="text-sm text-muted">{s.whyItMatters}</p>}
      <ul className={cx('grid gap-4 sm:grid-cols-2 lg:grid-cols-3', s.whyItMatters && 'mt-3')}>
        {sectionModules(s).map((m) => (
          <li key={m.slug} className="flex">
            <ModuleCard module={m} />
          </li>
        ))}
      </ul>
      {/* A planned section (scaffold) has no exercise yet. */}
      {s.exercise && (
        <dl className="mt-4 grid gap-3 text-xs sm:grid-cols-2">
          <Fact term="Exercise">
            {/* An exercise with its own page links to it; the line itself is the link text. */}
            {s.exercisePage ? (
              <Link href={learnHref.exercise(trackSlug)} className={cx('rounded-sm font-semibold text-accent underline underline-offset-2 hover:text-accent-hover', focusRing)}>
                {s.exercise}
              </Link>
            ) : (
              <DiagnosticText text={s.exercise} />
            )}
          </Fact>
          <Fact term="Done when">
            <DiagnosticText text={s.doneWhen} />
          </Fact>
        </dl>
      )}
    </>
  )
}

function Fact({ term, children }: { term: string; children: React.ReactNode }) {
  return (
    <div className="min-w-0">
      <dt className="text-[0.8125rem] font-medium text-subtle">{term}</dt>
      <dd className="mt-1 text-text">{children}</dd>
    </div>
  )
}
