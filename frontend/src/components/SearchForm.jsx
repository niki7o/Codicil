import { useEffect, useId, useState } from 'react'
import { useApi } from '../api.js'
import { navigate } from '../router.jsx'

const SAMPLES = ['Кодекс на труда', 'Закон за здравето', 'Закон за хазарта', 'Кодекс за социално осигуряване']

export function searchPath(law, type) {
  const params = new URLSearchParams({ q: law.trim() })
  if (type === 'added') params.set('type', 'added')
  return `/search?${params}`
}

export default function SearchForm({ initial = '', type = 'all', autoFocus = false }) {
  const [value, setValue] = useState(initial)
  const [error, setError] = useState('')
  const laws = useApi('/api/laws')
  const hintId = useId()
  const errorId = useId()
  useEffect(() => { setValue(initial); setError('') }, [initial])

  function go(law) {
    if (law.trim().length < 3) {
      setError('Напиши поне 3 букви от името на закона.')
      document.getElementById('q')?.focus()
      return
    }
    setError('')
    navigate(searchPath(law, type))
  }

  return (
    <form className="search" role="search" noValidate onSubmit={(event) => { event.preventDefault(); go(value) }}>
      <label htmlFor="q">Кой закон те интересува?</label>
      <p className="hint" id={hintId}>Например „Кодекс на труда“. Можеш да напишеш и част от името.</p>
      <div className="field">
        <input id="q" type="search" autoComplete="off" list="lawlist" maxLength={120} autoFocus={autoFocus}
          value={value} onChange={(event) => { setValue(event.target.value); if (error) setError('') }}
          aria-describedby={error ? `${hintId} ${errorId}` : hintId} aria-invalid={error ? 'true' : undefined} />
        <button type="submit">Търси</button>
      </div>
      {error && <p className="error" id={errorId} role="alert">{error}</p>}
      <datalist id="lawlist">{laws.data?.map((law) => <option key={law} value={law} />)}</datalist>
      <div className="samples">
        <p className="samples-label" id={`${hintId}-s`}>Често търсени:</p>
        <ul aria-labelledby={`${hintId}-s`}>
          {SAMPLES.map((law) => (
            <li key={law}><button type="button" className="chip" onClick={() => { setValue(law); go(law) }}>{law}</button></li>
          ))}
        </ul>
      </div>
    </form>
  )
}
