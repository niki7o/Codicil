// Loads the data the app shows: from the API (/api/web), or from the saved copy (/data/web.json)
// when the API cannot be reached. The rest of the app reads it through getData() after load() resolves.
let data = null
let source = null

export async function load() {
  try {
    const res = await fetch('/api/web', { headers: { Accept: 'application/json' } })
    if (!res.ok) throw new Error(`API ${res.status}`)
    data = await res.json()
    source = 'api'
  } catch {
    const res = await fetch('/data/web.json', { headers: { Accept: 'application/json' } })
    if (!res.ok) throw new Error(`Saved data ${res.status}`)
    data = await res.json()
    source = 'saved'
  }
  return data
}

export const getData = () => data
// 'api' when the data came from the server, 'saved' when the app fell back to the saved copy
export const getSource = () => source
