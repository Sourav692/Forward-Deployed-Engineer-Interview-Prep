import type { Metadata } from 'next'
import Link from 'next/link'
import { notFound } from 'next/navigation'
import { FLAG_HELP, FLAG_ORDER, PATHS, getPathById, pathVariants, personaFor } from '@/lib/paths'
import { moduleTag, trackTag } from '@/lib/curriculum-href'
import { allMinutes, getModuleBySlug, getTracks, learnHref, moduleInput, trackModules } from '@/lib/learn'
import type { CurriculumModule } from '@/lib/curriculum-types'
import { Breadcrumbs } from '@/components/learn/Breadcrumbs'
import { PathFlag } from '@/components/learn/PathFlag'
import { ModuleStatusBadge, StorageNotice, TrackProgress } from '@/components/learn/ProgressIslands'
import { ChoosePathPanel } from '@/components/start/ChoosePath'
import { OpenNextTrack } from '@/components/start/OpenNextTrack'
import { Tag, cx, focusRing } from '@/components/ui'
import { breadcrumbJsonLd, pageMetadata } from '@/lib/seo'
import { JsonLd } from '@/components/JsonLd'
import { PageHead } from '@/components/editorial/PageHead'
import { SHOW_STUDY_TIME } from '@/lib/study-time'

/**
 * Path detail (FE-10). Prerendered for every path (`generateStaticParams` +
 * `dynamicParams = false`, so unknown ids are a 404). A Server Component: the flags
 * come from `lib/paths.ts` at build time; only the learner's module status and the
 * "Choose this path" panel are client islands. The head is the Editorial PageHead.
 */

type Params = { pathId: string }

export const dynamicParams = false

export function generateStaticParams(): Params[] {
  return PATHS.map((p) => ({ pathId: p.id }))
}

export async function generateMetadata({ params }: { params: Promise<Params> }): Promise<Metadata> {
  const path = getPathById((await params).pathId)
  if (!path) return {}
  return pageMetadata({ path: `/start/paths/${path.id}`, title: `${path.title} Path`, description: path.summary })
}

const link = cx('rounded-sm font-semibold text-accent underline underline-offset-2 hover:text-accent-hover', focusRing)

/** The modules as rows, with each run of Coming soon modules folded into one "Planned" row. */
function moduleRows(modules: CurriculumModule[]): (CurriculumModule | CurriculumModule[])[] {
  const rows: (CurriculumModule | CurriculumModule[])[] = []
  for (const m of modules) {
    const last = rows.at(-1)
    if (m.status !== 'coming-soon') rows.push(m)
    else if (Array.isArray(last)) last.push(m)
    else rows.push([m])
  }
  return rows
}

export default async function PathPage({ params }: { params: Promise<Params> }) {
  const path = getPathById((await params).pathId)
  if (!path) notFound()

  const persona = personaFor(path)
  const base = path.variantOf ? getPathById(path.variantOf) : undefined
  const variants = pathVariants(path.id)
  const start = getModuleBySlug(path.startModule)
  // In code order (T1.3 before T1.4), whatever the curriculum's section grouping (IA-12).
  const byCode = (a: { code: string }, b: { code: string }) => a.code.localeCompare(b.code, 'en', { numeric: true })
  const tracks = getTracks().map((t) => ({ track: t, modules: [...trackModules(t)].sort(byCode) }))
  // Count the modules this page lists, so the totals match the rows (a hidden registry module is not one of them).
  const listed = tracks.flatMap((t) => t.modules)
  // One object per module: the badges and OpenNextTrack share it, so the page carries it once.
  const inputs = new Map(listed.map((m) => [m.slug, moduleInput(m)]))
  const minutes = allMinutes()
  const counts = FLAG_ORDER.map((f) => ({ f, n: listed.filter((m) => path.moduleFlags[m.slug] === f).length }))

  return (
    <>
      <JsonLd data={breadcrumbJsonLd([{ name: 'Home', path: '/' }, { name: 'Choose Your Path', path: '/start' }, { name: `${path.title} Path`, path: `/start/paths/${path.id}` }])} />
      <Breadcrumbs items={[{ label: 'Choose Your Path', href: '/start' }, { label: `${path.title} Path` }]} />
      <div className="max-w-4xl">
        <PageHead
          tag="Learning path"
          title={path.title}
          standfirst={path.summary}
          facts={[
            ...(persona ? [{ term: 'For', value: `${persona.title}. ${persona.startingPoint}.` }] : []),
            ...(SHOW_STUDY_TIME ? [{ term: 'Study time', value: `About ${path.estHours} h, required and recommended` }] : []),
            {
              term: 'Modules',
              value: counts
                .filter((c) => c.n > 0)
                .map((c) => `${c.n} ${c.f}`)
                .join(', '),
            },
            ...(base
              ? [
                  {
                    term: 'Variant of',
                    value: (
                      <Link href={`/start/paths/${base.id}`} className={link}>
                        {base.title}
                      </Link>
                    ),
                  },
                ]
              : []),
          ]}
        />

        <div className="mt-6">
          <StorageNotice />
        </div>

        {start && (
          <ChoosePathPanel pathId={path.id} startHref={learnHref.module(start)} startLabel={start.title} />
        )}

        <div className="mt-10 grid gap-6 sm:grid-cols-2">
          <section aria-labelledby="ready">
            <h2 id="ready" className="text-lg font-semibold">
              Ready When
            </h2>
            <ul className="mt-2 list-disc space-y-1 pl-5 text-sm">
              {path.readinessCriteria.map((c) => (
                <li key={c}>{c}</li>
              ))}
            </ul>
          </section>
          <section aria-labelledby="skip">
            <h2 id="skip" className="text-lg font-semibold">
              When to Skip
            </h2>
            <p className="mt-2 text-sm">{path.skipCriteria}</p>
          </section>
        </div>

        <section aria-labelledby="sequence" className="mt-10">
          <h2 id="sequence" className="text-xl font-semibold tracking-[-0.01em]">
            Modules, Track by Track
          </h2>
          <p className="mt-1 text-sm text-muted">Work through the tracks in this order. Open a track to see each module, its flag on this path and your status.</p>
          <dl className="mt-3 grid gap-x-4 gap-y-1.5 text-xs text-muted sm:grid-cols-2">
            {FLAG_ORDER.map((f) => (
              <div key={f} className="flex items-center gap-2">
                <dt>
                  <PathFlag flag={f} size="xs" />
                </dt>
                <dd>{FLAG_HELP[f]}</dd>
              </div>
            ))}
          </dl>

          <ol className="mt-6 border-t border-border-strong">
            {tracks.map(({ track, modules }) => {
              const onPath = modules.filter((m) => path.moduleFlags[m.slug] !== 'skip')
              const name = (
                <h3 className="cb-small-head flex min-w-0 flex-1 items-baseline gap-2">
                  {/* Only Learn tracks have a code; the interview track's title says what it is. */}
                  <span className="min-w-9 shrink-0 text-xs font-semibold tabular-nums text-subtle">{trackTag(track)}</span>
                  <span>{track.title}</span>
                </h3>
              )
              if (onPath.length === 0) {
                return (
                  <li key={track.slug} className="flex flex-wrap items-center gap-x-4 gap-y-1 border-b border-border py-3 pl-6 text-sm text-muted">
                    {name}
                    <span className="flex items-center gap-2 pl-11 sm:pl-0">
                      <PathFlag flag="skip" size="xs" /> Not part of this path
                    </span>
                  </li>
                )
              }
              return (
                <li key={track.slug} className="border-b border-border">
                  <details id={`track-${track.slug}`} open={track.slug === start?.track} className="cb-track">
                    <summary className={cx('flex cursor-pointer flex-wrap items-center gap-x-4 gap-y-1 py-3', focusRing)}>
                      {name}
                      <span className="flex w-full items-center gap-4 pl-11 text-xs text-muted sm:w-72 sm:pl-0">
                        <span className="w-24 shrink-0 tabular-nums">
                          {onPath.length} {onPath.length === 1 ? 'module' : 'modules'}
                        </span>
                        <span className="min-w-0 flex-1">
                          <TrackProgress trackSlug={track.slug} minutes={minutes} />
                        </span>
                      </span>
                    </summary>
                    <ul className="mb-4 divide-y divide-border rounded-md border border-border bg-surface sm:ml-6">
                      {moduleRows(modules).map((m) => {
                        if (Array.isArray(m)) {
                          return (
                            <li key={m[0].slug} className="px-3 py-2.5 text-sm text-muted">
                              <span className="font-medium">
                                Planned: {m.length} {m.length === 1 ? 'module' : 'modules'}.
                              </span>{' '}
                              {m.map((x) => x.title).join(', ')}
                            </li>
                          )
                        }
                        const flag = path.moduleFlags[m.slug]
                        return (
                          <li key={m.slug} className="flex flex-col gap-1.5 px-3 py-2.5 sm:flex-row sm:items-center sm:gap-3">
                            <div className="flex min-w-0 flex-1 items-baseline gap-2 sm:min-w-56">
                              {moduleTag(m) && <span className="min-w-9 shrink-0 text-xs font-semibold tabular-nums text-subtle">{moduleTag(m)}</span>}
                              <Link
                                href={learnHref.module(m)}
                                className={cx('min-w-0 rounded-sm text-sm hover:text-accent', flag === 'skip' ? 'text-muted' : 'font-medium', focusRing)}
                              >
                                {m.title}
                              </Link>
                            </div>
                            <div className="flex min-w-0 flex-wrap items-center gap-2 pl-11 sm:pl-0">
                              <PathFlag flag={flag} size="xs" srPrefix="Flag:" />
                              {m.status === 'partly' && <Tag>Partly ready</Tag>}
                              <ModuleStatusBadge input={inputs.get(m.slug)!} size="xs" />
                            </div>
                          </li>
                        )
                      })}
                      <li className="px-3 py-2.5 text-sm">
                        <Link href={learnHref.track(track.slug)} className={link}>
                          Open the track page
                        </Link>
                      </li>
                    </ul>
                  </details>
                </li>
              )
            })}
          </ol>
          <OpenNextTrack pathId={path.id} startTrack={start?.track} modules={[...inputs.values()]} />
        </section>

        {variants.length > 0 && (
          <section aria-labelledby="variants" className="mt-10">
            <h2 id="variants" className="text-lg font-semibold">
              Loop Variants
            </h2>
            <ul className="mt-2 space-y-2 text-sm">
              {variants.map((v) => (
                <li key={v.id}>
                  <Link href={`/start/paths/${v.id}`} className={link}>
                    {v.title}
                  </Link>
                  <span className="text-muted">: {v.summary}</span>
                </li>
              ))}
            </ul>
          </section>
        )}

        <p className="mt-10 text-sm text-muted">
          Not the right fit?{' '}
          <Link href="/start" className={link}>
            Compare all paths or take the diagnostic
          </Link>
          .
        </p>
      </div>
    </>
  )
}
