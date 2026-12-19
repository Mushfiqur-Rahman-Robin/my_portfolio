import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// Backend for the dev/preview proxy. Defaults to the local Django dev server;
// CI overrides it to the real API so the preview audit sees real content
// without cross-origin (CORS) noise.
const proxyTarget = process.env.VITE_PROXY_TARGET || 'http://127.0.0.1:8000'

export default defineConfig({
  plugins: [react()],
  server: {
    host: true,
    port: 5174,
    proxy: {
      '/api': {
        target: proxyTarget,
        changeOrigin: true,
      },
      '/media': {
        target: proxyTarget,
        changeOrigin: true,
      },
    },
  },
  build: {
    rollupOptions: {
      output: {
        manualChunks(id: string) {
          if (id.includes('node_modules')) {
            if (id.includes('axios')) return 'axios';
            return 'vendor';
          }
        },
      },
    },
  },
})
