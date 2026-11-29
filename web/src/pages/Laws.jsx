import { useState } from 'react'
import { useSignals } from '../aidata.js'
import { Link } from '../router.jsx'
import { safe } from '../safe.js'
import { Actions, Icon } from '../ui.jsx'

const TR = { а: 'a', б: 'b', в: 'v', г: 'g', д: 'd', е: 'e', ж: 'zh', з: 'z', и: 'i', й: 'y', к: 'k', л: 'l', м: 'm', н: 'n', о: 'o', п: 'p', р: 'r', с: 's', т: 't', у: 'u', ф: 'f', х: 'h', ц: 'ts', ч: 'ch', ш: 'sh', щ: 'sht', ъ: 'a', ь: 'y', ю: 'yu', я: 'ya' }
const slug = (s) => s.toLowerCase().split('').map((c) => TR[c] ?? c).join('').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '')

function LawRow({ law, n }) {
  // the full address: an RSS program cannot use a path without the site name
  const url = `${window.location.origin}/api/feed/${slug(law)}.xml`
  return (
    <li className="row law-row">
      <h3 className="row-title">{law}</h3>
      <Link to={`/signali?law=${encodeURIComponent(law)}`}>{n} {n === 1 ? 'сигнал' : 'сигнала'}</Link>
      <div className="feed">
        <a className="feed-link" href={safe(url.slice(window.location.origin.length))}><Icon name="rss" />RSS лента<span className="vh"> за {law}</span></a>
        <Actions cite={url} copyLabel="Копирай RSS адреса" print={false} doneText="Адресът е копиран."
          failText="Копирането не сработи. Натиснете с десен бутон върху „RSS лента“ и копирайте адреса на връзката." />
      </div>
    </li>
  )
}

export default function Laws() {
  const [q, setQ] = useState(() => new URLSearchParams(window.location.search).get('q') ?? '')
  const state = useSignals()
  const BY = {}
  ;(state.d?.signals || []).forEach((s) => (s.laws || [s.law]).forEach((l) => { BY[l] = (BY[l] || 0) + 1 }))
  const LAWS = Object.keys(BY).sort((a, b) => a.localeCompare(b, 'bg'))
  const list = LAWS.filter((l) => !q.trim() || l.toLowerCase().includes(q.trim().toLowerCase()))
  return (
    <div className="wrap"><div className="read">
      <div className="page-head">
        <h1 tabIndex={-1}>Следете закон</h1>
        <p className="lead">Изберете закон и вземете адреса на абонамента. Новите сигнали за него ще идват при вас, без регистрация и без имейл.</p>
      </div>
      <details className="no-print">
        <summary>Какво е RSS и как се използва</summary>
        <div className="body"><p>RSS е отворен формат за абонамент. Копирайте адреса на закона и го добавете в програма за четене на новини: например Thunderbird, Outlook или приложение за RSS на телефона. Програмата сама проверява за нови сигнали. Не събираме данни за абонатите.</p></div>
      </details>
      <form className="lawsearch" role="search" aria-label="Търсене на закон" onSubmit={(e) => e.preventDefault()}>
        <div className="field"><label htmlFor="lq">Име на закон</label><input className="input" id="lq" type="search" autoComplete="off" value={q} onChange={(e) => setQ(e.target.value)} /></div>
      </form>
      <p className="small muted" aria-live="polite">{list.length} {list.length === 1 ? 'закон' : 'закона'} със сигнали.</p>
      {list.length > 0
        ? <ol className="rows">{list.map((l) => <LawRow key={l} law={l} n={BY[l]} />)}</ol>
        : <div className="msg"><h3>Няма закон с „{q.trim()}“ в името</h3><p>Опитайте с една дума от името, например „осигуряване“. Тук са само законите, по които има сигнали.</p></div>}
    </div></div>
  )
}
