import { useEffect } from 'react'
import Footer from './components/Footer.jsx'
import Header from './components/Header.jsx'
import Examples from './pages/Examples.jsx'
import Home from './pages/Home.jsx'
import How from './pages/How.jsx'
import LimitsPage from './pages/LimitsPage.jsx'
import NotFound from './pages/NotFound.jsx'
import Search from './pages/Search.jsx'
import { useLocation } from './router.jsx'

const TITLES = {
  '/': 'Trace — виж кои други закони се променят вътре',
  '/search': 'Търси закон — Trace',
  '/examples': 'Примери — Trace',
  '/how': 'Как работи — Trace',
  '/limits': 'Ограничения — Trace',
}

export default function App() {
  const { path, search, hash } = useLocation()

  useEffect(() => {
    document.title = TITLES[path] ?? 'Trace'
    if (!hash) window.scrollTo({ top: 0, behavior: 'instant' })
  }, [path, hash])

  let page = <NotFound />
  if (path === '/') page = <Home />
  else if (path === '/search') page = <Search query={new URLSearchParams(search).get('q') ?? ''} />
  else if (path === '/examples') page = <Examples hash={hash} />
  else if (path === '/how') page = <How />
  else if (path === '/limits') page = <LimitsPage />

  return (
    <>
      <a className="skip" href="#main">Към съдържанието</a>
      <Header path={path} />
      <main id="main">{page}</main>
      <Footer />
    </>
  )
}
