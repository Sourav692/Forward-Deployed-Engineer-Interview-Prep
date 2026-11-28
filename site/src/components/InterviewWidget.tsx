'use client'

import { useCallback, useEffect, useRef, useState } from 'react'

type Kind = 'step' | 'gate' | 'outcome'
type FlowData = {
  type: 'flow'
  title: string
  subtitle?: string
  cols?: number
  nodes: { id: string; label: string; row: number; col: number; span?: number; kind?: Kind }[]
  scenarios: { name: string; outcome: string; fail?: string[]; steps: [string, string][] }[]
}
type SequenceData = {
  type: 'sequence'
  title: string
  subtitle?: string
  actors: { id: string; label: string; kind?: Kind }[]
  scenarios: { name: string; outcome: string; steps: [string[], string, '' | 'bad' | 'good'][] }[]
}
type CardsData = {
  type: 'flashcards'
  title: string
  subtitle?: string
  cards: { q: string; a: string; source: 'page' | 'added' }[]
}
export type WidgetData = FlowData | SequenceData | CardsData

/** Strings in widgets.json are authored HTML (bold, line breaks, entities) from the repo. */
const Html = ({ html, as: Tag = 'span', className }: { html: string; as?: 'span' | 'div' | 'p'; className?: string }) => (
  <Tag className={className} dangerouslySetInnerHTML={{ __html: html }} />
)

export function InterviewWidget({ data }: { data: WidgetData }) {
  return (
    <div className="iv-w" data-type={data.type}>
      <p className="iv-w-title">{data.title}</p>
      {data.subtitle && <p className="iv-w-sub">{data.subtitle}</p>}
      {data.type === 'flow' && <Flow data={data} />}
      {data.type === 'sequence' && <Sequence data={data} />}
      {data.type === 'flashcards' && <Cards data={data} />}
    </div>
  )
}

/** Scenario picker plus Back / Play / Next over one scenario's steps. */
function useStepper(count: (scenario: number) => number) {
  const [scenario, setScenario] = useState(0)
  const [step, setStep] = useState(0)
  const [playing, setPlaying] = useState(false)
  const last = count(scenario) - 1
  // Playback stops by itself at the last step: `running` is false there.
  const running = playing && step < last
  useEffect(() => {
    if (!running) return
    const t = setInterval(() => setStep((s) => (s < last ? s + 1 : s)), 1700)
    return () => clearInterval(t)
  }, [running, last])
  return {
    scenario, step, last, playing: running,
    pick: (i: number) => { setScenario(i); setStep(0); setPlaying(false) },
    next: () => { setPlaying(false); setStep((s) => Math.min(s + 1, last)) },
    back: () => { setPlaying(false); setStep((s) => Math.max(s - 1, 0)) },
    play: () => { if (running) setPlaying(false); else { if (step >= last) setStep(0); setPlaying(true) } },
  }
}

function Controls({ s, names }: { s: ReturnType<typeof useStepper>; names: string[] }) {
  return (
    <>
      <div className="iv-w-scen" role="group" aria-label="Scenario">
        {names.map((n, i) => (
          <button key={n} type="button" aria-pressed={s.scenario === i} onClick={() => s.pick(i)}>{n}</button>
        ))}
      </div>
    </>
  )
}

function Buttons({ s }: { s: ReturnType<typeof useStepper> }) {
  return (
    <div className="iv-w-ctrl">
      <button type="button" onClick={s.back} disabled={s.step === 0}>Back</button>
      <button type="button" onClick={s.play}>{s.playing ? 'Pause' : 'Play'}</button>
      <button type="button" onClick={s.next} disabled={s.step === s.last}>Next</button>
      <span className="iv-w-count" aria-live="polite">Step {s.step + 1} of {s.last + 1}</span>
    </div>
  )
}

const Legend = () => (
  <p className="iv-w-legend">
    <span><i data-state="act" />current</span>
    <span><i data-state="done" />passed or safe</span>
    <span><i data-state="fail" />failed or blocked</span>
  </p>
)

function Flow({ data }: { data: FlowData }) {
  const s = useStepper((i) => data.scenarios[i].steps.length)
  const sc = data.scenarios[s.scenario]
  const onPath = new Set(sc.steps.map((x) => x[0]))
  const state = (id: string) => {
    if (!onPath.has(id)) return 'dim'
    const fail = sc.fail?.includes(id)
    if (sc.steps[s.step][0] === id) return fail ? 'fail' : 'act'
    if (sc.steps.slice(0, s.step).some((x) => x[0] === id)) return fail ? 'fail' : 'done'
    return 'idle'
  }
  return (
    <>
      <Controls s={s} names={data.scenarios.map((x) => x.name)} />
      <div className="iv-w-grid" style={{ gridTemplateColumns: `repeat(${data.cols ?? 6}, minmax(0, 1fr))` }}>
        {data.nodes.map((n) => (
          <div
            key={n.id}
            className="iv-node"
            data-kind={n.kind ?? 'step'}
            data-state={state(n.id)}
            style={{ gridRow: n.row, gridColumn: n.span ? `${n.col} / span ${n.span}` : n.col }}
          >
            <Html html={n.label} />
          </div>
        ))}
      </div>
      <Legend />
      <Buttons s={s} />
      <p className="iv-w-note"><strong>Step {s.step + 1}:</strong> <Html html={sc.steps[s.step][1]} /></p>
      {s.step === s.last && <p className="iv-w-outcome"><strong>Outcome:</strong> <Html html={sc.outcome} /></p>}
    </>
  )
}

function Sequence({ data }: { data: SequenceData }) {
  const s = useStepper((i) => data.scenarios[i].steps.length)
  const sc = data.scenarios[s.scenario]
  const [actors, , tone] = sc.steps[s.step]
  return (
    <>
      <Controls s={s} names={data.scenarios.map((x) => x.name)} />
      <div className="iv-w-grid" style={{ gridTemplateColumns: `repeat(${data.actors.length}, minmax(0, 1fr))` }}>
        {data.actors.map((a) => (
          <div
            key={a.id}
            className="iv-node"
            data-kind={a.kind ?? 'step'}
            data-state={!actors.includes(a.id) ? 'dim' : tone === 'bad' ? 'fail' : tone === 'good' ? 'done' : 'act'}
          >
            <Html html={a.label} />
          </div>
        ))}
      </div>
      <Legend />
      <Buttons s={s} />
      <ol className="iv-w-log">
        {sc.steps.slice(0, s.step + 1).map(([, line, t], i) => (
          <li key={i} data-tone={t || undefined} data-current={i === s.step || undefined}><Html html={line} /></li>
        ))}
      </ol>
      {s.step === s.last && <p className="iv-w-outcome"><strong>Outcome:</strong> <Html html={sc.outcome} /></p>}
    </>
  )
}

function Cards({ data }: { data: CardsData }) {
  const n = data.cards.length
  const [order, setOrder] = useState(() => data.cards.map((_, i) => i))
  const [i, setI] = useState(0)
  const [flipped, setFlipped] = useState(false)
  const [known, setKnown] = useState<Set<number>>(() => new Set())
  const card = useRef<HTMLButtonElement>(null)
  const go = useCallback((d: number) => { setI((x) => (x + d + n) % n); setFlipped(false) }, [n])
  const c = data.cards[order[i]]
  const mark = (got: boolean) => {
    setKnown((k) => { const next = new Set(k); if (got) next.add(order[i]); else next.delete(order[i]); return next })
    go(1)
  }
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      const r = card.current?.getBoundingClientRect()
      if (!r || r.bottom < 0 || r.top > innerHeight) return
      if ((e.target as HTMLElement | null)?.closest('input, textarea, select')) return
      if (e.key === 'ArrowRight') go(1)
      if (e.key === 'ArrowLeft') go(-1)
    }
    addEventListener('keydown', onKey)
    return () => removeEventListener('keydown', onKey)
  }, [go])
  return (
    <>
      <button
        ref={card}
        type="button"
        className="iv-card"
        data-side={flipped ? 'back' : 'front'}
        data-known={known.has(order[i]) || undefined}
        onClick={() => setFlipped((f) => !f)}
        aria-label={flipped ? 'Answer. Activate to show the question.' : 'Question. Activate to show the answer.'}
      >
        <span className="iv-card-label">{flipped ? 'Your answer' : 'Interviewer asks'}</span>
        <Html html={flipped ? c.a : c.q} className="iv-card-text" />
        {c.source === 'added' && <span className="iv-card-tag">Added card, not from this page&apos;s question list</span>}
        <span className="iv-card-hint">Select the card, or press Space or Enter, to flip it</span>
      </button>
      <div className="iv-w-ctrl">
        <button type="button" onClick={() => go(-1)}>Previous</button>
        <button type="button" onClick={() => setFlipped((f) => !f)}>Flip</button>
        <button type="button" onClick={() => go(1)}>Next card</button>
        <button type="button" onClick={() => { setOrder((o) => [...o].sort(() => Math.random() - 0.5)); setI(0); setFlipped(false) }}>Shuffle</button>
        <button type="button" data-tone="good" onClick={() => mark(true)}>Got it</button>
        <button type="button" data-tone="bad" onClick={() => mark(false)}>Review again</button>
        <span className="iv-w-count" aria-live="polite">Card {i + 1} of {n}, {known.size} known</span>
      </div>
      <div className="iv-card-bar" role="progressbar" aria-label="Cards known" aria-valuemin={0} aria-valuemax={n} aria-valuenow={known.size}>
        <span style={{ width: `${(known.size / n) * 100}%` }} />
      </div>
    </>
  )
}
