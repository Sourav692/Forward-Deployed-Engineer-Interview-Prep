#!/usr/bin/env node
/**
 * Route audit (QA-03, plan §13). Run against a started build:
 *
 *   npx next start -p 3307 &
 *   BASE_URL=http://localhost:3307 npm run check:routes
 *
 * 1. Fetches `/sitemap.xml` and every URL in it (rewritten onto BASE_URL). Fails when a
 *    sitemap URL redirects (it must list canonical URLs only) or an entry has no
 *    `<lastmod>` (ENH-19).
 * 2. Collects every internal link (`href="/..."`) on those pages and fetches each
 *    one it has not already seen. Redirects are not followed: a 3xx counts as
 *    reachable (intentional redirects such as /learn/interview-practice).
 * 3. Fails on any 4xx/5xx or network error, listing the page that linked to it.
 * 4. Fails when a sitemap page's <title> or <h1> carries a code (T2.4, I3, G07, #19,
 *    Review 05; ENH-20), or lacks exactly one canonical link to itself, an
 *    `og:image`, a favicon or exactly one `<h1>` (audit checks PR-02, PR-03, PR-10),
 *    or when a lesson, case or worksheet lacks its author and last-updated date (PQ-15),
 *    or one of those content pages lacks a report link (PR-15).
 *    Fails when two sitemap pages share a <title>, or more than five a description, and
 *    reports how many titles pass 60 characters, where search results cut them (RD-24).
 * 5. Fails when a fixed source in `src/lib/redirects.ts` does not answer with exactly
 *    one 308 (307 when temporary) to its destination, or that destination is not a 200
 *    page (IA-11).
 * 6. Fails when a module marked `ready` or `partly` in `src/lib/curriculum.ts` has
 *    no published or live lesson in `content/learn/manifest.json` (an empty module
 *    would be dressed up as readable), mirroring `readingList()` in `src/lib/learn.ts`.
 *
 * Plain Node 24: the curriculum is imported as TypeScript through type stripping.
 */
import { readFileSync } from 'node:fs'
import { MODULES } from '../src/lib/curriculum.ts'
import { AUTHOR, STORY_BANK } from '../src/lib/editorial.ts'
import { REDIRECTS } from '../src/lib/redirects.ts'
import { scenarioHref } from '../src/lib/scenario.ts'

// A content page names its author and last-updated date (PQ-15) in one of two forms:
// the `Byline` string ("By … · Last updated …") or the Editorial `PageHead` spec line,
// a `<dl class="cb-facts">` with "By" and "Last updated" terms.
const DATE = '\\d{1,2} \\w{3} \\d{4}'
const BYLINE = [
  new RegExp(`By ${AUTHOR} · Last updated ${DATE}`),
  new RegExp(`<dt>By</dt><dd>${AUTHOR}</dd></div><div><dt>Last updated</dt><dd>${DATE}</dd>`),
]

const BASE = (process.env.BASE_URL ?? 'http://localhost:3307').replace(/\/$/, '')
const CONCURRENCY = 12
const errors = []

// ── 1. Ready modules must have something to read ─────────────────────────────
const manifest = JSON.parse(readFileSync(new URL('../content/learn/manifest.json', import.meta.url), 'utf8'))
const published = new Set(manifest.lessons.map((l) => l.slug))
// Pages that carry the author and date line: synced lessons, cases and worksheets.
const siteManifest = JSON.parse(readFileSync(new URL('../content/manifest.json', import.meta.url), 'utf8'))
const bylined = new Set([
  ...manifest.lessons.filter((l) => l.kind === 'sync').map((l) => l.href),
  ...(manifest.exercises ?? []).map((e) => e.href),
  ...siteManifest.modules.flatMap((m) => m.tracks.flatMap((t) => t.scenarios.map((sc) => scenarioHref({ moduleId: m.id, trackId: t.id, slug: sc.slug })))),
  STORY_BANK.href,
])
let readable = 0
for (const mod of MODULES) {
  if (mod.status !== 'ready' && mod.status !== 'partly') continue
  readable++
  const count = [...mod.lessons, ...mod.seeAlso].filter((s) => published.has(s)).length
  if (count === 0) errors.push(`module ${mod.slug} is marked ${mod.status} but has no published or live lessons`)
}

// ── 2. Crawl ─────────────────────────────────────────────────────────────────
async function get(path) {
  try {
    const res = await fetch(BASE + path, { redirect: 'manual' })
    const type = res.headers.get('content-type') ?? ''
    const body = res.status < 300 && type.includes('text/html') ? await res.text() : ''
    if (!body) await res.body?.cancel()
    return { status: res.status, body }
  } catch (err) {
    return { status: 0, body: '', error: err.cause?.code ?? err.message }
  }
}

async function pool(items, fn) {
  const queue = [...items]
  await Promise.all(
    Array.from({ length: CONCURRENCY }, async () => {
      while (queue.length) await fn(queue.shift())
    }),
  )
}

const sitemap = await get('/sitemap.xml')
if (sitemap.status !== 200) {
  console.error(`check-routes: ${BASE}/sitemap.xml returned ${sitemap.status || sitemap.error}. Is \`next start\` running?`)
  process.exit(1)
}
const sitemapXml = await (await fetch(`${BASE}/sitemap.xml`)).text()
const pages = [...sitemapXml.matchAll(/<loc>([^<]+)<\/loc>/g)].map((m) => new URL(m[1]).pathname)
if (pages.length === 0) {
  console.error('check-routes: sitemap.xml lists no URLs')
  process.exit(1)
}
const lastmods = sitemapXml.match(/<lastmod>\d{4}-\d{2}-\d{2}/g)?.length ?? 0
if (lastmods !== pages.length) errors.push(`sitemap.xml: ${lastmods} <lastmod> dates for ${pages.length} URLs; every entry needs one`)

const status = new Map() // path → status
const linkedFrom = new Map() // path → first page linking to it

const LINK = /\shref="(\/[^"#?]*)(?:[?#][^"]*)?"/g
const SKIP = /^\/(_next|search)\/|\.(css|js|png|jpe?g|svg|ico|webp|woff2?|json|txt|xml|ipynb|pdf)$/i

function decode(path) {
  try {
    return decodeURI(path.replace(/&amp;/g, '&'))
  } catch {
    return path
  }
}

/**
 * Codes that must not reach a page's <title> or <h1> (ENH-20, PQ-08): track and module
 * codes (T2.4, I3), scenario packs (G07), case numbers (#19) and review numbers. Codes
 * stay as small tags on Learn cards and module eyebrows only. `&#8217;` is an entity.
 */
const CODE = /\bT\d+\.\d+\b|\bI\d\b|\bG\d\d\b|(?<![&\w])#\d+|\bReview \d+/

/** Pages by <title> and by meta description, to find shared ones. */
const byTitle = new Map()
const byDescription = new Map()
const add = (map, key, path) => map.set(key, [...(map.get(key) ?? []), path])

/** Head tags and headings every public page needs. */
function headProblems(path, html) {
  const problems = []
  const title = html.match(/<title>([^<]*)<\/title>/)?.[1] ?? ''
  add(byTitle, title, path)
  add(byDescription, html.match(/<meta name="description" content="([^"]*)"/)?.[1] ?? '', path)
  const heading = (html.match(/<h1[^>]*>([\s\S]*?)<\/h1>/)?.[1] ?? '').replace(/<[^>]+>/g, '')
  for (const [tag, text] of [['<title>', title], ['<h1>', heading]]) {
    const code = text.match(CODE)?.[0]
    if (code) problems.push(`${tag} carries the code "${code}" (${text.trim().slice(0, 80)})`)
  }
  const canonical = [...html.matchAll(/<link\b[^>]*\brel="canonical"[^>]*>/g)].map((m) => m[0].match(/\bhref="([^"]*)"/)?.[1] ?? '')
  if (canonical.length !== 1) problems.push(`${canonical.length} canonical links`)
  else if (decode(new URL(canonical[0], BASE).pathname) !== decode(path)) problems.push(`canonical ${canonical[0]} is another page`)
  if (!/<meta\b[^>]*\bproperty="og:image"/.test(html)) problems.push('no og:image')
  // A missing value printed by a template: text that opens with "undefined" or "NaN". Prose may use either word later on.
  const text = html.replace(/<(script|style|code|pre|svg)\b[\s\S]*?<\/\1>|<!--[\s\S]*?-->/g, '')
  const stray = text.match(/>\s*(undefined|NaN)\b/)
  if (stray) problems.push(`stray "${stray[1]}" in the page text`)
  if (!/<link\b[^>]*\brel="(?:shortcut )?icon"/.test(html)) problems.push('no favicon')
  const h1 = html.match(/<h1[\s>]/g)?.length ?? 0
  if (h1 !== 1) problems.push(`${h1} <h1> elements`)
  if (bylined.has(path) && !BYLINE.some((re) => re.test(html))) problems.push('no author and last-updated date')
  const content = bylined.has(path)
  if (content && !/<a\b[^>]*\bhref="mailto:[^"]*\?subject=[^"]*"[^>]*>Report an issue<\/a>/.test(html)) {
    problems.push('no "Report an issue" link')
  }
  return problems
}

// Pages whose headings skip a level (an h2 then an h4), by page type. A report, not a failure:
// every skip left is in a lesson's Markdown source, none in a component.
const skipping = {}
function countSkips(path, html) {
  const levels = [...html.matchAll(/<h([1-6])[\s>]/g)].map((m) => Number(m[1]))
  if (!levels.some((level, i) => level > (levels[i - 1] ?? 0) + 1)) return
  const type = `/${path.split('/')[1]}`
  skipping[type] = (skipping[type] ?? 0) + 1
}

await pool(pages, async (path) => {
  const res = await get(path)
  status.set(path, res.status || res.error)
  countSkips(path, res.body)
  if (res.body) for (const p of headProblems(path, res.body)) errors.push(`${path}: ${p}`)
  for (const m of res.body.matchAll(LINK)) {
    const link = decode(m[1])
    if (SKIP.test(link) || link.startsWith('//')) continue
    if (!linkedFrom.has(link)) linkedFrom.set(link, path)
  }
})

for (const [title, paths] of byTitle) if (paths.length > 1) errors.push(`${paths.length} pages share the title "${title}": ${paths.join(', ')}`)
for (const [text, paths] of byDescription) {
  if (paths.length > 5 || !text) errors.push(`${paths.length} page(s) have the description "${text}": ${paths.slice(0, 6).join(', ')}`)
}
const longTitles = [...byTitle.keys()].filter((t) => t.replace(/&#?\w+;/g, '&').length > 60).length

for (const path of pages) {
  const code = status.get(path)
  if (typeof code === 'number' && code >= 300 && code < 400) errors.push(`${path}: in the sitemap but redirects (${code}); list the page it redirects to`)
}

const extra = [...linkedFrom.keys()].filter((p) => !status.has(p))
await pool(extra, async (path) => {
  const res = await get(encodeURI(path))
  status.set(path, res.status || res.error)
})

// ── 3. Redirect map (ENH-15, IA-11) ──────────────────────────────────────────
// Every fixed source answers with one redirect (308, or 307 when temporary) straight to
// its destination, and that page answers 200. Pattern sources (`:path*`) have no single
// URL to request; check:curriculum rejects their chains.
const fixed = REDIRECTS.filter((r) => !r.source.includes(':'))
await pool(fixed, async ({ source, destination, permanent }) => {
  const want = permanent ? 308 : 307
  let res
  try {
    res = await fetch(BASE + encodeURI(source), { redirect: 'manual' })
    await res.body?.cancel()
  } catch (err) {
    errors.push(`redirect ${source}: ${err.cause?.code ?? err.message}`)
    return
  }
  const location = res.headers.get('location')
  const url = location ? new URL(location, BASE) : null
  // Pathname plus any hash: the recall cards redirect to their lesson's #recall-card tab.
  const landed = url ? decode(url.pathname) + url.hash : null
  if (res.status !== want || landed !== destination) {
    errors.push(`redirect ${source}: expected ${want} → ${destination}, got ${res.status}${landed ? ` → ${landed}` : ''}`)
    return
  }
  const end = await get(encodeURI(destination))
  if (end.status !== 200) errors.push(`redirect ${source} → ${destination}, which returns ${end.status || end.error}`)
})

let redirects = 0
for (const [path, code] of status) {
  if (typeof code === 'number' && code >= 300 && code < 400) redirects++
  if (typeof code !== 'number' || code >= 400) {
    const from = linkedFrom.get(path)
    errors.push(`${path} → ${code}${from && !pages.includes(path) ? ` (linked from ${from})` : ''}`)
  }
}

console.log(
  `check-routes: ${pages.length} sitemap URLs, ${extra.length} more internal links, ${status.size} fetched (${redirects} redirects), ${fixed.length} mapped redirects, ${readable} ready/partly modules checked`,
)
console.log(`check-routes: ${longTitles} of ${byTitle.size} titles are over 60 characters`)
console.log(`check-routes: pages that skip a heading level: ${Object.entries(skipping).map(([type, n]) => `${type} ${n}`).join(', ') || 'none'}`)
if (errors.length) {
  console.error(`\n${errors.length} problem(s):`)
  for (const e of errors) console.error(`  ${e}`)
  process.exit(1)
}
console.log('check-routes: OK')
