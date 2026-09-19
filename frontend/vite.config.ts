import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import path from 'node:path'

export default defineConfig({
  plugins: [react()],
  resolve: { alias: { '@': path.resolve(__dirname, './src') } },
  server: {
    allowedHosts: ['frontend', 'host.docker.internal'],
    proxy: { '/api': { target: 'http://planner:8000', changeOrigin: true } },
  },
})
