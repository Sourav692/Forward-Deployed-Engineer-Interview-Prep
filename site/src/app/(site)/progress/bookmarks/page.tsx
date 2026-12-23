import type { Metadata } from 'next'
import { PageHead } from '@/components/editorial/PageHead'
import { Breadcrumbs } from '@/components/learn/Breadcrumbs'
import { BookmarkList } from '@/components/progress/ProgressLists'

/** /progress/bookmarks (FE-16). A static shell around a client island over the learner store. */

export const metadata: Metadata = {
  title: 'Bookmarks',
  description: 'Lessons and pages you bookmarked.',
}

export default function Page() {
  return (
    <div className="max-w-3xl">
      <Breadcrumbs items={[{ label: 'Progress', href: '/progress' }, { label: 'Bookmarks' }]} />
      <PageHead title="Bookmarks" standfirst="Lessons and pages you bookmarked." />
      <BookmarkList />
    </div>
  )
}
