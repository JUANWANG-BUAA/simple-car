<template>
  <div class="app">
    <!-- 顶部导航栏 -->
    <header class="top-bar">
      <div class="brand">
        <span class="brand-icon">◆</span>
        <span class="brand-text">SimpleCar</span>
      </div>
      <nav class="top-nav">
        <router-link 
          v-for="route in routes" 
          :key="route.path"
          :to="route.path"
          class="nav-item"
          :class="{ active: $route.path === route.path }"
        >
          {{ route.meta.title }}
        </router-link>
      </nav>
      <div class="top-actions">
        <button class="btn-emergency" @click="emergencyStop">
          紧急停止
        </button>
      </div>
    </header>

    <!-- 主内容区 -->
    <main class="main-content">
      <router-view />
    </main>

    <!-- 底部状态栏 -->
    <footer class="status-bar">
      <div class="status-section">
        <span class="status-label">连接</span>
        <span class="status-value" :class="{ 'status-ok': hardware.connected, 'status-error': !hardware.connected }">
          {{ hardware.connected ? '正常' : '断开' }}
        </span>
      </div>
      <div class="status-divider"></div>
      <div class="status-section">
        <span class="status-label">电池</span>
        <span class="status-value" :class="batteryStatusClass">
          {{ hardware.chassis.battery_voltage.toFixed(1) }}V / {{ hardware.chassis.battery_soc.toFixed(0) }}%
        </span>
      </div>
      <div class="status-divider"></div>
      <div class="status-section">
        <span class="status-label">网络</span>
        <span class="status-value" :class="{ 'status-ok': networkStatus === '正常', 'status-warn': networkStatus === '一般' }">
          {{ networkStatus }}
        </span>
      </div>
      <div class="status-divider"></div>
      <div class="status-section">
        <span class="status-label">IP</span>
        <span class="status-value">{{ localIP }}</span>
      </div>
      <div class="status-spacer"></div>
      <div class="status-section">
        <span class="status-label">系统时间</span>
        <span class="status-value">{{ currentTime }}</span>
      </div>
    </footer>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, computed } from 'vue'
import { useHardwareStore } from './stores/hardware'
import wsClient from './utils/websocket'
import router from './router'

const hardware = useHardwareStore()
const routes = router.getRoutes().filter(r => r.meta?.title)

// 网络状态
const networkStatus = ref('检测中...')
const localIP = ref('-')

// 检测网络状态
function checkNetwork() {
  const connection = navigator.connection || navigator.mozConnection || navigator.webkitConnection
  if (connection) {
    const effectiveType = connection.effectiveType
    if (effectiveType === '4g') networkStatus.value = '正常'
    else if (effectiveType === '3g') networkStatus.value = '一般'
    else networkStatus.value = effectiveType
  } else {
    networkStatus.value = navigator.onLine ? '正常' : '离线'
  }
}

// 获取本地IP（简化显示）
function getLocalIP() {
  // 实际项目中可以通过后端API获取
  localIP.value = window.location.hostname
}

// 当前时间
const currentTime = ref('')
let timeTimer = null

function updateTime() {
  const now = new Date()
  currentTime.value = now.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit'
  })
}

// 电池状态颜色
const batteryStatusClass = computed(() => {
  const soc = hardware.chassis.battery_soc
  if (soc > 50) return 'status-ok'
  if (soc > 20) return 'status-warn'
  return 'status-error'
})

// 紧急停止
function emergencyStop() {
  wsClient.send('emergency_stop')
}

// WebSocket 处理器
const handlers = {
  status: null,
  connected: null,
  disconnected: null,
  emergency_stop: null,
  sequence_update: null,
  error: null
}

onMounted(() => {
  // 初始化状态
  checkNetwork()
  getLocalIP()
  updateTime()
  timeTimer = setInterval(updateTime, 1000)
  window.addEventListener('online', checkNetwork)
  window.addEventListener('offline', checkNetwork)
  if (navigator.connection) {
    navigator.connection.addEventListener('change', checkNetwork)
  }

  // Setup WebSocket handlers
  handlers.status = (data) => hardware.updateState(data)
  handlers.connected = () => {
    hardware.setConnected(true)
    hardware.addLog('WebSocket connected', 'info')
  }
  handlers.disconnected = () => {
    hardware.setConnected(false)
    hardware.addLog('WebSocket disconnected', 'warn')
  }
  handlers.emergency_stop = () => {
    hardware.addLog('EMERGENCY STOP triggered!', 'error')
    alert('EMERGENCY STOP triggered!')
  }
  handlers.sequence_update = (data) => {
    if (data.status === 'completed') {
      hardware.setSequenceRunning(false)
      hardware.addLog(`Sequence completed`, 'info')
    } else if (data.status === 'error') {
      hardware.setSequenceRunning(false)
      hardware.addLog(`Sequence error: ${data.error}`, 'error')
    }
  }
  handlers.error = (data) => {
    hardware.addLog(`Error: ${data.message}`, 'error')
  }
  
  wsClient.on('status', handlers.status)
  wsClient.on('connected', handlers.connected)
  wsClient.on('disconnected', handlers.disconnected)
  wsClient.on('emergency_stop', handlers.emergency_stop)
  wsClient.on('sequence.update', handlers.sequence_update)
  wsClient.on('error', handlers.error)
  
  wsClient.connect()
})

onUnmounted(() => {
  // 清理定时器
  if (timeTimer) clearInterval(timeTimer)
  window.removeEventListener('online', checkNetwork)
  window.removeEventListener('offline', checkNetwork)
  if (navigator.connection) {
    navigator.connection.removeEventListener('change', checkNetwork)
  }

  // 清理 WebSocket
  if (handlers.status) wsClient.off('status', handlers.status)
  if (handlers.connected) wsClient.off('connected', handlers.connected)
  if (handlers.disconnected) wsClient.off('disconnected', handlers.disconnected)
  if (handlers.emergency_stop) wsClient.off('emergency_stop', handlers.emergency_stop)
  if (handlers.sequence_update) wsClient.off('sequence.update', handlers.sequence_update)
  if (handlers.error) wsClient.off('error', handlers.error)
  
  wsClient.disconnect()
})
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
  background: #f5f5f5;
  color: #333;
  font-size: 14px;
}

.app {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
}

/* 顶部导航栏 */
.top-bar {
  display: flex;
  align-items: center;
  height: 48px;
  background: #2c3e50;
  color: #fff;
  padding: 0 20px;
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 100;
}

.brand {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-right: 40px;
}

.brand-icon {
  width: 24px;
  height: 24px;
  background: #3498db;
  border-radius: 4px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
}

.brand-text {
  font-size: 16px;
  font-weight: 600;
  letter-spacing: 0.5px;
}

.top-nav {
  display: flex;
  gap: 4px;
  flex: 1;
}

.nav-item {
  padding: 0 16px;
  height: 48px;
  line-height: 48px;
  color: rgba(255,255,255,0.7);
  text-decoration: none;
  font-size: 13px;
  transition: all 0.2s;
  border-bottom: 2px solid transparent;
}

.nav-item:hover {
  color: #fff;
  background: rgba(255,255,255,0.05);
}

.nav-item.active {
  color: #fff;
  border-bottom-color: #3498db;
}

.top-actions {
  margin-left: auto;
}

.btn-emergency {
  padding: 6px 16px;
  background: #e74c3c;
  color: #fff;
  border: none;
  border-radius: 4px;
  font-size: 13px;
  cursor: pointer;
  transition: background 0.2s;
}

.btn-emergency:hover {
  background: #c0392b;
}

/* 主内容区 */
.main-content {
  flex: 1;
  margin-top: 48px;
  margin-bottom: 32px;
  padding: 20px;
  overflow-y: auto;
}

/* 底部状态栏 */
.status-bar {
  display: flex;
  align-items: center;
  height: 32px;
  background: #34495e;
  color: #fff;
  padding: 0 20px;
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  font-size: 12px;
  z-index: 100;
}

.status-section {
  display: flex;
  align-items: center;
  gap: 6px;
}

.status-label {
  color: rgba(255,255,255,0.5);
}

.status-value {
  color: rgba(255,255,255,0.9);
  font-weight: 500;
}

.status-ok {
  color: #2ecc71;
}

.status-warn {
  color: #f39c12;
}

.status-error {
  color: #e74c3c;
}

.status-divider {
  width: 1px;
  height: 16px;
  background: rgba(255,255,255,0.2);
  margin: 0 16px;
}

.status-spacer {
  flex: 1;
}

/* 滚动条 */
::-webkit-scrollbar {
  width: 6px;
  height: 6px;
}

::-webkit-scrollbar-track {
  background: #f1f1f1;
}

::-webkit-scrollbar-thumb {
  background: #c1c1c1;
  border-radius: 3px;
}

::-webkit-scrollbar-thumb:hover {
  background: #a8a8a8;
}

/* 表单元素基础样式 */
input[type="range"] {
  -webkit-appearance: none;
  height: 4px;
  background: #ddd;
  border-radius: 2px;
  outline: none;
}

input[type="range"]::-webkit-slider-thumb {
  -webkit-appearance: none;
  width: 14px;
  height: 14px;
  background: #3498db;
  border-radius: 50%;
  cursor: pointer;
}

input[type="number"],
input[type="text"] {
  padding: 6px 10px;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 13px;
  outline: none;
}

input[type="number"]:focus,
input[type="text"]:focus {
  border-color: #3498db;
}

button {
  padding: 8px 16px;
  border: none;
  border-radius: 4px;
  font-size: 13px;
  cursor: pointer;
  transition: all 0.2s;
}

button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}
</style>
