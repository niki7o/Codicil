import { Link } from '../router.jsx'
import Change from './Change.jsx'
import VoteBars from './VoteBars.jsx'

export default function SummaryCard({ example }) {
  const { summary, change, id } = example
  return (
    <article className="card">
      <div className="top"><b>{summary.kicker}</b><span>{summary.date}</span></div>
      <h3>{summary.heading}</h3>
      {summary.vote ? <VoteBars vote={summary.vote} /> : <Change change={{ before: change.before, after: change.after }} />}
      <p>{summary.text}</p>
      <Link className="more" to={`/examples#${id}`}>Виж сигнала и източниците →</Link>
    </article>
  )
}
