import { Link } from '../router.jsx'

export const PAGES = [
  ['/', 'Начало'],
  ['/search', 'Търси закон'],
  ['/examples', 'Примери'],
  ['/how', 'Как работи'],
  ['/limits', 'Ограничения'],
]

export default function Header({ path }) {
  return (
    <header>
      <div className="wrap bar">
        <Link className="logo" to="/">Trace<i>.</i></Link>
        <nav aria-label="Основна навигация">
          {PAGES.map(([to, label]) => (
            <Link key={to} to={to} aria-current={path === to ? 'page' : undefined}>{label}</Link>
          ))}
        </nav>
      </div>
    </header>
  )
}
