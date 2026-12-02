/**
 * Fails when a site link into this repository names a path the current checkout does not
 * track. It reads every GitHub `blob/main`, `tree/main`, raw and Colab link to the repository
 * in site/content, site/public and site/src, so a folder move cannot merge while a page still
 * points at the old path. Run with `npm run check:repo-links` (check:content runs it too).
 *
 * GitHub blob and tree links must name a tracked file or folder (GitHub sends a blob link to a
 * folder on to its tree view, and the course's generated rag-tracks.ts uses that form); raw and
 * Colab links must name a tracked file.
 */

import { readFileSync } from 'node:fs'
import { execFileSync } from 'node:child_process'
import { join, resolve } from 'node:path'

const SITE = resolve(import.meta.dirname, '..')
const ROOT = resolve(SITE, '..')
const SCANNED = ['site/content', 'site/public', 'site/src']
const REPO = 'Sourav692/Forward-Deployed-Engineer-Interview-Prep'

const git = (...args: string[]) =>
  execFileSync('git', ['-c', 'core.quotepath=off', ...args], { cwd: ROOT, encoding: 'utf8', maxBuffer: 1 << 28 })

const files = new Set(git('ls-files', '-z').split('\0').filter(Boolean))
const folders = new Set<string>()
for (const f of files) {
  for (let i = f.indexOf('/'); i !== -1; i = f.indexOf('/', i + 1)) folders.add(f.slice(0, i))
}

// Group 1 is blob|tree for GitHub links and undefined for raw and Colab ones. Group 4 is the
// path, ending at whitespace, a quote, a bracket, a backslash, `&` (an HTML entity) or `#`/`?`.
const repo = REPO.replace(/[.*+?^${}()|[\]\\/-]/g, '\\$&')
const LINK = new RegExp(
  `(?:github\\.com/${repo}/(blob|tree)|raw\\.githubusercontent\\.com/${repo}()|colab\\.research\\.google\\.com/github/${repo}/blob())/main/([^\\s"'\`()<>\\[\\]\\\\&#?|]+)`,
  'g',
)

const scanned = git('ls-files', '-z', '--cached', '--others', '--exclude-standard', '--', ...SCANNED)
  .split('\0')
  .filter(Boolean)

let links = 0
const failures: string[] = []
for (const file of scanned) {
  let text: string
  try {
    text = readFileSync(join(ROOT, file), 'utf8')
  } catch {
    continue // listed but deleted in the working tree
  }
  if (text.includes('\0')) continue // a binary file
  // JSON escapes `/` as `\/`; undo it so the path reads as in Markdown.
  text = text.replaceAll('\\/', '/')
  for (const m of text.matchAll(LINK)) {
    const raw = m[4].replace(/[.,;:!*_~]+$/, '') // sentence punctuation or Markdown emphasis
    if (raw.includes('${')) continue // a template literal; the path is built at runtime
    links++
    let path: string
    try {
      path = decodeURIComponent(raw)
    } catch {
      path = raw
    }
    path = path.replace(/\/+$/, '')
    // GitHub sends a blob link that names a folder on to its tree view, so both GitHub forms
    // accept a folder. Raw and Colab links need a file.
    const github = m[1] !== undefined
    const ok = files.has(path) || (github && folders.has(path))
    if (!ok) failures.push(`${file}: link to missing ${github ? 'file or folder' : 'file'} "${path}"`)
  }
}

if (failures.length) {
  console.error(`check-repo-links: ${failures.length} link(s) into this repository name an untracked path:`)
  for (const f of failures) console.error(`  ${f}`)
  process.exit(1)
}
console.log(`check-repo-links: ${links} links into this repository resolve (${scanned.length} files scanned).`)
