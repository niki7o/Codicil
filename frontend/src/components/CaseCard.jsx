import { Fragment, useEffect, useState } from 'react'
import { plainNames } from '../format.js'
import Change from './Change.jsx'
import OfficialLinks from './OfficialLinks.jsx'
import { factsText } from './factsText.js'

export default function CaseCard({ example, standing }) {
  const [copy, setCopy] = useState('idle')
  const text = factsText(example, standing)

  useEffect(() => {
    if (copy !== 'done') return undefined
    const timer = setTimeout(() => setCopy('idle'), 4000)
    return () => clearTimeout(timer)
  }, [copy])

  async function copyFacts() {
    try {
      await navigator.clipboard.writeText(text)
      setCopy('done')
    } catch {
      setCopy('manual')
    }
  }

  return (
    <article className="case" id={example.id} aria-labelledby={`${example.id}-title`}>
      <div className="case-side">
        <p className="big" aria-hidden="true">{example.big}</p>
        <h2 id={`${example.id}-title`} tabIndex={-1}>{example.title}</h2>
        <p className="docno">{example.docs.map((line) => <Fragment key={line}>{line}<br /></Fragment>)}</p>
      </div>
      <div className="case-body">
        <Change change={example.change} />
        <blockquote className="quote">
          {example.quote.map((line) => <Fragment key={line}>{line}<br /></Fragment>)}
        </blockquote>
        <dl className="facts">
          {example.facts.map(([label, value]) => <Fragment key={label}><dt>{label}</dt><dd>{plainNames(value)}</dd></Fragment>)}
        </dl>
        {example.note && <p className="note">{example.note}</p>}
        <OfficialLinks links={example.links} />
        <div className="actions">
          <button className="btn" type="button" onClick={copyFacts}>Копирай фактите и източниците</button>
          <p className="meta" role="status">
            {copy === 'done' ? 'Копирано. Постави текста в писмо или публикация и добави своята позиция.' : ''}
          </p>
        </div>
        {copy === 'manual' && (
          <>
            <label className="meta" htmlFor={`${example.id}-copy`}>Копирането не успя. Маркирай текста и го копирай ръчно:</label>
            <textarea className="copybox" id={`${example.id}-copy`} readOnly value={text}
              onFocus={(event) => event.target.select()} autoFocus />
          </>
        )}
        <p className="standing">{standing}</p>
      </div>
    </article>
  )
}
