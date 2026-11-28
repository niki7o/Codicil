import { Link } from '../router.jsx'

export default function NotFound() {
  return (
    <section className="wrap page-head">
      <h1 className="page-title" tabIndex={-1}>Тази страница не съществува</h1>
      <p>Може адресът да е въведен грешно.</p>
      <p><Link to="/">Към началната страница</Link> · <Link to="/search">Към търсенето</Link></p>
    </section>
  )
}
