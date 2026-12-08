/**
 * Keeps the agent instruction files in sync. AGENTS.md is the only file with content; every
 * CLAUDE.md is the single line `@AGENTS.md`, which Claude Code expands, so Claude Code, Codex
 * and OpenCode read the same rules. Run with `npm run check:agent-docs` (check:content runs it).
 *
 * Fails when:
 * - a CLAUDE.md holds anything but `@AGENTS.md`, or either file lacks its sibling;
 * - the root AGENTS.md does not link an area AGENTS.md, or links one that does not exist;
 * - a file is over FILE_LIMIT, or a folder's chain (the root file plus every AGENTS.md down to
 *   that folder, which is what Codex concatenates) is over CHAIN_LIMIT.
 *
 * Codex stops reading project docs at `project_doc_max_bytes` (32 KiB by default). The course
 * folder's chain is larger, so set `project_doc_max_bytes = 49152` in ~/.codex/config.toml.
 */

import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { execFileSync } from 'node:child_process'
import { join, posix, resolve } from 'node:path'

const ROOT = resolve(import.meta.dirname, '..', '..')
const FILE_LIMIT = 28 * 1024
const CHAIN_LIMIT = 48 * 1024
const IMPORT = '@AGENTS.md'

/** Returns one message per problem, given every agent doc path (repo-relative) and its text. */
export function problems(docs: Map<string, string>): string[] {
  const out: string[] = []
  const dir = (p: string) => posix.dirname(p)
  const agents = [...docs.keys()].filter((p) => posix.basename(p) === 'AGENTS.md')
  const claudes = [...docs.keys()].filter((p) => posix.basename(p) === 'CLAUDE.md')
  const sibling = (p: string, name: string) => posix.join(dir(p), name)

  for (const c of claudes) {
    if (docs.get(c)!.trim() !== IMPORT) out.push(`${c}: must be the single line ${IMPORT}; put the rules in AGENTS.md`)
    if (!docs.has(sibling(c, 'AGENTS.md'))) out.push(`${c}: no AGENTS.md beside it`)
  }
  for (const a of agents) if (!docs.has(sibling(a, 'CLAUDE.md'))) out.push(`${a}: no CLAUDE.md beside it`)

  const root = docs.get('AGENTS.md')
  if (root === undefined) return [...out, 'AGENTS.md: missing at the repo root']
  const linked = new Set([...root.matchAll(/\]\(([^)\s]+\/AGENTS\.md)\)/g)].map((m) => posix.normalize(m[1])))
  for (const a of agents) if (a !== 'AGENTS.md' && !linked.has(a)) out.push(`AGENTS.md: does not link ${a}`)
  for (const l of linked) if (!docs.has(l)) out.push(`AGENTS.md: links ${l}, which does not exist`)

  for (const a of agents) {
    const size = Buffer.byteLength(docs.get(a)!)
    if (size > FILE_LIMIT) out.push(`${a}: ${size} bytes, over ${FILE_LIMIT}`)
    let chain = 0
    for (let d = dir(a); ; d = dir(d)) {
      chain += Buffer.byteLength(docs.get(posix.join(d, 'AGENTS.md')) ?? '')
      if (d === '.') break
    }
    if (chain > CHAIN_LIMIT) out.push(`${a}: ${chain} bytes with the AGENTS.md files above it, over ${CHAIN_LIMIT}`)
  }
  return out
}

function selfTest() {
  const ok = new Map([
    ['AGENTS.md', 'see [x](x/AGENTS.md)'],
    ['CLAUDE.md', '@AGENTS.md\n'],
    ['x/AGENTS.md', 'rules'],
    ['x/CLAUDE.md', '@AGENTS.md'],
  ])
  assert.deepEqual(problems(ok), [])
  assert.equal(problems(new Map([...ok, ['x/CLAUDE.md', '@AGENTS.md\nextra']])).length, 1)
  assert.equal(problems(new Map([...ok].filter(([p]) => p !== 'x/CLAUDE.md'))).length, 1)
  assert.equal(problems(new Map([...ok, ['y/AGENTS.md', 'r'], ['y/CLAUDE.md', '@AGENTS.md']])).length, 1)
  assert.equal(problems(new Map([...ok, ['x/AGENTS.md', 'r'.repeat(FILE_LIMIT + 1)]])).length, 1)
}

selfTest()

const listed = execFileSync(
  'git',
  ['-c', 'core.quotepath=off', 'ls-files', '-z', '--cached', '--others', '--exclude-standard'],
  { cwd: ROOT, encoding: 'utf8', maxBuffer: 1 << 28 },
)
const docs = new Map<string, string>()
for (const p of listed.split('\0')) {
  if (!/(^|\/)(AGENTS|CLAUDE)\.md$/.test(p) || p.includes('node_modules/')) continue
  try {
    docs.set(p, readFileSync(join(ROOT, p), 'utf8'))
  } catch {} // listed in the index but deleted in the working tree
}

const found = problems(docs)
if (found.length) {
  for (const f of found) console.error(`✗ ${f}`)
  process.exit(1)
}
console.log(`check-agent-docs: ${docs.size} files, every CLAUDE.md imports its AGENTS.md`)
