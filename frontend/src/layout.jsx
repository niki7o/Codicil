import { D } from './ui.jsx'
import { Link } from './router.jsx'
import { S } from './strings.js'

const MOCK_PAGES = [
  ['/', 'Начало'], ['/signali', 'Сигнали'], [`/zakonoproekt/${D.bill.sign}`, 'Законопроект'], [`/signal/${D.bill.sign}-p102`, 'Един сигнал'],
  ['/zakoni', 'Закони'], ['/kak-raboti', 'Как работи'], ['/sastoyaniya', 'Състояния'], ['/nyama', 'Няма такава страница'],
]

function MockBar({ path }) {
  return (
    <div className="mockbar no-print">
      <div className="wrap">
        <strong>{S.mockTitle}.</strong><span>{S.mockNote}</span>
        <nav aria-label="Екрани в макета">
          {MOCK_PAGES.map(([to, t]) => <Link key={to} to={to} aria-current={to === path ? 'page' : undefined}>{t}</Link>)}
        </nav>
      </div>
    </div>
  )
}

function BrandMark() {
  return (
    <svg className="brand-mark" viewBox="0 0 64 64" aria-hidden="true" focusable="false">
      <rect x="7" y="5" width="32" height="44" rx="3.5" fill="none" stroke="var(--rule-2)" strokeWidth="2.5" />
      <rect x="15" y="13" width="32" height="46" rx="3.5" fill="var(--ink)" />
      <g fill="var(--sheet)">
        <rect x="20" y="20" width="21" height="3" rx="1" /><rect x="20" y="27" width="17" height="3" rx="1" />
        <rect x="20" y="41" width="19" height="3" rx="1" /><rect x="20" y="48" width="13" height="3" rx="1" />
      </g>
      <rect x="20" y="33.5" width="38" height="4.5" rx="1" fill="var(--pen)" />
    </svg>
  )
}

export function Header({ path }) {
  return (
    <>
      <MockBar path={path} />
      <header className="site-head">
        <div className="wrap">
          <Link className="brand" to="/"><BrandMark /><b>{S.brand}</b></Link>
          <nav className="site-nav" aria-label="Основна навигация">
            <ul>
              {S.nav.map(([to, t]) => <li key={to}><Link to={to} aria-current={path === to ? 'page' : undefined}>{t}</Link></li>)}
            </ul>
          </nav>
          <span className="head-date datadate">{S.dataDate} {D.dataDate}</span>
        </div>
      </header>
    </>
  )
}

export function Footer() {
  return (
    <footer className="site-foot">
      <div className="wrap">
        <div>
          <h2>Данни</h2>
          <p><span className="datadate">{S.dataDate} {D.dataDate}</span></p>
          <p>Публични документи на Народното събрание: законопроекти, доклади на комисиите, стенограми; Държавен вестник.</p>
        </div>
        <div>
          <h2>Източници</h2>
          <ul><li><a href="https://www.parliament.bg/">parliament.bg</a></li><li><a href="https://dv.parliament.bg/">dv.parliament.bg</a></li></ul>
        </div>
        <div>
          <h2>За проекта</h2>
          <ul>
            <li><Link to="/kak-raboti">Как работи и какво не твърдим</Link></li>
            <li><Link to="/kak-raboti#dostapnost">Декларация за достъпност</Link></li>
            <li><a href="https://github.com/niki7o/Stowaway">Хранилище с отворен код</a>, лиценз MIT</li>
          </ul>
        </div>
      </div>
    </footer>
  )
}
