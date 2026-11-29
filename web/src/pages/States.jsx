import { safe } from '../safe.js'
import { Link } from '../router.jsx'
import { S } from '../strings.js'
import { B, Chip, D, StatusChip, TypeChip } from '../ui.jsx'

function Sec({ id, title, children }) {
  return <section className="section" aria-labelledby={id}><h2 id={id}>{title}</h2><div className="stack">{children}</div></section>
}

const FINES = [
  ['ал. 1', ['51,13 евро', '511,29 евро'], ['51 евро', '511 евро']],
  ['ал. 2', ['255,65 евро', '2556,46 евро'], ['256 евро', '2556 евро']],
  ['ал. 3', ['511,29 евро', '5112,92 евро'], ['511 евро', '5113 евро']],
]
const Range = ([a, b]) => <>от <span className="num">{a}</span> до <span className="num">{b}</span></>

export default function States() {
  return (
    <div className="wrap"><div className="read">
      <div className="page-head">
        <h1 tabIndex={-1}>Състояния и общи елементи</h1>
        <p className="lead">Какво вижда човек, когато няма данни, когато сравнението е непълно и когато текстът е прочетен автоматично. Използва се само в макета.</p>
      </div>

      <Sec id="st-status" title="Статуси">
        <p className="small muted">Прекъсната рамка: предложение. Плътна рамка: проверено в стенограмата или в Държавен вестник.</p>
        <div className="chips">
          <Chip text="внесено" kind="chip--proposal" icon="dash" /><StatusChip status="committee" /><StatusChip status="adopted_plenary" />
          <StatusChip status="promulgated" /><Chip text="оттеглено" kind="chip--quiet" />
        </div>
        <div className="chips"><TypeChip type="law" /><TypeChip type="numbers" /><TypeChip type="rewrite" /><Chip text={S.linked} kind="chip--quiet" /></div>
      </Sec>

      <Sec id="st-prog" title="Етапи на законопроект">
        <ol className="progress">
          <li className="done"><span className="dot" aria-hidden="true" /><span><span className="st">Внесен</span><span className="vh"> (завършен етап)</span></span></li>
          <li className="cur"><span className="dot" aria-hidden="true" /><span><span className="st">Доклад за второ гласуване</span><span className="vh"> (текущ етап)</span></span></li>
          <li className="todo"><span className="dot" aria-hidden="true" /><span><span className="st">Второ гласуване</span><span className="vh"> (предстои)</span></span></li>
        </ol>
        <p className="small muted">Запълнен кръг: завършен. Кръг с точка: текущ. Прекъснат кръг: предстои.</p>
      </Sec>

      <Sec id="st-num" title="Числа: закръгляне, което не е сигнал">
        <p>
          Пример от данните: § 24 от {D.billsMain['52-602-01-29'].title.replace(/^Законопроект/, 'законопроекта')}, <span className="mono">52-602-01-29</span>.
          Предложение на н.п. Красимир Иванов по реда на чл. 79, ал. 8, т. 2 от ПОДНС. Разликата е под 1 евро за всяка сума, затова е свита в редакционните промени.
        </p>
        <details>
          <summary>3 редакционни промени: закръгляне на глоби</summary>
          <div className="body"><div className="tablewrap"><table>
            <caption>Суми в § 24, внесен текст → предложение</caption>
            <thead><tr><th scope="col">Алинея</th><th scope="col">Внесен текст</th><th scope="col"><span className="vh">посока</span></th><th scope="col">Предложение</th></tr></thead>
            <tbody>{FINES.map(([al, a, b]) => <tr key={al}><td>{al}</td><td>{Range(a)}</td><td className="arrow" aria-hidden="true">→</td><td>{Range(b)}</td></tr>)}</tbody>
          </table></div></div>
        </details>
      </Sec>

      <Sec id="st-labels" title="Автоматично създаден текст">
        <details>
          <summary>AI резюме — провери в оригинала</summary>
          <div className="body"><p className="muted">В макета няма резюме: функцията още не е изградена. Тук ще стоят едно-две изречения, винаги под цитата и сравнението.</p></div>
        </details>
        <div className="msg msg--dashed">
          <p className="label-line"><Chip text="OCR" kind="chip--quiet" /><span>прочетено автоматично от сканиран документ — провери в оригинала</span></p>
          <p className="small"><a href={safe(B.pdf)}>Оригиналът: внесен законопроект {B.sign} (PDF)</a></p>
        </div>
      </Sec>

      <Sec id="st-partial" title="Непълно сравнение">
        <div className="msg">
          <h3>Не успяхме да сравним 3 параграфа</h3>
          <p>Показваме ги като връзки към доклада, без догадки за съдържанието им.</p>
          <p className="small">Пример за разположение. Броят идва от разчитането на доклада.</p>
        </div>
        <div className="msg msg--dashed">
          <h3>Не успяхме да сравним този параграф</h3>
          <p>Вижте оригинала: <a href={safe(B.report.url)}>доклад за второ гласуване № {B.report.stan}</a>.</p>
        </div>
      </Sec>

      <Sec id="st-bill" title="Законопроект без доклад">
        <div className="msg"><h3>Още няма доклад за второ гласуване</h3><p>Сравнението се появява, когато водещата комисия публикува доклада си. Дотогава виждате внесения текст и етапите.</p></div>
        <div className="msg"><h3>Докладът е проект</h3><p>Комисията още не е гласувала. На мястото на решенията стои „подкрепя / не подкрепя“, затова не показваме решения. Сигналите тук са предварителни.</p></div>
      </Sec>

      <Sec id="st-empty" title="Празни резултати и грешки">
        <div className="msg"><h3>Няма сигнали с тези филтри</h3><p>Последният филтър, който премахна всички редове: вид „числа и дати“. <Link to="/signali">Изчистете филтрите</Link>.</p></div>
        <div className="msg"><h3>Няма сигнали за този закон</h3><p>Абонаментът за закона работи: новите сигнали ще се появят в него.</p></div>
        <div className="msg"><h3>Данните временно не са достъпни</h3><p>Документите са на <a href="https://www.parliament.bg/bg/bills">parliament.bg</a>. Опитайте отново по-късно.</p></div>
      </Sec>
      <p className="standing">{S.standing}</p>
    </div></div>
  )
}
