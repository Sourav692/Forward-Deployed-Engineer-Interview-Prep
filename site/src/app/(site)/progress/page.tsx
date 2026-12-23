import type { Metadata } from 'next'
import { PageHead } from '@/components/editorial/PageHead'
import Link from 'next/link'
import { Dashboard } from '@/components/progress/Dashboard'
import { dashboardData } from '@/lib/dashboard'
import { SHOW_STUDY_TIME } from '@/lib/study-time'

/**
 * /progress (FE-16): next up, interview readiness, revision queue, finish-by date,
 * track progress, recent activity and bookmarks. A static shell; the dashboard island
 * reads this browser's progress after hydration (`.website_spec/reference/2026-10-05-learn-ux.md` § Dashboard).
 */

export const metadata: Metadata = {
  title: 'Progress',
  description: 'Your study progress, readiness and revision queue, measured from what you have done in this browser.',
}

export default async function ProgressPage() {
  const data = await dashboardData()
  return (
    <>
      <PageHead
        title="Progress"
        standfirst={
          <>
            Your study, measured from what you have done in this browser.{' '}
            <Link href="/settings" className="text-accent underline underline-offset-2">
              Settings
            </Link>{' '}
            has {SHOW_STUDY_TIME ? 'your weekly hours and ' : 'your path and '}export, import and reset.
            </>
        }
      />
      <Dashboard modules={data.modules} sheets={data.sheets} />
    </>
  )
}
