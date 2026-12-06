/**
 * Asserts for the RAG theory import's transforms (FE-01): British spelling, link and
 * module-code rewriting, and the module page split. Run: `npm run check:rag-import`.
 */
import assert from 'node:assert/strict'
import { existsSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { britishSpelling } from '../src/lib/spelling.ts'
import { britishText, coursePage, fileNamesAsTitles, fileTitle, makeRenumber, renumberDiagram, siteAnimation, siteGuide, siteLab, withGuideFence, EXERCISE_HEADINGS, siteExercisePage, splitModulePage, transformLine, trimExercisePage, trimLessonPage } from './rag-theory-import.mjs'
import { parseAnimatedFence, parseGuideFence, parseLabFence, parseReading } from '../src/lib/reading.ts'
import { siteText } from './site-text-edits.mjs'
import { BEHAVIOURAL, RAG_THEORY } from '../src/lib/repo-paths.ts'

assert.equal(britishSpelling('Summarization'), 'Summarisation')
assert.equal(britishSpelling('analyzing'), 'analysing')
assert.equal(britishSpelling('labeled'), 'labelled')
assert.equal(britishSpelling('behavioral'), 'behavioural')
assert.equal(britishSpelling('centered'), 'centred')
assert.equal(britishSpelling('size'), 'size')
assert.equal(britishText('The optimizer and Parallelization; see a/optimize_x and evaluator–optimizer.'),
  'The optimiser and Parallelization; see a/optimize_x and evaluator–optimizer.')

const ctx = {
  link: (t: string) => (t.startsWith('http') ? t : `<${t}>`),
  moduleLink: (code: string) => (code === 'M13' ? `[M13](m13.md)` : null),
}
assert.equal(transformLine('See M13, M13.2 and [M13 chunking](x.md).', ctx), 'See [M13](m13.md), M13.2 and [M13 chunking](<x.md>).')
assert.equal(transformLine('## TL;DR', ctx), '## In short')
assert.equal(transformLine('## Normalize M13', ctx), '## Normalise M13')
assert.equal(transformLine('[Summarization survey](https://x.org/a)', ctx), '[Summarization survey](https://x.org/a)')

const page = '# M11 Theory: X\n\n*Part IV · RAG · [Module README](a)*\n\nLead.\n\n## TL;DR\n\nA.\n\n## Lessons\n\n| 1 |\n\n' +
  '## Interview Spotlight: 5 Questions\n\n### 1. Q?\n\n## Key Takeaways\n\nB.\n\n---\n*Previous: [M10](p). Next: [M12](n).*\n'
const { overview, interview, spotlight } = splitModulePage(page)
assert.ok(!overview.includes('Lessons') && !overview.includes('Part IV') && !overview.includes('Previous') && overview.includes('## Key Takeaways'))
assert.equal(interview, '# Interview questions\n\n### 1. Q?\n')
assert.equal(spotlight, 'Interview Spotlight: 5 Questions')
assert.equal(trimLessonPage('# T\n\n*[M11 theory](../README.md) · Lesson 11.2 · Notebooks: [`02a_creating_an_mcp_server.ipynb`](b) · [All theory pages](c)*\n\n## A\n\n## Key Takeaways\n\nK.\n'),
  '# T\n\n\n## A\n\n' + '## Run the notebooks\n\nThe code for this lesson is in these notebooks. Colab runs one in your browser: install the packages its first cell imports and set the API keys it reads. To run every notebook as written, clone the repository and use its uv environment.\n\n| Notebook | GitHub | Colab |\n|---|---|---|\n| Creating an MCP server | [Open on GitHub](b) | [Open in Colab](colab:b) |\n\n' + '## Key Takeaways\n\nK.\n')
assert.equal(fileTitle('01_open_source_llms_with_langchain.ipynb'), 'Open source LLMs with LangChain')
// A part exercise page loses its footer back to the part README; the site's breadcrumbs lead back.
assert.equal(trimExercisePage('# E\n\n## Solution\n\nS.\n\nBack to the part: [README.md](../README.md)\n'), '# E\n\n## Solution\n\nS.\n')

// An exercise page keeps its ten headings in order and loses its run date (decision 6, exercise page layout plan).
{
  const body = (h: string) => (h === 'Experiment workflow' ? '```mermaid\n## not a heading\n```' : h === 'Worked solution' ? 'Our run, 28 November 2026, scikit-learn 1.9.1, offline.' : 'x')
  const page = (hs: string[]) => `# E\n\n${hs.map((h) => `## ${h}\n\n${body(h)}\n`).join('\n')}\nBack to the part: [README.md](../README.md)\n`
  const out = siteExercisePage(page(EXERCISE_HEADINGS), 'e.md')
  assert.ok(out.includes('Our run: scikit-learn 1.9.1, offline.') && !out.includes('2026') && !out.includes('Back to the part'))
  assert.throws(() => siteExercisePage(page(EXERCISE_HEADINGS.slice(1)), 'e.md'), /heading 1 is "What you will learn", wants "Problem statement"/)
  assert.throws(() => siteExercisePage(page([...EXERCISE_HEADINGS, 'Extra']), 'e.md'), /heading 11 is "Extra"/)
  assert.throws(() => siteExercisePage(page(EXERCISE_HEADINGS).replace(', 28 November 2026', ''), 'e.md'), /no "Our run/)
}

// The course's numbering becomes the site's (IA-08).
const renumber = makeRenumber((n: string) => ({ '13': 'T6.2', '11': 'T5.1' })[n] ?? null, (k: number) => (k === 6 ? 'T7' : null))
assert.equal(renumber('M13 and M99, Lesson 13.2, notebook 11.3, M13.4 and the Part VI pipeline'),
  'T6.2 and M99, Lesson 2 of T6.2, notebook 3 of T5.1, lesson 4 of T6.2 and the T7 pipeline')
assert.equal(renumber('13.2', true), 'lesson 2 of T6.2')
assert.equal(renumber('Part IX', false), 'Part IX')
assert.equal(renumber('Lessons 13.2 and 13.4 build it; lessons 11.1 to 13.3 reuse it.'),
  'Lessons 2 and 4 of T6.2 build it; lesson 1 of T5.1 to lesson 3 of T6.2 reuse it.')
assert.equal(renumber('the echo agent in 13.1 does, at 11.0 s'), 'the echo agent in lesson 1 of T6.2 does, at 11.0 s')
assert.equal(renumberDiagram('    P["Prompt it<br/>M13"]', 'mermaid', renumber), '    P["Prompt it<br/>T6.2"]')
assert.equal(renumberDiagram('<path d="M13 42 v3"/><title>The M13 run</title>', 'animated', renumber), '<path d="M13 42 v3"/><title>The T6.2 run</title>')
assert.equal(renumberDiagram('x = "M13"', 'python', renumber), 'x = "M13"')
assert.equal(fileNamesAsTitles('See [`deep_agent_overview.md`](../a/deep_agent_overview.md) and `01a_AGENTIC_RAG_ARCHITECTURES.md`, not `refunds.md`.'),
  'See [Deep agent overview](../a/deep_agent_overview.md) and *Agentic RAG architectures*, not `refunds.md`.')
assert.equal(fileTitle('01a_LCEL_Introduction.ipynb'), 'LCEL Introduction')
const coded = { ...ctx, renumber, moduleLink: (code: string) => (code === 'M11' ? `[${renumber(code)}](m11.md)` : null) }
assert.equal(transformLine('See M11, M13 and [13.2](x.md).', coded), 'See [T5.1](m11.md), T6.2 and [lesson 2 of T6.2](<x.md>).')
assert.equal(transformLine('## How M13 connects', coded), '## How T6.2 connects')

// The ```lab fence the import writes becomes a lab chunk in the lesson (FE-05).
const fence = '```lab\nsrc: /labs/rag/m10_rag_lifecycle/top-k-retrieval-lab.html\ntitle: Top-k and the baseline\n```'
assert.deepEqual(parseReading(`# T\n\n## A\n\n${fence}\n`, 'lesson').sections[0].chunks, [
  { kind: 'lab', src: '/labs/rag/m10_rag_lifecycle/top-k-retrieval-lab.html', title: 'Top-k and the baseline' },
])
assert.equal(parseLabFence('src: https://evil.example/x.html\ntitle: X'), null)
assert.equal(parseLabFence('src: /labs/../secret.html\ntitle: X'), null)

// Labs lose Google Fonts, gain the site's tokens and glue, and may not make requests (FE-08, SEC-02).
const lab = siteLab('<head><link rel="preconnect" href="https://fonts.googleapis.com">\n<link href="https://fonts.googleapis.com/css2?family=X" rel="stylesheet">\n<style>a{}</style></head><body></body>', 'x.html')
assert.ok(!lab.includes('fonts.g') && lab.includes('/labs/_site-tokens.css') && lab.includes('/labs/_site-lab.js'))
assert.ok(lab.indexOf('<style>') < lab.indexOf('_site-tokens.css'), 'site tokens load after the lab styles')
for (const bad of ['fetch(u)', 'new WebSocket(u)', 'import("x")', '<img src="https://x.org/a.png">', 'url(https://x.org/a.png)']) {
  assert.throws(() => siteLab(`<head></head><script>${bad}</script>`, 'x.html'), /makes a request/)
}

// Animated diagrams lose their comments, take British spelling and may not run script or make requests (FE-12).
const figure = '<!-- Animated version of x. -->\n<figure class="anim sheet"><svg><path marker-end="url(#ah)"/><title>Summarize</title></svg></figure>'
const anim = siteAnimation(figure, 'x.anim.html')
assert.equal(anim, '<figure class="anim sheet"><svg><path marker-end="url(#ah)"/><title>Summarise</title></svg></figure>')
assert.deepEqual(parseReading(`# T\n\n## A\n\n\`\`\`animated\n${anim}\n\`\`\`\n`, 'lesson').sections[0].chunks, [{ kind: 'animated', html: anim }])
for (const bad of ['<script>x()</script>', '<g onclick="x()">', '<image href="https://x.org/a.png"/>', '<rect style="fill: url(https://x.org/a)"/>']) {
  const html = `<figure class="anim">${bad}</figure>`
  assert.throws(() => siteAnimation(html, 'x.anim.html'), /not allowed/)
  assert.equal(parseAnimatedFence(html), null)
}
assert.equal(parseAnimatedFence('<div class="anim"></div>'), null)

// The site names no vendor platform: such a notebook leaves the header, and a page still
// naming one fails unless the mention is only a link target to another lesson file.
assert.equal(trimLessonPage('*[M17 theory](../README.md) · Lesson 17.6 · Notebooks: [`06a_patterns.ipynb`](a), [`06b_hybrid_databricks.ipynb`](b) (optional) · [All theory pages](c)*\n'),
  '## Run the notebooks\n\nThe code for this lesson is in these notebooks. Colab runs one in your browser: install the packages its first cell imports and set the API keys it reads. To run every notebook as written, clone the repository and use its uv environment.\n\n| Notebook | GitHub | Colab |\n|---|---|---|\n| Patterns | [Open on GitHub](a) | [Open in Colab](colab:a) |\n')
assert.equal(trimLessonPage('*[M14 theory](../README.md) · Lesson 14.5 · Notebooks: [`05a_compare_databricks.ipynb`](a) · [All theory pages](c)*\n'), '')
assert.equal(siteText('x.md', 'See [lesson 6](06_on_databricks_vector_search.md#a).'), 'See [lesson 6](06_on_databricks_vector_search.md#a).')
assert.throws(() => siteText('x.md', 'Runs on a Unity Catalog volume.'), /vendor platform/)

// Behavioural pages word the author's story tags for readers.
assert.equal(siteText(`${BEHAVIOURAL}/x.md`, '**GROUNDED: the insurer**\n**PARTLY GROUNDED.** Fill it.\n**Grounding:** GROUNDED.'),
  '**Example story: the insurer**\n**Add your own detail.** Fill it.\n**Grounding:** nothing beyond your own facts; the story is complete.')

// Each vendored page comes from the course's part folders: the module page in mandatory/theory,
// a lesson page in whichever tier folder holds it, and never from both.
const course = mkdtempSync(join(tmpdir(), 'rag-course-'))
for (const page of ['mandatory/theory/README.md', 'mandatory/theory/01_a/README.md', 'optional/theory/02_b/README.md', 'mandatory/theory/03_c/README.md', 'optional/theory/03_c/README.md']) {
  mkdirSync(join(course, 'p04_x/m10_y', page, '..'), { recursive: true })
  writeFileSync(join(course, 'p04_x/m10_y', page), '# T\n')
}
const vendored = (file: string) => `${RAG_THEORY}/p04_x/m10_y/${file}`
assert.equal(coursePage(course, vendored('00_overview.md')), join(course, 'p04_x/m10_y/mandatory/theory/README.md'))
assert.equal(coursePage(course, vendored('99_interview_questions.md')), join(course, 'p04_x/m10_y/mandatory/theory/README.md'))
assert.equal(coursePage(course, vendored('01_a.md')), join(course, 'p04_x/m10_y/mandatory/theory/01_a/README.md'))
assert.equal(coursePage(course, vendored('02_b.md')), join(course, 'p04_x/m10_y/optional/theory/02_b/README.md'))
assert.throws(() => coursePage(course, vendored('03_c.md')), /both tiers/)
assert.throws(() => coursePage(course, vendored('04_d.md')), /no lesson page/)


// Interview guides: fonts self-hosted, nothing loaded from another origin, the fence after the callout.
const guideHead = '<head><title>Reflection agents — Forward Deployed Prep</title>\n<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n<link href="https://fonts.googleapis.com/css2?family=X&display=swap" rel="stylesheet">\n<style>a{}</style></head>'
const guide = siteGuide(`${guideHead}<body><a href="https://github.com/x">nb</a></body>`, 'guide.html')
assert.ok(!guide.includes('fonts.g') && guide.includes('<link rel="stylesheet" href="/guides/_fonts/guide-fonts.css">') && guide.includes('href="https://github.com/x"'))
for (const bad of ['<script src="https://cdn.x/y.js"></script>', '<img src="//x.org/a.png">', '<style>b{background:url(https://x/a.png)}</style>', '<script>fetch("/a")</script>'])
  assert.throws(() => siteGuide(`${guideHead}<body>${bad}</body>`, 'guide.html'), /another origin/)
assert.equal(withGuideFence("# T\n\n## A\n\n> **What you'll learn**\n>\n> - X\n\nBody.\n", '/guides/rag/t/m/l.html', 'L'),
  "# T\n\n## A\n\n> **What you'll learn**\n>\n> - X\n\n```guide\nsrc: /guides/rag/t/m/l.html\ntitle: L\n```\n\nBody.\n")
assert.deepEqual(parseGuideFence('src: /guides/rag/t/m/l.html\ntitle: L'), { src: '/guides/rag/t/m/l.html', title: 'L' })
assert.equal(parseGuideFence('src: /labs/x.html\ntitle: L'), null)

// Every ```guide fence in the vendored lessons names a guide that exists, and every guide has a fence.
const repo = join(import.meta.dirname, '..', '..')
const walk = (dir: string): string[] => (existsSync(dir) ? readdirSync(dir, { withFileTypes: true }).flatMap((e) => (e.isDirectory() ? walk(join(dir, e.name)) : [join(dir, e.name)])) : [])
const fenced = new Set(walk(join(repo, RAG_THEORY)).filter((f) => f.endsWith('.md')).flatMap((f) => [...readFileSync(f, 'utf8').matchAll(/^```guide\nsrc: (\S+)$/gm)].map((m) => m[1])))
const served = new Set(walk(join(repo, 'site', 'public', 'guides', 'rag')).filter((f) => f.endsWith('.html')).map((f) => f.slice(join(repo, 'site', 'public').length).split('\\').join('/')))
for (const src of fenced) assert.ok(served.has(src), `a lesson links ${src}, which is not in public/guides/`)
for (const src of served) assert.ok(fenced.has(src), `${src} has no lesson linking it`)

console.log('rag import transforms: all checks pass')
