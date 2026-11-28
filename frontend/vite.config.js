import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// In development the API runs on :5080; the browser only ever talks to one origin.
export default defineConfig({
  plugins: [react()],
  server: { port: 5174, proxy: { '/api': 'http://127.0.0.1:5080' } },
})
