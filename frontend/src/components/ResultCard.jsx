import { bgDate } from '../format.js'
import OfficialLinks from './OfficialLinks.jsx'

export default function ResultCard({ record, standing }) {
  return (
    <article className="res">
      <div className="side">
        <b>{record.par ? `§ ${record.par}` : 'добавка'}</b>
        <div>{record.sign}</div>
        <div>законопроект от {bgDate(record.date)}</div>
      </div>
      <div>
        <h3>{record.law}</h3>
        <p className="meta">чрез: {record.title} · (…) = пропуснат списък с броеве на „Държавен вестник“</p>
        <blockquote>{record.quote}</blockquote>
        {record.truncated && <p className="meta">Откъсът е съкратен. Пълният параграф е в оригинала.</p>}
        {record.file?.endsWith('.rtf') && (
          <p className="meta">При извличане от RTF номерата на точките може да липсват. Сравни с оригинала.</p>
        )}
        {record.partial && <p className="meta">Самата промяна не е в извлечения откъс. Прочети я в оригинала.</p>}
        <p><span className="flag">Автоматичен сигнал – непроверен</span><span className="meta">{record.status}</span></p>
        <p className="meta"><OfficialLinks links={record.links} /></p>
        {record.sha256 && (
          <details className="proof">
            <summary>Отпечатък на файла (SHA-256)</summary>
            <code>{record.file} · {record.sha256}</code>
          </details>
        )}
        <p className="meta">{standing}</p>
      </div>
    </article>
  )
}
