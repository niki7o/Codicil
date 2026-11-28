import { useEffect, useState } from 'react'
import { useApi } from '../api.js'
import ResultCard from '../components/ResultCard.jsx'
import SearchForm from '../components/SearchForm.jsx'
import Status from '../components/Status.jsx'
import { Link } from '../router.jsx'

const STEP = 10
const MAX = 50 // the API's largest page

export default function Search({ query }) {
  const [limit, setLimit] = useState(STEP)
  const [offset, setOffset] = useState(0)
  useEffect(() => { setLimit(STEP); setOffset(0) }, [query])

  const term = query.trim()
  const tooShort = term.length > 0 && term.length < 3
  const path = term.length >= 3
    ? `/api/signals?${new URLSearchParams({ law: term, limit: String(limit), offset: String(offset) })}`
    : null
  const result = useApi(path)
  const stats = useApi('/api/stats')
  const examples = useApi('/api/examples')
  const total = result.data?.total ?? 0
  const shownTo = offset + (result.data?.items.length ?? 0)

  function more() {
    if (limit < MAX) setLimit(limit + STEP)
    else { setOffset(offset + MAX); setLimit(STEP) }
  }

  return (
    <>
      <section className="wrap page-head">
        <h1>Търси закон</h1>
        <p className="sec-intro">Напиши име на закон и виж в кои обхванати законопроекти се променя.</p>
        <SearchForm initial={query} billsWithText={stats.data?.billsWithText} />
      </section>
      {term && (
        <section className="wrap block" aria-live="polite">
          <div className="res-head">
            <h2>{tooShort ? 'Напиши поне 3 букви' : result.data ? (total ? `Намерени записи: ${total}` : 'Няма намерен запис') : 'Резултати'}</h2>
            <Link to="/search">Изчисти търсенето</Link>
          </div>
          <Status loading={result.loading} error={result.error} onRetry={result.retry} />
          {offset > 0 && result.data && (
            <p className="meta">
              Записи {offset + 1}–{shownTo}.{' '}
              <button className="link-btn" type="button" onClick={() => { setOffset(0); setLimit(STEP) }}>Към началото</button>
            </p>
          )}
          {result.data && total === 0 && (
            <p className="empty">В обхванатите документи не открихме изменение на „{term}“. Това не значи, че такова няма. Опитай с част от името и провери в parliament.bg.</p>
          )}
          {result.data?.items.map((record) => (
            <ResultCard key={`${record.sign}-${record.par}-${record.law}`} record={record} standing={examples.data?.standing} />
          ))}
          {result.data && shownTo < total && (
            <button className="btn" type="button" onClick={more}>Покажи още</button>
          )}
        </section>
      )}
    </>
  )
}
