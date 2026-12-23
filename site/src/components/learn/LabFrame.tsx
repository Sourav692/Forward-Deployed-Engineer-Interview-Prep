'use client'

import { useEffect, useRef, useState } from 'react'
import { buttonClass } from '@/components/ui'
import { LabCard } from './LabCard'

/** Starting height before the lab reports its own (plan §6). */
const START_HEIGHT = 480
/** A lab that has not reported a height this long after it was opened has failed. */
const REPORT_TIMEOUT_MS = 15000

const theme = () => (document.documentElement.classList.contains('dark') ? 'dark' : 'light')

/**
 * An interactive lab inside a lesson (Phase 2, FE-10). It starts closed: its title and an
 * "Open lab" button, with no frame, so a lab costs nothing until a reader wants it and a tall
 * one does not split the lesson (RD-23). Closing it removes the frame.
 */
export function LabFrame({ src, title }: { src: string; title: string }) {
  const [open, setOpen] = useState(false)
  const [failed, setFailed] = useState(false)
  const action = open ? 'Close lab' : 'Open lab'
  if (failed) return <LabCard src={src} title={title} />
  return (
    <figure className="cb-lab-frame">
      <figcaption>
        <div>
          <p className="cb-label">Interactive lab</p>
          <p className="cb-lab-card__title">{title}</p>
        </div>
        <button
          type="button"
          aria-expanded={open}
          aria-label={`${action}: ${title}`}
          onClick={() => setOpen(!open)}
          className={buttonClass('secondary')}
        >
          {action}
        </button>
      </figcaption>
      {open && <Frame src={src} title={title} onFail={setFailed} />}
    </figure>
  )
}

/**
 * The open lab. It is a static page under /labs, framed with `sandbox="allow-scripts"`: it
 * runs, but without this origin, so it cannot read the learner's progress. It posts
 * `{ labHeight }` and the frame takes that height, so the lab shows without an inner
 * scrollbar; messages from anything but this frame are ignored. A sandboxed page cannot read
 * the site's theme either, so the frame sends it once the lab has reported (its script is
 * running by then) and again whenever it changes. A lab that has not reported 15 s after
 * opening falls back to the LabCard link.
 */
function Frame({ src, title, onFail }: { src: string; title: string; onFail: (failed: boolean) => void }) {
  const frame = useRef<HTMLIFrameElement>(null)
  const [height, setHeight] = useState(START_HEIGHT)
  const reported = useRef(false)

  useEffect(() => {
    const send = () => frame.current?.contentWindow?.postMessage({ theme: theme() }, '*')
    const onMessage = (e: MessageEvent) => {
      if (e.source !== frame.current?.contentWindow) return
      const h = (e.data as { labHeight?: unknown } | null)?.labHeight
      if (typeof h !== 'number' || !Number.isFinite(h)) return
      setHeight(Math.min(Math.max(Math.ceil(h), 200), 6000))
      if (!reported.current) {
        reported.current = true
        send()
      }
    }
    const observer = new MutationObserver(send)
    observer.observe(document.documentElement, { attributes: true, attributeFilter: ['class'] })
    window.addEventListener('message', onMessage)
    return () => {
      observer.disconnect()
      window.removeEventListener('message', onMessage)
    }
  }, [])

  useEffect(() => {
    const timer = setTimeout(() => !reported.current && onFail(true), REPORT_TIMEOUT_MS)
    return () => clearTimeout(timer)
  }, [onFail])

  return (
    <>
      <iframe ref={frame} src={src} title={`${title}, interactive lab`} sandbox="allow-scripts" style={{ height }} />
      <p className="cb-lab-frame__foot">
        <a href={src} target="_blank" rel="noopener" className="underline underline-offset-2">
          Open full screen<span className="sr-only">: {title} (opens in a new tab)</span>
        </a>
      </p>
    </>
  )
}
