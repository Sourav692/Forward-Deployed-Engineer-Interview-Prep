import Link from 'next/link'
import styles from './landing.module.css'

const SCENES = [
  { title: 'Understand the problem', body: 'Start with the person, the task, and what cannot go wrong. A useful system begins with a useful question.', href: '/start', cta: 'Choose your path', detail: 'Discovery notes become a clear brief.' },
  { title: 'Design the system', body: 'Follow the request through identity, retrieval, and an answer with evidence. Explain why each part belongs.', href: '/design', cta: 'Explore worked designs', detail: 'The brief becomes a connected architecture.' },
] as const

function Island({ scene, x = 0 }: { scene: 0 | 1; x?: number }) {
  return (
    <g transform={`translate(${x} 0)`} className={styles.island}>
      <ellipse cx="325" cy="435" rx="245" ry="35" fill="var(--text)" opacity="0.04" />
      <path d="M68 314 310 185 578 324 338 454Z" fill="var(--border)" />
      <path d="M68 298 310 169 578 308 338 438Z" fill="var(--surface)" stroke="var(--border-strong)" />
      <path d="M68 298v16l270 140v-16Z" fill="var(--surface-2)" stroke="var(--border-strong)" />
      <path d="M338 438v16l240-130v-16Z" fill="var(--accent-soft)" stroke="var(--border-strong)" />
      <g fill="none" stroke="var(--border)" strokeWidth="1">
        <path d="m125 270 270 140m-213-169 270 140m-213-169 270 140m-209-170 263 136" />
        <path d="m135 333 242-129m-180 160 242-129m-180 161 242-130m-180 162 242-130" />
      </g>
      {scene === 0 ? (
        <>
          <g stroke="var(--border-strong)" strokeLinejoin="round">
            <path d="m163 267 117-63 163 85-117 63Z" fill="var(--accent-soft)" />
            <path d="m163 267v21l163 85v-21Z" fill="var(--surface-2)" />
            <path d="m326 352 117-63v21l-117 63Z" fill="var(--border)" />
            <path d="m186 262 78-42 99 52-78 42Z" fill="var(--surface)" />
            <path d="m217 260 43-23m-28 38 43-23m-28 38 28-15" stroke="var(--accent)" strokeWidth="3" />
            <path d="m294 244 28-15 31 16-28 15Z" fill="var(--accent)" stroke="var(--accent)" />
            <path d="m359 302 33-18 43 23-33 18Z" fill="var(--surface)" />
          </g>
          <g transform="translate(430 135)" stroke="var(--border-strong)" strokeLinejoin="round">
            <path d="m0 0 71 37v95L0 95Z" fill="var(--surface-2)" />
            <path d="m0 0 6-4 71 37-6 4Z" fill="var(--surface)" />
            <path d="m71 37 6-4v95l-6 4Z" fill="var(--border)" />
            <path d="m12 26 46 24m-46-5 34 18m-34 3 43 23" stroke="var(--accent)" strokeWidth="4" />
          </g>
          <g fill="var(--accent)" stroke="var(--accent)">
            <circle cx="171" cy="226" r="12" /><path d="M160 244h22l7 37h-36Z" />
            <circle cx="330" cy="195" r="11" /><path d="M320 212h20l6 33h-32Z" />
          </g>
          <g fill="var(--text-muted)" opacity="0.8">
            <circle cx="311" cy="388" r="12" /><path d="M300 405h22l6 25h-34Z" />
          </g>
          <text x="91" y="477" className={styles.mapCaption}>Discovery</text>
        </>
      ) : (
        <>
          <g fill="none" stroke="var(--accent)" strokeWidth="3" strokeLinecap="round">
            <path d="m180 294 117-63 114 59-118 64Z" />
            <path d="m297 231 74-40m40 99 70-39m-188 103 84 44" strokeDasharray="5 7" />
          </g>
          <g stroke="var(--border-strong)" strokeLinejoin="round">
            <path d="m135 256 44-24 47 25-44 24Z" fill="var(--accent-soft)" />
            <path d="m135 256v42l47 25v-42Z" fill="var(--surface-2)" />
            <path d="m182 281 44-24v42l-44 24Z" fill="var(--border)" />
            <path d="m253 191 44-24 47 25-44 24Z" fill="var(--accent-soft)" />
            <path d="m253 191v42l47 25v-42Z" fill="var(--surface-2)" />
            <path d="m300 216 44-24v42l-44 24Z" fill="var(--border)" />
            <path d="m367 250 44-24 47 25-44 24Z" fill="var(--accent)" stroke="var(--accent)" />
            <path d="m367 250v42l47 25v-42Z" fill="var(--accent-soft)" />
            <path d="m414 275 44-24v42l-44 24Z" fill="var(--border)" />
            <path d="m249 319 44-24 47 25-44 24Z" fill="var(--accent-soft)" />
            <path d="m249 319v30l47 25v-30Z" fill="var(--surface-2)" />
            <path d="m296 344 44-24v30l-44 24Z" fill="var(--border)" />
          </g>
          <g stroke="var(--accent)" strokeWidth="3" fill="none">
            <path d="m146 271 23 12m95-77 23 12m-27 116 23 12" />
            <path d="m347 148 35 18v42l-35-18Z" fill="var(--surface)" />
            <path d="m358 172 8 13 13-3" />
            <path d="m457 216 35 18v42l-35-18Z" fill="var(--surface)" />
            <path d="m467 239 14 7m-14 5 14 7" />
          </g>
          <g fill="var(--text-muted)" fontSize="18" fontWeight="550">
            <text x="120" y="347">Identity</text><text x="258" y="157">Retrieval</text>
            <text x="447" y="326">Answer</text><text x="243" y="404">Evidence</text>
          </g>
          <text x="91" y="477" className={styles.mapCaption}>Architecture</text>
        </>
      )}
    </g>
  )
}

export function LearningJourney() {
  return (
    <section aria-labelledby="journey-heading" className="mt-12 border-t-4 border-text pt-6 sm:mt-16">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h2 id="journey-heading" className="text-[length:var(--text-section,1.875rem)]">From a Question to a System</h2>
          <p className="mt-4 max-w-xl text-[length:var(--text-lead,1rem)] leading-snug">Follow one idea from the customer’s desk to the architecture behind the answer.</p>
        </div>
        <a href="#areas" className="inline-flex min-h-11 items-center text-base text-accent underline">Skip journey</a>
      </div>
      <section aria-label="Discovery to architecture journey" className={styles.journey}>
        {SCENES.map((scene, index) => (
          <article key={scene.title} className={styles.staticScene}>
            <svg viewBox="30 110 580 390" role="img" aria-label={scene.detail} className={styles.staticMap}><Island scene={index as 0 | 1} /></svg>
            <div className="px-5 pb-6 pt-5">
              <h3 className="text-2xl">{scene.title}</h3>
              <p className="mt-2 text-sm leading-relaxed text-muted">{scene.body}</p>
              <Link href={scene.href} className="mt-3 inline-flex min-h-11 items-center text-base text-accent underline">{scene.cta}</Link>
            </div>
          </article>
        ))}
      </section>
      <p className="mt-4 text-sm leading-relaxed text-muted">Next: test the system, practise your explanation, and prepare for the interview.</p>
    </section>
  )
}
