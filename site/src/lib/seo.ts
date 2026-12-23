import type { Metadata } from 'next'
import { SITE_NAME, SITE_TAGLINE, SITE_URL } from './editorial'

/**
 * Search-engine helpers (plan §11, SEO-01): the production origin, canonical and Open
 * Graph metadata, and schema.org JSON-LD objects. Rendered with `<JsonLd>`.
 */

export const absoluteUrl = (path: string) => `${SITE_URL}${path === '/' ? '' : path}`

/**
 * The share image of the section a path is in (RD-25), or the site's own. The files come
 * from `scripts/share-images.mjs`.
 */
const SHARE_IMAGES: Record<string, string> = {
  start: 'Choose Your Path',
  learn: 'Learn',
  design: 'Casebook',
  practice: 'Practice',
  interview: 'Interview',
}
export function shareImage(path: string) {
  const section = path.split('/')[1]
  const name = SHARE_IMAGES[section]
  return {
    url: `/share/${name ? section : 'site'}.png`,
    width: 1200,
    height: 630,
    alt: name ? `${name}: ${SITE_NAME}` : `${SITE_NAME}: ${SITE_TAGLINE}`,
  }
}

/**
 * Canonical URL plus Open Graph title, description, URL and image for one page.
 * A page's `openGraph` replaces the layout's, so the share image is named here or the
 * page would have none.
 * `title` is left out on the home page, which keeps the layout's default title.
 */
export function pageMetadata({
  path,
  title,
  description,
  ogTitle = title,
  type = 'website',
}: {
  path: string
  title?: string
  description: string
  ogTitle?: string
  type?: 'website' | 'article'
}): Metadata {
  return {
    // An explicit `title: undefined` would wipe the layout's default title.
    ...(title && { title }),
    description,
    alternates: { canonical: absoluteUrl(path) },
    openGraph: {
      title: ogTitle,
      description,
      url: absoluteUrl(path),
      siteName: SITE_NAME,
      type,
      locale: 'en_GB',
      images: shareImage(path),
    },
  }
}

/** The home page's `WebSite` object. */
export const webSiteJsonLd = () => ({
  '@context': 'https://schema.org',
  '@type': 'WebSite',
  name: SITE_NAME,
  url: SITE_URL,
  inLanguage: 'en-GB',
})

export type Crumb = { name: string; path: string }

export function breadcrumbJsonLd(items: Crumb[]) {
  return {
    '@context': 'https://schema.org',
    '@type': 'BreadcrumbList',
    itemListElement: items.map((item, i) => ({
      '@type': 'ListItem',
      position: i + 1,
      name: item.name,
      item: absoluteUrl(item.path),
    })),
  }
}

const provider = () => ({ '@type': 'Organization', name: SITE_NAME, url: SITE_URL })

export function courseJsonLd({ name, description, path, code }: { name: string; description: string; path: string; code: string }) {
  return {
    '@context': 'https://schema.org',
    '@type': 'Course',
    name,
    description,
    courseCode: code,
    url: absoluteUrl(path),
    inLanguage: 'en-GB',
    isAccessibleForFree: true,
    provider: provider(),
  }
}

export function learningResourceJsonLd({
  name,
  description,
  path,
  minutes,
  partOf,
  type = 'Lesson',
}: {
  name: string
  description: string
  path: string
  minutes?: number
  /** schema.org `learningResourceType`. */
  type?: 'Lesson' | 'Case study' | 'Worksheet'
  /** The module the lesson belongs to. */
  partOf: { name: string; path: string }
}) {
  return {
    '@context': 'https://schema.org',
    '@type': 'LearningResource',
    name,
    description,
    url: absoluteUrl(path),
    learningResourceType: type,
    inLanguage: 'en-GB',
    isAccessibleForFree: true,
    ...(minutes ? { timeRequired: `PT${minutes}M` } : {}),
    isPartOf: { '@type': 'LearningResource', name: partOf.name, url: absoluteUrl(partOf.path) },
    provider: provider(),
  }
}
