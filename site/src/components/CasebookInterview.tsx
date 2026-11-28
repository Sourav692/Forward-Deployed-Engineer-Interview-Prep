'use client'

import { useEffect, useRef, useState } from 'react'
import { createPortal } from 'react-dom'
import { InterviewWidget, type WidgetData } from '@/components/InterviewWidget'
import './casebook-interview.css'

export type InterviewSection = { id: string; label: string; html: string; toc: { id: string; title: string }[] }
export type InterviewPayload = { slug: string; sections: InterviewSection[]; widgets: Record<string, WidgetData> }

/**
 * The interview view of a casebook: three sections (walkthrough, deep dives, quick review)
 * as tabs, each with its interactive widget mounted into the server-rendered HTML. Without
 * scripting every section shows in order. A link to an anchor this view lacks (the old
 * reader's sections, practice, full-pack tabs) goes on to the full casebook.
 */
export function CasebookInterview({ payload, fullHref }: { payload: InterviewPayload; fullHref: string }) {
  const root = useRef<HTMLDivElement>(null)
  const [active, setActive] = useState(payload.sections[0].id)
  const [ready, setReady] = useState(false)
  const [mounts, setMounts] = useState<{ el: Element; key: string }[]>([])

  useEffect(() => {
    const node = root.current
    if (!node) return
    setMounts([...node.querySelectorAll('[data-iv-widget]')].map((el) => ({ el, key: el.getAttribute('data-iv-widget') ?? '' })))
    const ids = payload.sections.map((s) => s.id)
    // Show the section a hash names; a hash this view lacks belongs to the full casebook.
    const follow = () => {
      let hash = ''
      try { hash = decodeURIComponent(location.hash.slice(1)) } catch { hash = '' }
      if (!hash) return true
      if (ids.includes(hash)) { setActive(hash); return true }
      const target = document.getElementById(hash)
      const section = target && node.contains(target) ? target.closest('[data-iv-section]')?.getAttribute('data-iv-section') : null
      if (!section) { location.replace(`${fullHref}#${encodeURIComponent(hash)}`); return false }
      setActive(section)
      requestAnimationFrame(() => target?.scrollIntoView({ block: 'start' }))
      return true
    }
    if (follow()) setReady(true)
    addEventListener('hashchange', follow)
    return () => removeEventListener('hashchange', follow)
  }, [payload.sections, fullHref])

  const choose = (id: string) => {
    setActive(id)
    history.replaceState(null, '', `#${id}`)
    root.current?.querySelector('.iv-tabs')?.scrollIntoView({ block: 'start', behavior: 'smooth' })
  }

  return (
    <div ref={root} className="iv" data-ready={ready ? '' : undefined}>
      <div className="iv-tabs" role="tablist" aria-label="Interview view sections">
        {payload.sections.map((s) => (
          <button
            key={s.id}
            type="button"
            role="tab"
            id={`tab-${s.id}`}
            aria-controls={s.id}
            aria-selected={active === s.id}
            className="iv-tab"
            onClick={() => choose(s.id)}
          >
            {s.label}
          </button>
        ))}
      </div>
      {payload.sections.map((s) => (
        <section
          key={s.id}
          id={s.id}
          role="tabpanel"
          aria-labelledby={`tab-${s.id}`}
          data-iv-section={s.id}
          className={`iv-section${active === s.id ? ' is-active' : ''}`}
        >
          <h2 className="iv-section-title">{s.label}</h2>
          {s.toc.length > 1 && (
            <nav className="iv-toc" aria-label={`${s.label}: on this page`}>
              <p className="iv-toc-head">On this page</p>
              <ol>
                {s.toc.map((t) => (
                  <li key={t.id}><a href={`#${t.id}`}>{t.title}</a></li>
                ))}
              </ol>
            </nav>
          )}
          <div className="iv-body" dangerouslySetInnerHTML={{ __html: s.html }} />
          <aside className="iv-deeper">
            <p className="iv-deeper-head">Go deeper</p>
            <p>
              This is the condensed interview version. The full casebook explains every step in prose, with the
              original diagrams, worked examples and sources.{' '}
              <a href={`${fullHref}#${s.id}`}>Read the full {s.label.toLowerCase()}</a>
            </p>
          </aside>
        </section>
      ))}
      {mounts.map(({ el, key }) =>
        payload.widgets[key] ? createPortal(<InterviewWidget data={payload.widgets[key]} />, el, `${key}`) : null,
      )}
    </div>
  )
}
