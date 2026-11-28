export const SNAPSHOT_DATE = '28.11.2026 г.'

export const bgDate = (iso) => (iso ? `${iso.slice(0, 10).split('-').reverse().join('.')} г.` : '')

// Only links to the National Assembly and the State Gazette are ever rendered.
export const isOfficial = (url) => /^https:\/\/(www\.|dv\.)?parliament\.bg\//.test(url ?? '')

// "69/2026" -> "брой 69 от 2026 г."
export const gazetteIssue = (dv) => {
  const [issue, year] = (dv ?? '').split('/')
  return issue ? `брой ${issue}${year ? ` от ${year} г.` : ''}` : ''
}

// Abbreviations as printed in parliament records, written out for readers who do not know them.
export function plainNames(text) {
  return (text ?? '')
    .replace(/гр\.\s?н\.\s?п\./g, 'група народни представители')
    .replace(/(^|[\s(;,:])н\.\s?п\.\s?/g, '$1')
    .replace(/ПОДНС/g, 'Правилника на Народното събрание')
}

// "Закон за хазарта" -> "Закона за хазарта" for use after a preposition ("променя ...").
export function definite(law) {
  return law.replace(/^Закон(?=\s)/, 'Закона').replace(/^Кодекс(?=\s)/, 'Кодекса')
}
