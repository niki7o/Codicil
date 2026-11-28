import { useEffect, useRef, useState } from 'react'
import { normalise, useApi } from '../api.js'
import { Legend } from '../components/HowToUse.jsx'
import ResultCard from '../components/ResultCard.jsx'
import Scope from '../components/Scope.jsx'
import SearchForm, { searchPath } from '../components/SearchForm.jsx'
import Status from '../components/Status.jsx'
import { Link, navigate } from '../router.jsx'

const STEP = 10
const MAX = 50 // the API's largest page

// Words in almost every law name; they would match everything.
const GENERIC = new Set(['закон', 'закона', 'законът', 'кодекс', 'кодекса', 'кодексът'])

// Laws that share a word with the query, for the "nothing found" message.
function suggestions(query, laws) {
  const words = normalise(query).split(' ').filter((w) => w.length >= 4 && !GENERIC.has(w)).map((w) => w.slice(0, 5))
  if (!words.length || !laws) return []
  return laws.filter((law) => words.some((w) => normalise(law).includes(w))).slice(0, 6)
}

export default function Search({ query, type }) {
  const [limit, setLimit] = useState(STEP)
  const [offset, setOffset] = useState(0)
  const focusIndex = useRef(null)
  const headings = useRef([])
  useEffect(() => { setLimit(STEP); setOffset(0) }, [query, type])

  const term = query.trim()
  const path = term.length >= 3
    ? `/api/signals?${new URLSearchParams({ law: term, type, limit: String(limit), offset: String(offset) })}`
    : null
  const result = useApi(path)
  const stats = useApi('/api/stats')
  const laws = useApi(result.data?.total === 0 ? '/api/laws' : null)
  const items = result.data?.items ?? []
  const total = result.data?.total ?? 0
  const shownTo = offset + items.length

  // After "Покажи още", move focus to the first new result so keyboard and screen reader users continue there.
  useEffect(() => {
    if (focusIndex.current !== null && items.length > focusIndex.current) {
      headings.current[focusIndex.current]?.focus()
      focusIndex.current = null
    }
  }, [items.length])

  function more() {
    if (limit < MAX) { focusIndex.current = items.length; setLimit(limit + STEP) }
    else { focusIndex.current = 0; setOffset(offset + MAX); setLimit(STEP) }
  }

  return (
    <>
      <section className="wrap page-head">
        <h1 tabIndex={-1}>Търси закон</h1>
        <p className="sec-intro">Виж в кои законопроекти се променя законът, който те интересува.</p>
        <SearchForm initial={query} type={type} autoFocus={!term} />
        <fieldset className="filter">
          <legend>Покажи</legend>
          {[['all', 'Всички резултати'], ['added', 'Само промени, добавени между двете гласувания']].map(([value, label]) => (
            <label key={value}>
              <input type="radio" name="type" value={value} checked={type === value}
                onChange={() => term.length >= 3 && navigate(searchPath(term, value), { replace: true })}
                disabled={term.length < 3} />
              {label}
            </label>
          ))}
        </fieldset>
        <Scope stats={stats.data} />
      </section>
      {term.length >= 3 && (
        <section className="wrap block" aria-labelledby="res-title">
          <div className="res-head">
            <h2 id="res-title">Резултати за „{term}“</h2>
            <Link to="/search">Изчисти търсенето</Link>
          </div>
          <p className="count" role="status">
            {result.data ? (total ? `Намерени: ${total}. Подредени от най-новия законопроект.` : 'Няма намерени резултати.') : ''}
          </p>
          {total > 0 && (
            <div className="legend-box">
              <p className="legend-title">Знаците при „Докъде е стигнал“:</p>
              <Legend />
              <Link to="/guide#words">Какво означават думите в резултатите</Link>
            </div>
          )}
          <Status loading={result.loading} error={result.error} onRetry={result.retry} />
          {result.data && total === 0 && (
            <div className="empty">
              <p>В законопроектите, които обхващаме, не открихме промяна на „{term}“. Това не означава, че такава няма.</p>
              {suggestions(term, laws.data).length > 0 && (
                <>
                  <p>Може би търсиш:</p>
                  <ul className="suggest">
                    {suggestions(term, laws.data).map((law) => (
                      <li key={law}><Link to={searchPath(law, type)}>{law}</Link></li>
                    ))}
                  </ul>
                </>
              )}
              <p>Опитай с по-кратка част от името или провери на сайта на Народното събрание.</p>
            </div>
          )}
          {offset > 0 && result.data && (
            <p className="meta">
              Показани са резултати от {offset + 1} до {shownTo}.{' '}
              <button className="text-btn" type="button" onClick={() => { setOffset(0); setLimit(STEP) }}>Към първите резултати</button>
            </p>
          )}
          <div className="results">
            {items.map((record, index) => (
              <ResultCard key={`${record.sign}-${record.par}-${record.law}`} record={record}
                ref={(node) => { headings.current[index] = node }} />
            ))}
          </div>
          {result.data && shownTo < total && (
            <button className="btn" type="button" onClick={more}>Покажи още резултати ({total - shownTo} остават)</button>
          )}
        </section>
      )}
    </>
  )
}
