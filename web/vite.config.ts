/// <reference types="vitest/config" />
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

export default defineConfig({
  plugins: [react()],
  server: {
    // In local dev the browser calls /api/* on the Vite server, which forwards to FastAPI.
    // This avoids CORS locally and mirrors how CloudFront could route /api in production.
    proxy: {
      '/api': {
        target: process.env.VITE_API_PROXY_TARGET ?? 'http://localhost:8000',
        rewrite: (path) => path.replace(/^\/api/, ''),
      },
    },
  },
  test: {
    environment: 'jsdom',
    setupFiles: ['./src/test-setup.ts'],
    env: { VITE_API_BASE_URL: 'http://api.test' },
  },
})
