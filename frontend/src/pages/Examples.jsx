import { useEffect } from 'react'
import { useApi } from '../api.js'
import CaseCard from '../components/CaseCard.jsx'
import Status from '../components/Status.jsx'

const ORDER = ['case-credit', 'case-budget', 'case-foreigners']

export default function Examples({ hash }) {
  const { data, loading, error, retry } = useApi('/api/examples')

  // The cards arrive after the page, so the jump to #case-… happens once they exist.
  useEffect(() => {
    if (!data || !hash) return
    const heading = document.getElementById(`${hash.slice(1)}-title`)
    heading?.scrollIntoView()
    heading?.focus({ preventScroll: true })
  }, [data, hash])

  return (
    <div className="band" style={{ marginTop: 0 }}>
      <section className="wrap" aria-labelledby="examples-title">
        <h1 id="examples-title" className="page-title" tabIndex={-1}>Три примера, проверени от човек</h1>
        <p className="sec-intro">Текстът на трите примера е сверен с доклада на комисията преди второто гласуване. С обнародвания текст в „Държавен вестник“ е сверен само първият пример.</p>
        <Status loading={loading} error={error} onRetry={retry} />
        {data && [...data.items]
          .sort((a, b) => ORDER.indexOf(a.id) - ORDER.indexOf(b.id))
          .map((example) => <CaseCard key={example.id} example={example} standing={data.standing} />)}
      </section>
    </div>
  )
}
