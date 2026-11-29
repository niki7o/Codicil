import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { load } from './data.js'
import './styles.css'

const root = createRoot(document.getElementById('root'))

// The pages read the data when their modules load, so they are imported only after the data has arrived.
async function start() {
  root.render(<p className="boot" role="status">Зареждане на данните…</p>)
  try {
    await load()
  } catch {
    root.render(
      <div className="boot" role="alert">
        <h1>Данните временно не са достъпни</h1>
        <p>Документите са на <a href="https://www.parliament.bg/bg/bills">parliament.bg</a>. Опитайте отново по-късно.</p>
      </div>,
    )
    return
  }
  const { default: App } = await import('./App.jsx')
  root.render(
    <StrictMode>
      <App />
    </StrictMode>,
  )
}

start()
