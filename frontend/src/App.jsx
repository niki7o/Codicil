import { useEffect, useRef } from 'react'
import { useSnapshotMode } from './api.js'
import Footer from './components/Footer.jsx'
import Header from './components/Header.jsx'
import { SNAPSHOT_DATE } from './format.js'
import Examples from './pages/Examples.jsx'
import Guide from './pages/Guide.jsx'
import Home from './pages/Home.jsx'
import NotFound from './pages/NotFound.jsx'
import Search from './pages/Search.jsx'
import { navigate, useLocation } from './router.jsx'

const TITLES = {
  '/': 'Codicil: виж кои други закони се променят вътре',
  '/search': 'Търси закон · Codicil',
  '/examples': 'Три проверени примера · Codicil',
  '/guide': 'Как да четем резултата · Codicil',
}
// Earlier addresses keep working.
const MOVED = { '/how': '/guide#what', '/limits': '/guide#limits' }

export default function App() {
  const { path, search, hash } = useLocation()
  const saved = useSnapshotMode()
  const first = useRef(true)

  useEffect(() => {
    if (MOVED[path]) navigate(MOVED[path], { replace: true })
  }, [path])

  // On every page change after the first: start at the top and move focus to the page heading,
  // so screen reader and keyboard users hear and continue from the new page.
  useEffect(() => {
    document.title = TITLES[path] ?? 'Страницата не е намерена · Codicil'
    if (first.current) { first.current = false; return }
    if (hash) return
    window.scrollTo({ top: 0, behavior: 'instant' })
    document.querySelector('main h1')?.focus({ preventScroll: true })
  }, [path, search, hash])

  const params = new URLSearchParams(search)
  let page = <NotFound />
  if (path === '/') page = <Home />
  else if (path === '/search') page = <Search query={params.get('q') ?? ''} type={params.get('type') === 'added' ? 'added' : 'all'} />
  else if (path === '/examples') page = <Examples hash={hash} />
  else if (path === '/guide') page = <Guide hash={hash} />
  else if (MOVED[path]) page = null

  function skip(event) {
    event.preventDefault()
    const main = document.getElementById('main')
    main.focus()
    main.scrollIntoView()
  }

  return (
    <>
      <a className="skip" href="#main" onClick={skip}>Към основното съдържание</a>
      <Header path={path} />
      {saved && (
        <p className="saved-note wrap" role="status">
          Сървърът не отговаря. Показваме запазеното копие на данните към {SNAPSHOT_DATE} Търсенето и примерите работят.
        </p>
      )}
      <main id="main" tabIndex={-1}>{page}</main>
      <Footer />
    </>
  )
}
