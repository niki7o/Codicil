import { Link } from '../router.jsx'

export default function NotFound() {
  return (
    <section className="wrap">
      <h1 className="page-title">Няма такава страница</h1>
      <p><Link to="/">Към началото</Link></p>
    </section>
  )
}
