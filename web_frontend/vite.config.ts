import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { fileURLToPath, URL } from 'node:url'

export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url))
    }
  },
  base: './',
  server: {
    port: 5173,
    proxy: {
      '/api': 'http://localhost:8000',
      '/ws': {
        target: 'ws://localhost:8000',
        ws: true
      }
    }
  },
  build: {
    outDir: '../web_backend/app/static',
    emptyOutDir: true,
    modulePreload: {
      resolveDependencies(_filename, deps, context) {
        if (context.hostType === 'html') {
          return deps.filter((dep) => !/(^|\/)(view-|AttitudeBall-|vendor-three)/.test(dep))
        }
        return deps
      }
    },
    rollupOptions: {
      output: {
        manualChunks(id) {
          if (!id.includes('node_modules')) {
            if (id.includes('src/views/SensorView.vue')) {
              return 'view-sensors'
            }
            if (id.includes('src/views/SequenceManageView.vue')) {
              return 'view-sequence'
            }
            if (id.includes('src/views/LogsView.vue') || id.includes('src/views/LogStreamView.vue')) {
              return 'view-logs'
            }
            return undefined
          }

          if (id.includes('node_modules/three') || id.includes('node_modules/@types/three')) {
            return 'vendor-three'
          }
          if (
            id.includes('node_modules/vue') ||
            id.includes('node_modules/pinia') ||
            id.includes('node_modules/vue-router')
          ) {
            return 'vendor-vue'
          }

          return undefined
        }
      }
    }
  }
})
