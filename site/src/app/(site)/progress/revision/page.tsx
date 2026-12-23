import type { Metadata } from 'next'
import { PageHead } from '@/components/editorial/PageHead'
import { Breadcrumbs } from '@/components/learn/Breadcrumbs'
import { RevisionList } from '@/components/progress/ProgressLists'
import { dashboardData } from '@/lib/dashboard'

/** /progress/revision (FE-16). A static shell around a client island over the learner store. */

export const metadata: Metadata = {
  title: 'Revision Queue',
  description: 'Modules to review: rated low, or whose rating has faded.',
}

export default async function Page() {
  return (
    <div className="max-w-3xl">
      <Breadcrumbs items={[{ label: 'Progress', href: '/progress' }, { label: 'Revision Queue' }]} />
      <PageHead title="Revision Queue" standfirst="Modules to review: rated low, or whose rating has faded." />
      <RevisionList modules={(await dashboardData()).modules} />
    </div>
  )
}
