/**
 * A lesson's search description, from its own words (RD-24). `check:routes` fails when more
 * than five pages end up with the same one.
 */

/** Search results show about this many characters. */
const MAX = 155
/** A shorter paragraph is a label or a lead-in, not a description. */
const MIN = 50

/** Markdown with its inline marks removed. */
const plain = (md: string) =>
  md
    .replace(/!?\[([^\]]*)\]\([^)]*\)/g, '$1')
    .replace(/\s*\[\d+(?:,\s*\d+)*\]/g, '')
    .replace(/<[^>]+>/g, '')
    .replace(/\*\*|__|`/g, '')
    .replace(/(^|\W)[*_](\S(?:[^*_]*\S)?)[*_](?=\W|$)/g, '$1$2')
    .replace(/\s+/g, ' ')
    .trim()

/** Whole sentences up to MAX; when even the first is longer, a cut at a word. */
export function shorten(text: string): string {
  if (text.length <= MAX) return text
  const end = Math.max(...['. ', '? ', '! '].map((s) => text.lastIndexOf(s, MAX - 1)))
  if (end >= MIN) return text.slice(0, end + 1)
  return `${text.slice(0, text.lastIndexOf(' ', MAX - 1)).replace(/[\s,;:–—-]+$/, '')}…`
}

/**
 * The lesson's subtitle or standfirst, else its first paragraph of prose, else its title and
 * first bullet or module objective. Question pages share one standfirst, so theirs starts with the title.
 */
export function lessonDescription(markdown: string, title: string, objective: string): string {
  const subtitle = markdown.match(/^<!-- subtitle: (.+?) -->$/m)?.[1]
  if (subtitle && subtitle.length >= MIN) return shorten(plain(subtitle))
  const blocks = markdown
    .replace(/^(`{3,}|~{3,})[^\n]*\n[\s\S]*?^\1[^\n]*$/gm, '')
    .replace(/<!--[\s\S]*?-->/g, '')
    .split(/\n\s*\n/)
    .map((b) => b.trim())
  // Prose only: no heading, quote, list, table, rule, image or HTML block.
  const first = blocks.find(
    (b) => !/^(#|>|[-*+] |\d+[.)] |\||---|!\[|<|\**(In this part|Status|Figure \d+)\b|.*Text alternative:)/.test(b) && plain(b).length >= MIN && !/:$/.test(b),
  )
  if (!first) {
    const point = blocks.find((b) => /^[-*+] /.test(b))?.split('\n')[0].slice(2)
    return shorten(`${title}: ${point ? plain(point) : `${objective}.`}`)
  }
  return shorten(/interview questions$/i.test(title) ? `${title}. ${plain(first)}` : plain(first))
}
