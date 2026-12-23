import Link from 'next/link'
import type { ReactNode } from 'react'
import { cx, focusRing } from '@/components/ui/cx'

/** Accent text link with an arrow, for "open the whole thing" actions. */
export function TextLink({ href, children }: { href: string; children: ReactNode }) {
  return (
    <Link
      href={href}
      className={cx('rounded-sm text-sm font-semibold text-accent transition-colors hover:text-accent-hover', focusRing)}
    >
      {children} <span aria-hidden>→</span>
    </Link>
  )
}

export type LinkItem = {
  href: string
  title: string
  /** One line under the title. */
  note?: string
  /** A second link under the row: a design's worksheet or a worksheet's design (ENH-21). */
  twin?: { href: string; label: string }
}

/** Ruled contents rows for a short list of pages: the title, then one line on what the page holds. */
export function LinkList({ items }: { items: LinkItem[] }) {
  return (
    <ul className="cb-rows max-w-3xl">
      {items.map((item) => (
        <li key={item.href} className="cb-row">
          <Link href={item.href} className="cb-row-link">
            <span className="cb-row-title">{item.title}</span>
            {item.note && <span className="cb-row-note">{item.note}</span>}
          </Link>
        </li>
      ))}
    </ul>
  )
}
