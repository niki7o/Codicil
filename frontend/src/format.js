export const bgDate = (iso) => (iso ? `${iso.slice(0, 10).split('-').reverse().join('.')} г.` : '')

// Only links to the National Assembly and the State Gazette are ever rendered.
export const isOfficial = (url) => /^https:\/\/(www\.|dv\.)?parliament\.bg\//.test(url ?? '')

export const isPassed = (record) => record.status.includes('Приет в пленарна зала')
