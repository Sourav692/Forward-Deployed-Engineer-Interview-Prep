/**
 * Site-only rewrites for pages outside the casebook: the worksheets and answer keys sync
 * copies, and the RAG & Agents Engineering theory pages the import vendors. The site names
 * no vendor platform (owner decision, 2 November 2026), so a line that names Databricks or
 * one of its products gets a rule here, worded vendor-neutrally. The root markdown and the
 * course keep their wording.
 *
 * Keys are repository paths. Each rule is [from, to], with `from` a string (every occurrence
 * is replaced) or a RegExp; a rule that matches nothing fails, so a source edit cannot leave
 * a dead rule behind. After the rules, any surviving `CUT` term fails too.
 */
import { BEHAVIOURAL as BEHAVIOURAL_ROOT, RAG_THEORY } from '../src/lib/repo-paths.ts'

/** Vendor platform names the site never shows. */
export const CUT = /databricks|unity catalog|delta sync|genie|lakebase|lakeview|unity gateway|agent bricks|\bDBUs?\b/i

const COURSE = RAG_THEORY
const BEHAVIOURAL = BEHAVIOURAL_ROOT

export const SITE_TEXT_EDITS = {
  [`${BEHAVIOURAL}/01_customer_focus_and_discovery.md`]: [
    ["the insurer's Unity Catalog governance rollout", "the insurer's data-governance rollout"],
  ],
  [`${BEHAVIOURAL}/answer_keys/01_customer_focus_and_discovery_answer_key.md`]: [
    ["the insurer's Unity Catalog governance rollout", "the insurer's data-governance rollout"],
  ],
  [`${BEHAVIOURAL}/answer_keys/02_communication_and_influence_answer_key.md`]: [
    ['against Unity Catalog grants', "against the data catalogue's grants"],
    ['compiled into the Vector Search query', 'compiled into the vector search query'],
    ['inside their Unity Catalog', 'inside their governed catalogue'],
  ],
  [`${BEHAVIOURAL}/answer_keys/05_ownership_standards_and_failure_answer_key.md`]: [
    ['Its Vector Search index is a derived copy that does not inherit Unity Catalog row filters.', "Its vector index is a derived copy that does not inherit the catalogue's row filters."],
    ["a Vector Search index — it's called AI Search now — is a derived copy that doesn't inherit Unity Catalog's row filters", "its vector index is a derived copy that doesn't inherit the catalogue's row filters"],
  ],
  [`${BEHAVIOURAL}/06_scale_beyond_yourself.md`]: [['Genie managed text-to-SQL', 'managed text-to-SQL']],
  [`${BEHAVIOURAL}/answer_keys/06_scale_beyond_yourself_answer_key.md`]: [
    ['A second, Databricks-native version documents', 'A second, platform-native version documents'],
    ['a second, Databricks-native version specifically to document the Vector Search / Unity Catalog governance gap', "a second, platform-native version specifically to document the gap between the vector index and the catalogue's governance"],
    ['For analytics, Genie Spaces won.', 'For analytics, a managed text-to-SQL service won.'],
    ['Genie managed text-to-SQL', 'managed text-to-SQL'],
    ['I used Genie Spaces — a managed text-to-SQL service — rather than', 'I used a managed text-to-SQL service rather than'],
  ],
  [`${BEHAVIOURAL}/answer_keys/07_leading_people_answer_key.md`]: [
    ['the evaluation dataset, the Genie Space curation', 'the evaluation dataset, curating the text-to-SQL space'],
  ],
  [`${COURSE}/llm-and-retrieval/embeddings-and-model-selection/open-source-embeddings-with-hugging-face.md`]: [
    ['through two automatic judges on Databricks,', 'through two automatic judges on a managed platform,'],
  ],
  [`${COURSE}/llm-and-retrieval/embeddings-and-model-selection/production-concerns-batching-caching-and-similarity-behaviour.md`]: [
    ['compares embedding models on Databricks with automatic judges', 'compares embedding models on a managed platform with automatic judges'],
  ],
  [`${COURSE}/llm-and-retrieval/embeddings-and-model-selection/benchmarking-embedding-models-with-mlflow-on-a-managed-platform.md`]: [
    [/^(# .*) \(Databricks\)$/m, '$1 on a managed platform'],
    ['## The project: an embedding model bake-off on Databricks', '## The project: an embedding model bake-off on a managed platform'],
    ["Databricks Vector Search serves each model's vectors", "a managed vector search service serves each model's vectors"],
    ["a Databricks workspace with Vector Search and MLflow's GenAI evaluation", "a workspace on the platform with vector search and MLflow's GenAI evaluation"],
  ],
  [`${COURSE}/retrieval-quality-engineering/retrieval-hybrid-rerank/retriever-patterns-compared-hybrid-rerank-in-a-managed-vector-store.md`]: [
    [/^(# .*) on Databricks Vector Search$/m, '$1 in a managed vector store'],
    ['`06b` moves hybrid search and reranking into the vector store. On a Databricks Vector Search index it embeds', '`06b`, an optional notebook, moves hybrid search and reranking into a managed vector store. It embeds'],
    ['Notebook 06b says the Databricks reranker', "Notebook 06b says the store's reranker"],
  ],
  [`${COURSE}/advanced-agents/coding-computer-use-and-deep-agents/deep-agents-orchestrator-sub-agents-skills-and-long-term-memory.md`]: [
    ['four Databricks Genie tools for', 'four tools over a managed text-to-SQL service for'],
    ['`databricks-claude-opus-4-6`, temperature 0.1', 'Claude Opus 4.6 on a model-serving endpoint, temperature 0.1'],
    ['| A Unity Catalog volume |', '| A governed storage volume |'],
  ],
  [`${COURSE}/agentic-and-self-correcting-rag/agentic-rag-foundations-grading-and-query-rewriting/agentic-rag-foundations-grading-and-query-rewriting-overview.md`]: [
    ['which moves the same graph onto a managed Databricks index', 'which moves the same graph onto a managed vector index'],
  ],
  [`${COURSE}/agentic-and-self-correcting-rag/agentic-rag-foundations-grading-and-query-rewriting/the-same-agent-on-a-managed-vector-search-index.md`]: [
    [/^(# .*) on Databricks Vector Search$/m, '$1 on a managed vector search index'],
    ['## The project: the same agent on Databricks Vector Search', '## The project: the same agent on a managed vector search index'],
    ['with models served on Databricks.', 'with models served on the same platform.'],
    ['behind a managed index on Databricks.', 'behind a managed vector search index.'],
    ['| **Delta Sync index** |', '| **Synced index** |'],
    ['Databricks offers three kinds of index', 'The platform offers three kinds of index'],
    ['uses a model served on Databricks, so', 'uses a model served on the platform, so'],
    ['runs only inside a Databricks workspace, with permission to create a catalog, a schema and a Vector Search endpoint.', "runs only inside the platform's workspace, with permission to create a catalog, a schema and a vector search endpoint."],
    ['swaps an in-memory vector store for Databricks Vector Search.', 'swaps an in-memory vector store for a managed vector search index.'],
  ],
  [`${COURSE}/agent-protocols-mcp-and-a2a/building-mcp-servers-and-clients/transports-sse-and-streamable-http.md`]: [
    [/Lesson \d+ of T[\d.]+'s Databricks server ends with `mcp\.run\(\)`\./, 'A server written for local use often ends with `mcp.run()`.'],
  ],
}

/**
 * The behavioural pages tag each sample story by how much of it comes from the author's own
 * STAR material (GROUNDED, PARTLY GROUNDED, NEEDS YOUR INPUT). Readers are not the author, so
 * the site words the tags for them (owner decision, 2 November 2026). Applied in order to
 * every page under BEHAVIOURAL_ROOT; the story bank's "Grounding:" field keeps its name,
 * because its page shows it as "What you need to make your own:".
 */
const STORY_TAGS = [
  // A tag alone on its line labels nothing on the site (every answer there is an example), so it goes.
  [/^\*\*GROUNDED\.\*\*\n\n/gm, ''],
  ['| GROUNDED | Every fact comes from your existing STAR material. Say it as written. |', '| Example story | A complete sample answer built from real engagements. Use its shape and tell it with your own facts. |'],
  ['| PARTLY GROUNDED | The spine is real, but a detail is marked `[FILL: ...]` and must come from you.', '| Add your own detail | A sample answer with a gap marked `[FILL: ...]` that only you can fill.'],
  ['| NEEDS YOUR INPUT | The repo has nothing here.', '| Your story | No sample story here.'],
  ['### How the grounding tags work', '### How the story tags work'],
  ['The story or result below still carries a bracketed placeholder.', 'The story or result below has a highlighted gap marked "Your detail".'],
  ['are NEEDS YOUR INPUT.**', 'have no sample story.**'],
  ['**Grounding:** GROUNDED.', '**Grounding:** nothing beyond your own facts; the story is complete.'],
  ['**Grounding:** PARTLY GROUNDED. ', '**Grounding:** '],
  ['<GROUNDED, or PARTLY GROUNDED and what you still need to find>', '<nothing, or what you still need to find>'],
  [/\bPARTLY GROUNDED\b/g, 'Add your own detail'],
  [/\bNEEDS YOUR INPUT\b/g, 'Your story'],
  [/\*\*GROUNDED — /g, '**Example story: '],
  [/\bGROUNDED\b/g, 'Example story'],
]
const STORY_TAG = /\b(?:GROUNDED|NEEDS YOUR INPUT)\b/

/** True when a notebook or link names a vendor platform; such links stay off the site. */
export const namesVendor = (text) => CUT.test(text)

/**
 * `markdown` as the site shows it: the rules for `path` applied, then checked for a surviving
 * vendor name. A link target that ends in `.md` is skipped, because sync turns it into a site
 * URL built from the lesson's slug.
 */
export function siteText(path, markdown) {
  let md = markdown
  if (path.startsWith(`${BEHAVIOURAL_ROOT}/`)) {
    for (const [from, to] of STORY_TAGS) md = typeof from === 'string' ? md.split(from).join(to) : md.replace(from, to)
    const tag = md.split('\n').find((l) => STORY_TAG.test(l))
    if (tag) throw new Error(`${path}: an author's story tag is left; add a STORY_TAGS rule in site-text-edits.mjs:\n  ${tag.trim()}`)
  }
  for (const [from, to] of SITE_TEXT_EDITS[path] ?? []) {
    const next = typeof from === 'string' ? md.split(from).join(to) : md.replace(from, to)
    if (next === md) throw new Error(`${path}: site text rule matches nothing: ${from}`)
    md = next
  }
  const line = md.split('\n').find((l) => CUT.test(l.replace(/\]\([^)\s]*\.md(?:#[^)\s]*)?\)/g, '](lesson)')))
  if (line) throw new Error(`${path}: names a vendor platform the site leaves out; add a rule in site-text-edits.mjs:\n  ${line.trim()}`)
  return md
}
