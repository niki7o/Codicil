import { useApi } from '../api.js'
import AddedList from '../components/AddedList.jsx'
import HowToCheck from '../components/HowToCheck.jsx'
import MakeNoise from '../components/MakeNoise.jsx'
import SearchForm from '../components/SearchForm.jsx'
import StatTiles from '../components/StatTiles.jsx'
import Status from '../components/Status.jsx'
import SummaryCard from '../components/SummaryCard.jsx'
import { isPassed } from '../format.js'
import { Link } from '../router.jsx'

export default function Home() {
  const stats = useApi('/api/stats')
  const examples = useApi('/api/examples')
  const added = useApi('/api/signals?type=added&limit=50')

  return (
    <>
      <div className="wrap">
        <div className="panel">
          <div>
            <span className="badge">52-ро Народно събрание · данни към 28.11.2026 г.</span>
            <h1>Виж кои други закони се <em>променят вътре.</em></h1>
            <p className="lead">Заглавието на един законопроект често назовава един закон. Вътре може да се променят и други. Trace ги показва с цитат и връзка към източника.</p>
            <div className="cta">
              <Link className="pill solid" to="/examples">Виж трите примера →</Link>
              <Link className="pill line" to="/how">Как работи</Link>
            </div>
            <SearchForm billsWithText={stats.data?.billsWithText} />
          </div>
          <StatTiles stats={stats.data} />
        </div>
        <Status error={stats.error} onRetry={stats.retry} />
      </div>

      <section className="wrap block" aria-labelledby="brief-title">
        <h2 id="brief-title">Три сигнала накратко</h2>
        <p className="block-sub">Сверени с докладите за второ гласуване. Автоматични сигнали за преглед от човек, не оценка на законосъобразността.</p>
        <Status loading={examples.loading} error={examples.error} onRetry={examples.retry} />
        <div className="cards">
          {examples.data?.items.map((example) => <SummaryCard key={example.id} example={example} />)}
        </div>
      </section>

      <section className="wrap block" aria-labelledby="added-title">
        <h2 id="added-title">Добавки между първо и второ четене</h2>
        <p className="block-sub">Открити автоматично в докладите; показани са тези с намерен ред от гласуването в стенограмата.</p>
        <div className="split">
          <div>
            <Status loading={added.loading} error={added.error} onRetry={added.retry} />
            {added.data && <AddedList records={added.data.items.filter(isPassed)} />}
          </div>
          <HowToCheck />
        </div>
      </section>

      <MakeNoise />
    </>
  )
}
