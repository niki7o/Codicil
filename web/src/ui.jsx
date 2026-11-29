import COMMITTEES from './committees.json'
import { safe } from './safe.js'
// Shared components. Every fact comes from the API (/api/web) or its saved copy; see data.js.
import { Fragment, useState } from 'react'
import { getData, getSource } from './data.js'
import { Link } from './router.jsx'
import { S } from './strings.js'

const D = getData()
export { D, getSource }
export const B = D.bill

// Routes used across pages
export const billPath = (sign) => `/zakonoproekt/${sign}`
export const signalPath = (id) => `/signal/${id}`

const ICONS = {
  law: 'M4 2.5h5.5L12 5v8.5H4z M9.5 2.5V5H12 M6.5 8h3M6.5 10.5h3',
  passenger: 'M4 2.5h5.5L12 5v8.5H4z M9.5 2.5V5H12 M6.5 8h3M6.5 10.5h3',
  numbers: 'M6 2.5 4.5 13.5M11.5 2.5 10 13.5M2.5 6h11M2 10h11',
  rewrite: 'M2.5 13.5h3l7-7-3-3-7 7z M8.5 4.5l3 3',
  check: 'm3 8.5 3 3 7-7',
  ext: 'M9 2.5h4.5V7M13.5 2.5 7.5 8.5 M11.5 9.5v4h-9v-9h4',
  copy: 'M5.5 5.5h8v8h-8z M10.5 5.5v-3h-8v8h3',
  print: 'M4.5 6V2.5h7V6 M2.5 6h11v5h-11z M4.5 9.5h7v4h-7z',
  link: 'M6.5 9.5l3-3 M7.5 4.5l1-1a2.8 2.8 0 0 1 4 4l-1 1M8.5 11.5l-1 1a2.8 2.8 0 0 1-4-4l1-1',
  rss: 'M3 3a10 10 0 0 1 10 10M3 7a6 6 0 0 1 6 6',
  back: 'M10 3.5 5.5 8l4.5 4.5',
}

export function Icon({ name }) {
  return (
    <svg className="i" viewBox="0 0 16 16" aria-hidden="true" focusable="false">
      {name === 'dash' ? <circle cx="8" cy="8" r="5.5" strokeDasharray="2.2 2" /> : <path d={ICONS[name]} />}
      {name === 'rss' && <circle cx="3.8" cy="12.2" r=".9" />}
    </svg>
  )
}

// Numbers as in the source, never broken across lines: "10 346,7", "16 или 24".
const NUM = /(\d{1,3}(?: \d{3})+(?:,\d+)?|\d+(?:,\d+)?)/g
export function Nums({ t }) {
  const parts = String(t ?? '').split(NUM)
  return parts.map((p, i) => (i % 2 ? <span key={i} className="num">{p}</span> : <Fragment key={i}>{p}</Fragment>))
}

// "Закон за ..." -> "Закона за ...", "Кодекс за ..." -> "Кодекса за ..." (object form after "изменя")
export const obj = (law) => law.replace(/^Закон /, 'Закона ').replace(/^Кодекс /, 'Кодекса ')
export const host = (u) => u.replace(/^https?:\/\/(www\.)?/, '')
export const pct = (a, b) => Math.round((100 * a) / Math.max(b, 1))

export function Chip({ text, kind, icon }) {
  return <span className={`chip ${kind}`}>{icon && <Icon name={icon} />}{text}</span>
}
export const TypeChip = ({ type }) => <Chip text={S.type[type]} kind="chip--flag" icon={type} />
export function StatusChip({ status }) {
  if (status === 'adopted_plenary' || status === 'promulgated') return <Chip text={S.status[status]} kind="chip--checked" icon="check" />
  return <Chip text={S.status[status] || S.status.committee} kind="chip--proposal" icon="dash" />
}

export function Vote({ v, block }) {
  if (!v) return null
  return <>{block && 'анблок, '}за <span className="num">{v.for}</span>, против <span className="num">{v.against}</span>, въздържали се <span className="num">{v.abstained}</span></>
}

export const Del = ({ children }) => <del><span className="vh">{S.del}</span>{children}</del>
export const Ins = ({ children }) => <ins><span className="vh">{S.ins}</span>{children}</ins>

/* ---------- one plain sentence per signal, from structured fields only ---------- */
function What({ s }) {
  if (s.what) return <Nums t={s.what} />          // built by pipeline/signals.py from structured fields, not AI
  if (s.type === 'law') return <>Между първо и второ четене е добавен {s.label}, който изменя {obj(s.law)}.</>
  if (s.type === 'rewrite') return <>Комисията предлага нова редакция на {s.label} от внесения текст: <span className="num">{s.changes}</span> промени в думите.</>
  if (s.type === 'numbers') return <>Предложение № <span className="num">{s.no}</span> променя суми в {s.label}, ал. 1 и добавя нов ред в таблицата.</>
  return null
}

// The status of a signal, from data only (rule 3: a proposal is not an adopted text; adopted is not in force):
// the vote on this very paragraph where the stenogram was read; otherwise the bill's real stage (parliament.bg).
const dmy = (d) => (d ? d.slice(0, 10).split('-').reverse().join('.') : '')
export function StatusText({ s }) {
  if (s.status === 'adopted_plenary' && s.vote) {
    return <>Прието в пленарна зала: <Vote v={s.vote} block={s.block} />.{s.stenogram && <> <a href={safe(s.stenogram)}>Стенограма</a>.</>}</>
  }
  const b = s.billStatus
  const specific = s.status && S.statusNote[s.status] && s.status !== 'committee' ? `${S.statusNote[s.status]} ` : ''
  if (!b) return specific || S.statusNote.committee
  const sten = b.vote2Stenogram ? <> <a href={safe(b.vote2Stenogram)}>Стенограма</a>.</> : null
  const v2 = b.vote2 ? ` на ${dmy(b.vote2)}` : ''
  if (s.type === 'passenger') {
    if (b.current === 'promulgated') return <>Законопроектът е приет{v2} и обнародван в ДВ бр. {b.dv}; параграфът не е сверен с обнародвания текст.{sten}</>
    if (b.current === 'vote2_ok' || b.current === 'readopted') return <>Законопроектът е приет на второ гласуване{v2}; в записа на parliament.bg няма брой на „Държавен вестник“.{sten}</>
    return <>Текст на внесения законопроект. Законопроектът: {b.label}.</>
  }
  if (b.current === 'promulgated') {
    return <>{specific}Законопроектът е приет на второ гласуване{v2} и обнародван в ДВ бр. {b.dv}. Гласуването на този параграф не е проверено в стенограмата; текстът не е сверен с обнародвания.{sten}</>
  }
  if (b.current === 'vote2_ok' || b.current === 'readopted') {
    return <>{specific}Законопроектът е приет на второ гласуване{v2}; в записа на parliament.bg няма брой на „Държавен вестник“. Гласуването на този параграф не е проверено в стенограмата.{sten}</>
  }
  if (b.current === 'vote2_no') return <>Законопроектът е отхвърлен на второ гласуване{b.vote2 ? '' : ''}.</>
  if (b.current === 'withdrawn') return <>Законопроектът е оттеглен от вносителя.</>
  return <>{specific}Предложение на комисията за второ гласуване; гласуването още не е проведено. Законопроектът: {b.label}.</>
}

const ASSEMBLY = { 51: '51-во Народно събрание', 52: '52-ро Народно събрание' }

// The changed lines of a "numbers" signal, as the committee report has them; changed words are marked.
function Changes({ c }) {
  const side = (parts, Mark) => parts.map(([text, changed], i) => (
    <Fragment key={i}>{i ? ' ' : ''}{changed ? <Mark><Nums t={text} /></Mark> : <Nums t={text} />}</Fragment>
  ))
  return (
    <div className="num-changes">
      {c.rows.map((row, i) => (
        <dl key={i}>
          <dt>{S.billText}</dt><dd>{side(row.ls, Del)}</dd>
          <dt>{S.comText}</dt><dd>{side(row.rs, Ins)}</dd>
        </dl>
      ))}
      {c.total > c.rows.length && <p className="small muted">Показани са {c.rows.length} от {c.total} реда с променени числа.</p>}
    </div>
  )
}

export function SignalRow({ s, hideBill }) {
  const anchor = s.anchor ? `#${s.anchor}` : (s.bill === B.sign ? `#u${s.label.replace(/\D/g, '')}` : '')
  const title = `${s.label} · ${s.law}`
  return (
    <li className="row" id={s.id}>
      <div className="row-title">
        <h3><Link to={billPath(s.bill) + anchor}>{title}</Link></h3>
      </div>
      <div className="chips">
        <TypeChip type={s.type} /><StatusChip status={s.status} />
        {s.linked && <Chip text={S.linked} kind="chip--quiet" />}
        {ASSEMBLY[s.bill.slice(0, 2)] && <Chip text={ASSEMBLY[s.bill.slice(0, 2)]} kind="chip--quiet" />}
      </div>
      <p className="row-what"><What s={s} /></p>
      {s.changes?.rows && <Changes c={s.changes} />}
      {s.quote && s.type === 'passenger' && <blockquote className="quote"><p><Nums t={s.quote.length > 400 ? `${s.quote.slice(0, 400)}…` : s.quote} /></p></blockquote>}
      {s.summary && <p className="row-note"><b>AI резюме — провери в оригинала:</b> <Nums t={s.summary} /></p>}
      {s.linked && <p className="row-note">{s.linked}</p>}
      <p className="row-note">
        {s.who && `${S.proposedBy} ${s.who}. `}
        <StatusText s={s} />
      </p>
      {!hideBill && (
        <p className="row-bill">
          {s.billTitle} · {s.billUrl ? <a href={safe(s.billUrl)} className="mono">{s.bill}</a> : <span className="mono">{s.bill}</span>} · {s.reportUrl
            ? <a href={safe(s.reportUrl)}>{S.report} от {s.reportDate}</a>
            : <a href={safe(s.sourceUrl)}>{s.sourceLabel || 'внесен законопроект'}{s.reportDate ? ` от ${s.reportDate}` : ''}</a>}
        </p>
      )}
    </li>
  )
}

/* ---------- source line: document, date, link, SHA-256, permalink ---------- */
export function SourceLine({ label, date, url, sha, permalink }) {
  return (
    <p className="source">
      <span>{label}</span>
      {date && <span>{date}</span>}
      <span><a href={safe(url)}>{host(url)}</a></span>
      {sha && (
        <span className="sha" tabIndex={0} title={sha}>
          {S.sha} <span className="sha-short">{sha.slice(0, 12)}…</span><span className="sha-full">{sha}</span>
        </span>
      )}
      {permalink && <span><Link to={permalink}>{S.permalink}</Link></span>}
    </p>
  )
}

export const ReportSource = ({ permalink }) => (
  <SourceLine label={`Доклад за второ гласуване, № ${B.report.stan}`} date={B.report.date} url={B.report.url} sha={B.report.sha} permalink={permalink} />
)

export const citeText = (label, quote) =>
  `${label}. ${quote} Източник: ${S.report} на ${B.committee} от ${B.report.date}, ${B.report.url}. SHA-256 ${B.report.sha}.`

export function Actions({ cite, children, copyLabel = S.copy, print = true, doneText = S.copied, failText = 'Копирането не сработи.' }) {
  const [done, setDone] = useState('')
  function copy() {
    const ok = () => setDone(doneText)
    const failed = () => setDone(failText)  // never say "copied" when nothing was copied
    if (navigator.clipboard) navigator.clipboard.writeText(cite).then(ok, failed)
    else failed()
  }
  return (
    <div className="actions no-print">
      <button type="button" className="btn btn--quiet" onClick={copy}><Icon name="copy" />{copyLabel}</button>
      {print && <button type="button" className="btn btn--quiet" onClick={() => window.print()}><Icon name="print" />{S.print}</button>}
      {children}
      <span className="small muted" role="status">{done}</span>
    </div>
  )
}

export function Progress({ stages }) {
  return (
    <ol className="progress">
      {stages.map((s) => (
        <li key={s.name} className="done">
          <span className="dot" aria-hidden="true" />
          <span><span className="st">{s.name}</span><span className="vh"> (завършен етап)</span><span className="dt">{s.date || s.dv || ''}</span></span>
        </li>
      ))}
    </ol>
  )
}

/* ---------- side by side, aligned line by line ---------- */
const norm = (t) => t.replace(/[“”„"]/g, '"').replace(/\s+/g, ' ').trim()
export function lcs(a, b) {
  const n = a.length, m = b.length
  const T = Array.from({ length: n + 1 }, () => new Uint16Array(m + 1))
  for (let i = n - 1; i >= 0; i--) for (let j = m - 1; j >= 0; j--) T[i][j] = a[i] === b[j] ? T[i + 1][j + 1] + 1 : Math.max(T[i + 1][j], T[i][j + 1])
  const out = []
  let i = 0, j = 0
  while (i < n || j < m) {
    if (i < n && j < m && a[i] === b[j]) { out.push(['=', a[i], b[j]]); i++; j++ }
    else if (j < m && (i === n || T[i][j + 1] >= T[i + 1][j])) out.push(['+', null, b[j++]])
    else out.push(['-', a[i++], null])
  }
  return out
}

// One changed line: mark only the changed words on each side.
export function WordSide({ ops, keep }) {
  const runs = []
  for (const [t, x, y] of ops) {
    if (t !== '=' && t !== keep) continue
    const changed = t === keep, word = t === '=' ? x : keep === '-' ? x : y
    const last = runs[runs.length - 1]
    if (last && last.changed === changed) last.words.push(word)
    else runs.push({ changed, words: [word] })
  }
  return runs.map((r, i) => {
    const text = <Nums t={r.words.join(' ')} />
    const sep = i ? ' ' : ''
    if (!r.changed) return <Fragment key={i}>{sep}{text}</Fragment>
    return <Fragment key={i}>{sep}{keep === '-' ? <Del>{text}</Del> : <Ins>{text}</Ins>}</Fragment>
  })
}

function EqRows({ lines }) {
  return lines.map((t, i) => <div key={i} className="al-row al-eq"><div><Nums t={t} /></div><div><Nums t={t} /></div></div>)
}
function Fold({ lines }) {
  const [open, setOpen] = useState(false)
  if (open) return <EqRows lines={lines} />
  return (
    <div className="al-fold">
      <button type="button" className="fold" aria-expanded="false" onClick={() => setOpen(true)}>… {lines.length} реда без промяна</button>
    </div>
  )
}

export function Aligned({ billLines, comLines }) {
  const ops = lcs((billLines || []).map(norm), (comLines || []).map(norm))
  const rows = []
  for (let k = 0; k < ops.length;) {
    if (ops[k][0] === '=') {
      const eq = []
      while (k < ops.length && ops[k][0] === '=') eq.push(ops[k++][1])
      rows.push({ eq })
      continue
    }
    const dl = [], il = []
    while (k < ops.length && ops[k][0] !== '=') { if (ops[k][0] === '-') dl.push(ops[k][1]); else il.push(ops[k][2]); k++ }
    for (let i = 0; i < Math.max(dl.length, il.length); i++) rows.push({ l: dl[i] ?? null, r: il[i] ?? null })
  }
  return (
    <div className="aligned">
      <div className="al-row al-head" aria-hidden="true"><div>{S.billText}</div><div>{S.comText}</div></div>
      {rows.map((row, i) => {
        if (row.eq) return row.eq.length <= 2 ? <EqRows key={i} lines={row.eq} /> : <Fold key={i} lines={row.eq} />
        if (row.l != null && row.r != null) {
          const ops2 = lcs(row.l.split(' '), row.r.split(' '))
          return <div key={i} className="al-row al-ch"><div><WordSide ops={ops2} keep="-" /></div><div><WordSide ops={ops2} keep="+" /></div></div>
        }
        if (row.l != null) return <div key={i} className="al-row al-ch"><div><Del><Nums t={row.l} /></Del></div><div className="al-none">няма в текста на комисията</div></div>
        return <div key={i} className="al-row al-ch"><div className="al-none">няма във внесения текст</div><div><Ins><Nums t={row.r} /></Ins></div></div>
      })}
    </div>
  )
}

// Where to send a written opinion on a bill: its lead committee (from the bill's record on parliament.bg).
// The Rules of Procedure allow opinions (чл. 73, ал. 8; чл. 31, ал. 2) but oblige no answer, so nothing is promised.
export function OpinionLine({ sign }) {
  const c = COMMITTEES[sign]
  // only for a bill we know is still open; for an unknown or already voted bill nothing is suggested
  if (!c?.open) return null
  const name = c.name.replace(/^Комисия /, 'Комисията ')
  return (
    <p className="opinion small">
      Можете да изпратите писмено становище до <a href={`https://www.parliament.bg/bg/parliamentarycommittees/${encodeURIComponent(c.id)}`}>{name}</a>{''} (чл. 73, ал. 8 и чл. 31, ал. 2 от Правилника на Народното събрание). Становищата се публикуват на страницата на комисията.
    </p>
  )
}

// A cached AI summary of one paragraph (pipeline/summarize.py). Shown only next to the quote and the diff, never alone,
// always with its label; the data holds only summaries that passed the gate and the AI's own verdict.
export function AiSummary({ ai }) {
  if (!ai?.summary) return null
  return (
    <div className="msg msg--dashed">
      <p className="label-line"><Chip text="AI" kind="chip--quiet" /><span>{ai.label || 'AI резюме — провери в оригинала'}</span></p>
      <p><Nums t={ai.summary} /></p>
    </div>
  )
}
