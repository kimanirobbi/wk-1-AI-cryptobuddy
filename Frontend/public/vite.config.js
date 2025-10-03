import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    host: true,
    port: 5173,
    proxy: {
      '/chat': {
        target: 'http://backend:5000',
        changeOrigin: true,
      },
      '/markets': {
        target: 'http://backend:5000',
        changeOrigin: true,
      },
      '/rates': {
        target: 'http://backend:5000',
        changeOrigin: true,
      },
    },
  },
})
