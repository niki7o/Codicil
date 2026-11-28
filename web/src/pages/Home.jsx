import { useEffect, useRef } from 'react'
import { Link } from '../router.jsx'
import { S } from '../strings.js'
import { B, Chip, D, Del, Icon, Ins, TypeChip, Vote, billPath, obj } from '../ui.jsx'

// The two sheets separate once on load, then tilt gently toward the pointer. Off under reduced motion and on narrow screens.
function useStack(stageRef, stackRef) {
  useEffect(() => {
    const stack = stackRef.current, stage = stageRef.current
    if (!stack || matchMedia('(prefers-reduced-motion: reduce)').matches || matchMedia('(max-width: 980px)').matches) return
    const path = stack.querySelector('.circled path')
    stack.style.setProperty('--sep', '0.15')
    path.style.setProperty('--draw', '260')
    const start = requestAnimationFrame(() => requestAnimationFrame(() => {
      stack.style.setProperty('--sep', '1')
      path.style.setProperty('--draw', '0')
    }))
    const hero = stage.closest('.hero3d')
    let raf = 0
    const move = (e) => {
      if (raf) return
      raf = requestAnimationFrame(() => {
        raf = 0
        const r = stage.getBoundingClientRect()
        const clamp = (v) => Math.max(-1, Math.min(1, v))
        stack.style.setProperty('--ry', `${-22 + clamp((e.clientX - (r.left + r.width / 2)) / r.width) * 8}deg`)
        stack.style.setProperty('--rx', `${14 - clamp((e.clientY - (r.top + r.height / 2)) / r.height) * 6}deg`)
      })
    }
    const leave = () => { stack.style.removeProperty('--ry'); stack.style.removeProperty('--rx') }
    hero.addEventListener('pointermove', move)
    hero.addEventListener('pointerleave', leave)
    return () => { cancelAnimationFrame(start); hero.removeEventListener('pointermove', move); hero.removeEventListener('pointerleave', leave) }
  }, [stageRef, stackRef])
}

function Hero() {
  const u = B.s102
  const stage = useRef(null), stack = useRef(null)
  useStack(stage, stack)
  return (
    <section className="hero3d" aria-labelledby="hero-h">
      <div className="hero3d-text">
        <h1 id="hero-h" className="stairs" tabIndex={-1}><span>Виж кои други закони се <span className="pen-under">променят вътре.</span></span></h1>
        <p className="lead">Заглавието на един законопроект назовава един закон, но вътре може да се променят и други. Codicil ти показва къде се променя законът, който те интересува, докъде е стигнала промяната и къде да я провериш.</p>
        <p className="actions">
          <Link className="btn btn--primary" to="/signali">Вижте сигналите</Link>
          <Link className="btn" to="/zakoni"><Icon name="rss" />Следете закон</Link>
        </p>
        <p className="datadate">{S.dataDate} {D.dataDate} · {D.signals.length} сигнала в макета</p>
      </div>
      <p className="vh">
        Пример: в {B.title} ({B.sign}) комисията добавя нов § 102, който изменя {obj(u.law)}: в чл. 123а, ал. 2, т. 5 думите „16 или 24“ се заменят с „16 или 28“.
        Прието в пленарна зала: <Vote v={u.vote} block={u.block} />. Източник: доклад № {B.report.stan} от {B.report.date}.
      </p>
      <div className="stage" aria-hidden="true" ref={stage}>
        <div className="stack" ref={stack}>
          <div className="sheet sheet--back">
            <p className="sh-cap">Внесен текст</p>
            <p className="sh-id mono">{B.sign} · внесен {B.stages[0].date}</p>
            <p className="sh-title">{B.title}</p>
            <i className="bar w9" /><i className="bar w7" /><i className="bar w8" /><i className="bar w5" />
            <div className="gap"><span>§ 102 — няма</span></div>
            <i className="bar w8" /><i className="bar w9" /><i className="bar w6" /><i className="bar w7" /><i className="bar w4" />
          </div>
          <div className="sheet sheet--front">
            <p className="sh-cap">Текст на комисията</p>
            <p className="sh-id mono">доклад № {B.report.stan} · {B.report.date}</p>
            <i className="bar w9" /><i className="bar w6" />
            <p className="sh-par">
              <span className="circled">§ 102.<svg viewBox="0 0 100 50" preserveAspectRatio="none"><path d="M8 28C6 12 40 4 70 7s30 18 22 30-58 12-78 2C5 32 6 20 18 14" /></svg></span>
              {' '}В Кодекса за социално осигуряване (обн., ДВ …) в чл. 123а, ал. 2, т. 5 думите <del>„16 или 24“</del> <ins>„16 или 28“</ins>.
            </p>
            <i className="bar w8" /><i className="bar w9" /><i className="bar w5" />
            <p className="sh-sha mono">SHA-256 {B.report.sha.slice(0, 12)}…</p>
          </div>
          <p className="note n1"><b>изменя друг закон</b> {u.law}</p>
          <p className="note n3">прието в пленарна зала: за <span className="num">{u.vote.for}</span>, против <span className="num">{u.vote.against}</span></p>
        </div>
      </div>
    </section>
  )
}

// The three examples a person checked against the committee report (EVIDENCE V). Signs and paragraphs as in the documents.
const EXAMPLES = [
  { sign: '52-602-01-13', to: `${billPath('52-602-01-13')}#u102`, title: 'Кредитни институции', what: 'нов § 102 изменя Кодекса за социално осигуряване', type: 'law' },
  { sign: '52-602-01-29', to: '/signali?q=52-602-01-29', title: 'Чужденци', what: '§ 37 и § 38 изменят Закона за здравното осигуряване и Закона за омбудсмана', type: 'law', linked: true },
  { sign: '52-602-01-19', to: '/signali?q=52-602-01-19', title: 'Бюджет 2026', what: 'предложение № 52-654-04-63 променя суми в чл. 16', type: 'numbers' },
]

export default function Home() {
  const added = D.signals.filter((x) => x.type === 'law').length
  return (
    <>
      <Hero />

      <section className="band band--plain" aria-labelledby="b1">
        <div className="band-in">
          <div className="band-head">
            <h2 id="b1">Как се използва Codicil</h2>
            <p className="muted">Четири стъпки: от закона, който следите, до документа в Народното събрание.</p>
          </div>
          <ol className="howto howto--panel">
            <li><h3>Напиши закона, който те интересува</h3><p>Например „Кодекс на труда“. Стига и част от името.</p></li>
            <li><h3>Виж докъде е стигнала промяната</h3><p>Всеки резултат показва етапите на законопроекта: стигнал е до етапа, още не, или не сме го проверили.</p></li>
            <li><h3>Прочети самия текст</h3><p>Показваме параграфа, който променя закона. Знакът (…) заменя дългия списък с предишни промени на закона.</p></li>
            <li><h3>Провери в оригинала и действай</h3><p>Връзките водят към документа в Народното събрание. Можеш да копираш фактите и източниците и да добавиш своята позиция.</p></li>
          </ol>
        </div>
      </section>

      <section className="band band--tint" aria-labelledby="b2">
        <div className="band-in center">
          <h2 id="b2">Промени, добавени между двете гласувания</h2>
          <p>Промени на други закони, които не са били във внесения законопроект. Приложението ги откри в докладите на комисиите и в стенограмите.</p>
          <p className="example">
            В Кодекса за социално осигуряване, чл. 123а, ал. 2, т. 5: <Del>„<span className="num">16 или 24</span>“</Del> <Ins>„<span className="num">16 или 28</span>“</Ins>
            <span className="mono muted">{B.sign}, § 102</span>
          </p>
          <p><Link to="/signali?type=law">Всички {added} добавени промени</Link></p>
        </div>
      </section>

      <section className="band band--plain" aria-labelledby="b3">
        <div className="band-in split ex-split">
          <div className="band-text">
            <h2 id="b3">Три примера, проверени от човек</h2>
            <p>Сверени са с доклада на комисията преди второто гласуване.</p>
            <p><Link className="pen-link" to="/signali">Всички сигнали</Link></p>
          </div>
          <div className="panel">
            <p className="panel-head"><span>Проверени примери</span><span className="num">{EXAMPLES.length}</span></p>
            <ul className="ex-rows">
              {EXAMPLES.map((x) => (
                <li key={x.sign}>
                  <Link to={x.to}>
                    <span className="tag">{x.sign}</span>
                    <span className="ex-t">{x.title}</span>
                    <span className="ex-w">{x.what}</span>
                    <span className="chips"><TypeChip type={x.type} />{x.linked && <Chip text={S.linked} kind="chip--quiet" />}</span>
                    <span className="ex-go" aria-hidden="true">→</span>
                  </Link>
                </li>
              ))}
            </ul>
          </div>
        </div>
      </section>

      <section className="band band--wash" aria-labelledby="b4">
        <div className="band-in">
          <h2 id="b4">Сигналът е покана да прочетете, не оценка</h2>
          <div className="ledger">
            <div>
              <h3>Показваме</h3>
              <ul>
                <li>какво е променено и къде, с цитат</li><li>кой е подписал предложението</li>
                <li>решението на комисията и гласуването, когато е проверено</li><li>връзка към документа и неговия отпечатък</li>
              </ul>
            </div>
            <div>
              <h3>Не твърдим</h3>
              <ul>
                <li>дали промяната е законосъобразна</li><li>какви са намеренията на някого</li>
                <li>че предложение е приет закон</li><li>че обнародван закон вече е в сила</li>
              </ul>
            </div>
          </div>
          <p className="small"><Link to="/kak-raboti">Как работи и колко точно е сравнението</Link></p>
        </div>
      </section>

      <section className="band band--ink band--curve" aria-labelledby="b5">
        <div className="band-in center">
          <h2 id="b5">Какво можеш да направиш</h2>
          <p>Организации и граждани могат да изпращат писмени становища до Народното събрание.</p>
          <p className="actions">
            <Link className="btn btn--onink" to="/signali">Вижте сигналите</Link>
            <Link className="btn btn--ghost" to="/zakoni"><Icon name="rss" />Следете закон</Link>
          </p>
        </div>
      </section>
    </>
  )
}
