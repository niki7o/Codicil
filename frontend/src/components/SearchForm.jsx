import { useEffect, useState } from 'react'
import { useApi } from '../api.js'
import { navigate } from '../router.jsx'

const SAMPLES = ['Кодекс за социално осигуряване', 'Закон за хазарта', 'Кодекс на труда', 'Закон за здравето']

export default function SearchForm({ initial = '', billsWithText }) {
  const [value, setValue] = useState(initial)
  const laws = useApi('/api/laws')
  useEffect(() => setValue(initial), [initial])

  const go = (law) => navigate(`/search?q=${encodeURIComponent(law)}`)

  return (
    <form className="search" role="search" onSubmit={(event) => { event.preventDefault(); go(value) }}>
      <label htmlFor="q">Кой променя моя закон?</label>
      <div className="field">
        <input id="q" type="search" autoComplete="off" placeholder="Име на закон" list="lawlist" maxLength={120}
          value={value} onChange={(event) => setValue(event.target.value)} />
        <button type="submit">Търси</button>
      </div>
      <datalist id="lawlist">{laws.data?.map((law) => <option key={law} value={law} />)}</datalist>
      <div className="chips" aria-label="Примерни търсения">
        {SAMPLES.map((law) => (
          <button key={law} type="button" className="chip" onClick={() => { setValue(law); go(law) }}>{law}</button>
        ))}
      </div>
      <p className="scope">
        Търсенето обхваща {billsWithText ?? '…'} законопроекта от 52-рото НС с номер 52-602 и прочетен текст, плюс подкрепените добавки,
        открити в докладите. Не са всички законопроекти. Липсата на резултат не значи, че законът не се променя.
      </p>
    </form>
  )
}
