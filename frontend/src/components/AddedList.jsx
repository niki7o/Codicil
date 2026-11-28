import { bgDate, definite, plainNames } from '../format.js'
import Excerpt from './Excerpt.jsx'
import OfficialLinks from './OfficialLinks.jsx'

export default function AddedList({ records }) {
  return (
    <ul className="list">
      {records.map((record) => (
        <li className="item" key={`${record.sign}-${record.par}-${record.law}`}>
          <h3 className="name">Промяна на {definite(record.law)}{record.par && `, § ${record.par}`}</h3>
          <p className="meta">Добавена в „{record.title}“, № {record.sign}, внесен на {bgDate(record.date)}</p>
          <p className="meta"><b>Предложение, подписано от:</b> {plainNames(record.proposers)}</p>
          <p className="badges">
            <span className="badge-ok">Подкрепена от комисията</span>
            {record.plenary === 'adopted_plenary' && (
              <span className="badge-ok">Приета в пленарна зала{record.blockVote ? ' (блоково)' : ''}</span>
            )}
          </p>
          <details>
            <summary>Цитат и източници</summary>
            <Excerpt record={record} />
            <OfficialLinks links={record.links} />
          </details>
        </li>
      ))}
    </ul>
  )
}
