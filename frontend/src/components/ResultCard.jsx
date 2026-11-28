import { forwardRef, useId } from 'react'
import { STANDING } from '../copy.js'
import { plainNames } from '../format.js'
import Excerpt from './Excerpt.jsx'
import OfficialLinks from './OfficialLinks.jsx'
import Stages from './Stages.jsx'

const ResultCard = forwardRef(function ResultCard({ record }, headingRef) {
  const id = useId()
  return (
    <article className="res" aria-labelledby={id}>
      <p className="kind">{record.kind === 'added' ? 'Добавено между двете гласувания' : 'Параграф във внесения законопроект'}</p>
      <h3 id={id} ref={headingRef} tabIndex={-1}>{record.law}</h3>
      <p className="summary">
        Променя се {record.par ? `с § ${record.par} ` : ''}от „{record.title}“, № {record.sign}.
      </p>
      {record.proposers && <p className="meta"><b>Предложение, подписано от:</b> {plainNames(record.proposers)}</p>}
      <Stages record={record} />
      <Excerpt record={record} />
      <OfficialLinks links={record.links} />
      {record.sha256 && (
        <details className="proof">
          <summary>Отпечатък на файла (SHA-256)</summary>
          <p className="meta">Сравни го с отпечатъка на файла, който изтеглиш от Народното събрание.</p>
          <code>{record.file}<br />{record.sha256}</code>
        </details>
      )}
      <p className="standing">{STANDING}</p>
    </article>
  )
})

export default ResultCard
