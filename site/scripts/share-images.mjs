/**
 * Draws the share images in `public/share/` (RD-25): one card for the site and one per
 * section, 1200×630, as `pageMetadata` (src/lib/seo.ts) names them. They are drawn by a
 * running site, so they use its own tokens and display face, which `next/og` cannot load
 * (it reads no variable fonts). Run it again only when a name, line or colour changes:
 *
 *   BASE_URL=http://localhost:3000 node scripts/share-images.mjs
 */
import { join } from 'node:path'
import { chromium } from '@playwright/test'

const CARDS = {
  site: ['Forward Deployed', 'Learn the foundations, work through real designs, and practise the decisions interviews test.'],
  start: ['Choose Your Path', 'A study path for your background and your interview date.'],
  learn: ['Learn', 'Lessons from engineering foundations to work in the field.'],
  design: ['Casebook', 'Worked AI system designs, grouped by theme.'],
  practice: ['Practice', 'Worksheets to fill in and score against a model answer.'],
  interview: ['Interview', 'What each round tests, mocks to score, and a final-week review.'],
}

const browser = await chromium.launch().catch(() => chromium.launch({ channel: 'chrome' }))
const page = await browser.newPage({ viewport: { width: 1200, height: 630 }, colorScheme: 'light' })
await page.goto(`${process.env.BASE_URL ?? 'http://localhost:3000'}/learn`)
await page.addStyleTag({ content: 'nextjs-portal { display: none }' })
for (const [name, [title, line]] of Object.entries(CARDS)) {
  await page.evaluate(
    async ({ title, line, site }) => {
      document.querySelector('#share')?.remove()
      const card = document.createElement('div')
      card.id = 'share'
      card.style.cssText =
        'position:fixed;inset:0;z-index:9999;display:flex;flex-direction:column;justify-content:space-between;padding:64px 80px 72px;background:var(--color-paper);color:var(--color-ink);border-top:16px solid var(--color-ink)'
      card.innerHTML = `<div style="font:600 32px var(--font-body)">${site ? '' : 'Forward Deployed'}</div>
        <div><div style="font-family:var(--font-display);font-variation-settings:'wdth' 75, 'opsz' 96;font-weight:800;font-size:${title.length > 12 ? 148 : 200}px;line-height:.95;letter-spacing:-.02em">${title}</div>
        <div style="margin-top:36px;font:500 40px/1.3 var(--font-body);color:var(--color-ink-2);max-width:960px">${line}</div></div>`
      ;(document.querySelector('.editorial-page') ?? document.body).append(card)
      await document.fonts.ready
    },
    { title, line, site: name === 'site' },
  )
  await page.waitForTimeout(300)
  await page.screenshot({ path: join(import.meta.dirname, '..', 'public', 'share', `${name}.png`) })
}
await browser.close()
