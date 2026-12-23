import type { Metadata } from 'next'
import { PageHead } from '@/components/editorial/PageHead'
import { CHANGELOG } from '@/lib/changelog'
import { formatDate } from '@/lib/editorial'
import { breadcrumbJsonLd, pageMetadata } from '@/lib/seo'
import { JsonLd } from '@/components/JsonLd'
import { Breadcrumbs } from '@/components/learn/Breadcrumbs'

/** /changelog (audit check PR-06): what changed on the site, newest first, from `changelog.ts`. */

export const metadata: Metadata = pageMetadata({
  path: '/changelog',
  title: 'Changelog',
  description: 'What has changed on Forward Deployed, newest first: new features, new content and larger rewrites.',
})

export default function ChangelogPage() {
  return (
    <div className="py-8 sm:py-10">
      <JsonLd data={breadcrumbJsonLd([{ name: 'Home', path: '/' }, { name: 'Library', path: '/library' }, { name: 'Changelog', path: '/changelog' }])} />
      <Breadcrumbs items={[{ label: 'Library', href: '/library' }, { label: 'Changelog' }]} />
      <PageHead title="Changelog" standfirst="New features, new content and larger rewrites, newest first." />
      <ol className="flex max-w-3xl flex-col gap-6">
        {CHANGELOG.map((entry) => (
          <li key={`${entry.date}-${entry.title}`} className="border-t border-border-strong pt-4">
            <p className="text-[0.8125rem] text-subtle">
              <time dateTime={entry.date}>{formatDate(entry.date)}</time>
            </p>
            <h2 className="mt-1 text-lg font-semibold">{entry.title}</h2>
            <p className="mt-1 text-base leading-relaxed text-muted">{entry.summary}</p>
          </li>
        ))}
      </ol>
    </div>
  )
}
