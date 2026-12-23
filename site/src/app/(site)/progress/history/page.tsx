import type { Metadata } from 'next'
import { PageHead } from '@/components/editorial/PageHead'
import { Breadcrumbs } from '@/components/learn/Breadcrumbs'
import { HistoryList } from '@/components/progress/ProgressLists'

/** /progress/history (FE-16). A static shell around a client island over the learner store. */

export const metadata: Metadata = {
  title: 'History',
  description: 'Everything you have done on the site in this browser, newest first.',
}

export default function Page() {
  return (
    <div className="max-w-3xl">
      <Breadcrumbs items={[{ label: 'Progress', href: '/progress' }, { label: 'History' }]} />
      <PageHead title="History" standfirst="Everything you have done on the site in this browser, newest first." />
      <HistoryList />
    </div>
  )
}
