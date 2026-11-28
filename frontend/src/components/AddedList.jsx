import { bgDate, isPassed } from '../format.js'
import OfficialLinks from './OfficialLinks.jsx'

export default function AddedList({ records }) {
  return (
    <div className="list">
      <div className="legend">
        <span><span className="dot on" /> подкрепено от комисията</span>
        <span><span className="dot on" /><span className="dot on" /> и прието в пленарна зала</span>
        <span>В сила: не е проверявано тук</span>
      </div>
      {records.map((record) => (
        <div className="item" key={`${record.sign}-${record.par}-${record.law}`}>
          <div>
            <p className="name">{record.law}{record.par && ` · § ${record.par}`}</p>
            <p className="meta">чрез № {record.sign}, внесен на {bgDate(record.date)} · {record.title}</p>
            <p className="meta">{record.status.replace('Добавка между четенията. ', '')}</p>
            <details>
              <summary>Цитат и източници</summary>
              <blockquote>{record.quote}</blockquote>
              <p><OfficialLinks links={record.links} /></p>
            </details>
          </div>
          <div className="track" role="img"
            aria-label={isPassed(record) ? 'Подкрепено от комисията и прието в пленарна зала' : 'Подкрепено от комисията'}>
            <span className="dot on" /><span className={isPassed(record) ? 'dot on' : 'dot'} />
          </div>
        </div>
      ))}
    </div>
  )
}
