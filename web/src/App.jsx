import { useEffect, useRef } from 'react'
import { Footer, Header } from './layout.jsx'
import AiChanges from './pages/AiChanges.jsx'
import Bill from './pages/Bill.jsx'
import BillAi, { BillIndex } from './pages/BillAi.jsx'
import Home from './pages/Home.jsx'
import How from './pages/How.jsx'
import Laws from './pages/Laws.jsx'
import NotFound from './pages/NotFound.jsx'
import Signal from './pages/Signal.jsx'
import Signals from './pages/Signals.jsx'
import States from './pages/States.jsx'
import { useLocation } from './router.jsx'
import { S, TITLES } from './strings.js'
import { B } from './ui.jsx'

function route(path) {
  if (path === '/') return ['home', <Home />]
  if (path === '/signali') return ['signals', <Signals />]
  if (path === '/ai-promeni') return ['ai', <AiChanges />]
  if (path === '/zakoni') return ['laws', <Laws />]
  if (path === '/kak-raboti') return ['how', <How />]
  if (path === '/sastoyaniya') return ['states', <States />]
  if (path === `/zakonoproekt/${B.sign}`) return ['bill', <Bill />]
  if (path === '/zakonoproekt' || path === '/zakonoproekt/') return ['bills', <BillIndex />]
  const m = path.match(/^\/zakonoproekt\/(\d{2}-\d{3}-\d{2}-\d{1,4})\/?$/)
  if (m) return ['billai', <BillAi key={m[1]} sign={m[1]} />]
  if (path === `/signal/${B.sign}-p102`) return ['signal', <Signal />]
  return ['notfound', <NotFound />]
}

export default function App() {
  const { path, search, hash } = useLocation()
  const [key, page] = route(path)

  useEffect(() => {
    const sign = path.split('/')[2]
    document.title = TITLES[key] ?? (key === 'billai' ? `Законопроект ${sign} · Codicil` : key === 'bill' ? `${B.sign}, ${B.title} · Codicil` : `§ 102 (нов), ${B.s102.law} · Codicil`)
    document.body.dataset.page = key // page-specific styles (home bands, inner-page head band)
  }, [key, path])

  // After a navigation (not on first load or refresh): go to the anchor if there is one,
  // otherwise to the top, and move focus to the heading for screen-reader and keyboard users.
  const last = useRef(null)
  useEffect(() => {
    const here = path + search + hash
    const firstLoad = last.current === null
    if (last.current === here) return
    last.current = here
    if (hash) {
      requestAnimationFrame(() => document.getElementById(decodeURIComponent(hash.slice(1)))?.scrollIntoView())
      return
    }
    if (firstLoad) return
    window.scrollTo({ top: 0, behavior: 'instant' })
    document.querySelector('main h1')?.focus({ preventScroll: true })
  }, [path, search, hash])

  function skip(event) {
    event.preventDefault()
    const main = document.getElementById('main')
    main.focus()
    main.scrollIntoView()
  }

  return (
    <>
      <a className="skip" href="#main" onClick={skip}>{S.skip}</a>
      <Header path={path} />
      <main id="main" tabIndex={-1} key={path}>{page}</main>
      <Footer />
    </>
  )
}
