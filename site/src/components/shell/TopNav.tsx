'use client'

import Link from 'next/link'
import { usePathname } from 'next/navigation'
import { NAV, UTILITY_NAV } from '@/lib/editorial'
import { cx } from '@/components/ui/cx'
import { isActive } from './nav'

/**
 * Desktop navigation (1024 px and up): the areas, then Progress. Glossary, Library and
 * Settings live in the footer and the mobile menu (`FOOTER_NAV`). A Client Component
 * only because `usePathname` (which marks the current area) runs in the browser; it
 * still renders to HTML on the server for the first load.
 */
export function TopNav() {
  const pathname = usePathname()
  return (
    <>
      <nav aria-label="Primary" className="ml-2 hidden items-center gap-0.5 lg:flex">
        {NAV.map((item) => {
          const current = isActive(pathname, item.match)
          return (
            <Link
              key={item.id}
              href={item.href}
              aria-current={current ? 'page' : undefined}
              className={cx(
                'whitespace-nowrap border-b-2 px-2.5 py-1.5 text-sm transition-colors',
                current
                  ? 'border-text text-text'
                  : 'border-transparent text-muted hover:border-border-strong hover:text-text',
              )}
            >
              {item.label}
            </Link>
          )
        })}
      </nav>
      <nav aria-label="Utility" className="ml-auto hidden items-center gap-0.5 lg:flex">
        {UTILITY_NAV.map((item) => {
          const current = isActive(pathname, item.match)
          return (
            <Link
              key={item.id}
              href={item.href}
              aria-current={current ? 'page' : undefined}
              className={cx(
                'whitespace-nowrap border-b-2 px-2 py-1.5 text-[0.8125rem] transition-colors hover:text-text',
                current ? 'border-text text-text' : 'border-transparent text-muted hover:border-border-strong',
              )}
            >
              {item.label}
            </Link>
          )
        })}
      </nav>
    </>
  )
}
