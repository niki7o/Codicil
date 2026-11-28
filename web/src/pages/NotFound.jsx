import { Link } from '../router.jsx'

export default function NotFound() {
  return (
    <div className="wrap"><div className="read page-head">
      <h1 tabIndex={-1}>Няма такава страница</h1>
      <p className="lead">Адресът може да е сгрешен или законопроектът да няма доклад за второ гласуване.</p>
      <p className="actions"><Link className="btn btn--primary" to="/signali">Към сигналите</Link><Link className="btn" to="/">Начална страница</Link></p>
    </div></div>
  )
}
