// High-level AI-confirmed changes: from the API (backend/main.py), or, when it is not running, from the copy saved
// with the build (public/data/ai_changes.json, written by pipeline/ai_changes.py). Both hold the same data.
import { useEffect, useState } from 'react'

let saved = null
async function savedCopy() {
  saved ??= fetch('/data/ai_changes.json').then((r) => (r.ok ? r.json() : Promise.reject(new Error('no saved copy'))))
  return saved
}

async function api(url) {
  const r = await fetch(url, { headers: { Accept: 'application/json' } })
  const json = (r.headers.get('content-type') || '').includes('json')
  // only the API's own JSON 404 means "no such bill"; a plain 404 (no API behind this address) falls back to the saved copy
  if (r.status === 404 && json) return { notFound: true }
  if (r.ok && json) return r.json()
  throw new Error('no api')
}

const FROM_SAVED = {
  all: (d) => d,
  bills: (d) => ({ generated: d.generated, count: d.bills.length, bills: d.bills }),
  bill: (d, sign) => {
    const bill = d.bills.find((b) => b.sign === sign)
    if (!bill) return { notFound: true }
    const items = d.items.filter((i) => i.bill === sign)
    return { generated: d.generated, aiLabel: d.aiLabel, standing: d.standing, bill, count: items.length, items }
  },
}
const URLS = { all: () => '/api/ai-changes', bills: () => '/api/bills', bill: (sign) => `/api/bills/${encodeURIComponent(sign)}` }

export async function loadAi(kind, sign) {
  try {
    return { ...(await api(URLS[kind](sign))), source: 'api' }
  } catch {
    return { ...FROM_SAVED[kind](await savedCopy(), sign), source: 'saved' }
  }
}

export function useAi(kind, sign) {
  const [state, setState] = useState({ status: 'loading' })
  useEffect(() => {
    let live = true
    setState({ status: 'loading' })
    loadAi(kind, sign)
      .then((d) => live && setState(d.notFound ? { status: 'notfound' } : { status: 'ok', d }))
      .catch(() => live && setState({ status: 'error' }))
    return () => { live = false }
  }, [kind, sign])
  return state
}

// The whole report of one bill (bill text next to committee text), loaded only when its page is opened.
export function useBillText(sign) {
  const [state, setState] = useState({ status: 'loading' })
  useEffect(() => {
    let live = true
    const get = async () => {
      try {
        return await api(`/api/bills/${encodeURIComponent(sign)}/text`)   // a 404 from the server is the answer
      } catch { /* server not reachable: fall back to the saved copy */ }
      const r = await fetch(`/data/bills/${encodeURIComponent(sign)}.json`)
      if (!r.ok || !(r.headers.get('content-type') || '').includes('json')) return { notFound: true }
      return r.json()
    }
    get().then((d) => live && setState(d.notFound ? { status: 'notfound' } : { status: 'ok', d }))
      .catch(() => live && setState({ status: 'error' }))
    return () => { live = false }
  }, [sign])
  return state
}

// Every signal of every type (pipeline/signals.py): the one data source for Signals, Laws and the bill pages.
let signalsSaved = null
export function useSignals() {
  const [state, setState] = useState({ status: 'loading' })
  useEffect(() => {
    let live = true
    const get = async () => {
      try { return { ...(await api('/api/signals')), source: 'api' } } catch { /* saved copy */ }
      signalsSaved ??= fetch('/data/signals.json').then((r) => (r.ok ? r.json() : Promise.reject(new Error('no data'))))
      return { ...(await signalsSaved), source: 'saved' }
    }
    get().then((d) => live && setState({ status: 'ok', d })).catch(() => live && setState({ status: 'error' }))
    return () => { live = false }
  }, [])
  return state
}

// A bill's status and timeline from parliament.bg's records (pipeline/statuses.py)
let statusesSaved = null
export function useStatus(sign) {
  const [state, setState] = useState({ status: 'loading' })
  useEffect(() => {
    let live = true
    const get = async () => {
      try {
        return await api(`/api/bills/${encodeURIComponent(sign)}/status`)
      } catch { /* server not reachable: saved copy */ }
      statusesSaved ??= fetch('/data/statuses.json').then((r) => (r.ok ? r.json() : Promise.reject(new Error('no data'))))
      const all = await statusesSaved
      return all.bills[sign] ? { ...all.bills[sign], source: all.source } : { notFound: true }
    }
    get().then((d) => live && setState(d.notFound ? { status: 'notfound' } : { status: 'ok', d }))
      .catch(() => live && setState({ status: 'error' }))
    return () => { live = false }
  }, [sign])
  return state
}

export const fd = (d) => (d ? d.slice(0, 10).split('-').reverse().join('.') : '')
export const sourceNote = (d) => (d.source === 'api' ? 'от сървъра' : 'запазено копие на данните')
