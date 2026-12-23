'use client'

import { useEffect } from 'react'
import type { ModuleInput } from '@/components/learn/progress-model'
import { nextUp } from '@/components/progress/dashboard-model'
import { getPathById } from '@/lib/paths'

/**
 * Opens the path page's track that holds the reader's next module, the one the dashboard
 * names. The server opens the path's first track, which is right for a first visit; the
 * reader's progress is only known in the browser. Renders nothing.
 */
export function OpenNextTrack({ pathId, startTrack, modules }: { pathId: string; startTrack?: string; modules: ModuleInput[] }) {
  useEffect(() => {
    const track = nextUp(modules, getPathById(pathId) ?? null)?.module.track
    if (!track || track === startTrack) return
    const row = (slug: string) => document.getElementById(`track-${slug}`) as HTMLDetailsElement | null
    if (!row(track)) return
    row(track)!.open = true
    if (startTrack && row(startTrack)) row(startTrack)!.open = false
    // Once, on arrival: after that the reader decides what is open.
  }, [pathId, startTrack, modules])
  return null
}
