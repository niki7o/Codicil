import { useApi } from '../api.js'
import AddedList from '../components/AddedList.jsx'
import HowToUse from '../components/HowToUse.jsx'
import Scope from '../components/Scope.jsx'
import SearchForm from '../components/SearchForm.jsx'
import Status from '../components/Status.jsx'
import SummaryCard from '../components/SummaryCard.jsx'
import { SNAPSHOT_DATE } from '../format.js'
import { Link } from '../router.jsx'

export default function Home() {
  const stats = useApi('/api/stats')
  const examples = useApi('/api/examples')
  const added = useApi('/api/signals?type=added&limit=50')
  const s = stats.data

  return (
    <>
      <div className="wrap">
        <div className="panel">
          <div>
            <p className="badge">Данни на Народното събрание към {SNAPSHOT_DATE}</p>
            <h1 tabIndex={-1}>Виж кои други закони се <em>променят вътре.</em></h1>
            <p className="lead">Заглавието на един законопроект назовава един закон, но вътре може да се променят и други. Codicil ти показва къде се променя законът, който те интересува, докъде е стигнала промяната и къде да я провериш.</p>
            <SearchForm />
            <Scope stats={s} />
          </div>
          <HowToUse />
        </div>
        <Status error={stats.error} onRetry={stats.retry} />
      </div>

      <section className="wrap block" aria-labelledby="brief-title">
        <h2 id="brief-title">Три примера, проверени от човек</h2>
        <p className="block-sub">Сверени са с доклада на комисията преди второто гласуване.</p>
        <Status loading={examples.loading} error={examples.error} onRetry={examples.retry} />
        <div className="cards">
          {examples.data?.items.map((example) => <SummaryCard key={example.id} example={example} />)}
        </div>
      </section>

      <section className="wrap block" aria-labelledby="added-title">
        <h2 id="added-title">Промени, добавени между двете гласувания</h2>
        <p className="block-sub">Промени на други закони, които не са били във внесения законопроект. Приложението ги откри в докладите на комисиите и в стенограмите.</p>
        <Status loading={added.loading} error={added.error} onRetry={added.retry} />
        {added.data && <AddedList records={added.data.items} />}
      </section>

      <div className="loud">
        <section className="wrap" aria-labelledby="loud-title">
          <h2 id="loud-title">Системата разчита на мълчанието ти. Вдигни шум!</h2>
          <p>Организации и граждани могат да изпращат писмени становища до Народното събрание.</p>
          <p><Link to="/guide#action">Какво можеш да направиш</Link></p>
        </section>
      </div>
    </>
  )
}
