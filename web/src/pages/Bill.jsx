import { safe } from '../safe.js'
import { Link } from '../router.jsx'
import { AiSection, ProposalsFor } from './BillAi.jsx'
import { S } from '../strings.js'
import {
  Actions, AiSummary, Aligned, OpinionLine, B, D, Icon, Nums, Progress, ReportSource, SignalRow, StatusChip, TypeChip, Vote, citeText, obj, signalPath,
} from '../ui.jsx'

const LAW = 'Закон за кредитните институции'

// The new § 102: no submitted text to compare, so the committee text is quoted whole.
export function Unit102({ single }) {
  const u = B.s102, quote = u.committeeText.join(' ')
  return (
    <section className={`unit${single ? ' unit--single' : ''}`} id="u102" aria-labelledby={single ? 'h-page' : 'h-u102'}>
      {!single && (
        <div className="unit-head">
          <h3 id="h-u102">§ 102 (нов)<span className="law">{u.law}</span></h3>
          <div className="chips"><TypeChip type="law" /><StatusChip status="adopted_plenary" /></div>
        </div>
      )}
      <p className="what">Между първо и второ четене комисията предлага да се създаде нов § 102, който изменя {obj(u.law)}. Внесеният законопроект има свой § 102, който става § 103.</p>
      <AiSummary ai={u.ai} />
      <div>
        <div className="quote-cap"><b>{S.comText}</b><span className="muted">нов параграф по предложение на комисията</span></div>
        <blockquote className="quote"><p><Nums t={quote} /></p></blockquote>
        <ReportSource permalink={single ? null : signalPath(`${B.sign}-p102`)} />
      </div>
      <div className="tablewrap">
        <table>
          <caption>Думи и числа, които § 102 заменя</caption>
          <thead><tr><th scope="col">Място в кодекса</th><th scope="col">Думите</th><th scope="col"><span className="vh">посока</span></th><th scope="col">се заменят с</th></tr></thead>
          <tbody><tr><td>чл. 123а, ал. 2, т. 5</td><td>„<span className="num">16 или 24</span>“</td><td className="arrow" aria-hidden="true">→</td><td>„<span className="num">16 или 28</span>“</td></tr></tbody>
        </table>
      </div>
      <dl className="facts">
        <dt>{S.proposedBy}</dt><dd>н.п. {u.proposal.who}, {u.proposal.route}</dd>
        <dt>{S.decision}</dt><dd>„{u.proposal.decision}“</dd>
        <dt>{S.statusL}</dt>
        <dd>Прието в пленарна зала на <span className="num">{B.stages[3].date}</span>: <Vote v={u.vote} block={u.block} />. Законът е обнародван в {B.stages[4].dv}; текстът на § 102 не е сверен с обнародвания текст.</dd>
        <dt>Цитат от стенограмата</dt>
        <dd>„{u.plenaryQuote}“ <a href={safe(B.stenogram.url)}>Стенограма № {B.stenogram.id}, {B.stenogram.date}</a></dd>
        <dt>{S.document}</dt><dd>Доклад за второ гласуване на {B.committee}, <span className="num">{B.report.date}</span></dd>
      </dl>
      <details>
        <summary>Текстът на предложението, както е в доклада</summary>
        <div className="body"><blockquote className="quote">{u.proposal.text.map((t, i) => <p key={i}><Nums t={t} /></p>)}</blockquote></div>
      </details>
      <Actions cite={citeText(`§ 102 (нов), ${u.law}`, `„${quote}“`)}>
        {!single && <Link className="btn btn--quiet" to={signalPath(`${B.sign}-p102`)}><Icon name="link" />Само този сигнал</Link>}
      </Actions>
      {single && <OpinionLine sign={B.sign} />}
      {single && <p className="standing">{S.standing}</p>}
    </section>
  )
}

function UnitRewrite({ u, id }) {
  const p = u.proposals[0]
  return (
    <section className="unit" id={id} aria-labelledby={`h-${id}`}>
      <div className="unit-head">
        <h3 id={`h-${id}`}>{u.label}<span className="law">{LAW}</span></h3>
        <div className="chips"><TypeChip type="rewrite" /><StatusChip status="committee" /></div>
      </div>
      <p className="what">
        Комисията предлага нова редакция на {u.label} от внесения текст: <span className="num">{u.changes}</span> промени в думите.
        Законът е обнародван ({B.stages[4].dv}); тази редакция не е сверена с обнародвания текст.
      </p>
      <AiSummary ai={u.ai} />
      <div>
        <p className="legend"><span><del>зачеркнато</del> = изтрито от внесения текст</span><span><ins>подчертано</ins> = добавено от комисията</span></p>
        <Aligned billLines={u.billText} comLines={u.committeeText} />
        <ReportSource />
      </div>
      <dl className="facts">
        <dt>{S.proposedBy}</dt><dd>{p ? `н.п. ${p.who}${p.route ? `, ${p.route}` : ''}` : 'внесено от комисията'}</dd>
        <dt>{S.decision}</dt><dd>{p?.decision ? `„${p.decision}“` : '—'}</dd>
        <dt>{S.statusL}</dt><dd>Подкрепено от комисията. Предложение: не е проверено в стенограмата.</dd>
        <dt>{S.document}</dt><dd>Доклад за второ гласуване на {B.committee}, <span className="num">{B.report.date}</span></dd>
      </dl>
      <Actions cite={citeText(`${u.label}, ${LAW}`, 'Нова редакция, предложена от комисията.')} />
    </section>
  )
}

export default function Bill() {
  const c = B.report.counts
  const signals = D.signals.filter((s) => s.bill === B.sign)
  return (
    <div className="wrap"><div className="bill-grid">
      <div>
        <div className="page-head">
          <h1 tabIndex={-1}>{B.title}</h1>
          <p className="idline">
            <span className="mono">{B.sign}</span><span>внесен {B.stages[0].date}</span><span>водеща: {B.committee}</span>
            <span><a href={safe(B.url)}>Страница на законопроекта в parliament.bg</a></span>
          </p>
          <div className="chips">
            <StatusChip status="promulgated" />
            <span className="small muted">{B.stages[4].dv}. Обнародван не означава в сила: проверете датата на влизане в сила в закона.</span>
          </div>
        </div>

        <section className="section" aria-labelledby="h-sig">
          <div className="section-head"><h2 id="h-sig">{signals.length} сигнала за проверка</h2><span className="small muted">от доклада от {B.report.date}</span></div>
          <ol className="rows">{signals.map((s) => <SignalRow key={s.id} s={s} hideBill />)}</ol>
          <p className="summary-counts" aria-label="Обобщение на доклада">
            <span><b>{B.report.units}</b> параграфа в доклада</span><span><b>{c.supported}</b> подкрепени без промяна</span>
            <span><b>{c.rewritten}</b> с нова редакция</span><span><b>{c.new}</b> нов</span><span><b>{B.report.unparsed}</b> не успяхме да сравним</span>
          </p>
        </section>

        <section className="section" aria-labelledby="h-cmp">
          <h2 id="h-cmp">Сравнение: внесен текст и текст на комисията</h2>
          <p className="muted small">Показани са параграфите със сигнал. Останалите с нова редакция са в списъка в края на раздела.</p>
          <Unit102 />
          <UnitRewrite u={B.s4} id="u4" />
          <UnitRewrite u={B.s75} id="u75" />
          <details>
            <summary>{B.editorial.length} редакционни промени: {B.editorial.join(', ')} („заглавие“ → „наименование“)</summary>
            <div className="body"><p>Промени само в думата, с която законът назовава собственото си заглавие. Не се броят за сигнал.</p></div>
          </details>
          <details>
            <summary>Още {B.otherRewritten.length} параграфа с нова редакция</summary>
            <div className="body">
              <div className="tablewrap">
                <table>
                  <caption className="vh">Параграфи с нова редакция</caption>
                  <thead><tr><th scope="col">Параграф</th><th scope="col" className="n">Промени в думите</th><th scope="col">Предложение, подписано от</th></tr></thead>
                  <tbody>{B.otherRewritten.map((r) => <tr key={r.label}><td>{r.label}</td><td className="n">{r.changes}</td><td>{r.proposer ? `н.п. ${r.proposer}` : '—'}</td></tr>)}</tbody>
                </table>
              </div>
              <p className="small muted">Тук сравнението дума по дума е отворено само за § 4 и § 75. <a href={safe(B.report.url)}>Докладът в parliament.bg</a>.</p>
            </div>
          </details>
        </section>
        <AiSection sign={B.sign} shownAbove={['нов § 102']} />
        <ProposalsFor sign={B.sign} />
        <OpinionLine sign={B.sign} />
        <p className="standing">{S.standing}</p>
      </div>

      <aside aria-label="Етапи и източници">
        <section><h2>Етапи</h2><Progress stages={B.stages} /><p className="small muted">Показани са само проверени етапи.</p></section>
        <section>
          <h2>Източници</h2>
          <ul className="srclist">
            <li><a href={safe(B.pdf)}>Внесен законопроект (PDF)</a><span className="mono">{B.stages[0].date} · SHA-256 {B.pdfSha.slice(0, 12)}…</span><span className="small muted">сканиран документ без текстов слой</span></li>
            <li><a href={safe(B.report.url)}>Доклад за второ гласуване</a><span className="mono">{B.report.date} · № {B.report.stan} · SHA-256 {B.report.sha.slice(0, 12)}…</span></li>
            <li><a href={safe(B.stenogram.url)}>Стенограма № {B.stenogram.id}</a><span className="mono">{B.stenogram.date} · SHA-256 {B.stenogram.sha.slice(0, 12)}…</span></li>
            <li><span>{B.stages[4].dv}</span><span className="small muted">обнародван закон; текстът не е сверен с обнародвания</span></li>
          </ul>
        </section>
        <section className="no-print"><h2>Следете закона</h2><p><Link to="/zakoni?q=кредитните"><Icon name="rss" /> Абонамент за Закона за кредитните институции</Link></p></section>
      </aside>
    </div></div>
  )
}
