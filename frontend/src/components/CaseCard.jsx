import { Fragment, useEffect, useState } from 'react'
import Change from './Change.jsx'
import OfficialLinks from './OfficialLinks.jsx'
import { factsText } from './factsText.js'

export default function CaseCard({ example, standing }) {
  const [copy, setCopy] = useState('idle')
  const text = factsText(example, standing)

  useEffect(() => {
    if (copy !== 'done') return undefined
    const timer = setTimeout(() => setCopy('idle'), 2200)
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
    <article className="case" id={example.id}>
      <div className="case-side">
        <div className="big">{example.big}</div>
        <h3>{example.title}</h3>
        <span className="docno">{example.docs.map((line) => <Fragment key={line}>{line}<br /></Fragment>)}</span>
      </div>
      <div className="case-body">
        <Change change={example.change} />
        <blockquote className="quote">
          {example.quote.map((line) => <Fragment key={line}>{line}<br /></Fragment>)}
        </blockquote>
        <dl className="facts">
          {example.facts.map(([label, value]) => <Fragment key={label}><dt>{label}</dt><dd>{value}</dd></Fragment>)}
        </dl>
        {example.note && <p className="note">{example.note}</p>}
        <div className="actions">
          <button className="btn" type="button" onClick={copyFacts}>{copy === 'done' ? 'Копирано' : 'Копирай фактите'}</button>
          <OfficialLinks links={example.links} separator={null} />
        </div>
        {copy === 'manual' && (
          <textarea className="copybox" aria-label="Фактите за копиране" readOnly value={text}
            onFocus={(event) => event.target.select()} autoFocus />
        )}
        <p className="standing">{standing}</p>
      </div>
    </article>
  )
}
