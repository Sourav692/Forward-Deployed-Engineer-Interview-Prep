import { readFile } from 'node:fs/promises'
import { join } from 'node:path'
import { shareImage } from '@/lib/seo'

/**
 * The share image of a page that sets no metadata of its own, such as /progress, which
 * inherits it from the root segment. Also keeps /opengraph-image answering: links shared
 * before the section images (RD-25) point at it. The same file as `pageMetadata`'s default.
 */
const image = shareImage('/')
export const alt = image.alt
export const size = { width: image.width, height: image.height }
export const contentType = 'image/png'

export default async function Image() {
  return new Response(new Uint8Array(await readFile(join(process.cwd(), 'public', image.url))), { headers: { 'Content-Type': contentType } })
}
