import { useState } from 'react'
import { Link } from '../router.jsx'
import { S } from '../strings.js'
import { D, SignalRow } from '../ui.jsx'

const LABEL = { q: 'търсене', type: 'вид', law: 'закон', status: 'статус' }
const STATUS = { adopted_plenary: 'прието в пленарна зала', proposal: 'подкрепено от комисията, гласуването не е проверено' }
const LAWS = [...new Set(D.signals.map((s) => s.law))].sort((a, b) => a.localeCompare(b, 'bg'))
const EMPTY = { q: '', type: '', law: '', status: '' }

const match = (s, f) => {
  const q = f.q.trim().toLowerCase()
  return (!q || `${s.bill} ${s.law} ${s.billTitle}`.toLowerCase().includes(q))
    && (!f.type || s.type === f.type) && (!f.law || s.law === f.law)
    && (!f.status || (f.status === 'adopted_plenary' ? s.status === f.status : s.status !== 'adopted_plenary'))
}
const plural = (n) => `${n} ${n === 1 ? 'сигнал' : 'сигнала'}`

export default function Signals() {
  const [f, setF] = useState(() => {
    const p = new URLSearchParams(window.location.search)
    return { q: p.get('q') ?? '', type: p.get('type') ?? '', law: p.get('law') ?? '', status: p.get('status') ?? '' }
  })
  const set = (k) => (e) => setF({ ...f, [k]: e.target.value })
  const rows = D.signals.filter((s) => match(s, f))
  const shown = { q: f.q.trim() && `„${f.q.trim()}“`, type: S.type[f.type], law: f.law, status: STATUS[f.status] }
  const active = Object.keys(EMPTY).filter((k) => f[k])
  // which single filter, if removed, brings results back
  const back = active.map((k) => [k, D.signals.filter((s) => match(s, { ...f, [k]: '' })).length]).filter(([, c]) => c > 0)
  const clear = () => setF(EMPTY)

  return (
    <div className="wrap"><div className="read">
      <div className="page-head">
        <h1 tabIndex={-1}>Сигнали за проверка</h1>
        <p className="lead">Промени между първо и второ четене, които човек трябва да прочете. Всеки ред води към цитата и документа.</p>
        <p className="datadate">{S.dataDate} {D.dataDate}</p>
      </div>

      <form className="filters" role="search" aria-label="Филтри на сигналите" onSubmit={(e) => e.preventDefault()}>
        <div className="field f-search">
          <label htmlFor="q">Търсене</label>
          <span className="hint" id="q-hint">Номер на законопроект (напр. 52-602-01-29) или име на закон</span>
          <input className="input" id="q" type="search" autoComplete="off" aria-describedby="q-hint" value={f.q} onChange={set('q')} />
        </div>
        <div className="field">
          <label htmlFor="t">Вид сигнал</label>
          <select className="select" id="t" value={f.type} onChange={set('type')}>
            <option value="">Всички</option>
            {Object.entries(S.type).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
          </select>
        </div>
        <div className="field">
          <label htmlFor="l">Закон</label>
          <select className="select" id="l" value={f.law} onChange={set('law')}>
            <option value="">Всички</option>
            {LAWS.map((l) => <option key={l}>{l}</option>)}
          </select>
        </div>
        <div className="field">
          <label htmlFor="s">Статус</label>
          <select className="select" id="s" value={f.status} onChange={set('status')}>
            <option value="">Всички</option>
            {Object.entries(STATUS).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
          </select>
        </div>
      </form>

      <div className="activebar">
        <p aria-live="polite">{rows.length ? <>Намерени са <strong>{rows.length}</strong> {rows.length === 1 ? 'сигнал' : 'сигнала'}.</> : 'Няма намерени сигнали.'}</p>
        <p>Подредени по дата на доклада, най-новите първо.</p>
      </div>
      {active.length > 0 && (
        <p className="small">
          Филтри: {active.map((k) => `${LABEL[k]} ${shown[k]}`).join('; ')}. <button type="button" className="linkbtn" onClick={clear}>изчисти</button>
        </p>
      )}

      {rows.length > 0 ? (
        <>
          <ol className="rows">{rows.map((s) => <SignalRow key={s.id} s={s} />)}</ol>
          <nav className="pager" aria-label="Страници">
            <span className="off">Страница 1 от 1</span>
            <ol><li><span className="cur" aria-current="page">1</span></li></ol>
            <span className="off">Следваща</span>
          </nav>
        </>
      ) : (
        <div className="msg">
          <h3>Няма сигнали с тези филтри</h3>
          {back.length > 0 && <p>{back.map(([k, c]) => `Без филтъра „${LABEL[k]}: ${shown[k]}“ има ${plural(c)}.`).join(' ')}</p>}
          <p><button type="button" className="linkbtn" onClick={clear}>Изчистете всички филтри</button> или вижте <Link to="/zakoni">законите със сигнали</Link>.</p>
        </div>
      )}
      <p className="standing">{S.standing}</p>
    </div></div>
  )
}
