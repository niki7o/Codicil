import { safe } from '../safe.js'
// A bill's high-level changes confirmed by the AI, each shown in full: the paragraph as submitted and as proposed by
// the committee, side by side, changed words highlighted, with the AI's short summary on top. Only the core signal
// is here (the committee's text changes another law); routine redrafting of the bill's own law is not.
import { useState } from 'react'
import { fd, sourceNote, useAi, useBillText, useSignals, useStatus } from '../aidata.js'
import { Link } from '../router.jsx'
import { S } from '../strings.js'
import { Aligned, Chip, Del, Ins, Nums, OpinionLine, SignalRow, SourceLine, StatusText, WordSide, lcs, obj } from '../ui.jsx'

const lawList = (laws) => laws.map(obj).join(' и ')
export const unitId = (c) => `ai-${c.id}`

function What({ c }) {
  if (c.kind === 'new') {
    const label = c.label.startsWith('нов') ? c.label : `нов ${c.label}`
    return <>Между първо и второ четене комисията предлага {label}, който изменя {lawList(c.laws)}. Във внесения текст няма такъв параграф.</>
  }
  return <>Комисията предлага нова редакция на {c.label}, с която се изменя и {lawList(c.laws)}. Във внесения текст на параграфа този закон не се изменя.</>
}

// ---------- full first-reading text vs full second-reading text (rows built by pipeline/fulltext.py) ----------
// Changed words come precomputed (pipeline/textnorm.py: judged on normalized words, so "3" vs "три" is not marked);
// the text shown is always the original. Older data without them falls back to a plain word comparison.
function Runs({ runs, mark }) {
  return runs.map(([t, changed], i) => {
    const text = <Nums t={t} />, sep = i ? ' ' : ''
    if (!changed) return <span key={i}>{sep}{text}</span>
    return <span key={i}>{sep}{mark === 'del' ? <Del>{text}</Del> : <Ins>{text}</Ins>}</span>
  })
}
function ChRow({ row, hl }) {
  const cls = `al-row al-ch${hl ? ' al-hl' : ''}${row.minor ? ' al-minor' : ''}`
  if (row.ls && row.rs) return <div className={cls}><div><Runs runs={row.ls} mark="del" /></div><div><Runs runs={row.rs} mark="ins" /></div></div>
  const ops = lcs(row.l.split(' '), row.r.split(' '))
  return <div className={cls}><div><WordSide ops={ops} keep="-" /></div><div><WordSide ops={ops} keep="+" /></div></div>
}
function Row({ row, hl }) {
  if (row.t === 'ch') return <ChRow row={row} hl={hl} />
  if (row.t === 'del') return <div className={`al-row al-ch${hl ? ' al-hl' : ''}`}><div><Del><Nums t={row.l} /></Del></div><div className="al-none">няма във второ четене</div></div>
  return <div className={`al-row al-ch${hl ? ' al-hl' : ''}`}><div className="al-none">няма във внесения текст</div><div><Ins><Nums t={row.r} /></Ins></div></div>
}
function EqRun({ lines }) {
  const [open, setOpen] = useState(false)
  if (lines.length <= 2 || open) return lines.map((t, i) => <div key={i} className="al-row al-eq"><div><Nums t={t} /></div><div><Nums t={t} /></div></div>)
  return <div className="al-fold"><button type="button" className="fold" aria-expanded="false" onClick={() => setOpen(true)}>… {lines.length} реда без промяна</button></div>
}
function SmallRun({ rows, minorOnly }) {
  const [open, setOpen] = useState(false)
  if (open) return <>{rows.map((r, i) => <Row key={i} row={r} />)}<div className="al-fold"><button type="button" className="fold" aria-expanded="true" onClick={() => setOpen(false)}>скрий</button></div></>
  const n = rows.length
  return (
    <div className="al-fold al-small">
      <button type="button" className="fold" aria-expanded="false" onClick={() => setOpen(true)}>
        … {n} {minorOnly ? (n === 1 ? 'ред само с преномериране или изписване' : 'реда само с преномериране или изписване') : (n === 1 ? 'по-малка промяна' : 'по-малки промени')} (покажи)
      </button>
    </div>
  )
}

function FullCompare({ report, byId, onlyImportant }) {
  const ai = (row) => (row.u != null ? report.units[row.u]?.ai : null)
  const blocks = []   // {eq} | {small: rows} | {hl: id, rows}
  for (const row of report.rows) {
    const id = row.t === 'eq' ? null : ai(row)
    const last = blocks[blocks.length - 1]
    if (row.t === 'eq') { blocks.push({ eq: row.lines }); continue }
    if (id && byId[id]) {
      if (last?.hl === id) last.rows.push(row); else blocks.push({ hl: id, rows: [row] })
      continue
    }
    const hide = row.minor || onlyImportant
    if (!hide) { blocks.push({ show: row }); continue }
    if (last?.small && last.minorOnly === !!(row.minor && !onlyImportant)) last.small.push(row)
    else blocks.push({ small: [row], minorOnly: !!(row.minor && !onlyImportant) })
  }
  const seen = new Set()
  return (
    <div className="aligned">
      <div className="al-row al-head" aria-hidden="true"><div>Първо четене: внесен текст</div><div>Второ четене: текст на комисията</div></div>
      {blocks.map((b, i) => {
        if (b.eq) return <EqRun key={i} lines={b.eq} />
        if (b.show) return <Row key={i} row={b.show} />
        if (b.small) return <SmallRun key={i} rows={b.small} minorOnly={b.minorOnly} />
        const first = !seen.has(b.hl); seen.add(b.hl)
        return (
          <div key={i} className="al-hl-block">
            {first && <div className="al-card"><AiUnit c={byId[b.hl]} compact /></div>}
            {b.rows.map((r, k) => <Row key={k} row={r} hl />)}
          </div>
        )
      })}
    </div>
  )
}

function WholeText({ reports, items }) {
  const [onlyImportant, setOnly] = useState(true)
  const byId = Object.fromEntries(items.map((c) => [c.id, c]))
  return (
    <>
      <div className="activebar">
        <label className="small"><input type="checkbox" checked={onlyImportant} onChange={(e) => setOnly(e.target.checked)} /> Само важните промени (останалите са свити)</label>
        <p className="legend"><span><del>зачеркнато</del> = няма във второ четене</span><span><ins>подчертано</ins> = добавено от комисията</span></p>
      </div>
      {reports.map((r) => (
        <div key={r.stan} className="whole">
          <SourceLine label={`Целият доклад за второ гласуване, № ${r.stan}: ${r.units.length} параграфа`} date={fd(r.date)} url={r.reportUrl} />
          {r.unparsed > 0 && <p className="small muted">{r.unparsed} реда от доклада не успяхме да разпределим по параграфи; вижте ги в оригинала.</p>}
          <FullCompare report={r} byId={byId} onlyImportant={onlyImportant} />
        </div>
      ))}
    </>
  )
}

// Who found the change: code (the amendment rule + whole-bill baseline), the AI on the paragraph, the AI reading the
// whole bill (its quote checked word for word by code). Agreement of two independent readings is the strongest signal.
export function DetectorChips({ c }) {
  const d = c.detectors || ['code', 'ai-paragraph']
  return (
    <>
      {c.agreement === 'both' && <Chip text="кодът и AI (целият текст) откриват промяната" kind="chip--quiet" icon="check" />}
      {c.agreement === 'code_only' && <Chip text={d.includes('ai-paragraph') ? 'открито от кода, AI потвърди параграфа' : 'открито от кода'} kind="chip--quiet" icon="check" />}
      {c.agreement === 'code_only' && c.scanned && <Chip text="AI не го откри при четене на целия текст" kind="chip--quiet" />}
      {c.agreement === 'ai_only' && <Chip text="открито от AI в целия текст; цитатът е проверен в документа" kind="chip--quiet" icon="check" />}
      {c.check === 'unverifiable' && <Chip text="не може да се провери спрямо всички обединени законопроекти" kind="chip--quiet" />}
      {c.linked && <Chip text={S.linked} kind="chip--quiet" />}
    </>
  )
}

function AiUnit({ c, compact }) {
  const id = unitId(c)
  return (
    <section className="unit unit--ai" id={id} aria-labelledby={`h-${id}`}>
      <div className="unit-head">
        <h3 id={`h-${id}`}>{c.label}<span className="law">{c.laws.join(', ')}</span></h3>
        <div className="chips">
          <Chip text={S.type.law} kind="chip--flag" icon="law" />
          <Chip text={S.status.committee} kind="chip--proposal" icon="dash" />
          <DetectorChips c={c} />
        </div>
      </div>
      <p className="what"><What c={c} /></p>
      {c.linked && <p className="row-note">{c.linked}</p>}

      {c.summary && (
        <div className="msg msg--dashed">
          <p className="label-line"><Chip text="AI" kind="chip--quiet" /><span>AI резюме — провери в оригинала</span></p>
          <p><Nums t={c.summary} /></p>
        </div>
      )}

      {!compact && (
        <div>
          <p className="legend"><span><del>зачеркнато</del> = изтрито от внесения текст</span><span><ins>подчертано</ins> = добавено от комисията</span></p>
          <Aligned billLines={c.billText} comLines={c.committeeText} />
          <SourceLine label={`Доклад за второ гласуване, № ${c.stan}`} date={fd(c.reportDate)} url={c.reportUrl} />
        </div>
      )}

      <dl className="facts">
        {c.proposers.length > 0 && <><dt>{S.proposedBy}</dt><dd>{c.proposers.map((p) => p.who).join('; ')}</dd></>}
        <dt>{S.statusL}</dt>
        <dd>
          <StatusText s={{ ...c, type: 'law' }} />
        </dd>
        {c.quote && <><dt>Цитат от текста на комисията, проверен дума по дума</dt><dd>„<Nums t={c.quote.length > 400 ? `${c.quote.slice(0, 400)}…` : c.quote} />“</dd></>}
      </dl>
    </section>
  )
}

// The section, for any bill page (also appended to the hand-checked page of 52-602-01-13).
// shownAbove: labels of paragraphs whose AI summary the page already shows (the hand-checked 52-602-01-13 page),
// so the same summary is not repeated here.
export function AiSection({ sign, heading = true, shownAbove = [] }) {
  const state = useAi('bill', sign)
  const text = useBillText(sign)
  if (state.status === 'loading' || text.status === 'loading') return <p aria-live="polite">Зареждане на сравнението…</p>
  if (state.status === 'error') return <div className="msg"><h3>Данните не могат да се заредят</h3><p>Нито сървърът, нито запазеното копие отговарят.</p></div>
  // a bill without a high-level change still gets the full comparison (every bill with a second-reading report)
  if (state.status === 'notfound' && text.status !== 'ok') return heading ? null : <div className="msg"><h3>Няма доклад за второ четене</h3><p>За този законопроект няма разчетен доклад на комисията за второ гласуване, затова няма сравнение между четенията. <Link to="/zakonoproekt">Законопроекти с важни промени</Link>.</p></div>
  const raw = state.status === 'ok' ? state.d : { count: 0, items: [], generated: text.d.generated, source: 'saved' }
  const d = { ...raw, items: raw.items.map((c) => (shownAbove.includes(c.label) ? { ...c, summary: null } : c)) }
  return (
    <section className="section" aria-labelledby="h-ai">
      <div className="section-head">
        <h2 id="h-ai">{d.count ? `${d.count} ${d.count === 1 ? 'промяна в друг закон с проверен цитат' : 'промени в друг закон с проверен цитат'}` : 'Сравнение между първо и второ четене'}</h2>
        <span className="small muted">{S.dataDate} {fd(d.generated)}{state.status === 'ok' ? ` · ${sourceNote(d)}` : ''}</span>
      </div>
      {!d.count && <p className="small">В този законопроект няма промяна в друг закон, добавена между четенията и потвърдена с цитат. Всички промени между четенията са по-долу, свити.</p>}
      <p className="muted small">Целият законопроект, ред по ред: първо четене (внесеният текст) до второ четене (текстът на комисията). Отбелязани и отворени са промените от най-високо ниво: текстът на комисията изменя друг закон, който внесеният законопроект не изменя никъде; откриват ги кодът и AI, който чете целия законопроект, и всяка е доказана с цитат, проверен дума по дума. Всички останали промени са свити и могат да се отворят.</p>
      {text.status === 'ok'
        ? <WholeText reports={text.d.reports} items={d.items} />
        : text.status === 'loading'
          ? <p aria-live="polite">Зареждане на целия текст…</p>
          : d.items.map((c) => <AiUnit key={c.id} c={c} />)}
    </section>
  )
}

// ---------- every MP proposal between the readings, with the committee's decision as the report states it ----------
const STANCE = {
  supported: 'подкрепено от комисията', rejected: 'не е подкрепено', inadmissible: 'недопустимо', withdrawn: 'оттеглено',
  unclear: 'няма отделно решение в доклада',
}
export function Proposals({ reports }) {
  const all = reports.flatMap((r) => (r.proposals || []).map((p) => ({ ...p, stan: r.stan, reportUrl: r.reportUrl })))
  const [f, setF] = useState('')
  const [n, setN] = useState(20)
  if (!all.length) return null
  const rows = all.filter((p) => !f || (f === 'law' ? p.otherLaws.length > 0 : p.stance === f))
  const count = (k) => all.filter((p) => p.stance === k).length
  return (
    <section className="section" aria-labelledby="h-props">
      <div className="section-head">
        <h2 id="h-props">{all.length} {all.length === 1 ? 'предложение' : 'предложения'} между първо и второ четене</h2>
        <span className="small muted">{count('supported')} подкрепени · {count('rejected')} неподкрепени</span>
      </div>
      <div className="field">
        <label htmlFor="pf">Покажи</label>
        <select className="select" id="pf" value={f} onChange={(e) => { setF(e.target.value); setN(20) }}>
          <option value="">Всички</option>
          <option value="law">Само изменящите друг закон</option>
          {Object.entries(STANCE).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
        </select>
      </div>
      <div className="tablewrap">
        <table>
          <caption className="vh">Предложения между първо и второ четене и решенията на комисията</caption>
          <thead><tr><th scope="col">Параграф</th><th scope="col">{S.proposedBy}</th><th scope="col">Решение на комисията</th><th scope="col">Друг закон</th></tr></thead>
          <tbody>
            {rows.slice(0, n).map((p, i) => (
              <tr key={i}>
                <td>{p.label}</td>
                <td>
                  {p.who}{p.no ? <span className="mono"> (№ {p.no})</span> : null}
                  {p.text && <details><summary>Текстът на предложението</summary><div className="body"><p className="small"><Nums t={p.text} />{p.text.length >= 500 ? '…' : ''}</p></div></details>}
                </td>
                <td>{STANCE[p.stance] || p.stance}{p.decision && p.stance !== 'unclear' ? <span className="small muted"> — „{p.decision}“</span> : null}</td>
                <td>{p.otherLaws.length ? p.otherLaws.join(', ') : '—'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {rows.length > n && <p><button type="button" className="linkbtn" onClick={() => setN(n + 50)}>Покажи още ({rows.length - n})</button></p>}
      <p className="small muted">Източник: докладите на комисията за второ гласуване. „Няма отделно решение“ значи, че комисията е решила за параграфа като цяло.</p>
    </section>
  )
}

export function ProposalsFor({ sign }) {
  const text = useBillText(sign)
  return text.status === 'ok' ? <Proposals reports={text.d.reports} /> : null
}

// ---------- the bill's status and timeline, from parliament.bg's own records ----------
export function Timeline({ sign, aside = false }) {
  const st = useStatus(sign)
  if (st.status !== 'ok') return null
  const b = st.d
  // the committees that approved the bill for first reading are grouped into one line
  const steps = []
  for (const x of b.steps) {
    const last = steps[steps.length - 1]
    if (x.key === 'committee1_ok' && last?.key === 'committee1_ok') { last.n += 1; last.date = last.date || x.date; continue }
    steps.push({ ...x, n: 1 })
  }
  return (
    <section className={aside ? undefined : 'section'} aria-labelledby="h-stages">
      {aside ? <h2 id="h-stages">Етапи</h2> : (
        <div className="section-head">
          <h2 id="h-stages">Етапи</h2>
          <span className="small muted">по данни на <a href={safe(b.url)}>parliament.bg</a></span>
        </div>
      )}
      <p><Chip text={b.label + (b.dv ? `, ДВ бр. ${b.dv}` : '')} kind={b.current === 'promulgated' || b.current === 'vote2_ok' ? 'chip--checked' : 'chip--proposal'} icon={b.current === 'promulgated' ? 'check' : 'dash'} />
        {b.note && <span className="small muted"> {b.note}</span>}</p>
      <ol className="progress">
        {steps.map((x, i) => (
          <li key={i} className="done">
            <span className="dot" aria-hidden="true" />
            <span>
              <span className="st">{x.key === 'committee1_ok' && x.n > 1 ? `приет от ${x.n} комисии на първо четене` : x.into ? 'обединен в общ законопроект' : x.label}</span>
              {x.date && <span className="dt">{fd(x.date)}</span>}
              {x.stenogram && <> · <a href={safe(x.stenogram)}>стенограма</a></>}
              {x.report && <> · <a href={safe(x.report)}>доклад</a></>}
              {x.into && <> · <Link to={`/zakonoproekt/${x.into}`}>{x.into}</Link></>}
              {x.from?.length > 0 && <> · {x.from.map((f, k) => <span key={f}>{k ? ', ' : ''}<Link to={`/zakonoproekt/${f}`}>{f}</Link></span>)}</>}
            </span>
          </li>
        ))}
      </ol>
      {aside && <p className="small muted">По данни на <a href={safe(b.url)}>parliament.bg</a> (страницата на законопроекта).</p>}
    </section>
  )
}

// /zakonoproekt/{sign} for a bill without a hand-checked page.
export default function BillAi({ sign }) {
  const state = useAi('bill', sign)
  const text = useBillText(sign)
  const sig = useSignals()
  const b = state.d?.bill
  const mine = (sig.d?.signals || []).filter((s) => s.bill === sign && s.type !== 'law')   // 'law' ones are in the comparison
  const title = b?.title || (sig.d?.signals || []).find((s) => s.bill === sign)?.billTitle || text.d?.reports?.[0]?.title
  return (
    <div className="wrap"><div className="bill-grid">
      <div>
      <div className="page-head">
        <h1 tabIndex={-1}>{title || `Законопроект ${sign}`}</h1>
        <p className="idline">
          <span className="mono">{sign}</span>
          {b?.url && <span><a href={safe(b.url)}>Страница на законопроекта в parliament.bg</a></span>}
        </p>
      </div>
      {mine.length > 0 && (
        <section className="section" aria-labelledby="h-sig">
          <div className="section-head"><h2 id="h-sig">{mine.length} {mine.length === 1 ? 'друг сигнал' : 'други сигнала'} за проверка</h2></div>
          <ol className="rows">{mine.slice(0, 50).map((s) => <SignalRow key={s.id} s={s} hideBill />)}</ol>
          {mine.length > 50 && <p className="small muted">Показани са първите 50. <Link to={`/signali?q=${sign}`}>Всички в „Сигнали“</Link>.</p>}
        </section>
      )}
      <AiSection sign={sign} heading={false} />
      {text.status === 'ok' && <Proposals reports={text.d.reports} />}
      <OpinionLine sign={sign} />
      <p className="standing">{S.standing}</p>
      </div>
      <aside aria-label="Етапи и източници">
        <Timeline sign={sign} aside />
        {text.status === 'ok' && (
          <section>
            <h2>Източници</h2>
            <ul className="srclist">
              {text.d.reports.map((r) => (
                <li key={r.stan}><a href={safe(r.reportUrl)}>Доклад за второ гласуване</a><span className="mono">{fd(r.date)} · № {r.stan}</span></li>
              ))}
            </ul>
          </section>
        )}
      </aside>
    </div></div>
  )
}

// /zakonoproekt: the bills that have high-level changes.
export function BillIndex() {
  const state = useAi('bills')
  return (
    <div className="wrap"><div className="read">
      <div className="page-head">
        <h1 tabIndex={-1}>Законопроекти с важни промени</h1>
        <p className="lead">Законопроекти, в които между първо и второ четене текстът на комисията изменя друг закон, с дословно сверен цитат. Отворете законопроект, за да видите внесения текст и текста на комисията един до друг.</p>
        {state.d && <p className="datadate">{S.dataDate} {fd(state.d.generated)} · {sourceNote(state.d)}</p>}
      </div>
      {state.status === 'loading' && <p aria-live="polite">Зареждане…</p>}
      {state.status === 'error' && <div className="msg"><h3>Данните не могат да се заредят</h3><p>Нито сървърът, нито запазеното копие отговарят.</p></div>}
      {state.d && (
        <ol className="rows">
          {state.d.bills.map((b) => (
            <li className="row" key={b.sign}>
              <div className="row-title"><h3><Link to={`/zakonoproekt/${b.sign}`}>{b.title}</Link></h3></div>
              <p className="row-what">{b.count} {b.count === 1 ? 'важна промяна' : 'важни промени'}: изменя {lawList(b.laws)}.</p>
              <p className="row-bill"><span className="mono">{b.sign}</span> · последен доклад от {fd(b.lastReport)}{b.stage ? ` · ${b.stage}` : ''}</p>
            </li>
          ))}
        </ol>
      )}
      <p className="standing">{S.standing}</p>
    </div></div>
  )
}
