import { createApp } from 'vue'
import { createPinia } from 'pinia'
import piniaPluginPersistedstate from 'pinia-plugin-persistedstate'

import App from './App.vue'
import router from './router'

// 导入全局样式
import './styles/global.scss'

const app = createApp(App)

const pinia = createPinia()
pinia.use(piniaPluginPersistedstate)

app.config.errorHandler = (err, instance, info) => {
  console.error('Vue runtime error:', { err, instance, info })
}

window.addEventListener('error', (event) => {
  console.error('Unhandled browser error:', event.error || event.message)
})

window.addEventListener('unhandledrejection', (event) => {
  console.error('Unhandled promise rejection:', event.reason)
})

app.use(pinia)
app.use(router)

app.mount('#app')
