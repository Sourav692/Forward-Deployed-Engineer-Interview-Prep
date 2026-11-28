import 'server-only'
import { readFile, readdir } from 'node:fs/promises'
import { join } from 'node:path'
import { cache } from 'react'
import type { InterviewPayload } from '@/components/CasebookInterview'

const DIR = () => join(process.cwd(), 'content', 'casebook-interview')

/**
 * The interview view of a casebook, written by `scripts/casebook-interview.mjs` from
 * `02_System_Design_Case_Studies/Interview_View/<slug>/`. A case with one is served at
 * /design/<slug>, and its full casebook at /design/<slug>/full.
 */
export const getCasebookInterview = cache(async (slug: string): Promise<InterviewPayload | null> => {
  if (!/^[a-z0-9-]+$/.test(slug)) return null
  try {
    return JSON.parse(await readFile(join(DIR(), `${slug}.json`), 'utf8'))
  } catch (error) {
    if ((error as NodeJS.ErrnoException).code === 'ENOENT') return null
    throw error
  }
})

/** Slugs of the cases that have an interview view. */
export const interviewSlugs = cache(async (): Promise<string[]> => {
  try {
    return (await readdir(DIR())).filter((f) => f.endsWith('.json')).map((f) => f.slice(0, -5)).sort()
  } catch (error) {
    if ((error as NodeJS.ErrnoException).code === 'ENOENT') return []
    throw error
  }
})

export const fullCasebookHref = (caseHref: string) => `${caseHref}/full`
