import { buttonClass } from '@/components/ui'

/**
 * A lesson's interview guide: a standalone page under /guides/ that recasts the lesson in the
 * interview-guide format (course-content skill, guide step). The theory import copies it from the
 * course and writes the ```guide fence this card comes from.
 */
export function GuideCard({ src, title }: { src: string; title: string }) {
  return (
    <aside className="cb-lab-card" aria-label={`Interview guide: ${title}`}>
      <p className="cb-label">Interview guide</p>
      <p className="cb-lab-card__title">{title}</p>
      <p className="cb-lab-card__lead">This lesson recast for interview prep, with diagrams, trade-offs, failure cases and what to say. It opens in a new tab.</p>
      <a href={src} target="_blank" rel="noopener" className={buttonClass('secondary', 'mt-3')}>
        Open the guide<span className="sr-only"> (opens in a new tab)</span>
      </a>
    </aside>
  )
}
