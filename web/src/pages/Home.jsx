import { useEffect, useRef } from 'react'
import { Link } from '../router.jsx'
import { S } from '../strings.js'
import { B, D, Icon, StatusChip, TypeChip, Vote, obj } from '../ui.jsx'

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
        </div>
      </div>
    </section>
  )
}


// "За кого е": four audiences, what they need and what they get.
const AUD = [
  { id: 'ngo', who: 'Организации', sub: 'неправителствени и браншови', need: 'Сигнал, че законът, който следят, се променя, с връзка към доклада на комисията.', gets: 'абонамент за закон' },
  { id: 'press', who: 'Журналисти', sub: 'и редакции', need: 'Цитат, номер на документ, дата и, когато е извлечено, кой е подписал предложението.', gets: 'цитат с източник' },
  { id: 'admin', who: 'Експерти', sub: 'в администрацията', need: 'Точно какво се променя спрямо внесения текст, дума по дума.', gets: 'двата текста един до друг' },
  { id: 'public', who: 'Граждани', sub: 'всеки, който иска да разбере', need: 'Какво се предлага да се промени и докъде е стигнала промяната. При част от сигналите има кратко AI резюме.', gets: 'цитат, източник и статус' },
]

function Audiences() {
  return (
    <section className="band band--plain" aria-labelledby="p3">
      <div className="band-in">
        <div className="aud-head">
          <h2 id="p3">За кого е</h2>
          <p>За хората, които трябва да знаят навреме и да могат да докажат какво пише в документа.</p>
        </div>
        <ul className="aud-grid">
          {AUD.map((a) => (
            <li key={a.id}>
              <h3>{a.who}<span>{a.sub}</span></h3>
              <p>{a.need}</p>
              <p className="aud-gets"><span>Получават</span>{a.gets}</p>
            </li>
          ))}
        </ul>
      </div>
    </section>
  )
}

export default function Home() {
  return (
    <>
      <Hero />

      <section className="band band--plain" aria-labelledby="p1">
        <div className="band-in split">
          <div className="band-text">
            <h2 id="p1">Законът, който следиш, може да се промени в чужд законопроект</h2>
            <p>Между първо и второ гласуване комисията пише нов текст. В него могат да се появят параграфи, които изменят други закони. Те стоят в доклад, който повтаря целия законопроект и малко хора четат до края. Времето понякога е кратко: в 7 проверени законопроекта от окончателния доклад до залата са минали от 1 до 16 дни.</p>
          </div>
          <dl className="facts-big">
            <div><dt>законопроекта в 52-рото Народно събрание</dt><dd className="num">288</dd></div>
            <div><dt>добавени изменения на други закони в първоначално проверената извадка</dt><dd className="num">8</dd></div>
            <div><dt>дни (медиана) от окончателния доклад до гласуването в зала</dt><dd className="num">2</dd></div>
            <p className="facts-note">По публичните данни на Народното събрание към {D.dataDate}. Осемте случая са в 7 законопроекта и не са случайна извадка; дните са по датите на документите.</p>
          </dl>
        </div>
      </section>

      <section className="band band--wash" aria-labelledby="p2">
        <div className="band-in">
          <h2 id="p2">Какво прави Codicil</h2>
          <div className="does">
            <div>
              <svg className="does-icon" viewBox="0 0 48 48" aria-hidden="true" focusable="false">
                <path d="M14 10h17l7 7v25H14z" /><path d="M31 10v7h7" /><path d="M10 14v32h22" /><path d="M19 22h12M19 28h14M19 34h9" />
              </svg>
              <h3>Чете</h3>
              <p>Публичните документи на Народното събрание: внесения законопроект, доклада на комисията, стенограмата. Без регистрация и без данни за теб.</p>
            </div>
            <div>
              <svg className="does-icon" viewBox="0 0 48 48" aria-hidden="true" focusable="false">
                <rect x="4" y="8" width="18" height="32" rx="2" /><rect x="26" y="8" width="18" height="32" rx="2" />
                <path d="M8 15h10M8 21h10M30 15h10M30 21h10M8 33h8M30 33h10" />
                <path d="M7 27h12" className="di-del" /><path d="M30 29h10" className="di-ins" /><path d="M30 26.5h10" />
              </svg>
              <h3>Сравнява</h3>
              <p>Внесения текст с текста на комисията, параграф по параграф и дума по дума. Каквото не може да подреди, показва като връзка към оригинала.</p>
            </div>
            <div>
              <svg className="does-icon" viewBox="0 0 48 48" aria-hidden="true" focusable="false">
                <path d="M10 8h20l8 8v24H10z" /><path d="M30 8v8h8" /><path d="M16 20h16M16 32h10" />
                <rect x="13" y="23.5" width="22" height="5" rx="1" className="di-mark" />
                <path d="M33 34l4 4 8-9" />
              </svg>
              <h3>Отбелязва</h3>
              <p>Параграф, който изменя друг закон, променени суми и срокове, преработен текст. Всеки сигнал е с цитат, дата, връзка и отпечатък на документа.</p>
            </div>
          </div>
        </div>
      </section>

      <Audiences />

      <section className="band band--sheet" aria-labelledby="b4">
        <div className="band-in">
          <h2 id="b4">Сигналът е покана да прочетете, не оценка</h2>
          <div className="ledger">
            <div>
              <h3>Показваме</h3>
              <ul>
                <li>какво е променено и къде, с цитат</li><li>кой е подписал предложението, когато е извлечено</li>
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
        <span className="giant-par" aria-hidden="true">§</span>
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
