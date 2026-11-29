import { safe } from '../safe.js'
// High-level changes confirmed by the AI: the committee's text changes another law (found by code, confirmed by
// the AI with a verbatim quote). Data: GET /api/ai-changes (backend/main.py); if the API is not running, the copy
// saved with the build (public/data/ai_changes.json, written by pipeline/ai_changes.py).
import { useEffect, useState } from 'react'
import { S } from '../strings.js'
import { Link } from '../router.jsx'
import { Chip, Nums, StatusText, obj } from '../ui.jsx'
import { DetectorChips, unitId } from './BillAi.jsx'

async function load() {
  for (const [url, source] of [['/api/ai-changes', 'api'], ['/data/ai_changes.json', 'saved']]) {
    try {
      const r = await fetch(url, { headers: { Accept: 'application/json' } })
      if (r.ok && (r.headers.get('content-type') || '').includes('json')) return { ...(await r.json()), source }
    } catch { /* try the next source */ }
  }
  throw new Error('no data')
}

const fd = (d) => (d ? d.split('-').reverse().join('.') : '')
const lawList = (laws) => laws.map(obj).join(' и ')

function What({ c }) {
  if (c.kind === 'new') return <>Между първо и второ четене комисията предлага {c.label.startsWith('нов') ? c.label : `нов ${c.label}`}, който изменя {lawList(c.laws)}.</>
  return <>Комисията предлага нова редакция на {c.label}, с която се изменя и {lawList(c.laws)}.</>
}

function Change({ c }) {
  return (
    <li className="row" id={c.id}>
      <div className="row-title"><h3><Link to={`/zakonoproekt/${c.bill}#${unitId(c)}`}>{c.label} · {c.laws.join(', ')}</Link></h3></div>
      <div className="chips">
        <Chip text={S.type.law} kind="chip--flag" icon="law" />
        <Chip text={S.status.committee} kind="chip--proposal" icon="dash" />
        <DetectorChips c={c} />
      </div>
      <p className="row-what"><What c={c} /></p>
      {c.linked && <p className="row-note">{c.linked}</p>}
      {c.quote && (
        <>
          <p className="quote-cap"><b>Цитат от текста на комисията</b><a href={safe(c.reportUrl)}>{S.report} от {fd(c.reportDate)}</a></p>
          <blockquote className="quote"><p><Nums t={c.quote.length > 600 ? `${c.quote.slice(0, 600)}…` : c.quote} /></p></blockquote>
        </>
      )}
      {c.summary && (
        <div className="msg msg--dashed ai-sum">
          <p className="label-line"><Chip text="AI" kind="chip--quiet" /><span>AI резюме — провери в оригинала</span></p>
          <p><Nums t={c.summary} /></p>
        </div>
      )}
      {c.proposers.length > 0 && <p className="row-note">{c.proposers.map((p) => `${S.proposedBy} ${p.who}.`).join(' ')}</p>}
      <p className="row-note">
        <StatusText s={{ ...c, type: 'law' }} />
      </p>
      <p className="row-bill">
        {c.billTitle} · {c.billUrl ? <a href={safe(c.billUrl)} className="mono">{c.bill}</a> : <span className="mono">{c.bill}</span>}
        {' · '}<a href={safe(c.reportUrl)}>{S.report} от {fd(c.reportDate)}</a>
      </p>
    </li>
  )
}

export default function AiChanges() {
  const [state, setState] = useState({ status: 'loading' })
  const [q, setQ] = useState('')
  useEffect(() => {
    let live = true
    load().then((d) => live && setState({ status: 'ok', d })).catch(() => live && setState({ status: 'error' }))
    return () => { live = false }
  }, [])

  const d = state.d
  const query = q.trim().toLowerCase()
  const rows = d ? d.items.filter((c) => !query || `${c.bill} ${c.billTitle} ${c.laws.join(' ')}`.toLowerCase().includes(query)) : []

  return (
    <div className="wrap"><div className="read">
      <div className="page-head">
        <h1 tabIndex={-1}>Изменения на други закони, с проверен цитат</h1>
        <p className="lead">Само сигналите от най-високо ниво: между първо и второ четене текстът на комисията изменя друг закон. Търсят я два независими начина: кодът (по формата на изменящия текст) и AI, който чете целия законопроект. Показва се само промяна с цитат, сверен дума по дума в документа. При всяка пише кой я е открил: кодът, AI при четене на целия законопроект или и двете. „Открита от кода“ не значи, че AI я е намерил самостоятелно. Преработките на самия закон не са тук.</p>
        {d && <p className="datadate">{S.dataDate} {fd(d.generated.slice(0, 10))} · {d.source === 'api' ? 'от сървъра' : 'запазено копие на данните'}</p>}
      </div>

      {state.status === 'loading' && <p aria-live="polite">Зареждане…</p>}
      {state.status === 'error' && (
        <div className="msg"><h3>Данните не могат да се заредят</h3><p>Нито сървърът, нито запазеното копие отговарят. Опитайте отново по-късно.</p></div>
      )}

      {d && (
        <>
          <form className="filters" role="search" aria-label="Търсене в промените" onSubmit={(e) => e.preventDefault()}>
            <div className="field f-search">
              <label htmlFor="aiq">Търсене</label>
              <span className="hint" id="aiq-hint">Номер на законопроект или име на закон</span>
              <input className="input" id="aiq" type="search" autoComplete="off" aria-describedby="aiq-hint" value={q} onChange={(e) => setQ(e.target.value)} />
            </div>
          </form>
          <div className="activebar">
            <p aria-live="polite">{rows.length ? <>Показани са <strong>{rows.length}</strong> от {d.items.length} промени.</> : 'Няма намерени промени.'}</p>
            <p>Подредени по дата на доклада, най-новите първо.</p>
          </div>
          <p className="summary-counts">
            <span>отговори на AI: <b>{d.counts.aiAnswers}</b></span>
            <span>потвърдени промени в друг закон: <b>{d.counts.confirmedOtherLaw}</b></span>
            {d.counts.unverifiable > 0 && <span>не може да се провери напълно: <b>{d.counts.unverifiable}</b></span>}
          </p>
          {d.counts.hiddenUnverifiable > 0 && (
            <p className="small muted">
              Не са показани още {d.counts.hiddenUnverifiable} промени в общи законопроекти: не всички обединени законопроекти
              са прочетени, затова не може да се провери дали законът не се изменя още при първо гласуване.
            </p>
          )}
          {rows.length > 0 && <ol className="rows">{rows.map((c) => <Change key={c.id} c={c} />)}</ol>}
        </>
      )}
      <p className="standing">{S.standing}</p>
    </div></div>
  )
}
