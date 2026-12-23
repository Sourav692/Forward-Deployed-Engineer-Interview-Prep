/**
 * Puts a drawn diagram on the site's palette (RD-22). Some sources name their own colours
 * (a blue, purple, green, amber and red set of `classDef` fills), and the casebook figures
 * were drawn in the site's earlier greys. Their source files stay as they are: the published
 * SVG gets the colours below. Used by render-diagrams.mjs and casebook-rewrites.mjs.
 *
 * The hexes are the Editorial tokens of globals.css, written out because an SVG shown as an
 * image cannot read the page's variables. Only `tint` is new: the green accent mixed into paper.
 */
const PALETTE = {
  light: { paper: '#f7f5f0', paper2: '#eeebe4', paper3: '#e5e1d9', ink: '#0c0d12', muted: '#615d57', rule: '#d0cdc7', accent: '#007439', tint: '#dce7da' },
  dark: { paper: '#110f0a', paper2: '#181611', paper3: '#26231c', ink: '#eaebf1', muted: '#a29e98', rule: '#32302b', accent: '#519866', tint: '#1b2a1c' },
}

/** Each colour a source or an earlier drawing uses, and the token that replaces it. */
const ROLES = {
  // classDef sets: fill, border, text.
  '#dbeafe': 'paper', '#2563eb': 'muted', '#172554': 'ink',
  '#ede9fe': 'paper2', '#7c3aed': 'muted', '#4c1d95': 'ink',
  '#dcfce7': 'tint', '#15803d': 'accent', '#14532d': 'ink',
  '#fef3c7': 'paper3', '#b45309': 'muted', '#78350f': 'ink',
  '#fee2e2': 'paper', '#dc2626': 'ink', '#7f1d1d': 'ink',
  '#e4efe9': 'tint', '#1f6f5c': 'accent', '#f4ead2': 'paper3', '#a06a08': 'muted',
  '#fee': 'paper', '#933': 'ink', '#eef': 'paper', '#446': 'muted', '#efe': 'tint', '#464': 'accent', '#f9d': 'paper3',
  // Solid nodes with white text, and red text. Their labels can carry another class's colour, so the fill goes light.
  '#a63d40': 'paper3', '#5c1f22': 'ink', '#c77b30': 'paper3', '#7a4a18': 'ink', '#fff': 'ink', '#c0392b': 'ink',
  // Mermaid's own sequence notes and actors.
  '#fff5ad': 'paper3', '#edf2ae': 'paper3', '#333': 'ink', '#eaeaea': 'paper2', '#666': 'muted', '#999': 'muted',
  // The site's earlier light theme: label background, cluster, node, node border, cluster border, line, text.
  '#ffffff': 'paper', '#fafcfe': 'paper', '#f4f6f8': 'paper2', '#c7cbd0': 'muted', '#dfe1e5': 'rule', '#5f636a': 'muted', '#1b1f26': 'ink',
  // The same, dark.
  '#14171e': 'paper', '#0d0f15': 'paper', '#1c1f27': 'paper2', '#3e424c': 'muted', '#272b34': 'rule', '#a1a5ac': 'muted', '#e9ebef': 'ink',
}

/** True when a drawing was made for the dark theme: its text is one of the dark themes' inks. */
const isDark = (svg) => svg.includes('#e9ebef') || svg.includes(PALETTE.dark.ink)

const hex2 = (n) => Math.round(n).toString(16).padStart(2, '0')

export function editorialSvg(svg) {
  const colours = PALETTE[isDark(svg) ? 'dark' : 'light']
  const swap = (hex) => colours[ROLES[hex.toLowerCase()]]
  return svg
    .replace(/#(?:[0-9a-f]{6}|[0-9a-f]{3})\b/gi, (hex) => swap(hex) ?? hex)
    // Mermaid repeats a classDef colour as rgb() on each label, and a sequence lane's as rgba().
    .replace(/rgba?\((\d+),\s*(\d+),\s*(\d+)(?:,\s*([\d.]+))?\)/g, (all, r, g, b, alpha) => {
      const to = swap(`#${[r, g, b].map((n) => hex2(Number(n))).join('')}`)
      return to ? to + (alpha ? hex2(Number(alpha) * 255) : '') : all
    })
    .replace(/filter:\s*drop-shadow\((?:[^()]|\([^()]*\))*\)\s*(?:!important)?;?/g, '')
}
