import { navigate } from '../router.jsx'
import { searchPath } from './SearchForm.jsx'

// The how-to-use guide: each step shows a small, non-interactive copy of the real element it explains.
// The previews are hidden from screen readers; the step text says the same in words.
export const LEGEND = [
  ['done', '✓', 'Да, стигнал е до този етап'],
  ['todo', '', 'Още не'],
  ['unknown', '?', 'Не сме го проверили'],
]

export function Legend() {
  return (
    <ul className="legend-list">
      {LEGEND.map(([state, mark, text]) => (
        <li key={state} className={state}><span className="mark" aria-hidden="true">{mark}</span>{text}</li>
      ))}
    </ul>
  )
}

export default function HowToUse({ headingLevel = 2, withTry = true }) {
  const Heading = `h${headingLevel}`
  const Step = `h${headingLevel + 1}`
  return (
    <section className="howto" aria-labelledby="howto-title">
      <Heading id="howto-title" tabIndex={-1}>Как се използва Codicil</Heading>
      <ol className="howto-steps">
        <li>
          <Step>Напиши закона, който те интересува</Step>
          <p>Например „Кодекс на труда“. Стига и част от името. Под полето има често търсени закони.</p>
          <div className="preview" aria-hidden="true">
            <span className="pv-field">Кодекс на труда</span><span className="pv-button">Търси</span>
          </div>
        </li>
        <li>
          <Step>Виж докъде е стигнала промяната</Step>
          <p>Всеки резултат показва етапите на законопроекта. Знаците означават:</p>
          <Legend />
        </li>
        <li>
          <Step>Прочети самия текст</Step>
          <p>Показваме параграфа, който променя закона. Знакът (…) заменя дългия списък с предишни промени на закона.</p>
          <div className="preview pv-quote" aria-hidden="true">§ 12. В Кодекса на труда (…) се правят следните изменения…</div>
        </li>
        <li>
          <Step>Провери в оригинала и действай</Step>
          <p>Връзките със стрелка ↗ водят към документа в Народното събрание и се отварят в нов раздел. В примерите можеш да копираш фактите и източниците и да добавиш своята позиция.</p>
          <div className="preview" aria-hidden="true">
            <span className="pv-link">Текст на законопроекта ↗</span><span className="pv-copy">Копирай фактите и източниците</span>
          </div>
        </li>
      </ol>
      {withTry && (
        <button type="button" className="btn" onClick={() => navigate(searchPath('Закон за хазарта', 'all'))}>
          Пробвай с пример: Закон за хазарта
        </button>
      )}
    </section>
  )
}
