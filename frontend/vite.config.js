import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  // The backend's CORS setting allows only port 5173, so fail instead of picking another port.
  server: { port: 5173, strictPort: true },
})
