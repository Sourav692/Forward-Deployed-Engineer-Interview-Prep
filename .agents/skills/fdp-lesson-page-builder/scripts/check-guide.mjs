// Automated checks for built guides. From the repository's site/ folder (Playwright resolves there):
//   node ../.claude/skills/fdp-lesson-page-builder/scripts/check-guide.mjs .. <guide.html>...
// Checks: title form, em dashes, banned words, course numbering, duplicate ids, external loads,
// notebook links to missing files, sideways scroll at 390px, SVG labels spilling out of boxes.
import { createRequire } from 'node:module'
const { chromium } = createRequire(process.cwd() + '/')('playwright')
import { existsSync, readFileSync } from 'node:fs'
import { join } from 'node:path'
const [root, ...files] = process.argv.slice(2)
const BANNED = /\b(leverag\w*|utili[sz]\w*|robust\w*|crucial\w*|seamless\w*|delv\w*|tapestry|pivotal|game[- ]chang\w*|unlock\w*|empower\w*|cutting[- ]edge|in today's|it's worth noting|not just\b[^.]{0,80}\bbut\b)/gi
const b = await chromium.launch()
let bad = 0
for (const f of files) {
  const html = readFileSync(f, 'utf8'); const probs = []
  const body = html.replace(/<head>[\s\S]*?<\/head>/, '').replace(/<style>[\s\S]*?<\/style>/g, '').replace(/<script>[\s\S]*?<\/script>/g, '')
  const text = body.replace(/<[^>]+>/g, ' ')
  if (!/<title>[^<]+ — Forward Deployed Prep<\/title>/.test(html)) probs.push('title must be "<Lesson> — Forward Deployed Prep"')
  const dashes = (text.match(/—/g) || []).length; if (dashes > 2) probs.push(`em dashes in body: ${dashes} (max 2)`)
  const ban = [...new Set((text.match(BANNED) || []).map((s) => s.toLowerCase()))]; if (ban.length) probs.push('banned: ' + ban.join(', '))
  for (const w of ['Databricks', 'databricks', 'Unity Catalog', 'Genie', 'Mosaic AI', 'Lakehouse', 'TODO', 'TBD', 'XXX', 'Lorem']) if (text.includes(w)) probs.push('forbidden text: ' + w)
  if (/\bM\d{2}\b|Lesson \d{2}\.\d|Part [IVX]+\b/.test(text)) probs.push('course numbering left (M25 / Lesson 25.x / Part VII): ' + text.match(/\bM\d{2}\b|Lesson \d{2}\.\d|Part [IVX]+\b/)[0])
  const ids = [...html.matchAll(/\sid="([^"]+)"/g)].map((m) => m[1]); const dup = ids.filter((x, i) => ids.indexOf(x) !== i); if (dup.length) probs.push('duplicate ids: ' + [...new Set(dup)].join(','))
  const load = html.replace(/<link[^>]+fonts\.(googleapis|gstatic)\.com[^>]*>/g, '').match(/<(?!a\b)\w+\b[^>]*\s(?:src|href|srcset|data)\s*=\s*["']?(?:https?:)?\/\/|url\(\s*["']?(?:https?:)?\/\/|@import/i)
  if (load) probs.push('external load: ' + load[0].slice(0, 80))
  for (const m of html.matchAll(/href="https:\/\/(?:github\.com|colab\.research\.google\.com\/github)\/Sourav692\/Forward-Deployed-Engineer-Interview-Prep\/(?:blob|tree)\/main\/([^"#?]+)"/g)) if (!existsSync(join(root, decodeURI(m[1])))) probs.push('link to missing file: ' + m[1])
  if (/github\.com\/Sourav692\/(?!Forward-Deployed-Engineer-Interview-Prep)/.test(html)) probs.push('link to another repo (old course repo?)')
  const p = await b.newPage({ viewport: { width: 390, height: 844 } })
  await p.goto('file://' + f)
  const r = await p.evaluate(() => {
    const out = { sw: document.documentElement.scrollWidth, labels: [] }
    for (const svg of document.querySelectorAll('svg.diagram')) {
      const boxes = [...svg.querySelectorAll('rect')].map((x) => x.getBBox())
      for (const t of svg.querySelectorAll('text')) {
        const tb = t.getBBox(); if (!tb.width) continue
        const inBox = boxes.some((bx) => tb.x >= bx.x - 1 && tb.x + tb.width <= bx.x + bx.width + 1 && tb.y >= bx.y - 1 && tb.y + tb.height <= bx.y + bx.height + 1)
        const cx = tb.x + tb.width / 2, cy = tb.y + tb.height / 2
        const over = boxes.some((bx) => cx > bx.x && cx < bx.x + bx.width && cy > bx.y && cy < bx.y + bx.height)
        if (over && !inBox) out.labels.push(t.textContent.trim().slice(0, 40))
      }
    }
    return out
  })
  if (r.sw > 390) probs.push(`scrollWidth ${r.sw} at 390px`)
  if (r.labels.length) probs.push('SVG labels spill out of their box: ' + r.labels.join(' | '))
  await p.close()
  console.log((probs.length ? 'FAIL ' : 'PASS ') + f.split('/').slice(-2)[0] + ` (${html.length} bytes)` + (probs.length ? '\n  - ' + probs.join('\n  - ') : ''))
  bad += probs.length ? 1 : 0
}
await b.close(); process.exit(bad ? 1 : 0)
