import { useState } from 'react'
import { fd, sourceNote, useSignals } from '../aidata.js'
import { Link } from '../router.jsx'
import { S } from '../strings.js'
import { SignalRow } from '../ui.jsx'

const LABEL = { q: 'търсене', type: 'вид', law: 'закон', status: 'статус', ns: 'събрание' }
const STATUS = { adopted_plenary: 'прието в пленарна зала', proposal: 'подкрепено от комисията, гласуването не е проверено' }
const EMPTY = { q: '', type: '', law: '', status: '', ns: '' }
const PER = 25
const HIGH = ['law', 'passenger']   // "Важни": another law changed (between readings, or already in the submitted bill)

const match = (s, f) => {
  const q = f.q.trim().toLowerCase()
  return (!q || `${s.bill} ${s.law} ${s.billTitle}`.toLowerCase().includes(q))
    && (!f.type || (f.type === 'high' ? HIGH.includes(s.type) : s.type === f.type)) && (!f.law || (s.laws || [s.law]).includes(f.law))
    && (!f.ns || s.bill.startsWith(`${f.ns}-`))
    && (!f.status || (f.status === 'adopted_plenary' ? s.status === f.status : s.status !== 'adopted_plenary'))
}
const plural = (n) => `${n} ${n === 1 ? 'сигнал' : 'сигнала'}`

export default function Signals() {
  const state = useSignals()
  const [f, setF] = useState(() => {
    const p = new URLSearchParams(window.location.search)
    return { q: p.get('q') ?? '', type: p.get('type') ?? (p.get('law') || p.get('q') ? '' : 'high'), law: p.get('law') ?? '', status: p.get('status') ?? '', ns: p.get('ns') ?? '' }
  })
  const all = state.d?.signals || []
  const LAWS = [...new Set(all.flatMap((s) => s.laws || [s.law]))].sort((a, b) => a.localeCompare(b, 'bg'))
  const [pgState, setPg] = useState(1)
  const set = (k) => (e) => { setF({ ...f, [k]: e.target.value }); setPg(1) }
  const rows = all.filter((s) => match(s, f))
  const pages = Math.max(1, Math.ceil(rows.length / PER)), pg = Math.min(pgState, pages)
  // changing the page starts the reader at the top, not at the pager at the bottom of the old page
  const goTo = (n) => {
    setPg(n)
    const smooth = !window.matchMedia('(prefers-reduced-motion: reduce)').matches
    window.scrollTo({ top: 0, behavior: smooth ? 'smooth' : 'auto' })
  }
  const shown = { q: f.q.trim() && `„${f.q.trim()}“`, type: f.type === 'high' ? 'важни' : S.type[f.type], law: f.law, status: STATUS[f.status], ns: f.ns && `${f.ns}-о` }
  const active = Object.keys(EMPTY).filter((k) => f[k])
  // which single filter, if removed, brings results back
  const back = active.map((k) => [k, all.filter((s) => match(s, { ...f, [k]: '' })).length]).filter(([, c]) => c > 0)
  const clear = () => setF(EMPTY)
  if (state.status === 'loading') return <div className="wrap"><div className="read"><p aria-live="polite">Зареждане на сигналите…</p></div></div>
  if (state.status === 'error') return <div className="wrap"><div className="read"><div className="msg"><h3>Сигналите не могат да се заредят</h3><p>Нито сървърът, нито запазеното копие отговарят.</p></div></div></div>

  return (
    <div className="wrap"><div className="read">
      <div className="page-head">
        <h1 tabIndex={-1}>Сигнали за проверка</h1>
        <p className="lead">Промени между първо и второ четене, които човек трябва да прочете. Всеки ред води към цитата и документа.</p>
        <p className="datadate">{S.dataDate} {fd(state.d.generated)} · {sourceNote(state.d)} · {all.length} сигнала от всички видове: {all.filter((s) => s.bill.startsWith('52-')).length} от 52-рото и {all.filter((s) => s.bill.startsWith('51-')).length} от 51-вото Народно събрание</p>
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
            <option value="high">Важни: изменя друг закон</option>
            <option value="">Всички видове</option>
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
          <label htmlFor="ns">Народно събрание</label>
          <select className="select" id="ns" value={f.ns} onChange={set('ns')}>
            <option value="">Всички</option>
            <option value="52">52-ро</option>
            <option value="51">51-во</option>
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
          <ol className="rows">{rows.slice((pg - 1) * PER, pg * PER).map((s) => <SignalRow key={s.id} s={s} />)}</ol>
          <nav className="pager" aria-label="Страници">
            {pg > 1 ? <button type="button" className="linkbtn" onClick={() => goTo(pg - 1)}>Предишна</button> : <span className="off">Предишна</span>}
            <span>Страница {pg} от {pages}</span>
            {pg < pages ? <button type="button" className="linkbtn" onClick={() => goTo(pg + 1)}>Следваща</button> : <span className="off">Следваща</span>}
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
