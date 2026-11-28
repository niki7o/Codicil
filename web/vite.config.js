import net from 'node:net'
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

const API_PORT = 5080

function apiIsRunning() {
  return new Promise((resolve) => {
    const socket = net.connect({ host: '127.0.0.1', port: API_PORT })
    const done = (up) => { socket.destroy(); resolve(up) }
    socket.setTimeout(800, () => done(false))
    socket.once('connect', () => done(true))
    socket.once('error', () => done(false))
  })
}

// Without a backend, answer /api with an empty non-JSON reply. The app then uses the saved data
// (see src/api.js) and there are no proxy errors in the terminal or the browser console.
const noApi = {
  name: 'no-api',
  configureServer(server) {
    server.middlewares.use('/api', (request, response) => {
      response.setHeader('Content-Type', 'text/plain')
      response.end()
    })
    server.config.logger.info(`No API on :${API_PORT}, using saved data. Restart after starting the API.`)
  },
}

// In development the API runs on :5080; the browser only ever talks to one origin.
export default defineConfig(async ({ command }) => {
  const live = command !== 'serve' || (await apiIsRunning())
  return {
    plugins: [react(), !live && noApi],
    server: { port: 5174, proxy: live ? { '/api': `http://127.0.0.1:${API_PORT}` } : undefined },
  }
})
