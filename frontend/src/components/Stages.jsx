import { SNAPSHOT_DATE, bgDate, gazetteIssue } from '../format.js'

const ORDER = ['submitted', 'first_vote_passed', 'second_vote_passed', 'promulgated']
const STATE_TEXT = { done: 'Да', todo: `Още не (към ${SNAPSHOT_DATE})`, unknown: 'Не е проверено' }
const MARK = { done: '✓', todo: '', unknown: '?' }

// A detail that starts a new sentence follows a full stop; a short one follows a comma.
const joinDetail = (detail) => (!detail ? '' : /^[А-ЯA-Z]/.test(detail) ? `. ${detail}` : `, ${detail}`)

export function stagesFor(record) {
  const reached = ORDER.indexOf(record.stage)
  if (record.kind === 'added') {
    const vote = record.vote
    return {
      steps: [
        ['Законопроектът е внесен', 'done', `на ${bgDate(record.date)}`],
        ['Промяната е предложена след първото гласуване', 'done'],
        ['Комисията я подкрепя', 'done'],
        ['Приета в пленарна зала', record.plenary === 'adopted_plenary' ? 'done' : 'unknown',
          vote ? `${vote.for} за, ${vote.against} против, ${vote.abstained} въздържали се${record.blockVote ? '. Блоково гласуване: резултатът е за няколко текста заедно' : ''}` : ''],
        ['В „Държавен вестник“', 'unknown',
          record.stage === 'promulgated' ? `Законът е обнародван (${gazetteIssue(record.dv)}). Дали тази промяна е в обнародвания текст, не сме проверили.` : ''],
      ],
      note: '',
    }
  }
  return {
    steps: [
      ['Внесен в Народното събрание', 'done', `на ${bgDate(record.date)}`],
      ['Приет на първо гласуване', reached >= 1 ? 'done' : 'todo'],
      ['Приет на второ гласуване', reached >= 2 ? 'done' : 'todo'],
      ['Обнародван в „Държавен вестник“', reached >= 3 ? 'done' : 'todo', reached >= 3 ? gazetteIssue(record.dv) : ''],
    ],
    note: 'Етапите са на целия законопроект. Дали този параграф е останал същият в приетия текст, не сме проверили.',
  }
}

export default function Stages({ record }) {
  const { steps, note } = stagesFor(record)
  return (
    <div className="stages-wrap">
      <p className="stages-label">Докъде е стигнал:</p>
      <ol className="stages">
        {steps.map(([label, state, detail]) => (
          <li key={label} className={state}>
            <span className="mark" aria-hidden="true">{MARK[state]}</span>
            <span className="step-text">
              <span className="step-name">{label}</span>
              <span className="step-state">{STATE_TEXT[state]}{joinDetail(detail)}</span>
            </span>
          </li>
        ))}
      </ol>
      {note && <p className="meta">{note}</p>}
    </div>
  )
}
