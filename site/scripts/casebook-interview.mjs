import { readFile, readdir, writeFile, mkdir } from 'node:fs/promises'
import { existsSync } from 'node:fs'
import { join } from 'node:path'
import { Marked } from 'marked'
import { CASEBOOK_REWRITES, INTERVIEW_VIEW_DIR } from '../src/lib/repo-paths.ts'

/**
 * The casebook's interview view (/design/<slug>) from
 * `CASEBOOK_REWRITES/<slug>/INTERVIEW_VIEW_DIR/` (repo-paths.ts): case-brief.md, walkthrough.md,
 * deep-dives.md, quick-review.md and widgets.json, authored with the casebook-interview-view skill.
 * Each becomes `content/casebook-interview/<slug>.json`; never edit content/ directly.
 * The full casebook (Casebook_Rewrites) stays the source of truth and moves to
 * /design/<slug>/full for cases that have an interview view.
 *
 * A `<!-- DIAGRAM:<key> START -->…<!-- DIAGRAM:<key> END -->` block is replaced by a
 * placeholder the page mounts the `widgets.json[<key>]` widget into; the block's own
 * Mermaid or note is the offline fallback and is dropped here.
 */

export const INTERVIEW_SECTIONS = [
  { id: 'case-brief', label: 'Case brief' },
  { id: 'walkthrough', label: 'Design walkthrough' },
  { id: 'deep-dives', label: 'Technical deep dives' },
  { id: 'quick-review', label: 'Quick review' },
]
const WIDGET_TYPES = new Set(['flow', 'sequence', 'flashcards'])

const ENTITIES = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'", '#39': "'" }
const plainText = html =>
  html.replace(/<[^>]+>/g, '').replace(/&(#39|[a-z]+);/g, (whole, name) => ENTITIES[name] ?? whole)

const slugify = text =>
  text.toLowerCase().replace(/<[^>]+>/g, '').replace(/&[a-z]+;/g, '').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '')

function render(markdown, section, file) {
  const toc = []
  const used = new Set()
  const widgets = []
  const body = markdown
    .replace(/^# .*\n+/, '')
    .replace(/<!-- DIAGRAM:([\w-]+) START -->[\s\S]*?<!-- DIAGRAM:\1 END -->/g, (_, key) => {
      widgets.push(key)
      return `\n\n<div class="iv-widget" data-iv-widget="${key}"></div>\n\n`
    })
  const marked = new Marked({ gfm: true })
  marked.use({
    renderer: {
      heading({ tokens, depth }) {
        const html = this.parser.parseInline(tokens)
        let id = `${section}--${slugify(html)}`
        for (let n = 2; used.has(id); n++) id = `${section}--${slugify(html)}-${n}`
        used.add(id)
        if (depth === 2) toc.push({ id, title: plainText(html) })
        return `<h${depth + 1} id="${id}">${html}</h${depth + 1}>\n`
      },
    },
  })
  // Wrap tables so wide ones scroll inside the reading column, not the page.
  // Checklist items are static gates, not form fields: a disabled checkbox needs a label
  // for screen readers, so draw the box as decoration instead.
  const html = marked
    .parse(body)
    .replace(/<table>/g, '<div class="iv-table"><table>')
    .replace(/<\/table>/g, '</table></div>')
    .replace(/<input (?:checked="" )?disabled="" type="checkbox">\s?/g, '<span class="iv-check" aria-hidden="true"></span>')
  if (/<script|\son\w+=|<iframe|<style/i.test(html)) throw new Error(`${file}: executable or styled HTML is not allowed`)
  return { html, toc, widgets }
}

export async function syncCasebookInterview({ repoRoot, siteDir, slugs }) {
  const source = join(repoRoot, CASEBOOK_REWRITES)
  const out = join(siteDir, 'content', 'casebook-interview')
  await mkdir(out, { recursive: true })
  if (!existsSync(source)) return []
  const done = []
  const folders = (await readdir(source, { withFileTypes: true })).filter(d => d.isDirectory() && /^[a-z0-9-]+$/.test(d.name) && d.name !== INTERVIEW_VIEW_DIR && existsSync(join(source, d.name, INTERVIEW_VIEW_DIR))).map(d => d.name).sort()
  for (const slug of folders) {
    if (!slugs.includes(slug)) throw new Error(`${slug}/${INTERVIEW_VIEW_DIR} has no casebook case with that slug`)
    const dir = join(source, slug, INTERVIEW_VIEW_DIR)
    const widgets = JSON.parse(await readFile(join(dir, 'widgets.json'), 'utf8'))
    const sections = []
    for (const { id, label } of INTERVIEW_SECTIONS) {
      const file = join(dir, `${id}.md`)
      if (!existsSync(file)) throw new Error(`${slug}/${INTERVIEW_VIEW_DIR} is missing ${id}.md`)
      const { html, toc, widgets: keys } = render(await readFile(file, 'utf8'), id, `${slug}/${id}.md`)
      for (const key of keys) {
        const widget = widgets[key]
        if (!widget || !WIDGET_TYPES.has(widget.type)) throw new Error(`${slug}/${INTERVIEW_VIEW_DIR}: widget "${key}" is missing or has an unknown type`)
      }
      sections.push({ id, label, html, toc })
    }
    await writeFile(join(out, `${slug}.json`), JSON.stringify({ slug, sections, widgets }))
    done.push(slug)
  }
  console.log(`casebook interview view: ${done.length} cases`)
  return done
}
