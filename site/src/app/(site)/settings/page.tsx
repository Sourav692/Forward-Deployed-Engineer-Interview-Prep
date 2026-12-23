import type { Metadata } from 'next'
import { PageHead } from '@/components/editorial/PageHead'
import { StorageNotice } from '@/components/learn/ProgressIslands'
import { SettingsView } from '@/components/progress/SettingsView'
import { Toaster } from '@/components/ui'
import { SHOW_STUDY_TIME } from '@/lib/study-time'

/**
 * /settings (FE-17). A static shell: the settings themselves are a client island that
 * reads the learner store after hydration. `robots.ts` keeps it out of search.
 */

export const metadata: Metadata = {
  title: 'Settings',
  description: `${SHOW_STUDY_TIME ? 'Weekly study hours' : 'Your learning path'}, and export, import or reset of the progress stored in this browser.`,
}

export default function SettingsPage() {
  return (
    <div className="py-8 sm:py-10">
      <PageHead
        title="Settings"
        standfirst="Your path, pace and progress live only in this browser. Nothing is sent to a server."
      />
      <StorageNotice />
      <SettingsView />
      <Toaster />
    </div>
  )
}
