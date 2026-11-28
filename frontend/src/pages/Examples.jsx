import { useEffect } from 'react'
import { useApi } from '../api.js'
import CaseCard from '../components/CaseCard.jsx'
import Status from '../components/Status.jsx'

const ORDER = ['case-credit', 'case-budget', 'case-foreigners']

export default function Examples({ hash }) {
  const { data, loading, error, retry } = useApi('/api/examples')

  // The cards arrive after the page, so the jump to #case-… happens once they exist.
  useEffect(() => {
    if (data && hash) document.getElementById(hash.slice(1))?.scrollIntoView()
  }, [data, hash])

  return (
    <div className="band" style={{ marginTop: 0 }}>
      <section className="wrap">
        <h1 className="page-title">Три сигнала, сверени с докладите на комисиите</h1>
        <p className="sec-intro">Текстът на тези три примера е сверен с доклада за второ гласуване. С обнародвания текст в „Държавен вестник“ е сверена само промяната за социалното осигуряване (§ 102).</p>
        <Status loading={loading} error={error} onRetry={retry} />
        {data && [...data.items]
          .sort((a, b) => ORDER.indexOf(a.id) - ORDER.indexOf(b.id))
          .map((example) => <CaseCard key={example.id} example={example} standing={data.standing} />)}
      </section>
    </div>
  )
}
