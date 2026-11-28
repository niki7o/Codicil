import { Link } from '../router.jsx'

export const PAGES = [
  ['/', 'Начало'],
  ['/search', 'Търсене'],
  ['/examples', 'Примери'],
  ['/guide', 'Как да четем резултата'],
]

export default function Header({ path }) {
  return (
    <header>
      <div className="wrap bar">
        <Link className="logo" to="/" aria-label="Codicil, към началната страница">Codicil<i aria-hidden="true">.</i></Link>
        <nav aria-label="Основно меню">
          <ul>
            {PAGES.map(([to, label]) => (
              <li key={to}><Link to={to} aria-current={path === to ? 'page' : undefined}>{label}</Link></li>
            ))}
          </ul>
        </nav>
      </div>
    </header>
  )
}
