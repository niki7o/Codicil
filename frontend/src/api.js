import { useEffect, useState } from 'react'

// Reads from the API. If the API cannot be reached (no server, or a static host without /api),
// the same answers are computed from the saved copy in /data/snapshot.json, and the app says so.

let snapshot = null
const listeners = new Set()
let usingSnapshot = false

function setUsingSnapshot(value) {
  if (usingSnapshot === value) return
  usingSnapshot = value
  listeners.forEach((listener) => listener(value))
}

export function useSnapshotMode() {
  const [value, setValue] = useState(usingSnapshot)
  useEffect(() => {
    listeners.add(setValue)
    setValue(usingSnapshot)
    return () => listeners.delete(setValue)
  }, [])
  return value
}

function loadSnapshot() {
  snapshot ??= fetch('/data/snapshot.json', { headers: { Accept: 'application/json' } }).then((response) => {
    if (!response.ok) throw new Error('No saved data')
    return response.json()
  })
  snapshot.catch(() => { snapshot = null })
  return snapshot
}

// Same folding as the API: case, quotation marks, spaces and the definite forms Закона / Кодекса.
export function normalise(text) {
  return text.toLowerCase().replace(/[„“"]/g, '').replace(/\s+/g, ' ')
    .replaceAll('закона ', 'закон ').replaceAll('кодекса ', 'кодекс ').trim()
}

function answerFromSnapshot(path, data) {
  const url = new URL(path, window.location.origin)
  if (url.pathname === '/api/stats') return data.stats
  if (url.pathname === '/api/laws') return data.laws
  if (url.pathname === '/api/examples') return data.examples
  if (url.pathname === '/api/signals') {
    const law = normalise(url.searchParams.get('law') ?? '')
    const type = url.searchParams.get('type') ?? 'all'
    const limit = Math.min(Number(url.searchParams.get('limit') ?? 10), 50)
    const offset = Number(url.searchParams.get('offset') ?? 0)
    const rows = data.signals
      .filter((r) => (!law || normalise(r.law).includes(law)) && (type === 'all' || (r.kind === 'added') === (type === 'added')))
      .sort((a, b) => (b.date ?? '').localeCompare(a.date ?? ''))
    return { items: rows.slice(offset, offset + limit), total: rows.length, limit, offset }
  }
  throw new Error(`Not in the saved data: ${url.pathname}`)
}

async function getJson(path, signal) {
  let response = null
  try {
    response = await fetch(path, { signal, headers: { Accept: 'application/json' } })
  } catch (error) {
    if (error.name === 'AbortError') throw error
  }
  const isJson = response?.headers.get('content-type')?.includes('application/json')
  if (response && isJson) {
    if (!response.ok) {
      const error = new Error(`HTTP ${response.status}`)
      error.status = response.status
      throw error
    }
    setUsingSnapshot(false)
    return response.json()
  }
  const data = await loadSnapshot()
  setUsingSnapshot(true)
  return answerFromSnapshot(path, data)
}

// Loads one GET endpoint. A null path means "nothing to load".
export function useApi(path) {
  const [state, setState] = useState({ path: null, data: null, error: null })
  const [attempt, setAttempt] = useState(0)

  useEffect(() => {
    if (!path) return undefined
    const controller = new AbortController()
    setState({ path: null, data: null, error: null })
    getJson(path, controller.signal)
      .then((data) => setState({ path, data, error: null }))
      .catch((error) => {
        if (error.name !== 'AbortError') setState({ path, data: null, error })
      })
    return () => controller.abort()
  }, [path, attempt])

  const fresh = state.path === path
  return {
    data: fresh ? state.data : null,
    error: fresh ? state.error : null,
    loading: Boolean(path) && !fresh,
    retry: () => setAttempt((n) => n + 1),
  }
}
