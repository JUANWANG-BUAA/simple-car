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
    if (data.status === 'started') {
      hardware.setSequenceRunning(true)
      hardware.addLog(`Sequence started: ${data.total} steps`, 'info')
    } else if (data.status === 'completed') {
      hardware.setSequenceRunning(false)
      hardware.addLog(`Sequence completed`, 'info')
    } else if (data.status === 'stopped') {
      hardware.setSequenceRunning(false)
      hardware.addLog(`Sequence stopped`, 'warning')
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
/* CSS Variables for consistent theming */
:root {
  --primary-color: #4f46e5;
  --primary-hover: #4338ca;
  --success-color: #10b981;
  --success-bg: #d1fae5;
  --warning-color: #f59e0b;
  --warning-bg: #fef3c7;
  --danger-color: #ef4444;
  --danger-bg: #fee2e2;
  --info-color: #3b82f6;
  --info-bg: #dbeafe;

  --bg-primary: #f8fafc;
  --bg-card: #ffffff;
  --bg-hover: #f1f5f9;

  --text-primary: #1e293b;
  --text-secondary: #64748b;
  --text-muted: #94a3b8;

  --border-color: #e2e8f0;
  --border-radius: 12px;
  --shadow-sm: 0 1px 3px rgba(0,0,0,0.05), 0 1px 2px rgba(0,0,0,0.1);
  --shadow-md: 0 4px 6px -1px rgba(0,0,0,0.1), 0 2px 4px -1px rgba(0,0,0,0.06);
  --shadow-lg: 0 10px 15px -3px rgba(0,0,0,0.1), 0 4px 6px -2px rgba(0,0,0,0.05);

  --transition-fast: 0.15s ease;
  --transition-normal: 0.25s ease;
}

* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
  background: var(--bg-primary);
  color: var(--text-primary);
  font-size: 14px;
  line-height: 1.5;
}

.app {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
  background: linear-gradient(135deg, #f0f4ff 0%, #f8fafc 50%, #f0f9ff 100%);
}

/* 顶部导航栏 */
.top-bar {
  display: flex;
  align-items: center;
  height: 56px;
  background: linear-gradient(135deg, #1e293b 0%, #334155 100%);
  color: #fff;
  padding: 0 24px;
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 100;
  box-shadow: 0 2px 8px rgba(0,0,0,0.15);
}

.brand {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-right: 48px;
}

.brand-icon {
  width: 32px;
  height: 32px;
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 16px;
  box-shadow: 0 2px 8px rgba(99, 102, 241, 0.4);
}

.brand-text {
  font-size: 18px;
  font-weight: 700;
  letter-spacing: 0.5px;
  background: linear-gradient(135deg, #fff 0%, #e2e8f0 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.top-nav {
  display: flex;
  gap: 4px;
  flex: 1;
}

.nav-item {
  padding: 0 20px;
  height: 56px;
  line-height: 56px;
  color: rgba(255,255,255,0.7);
  text-decoration: none;
  font-size: 14px;
  font-weight: 500;
  transition: all var(--transition-normal);
  border-bottom: 3px solid transparent;
  position: relative;
}

.nav-item::before {
  content: '';
  position: absolute;
  bottom: 0;
  left: 50%;
  width: 0;
  height: 3px;
  background: linear-gradient(90deg, #6366f1, #8b5cf6);
  transition: all var(--transition-normal);
  transform: translateX(-50%);
  border-radius: 3px 3px 0 0;
}

.nav-item:hover {
  color: #fff;
  background: rgba(255,255,255,0.05);
}

.nav-item:hover::before {
  width: 60%;
}

.nav-item.active {
  color: #fff;
  background: rgba(255,255,255,0.08);
}

.nav-item.active::before {
  width: 80%;
}

.top-actions {
  margin-left: auto;
}

.btn-emergency {
  padding: 8px 20px;
  background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
  color: #fff;
  border: none;
  border-radius: 8px;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  transition: all var(--transition-fast);
  box-shadow: 0 2px 8px rgba(239, 68, 68, 0.3);
}

.btn-emergency:hover {
  background: linear-gradient(135deg, #dc2626 0%, #b91c1c 100%);
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(239, 68, 68, 0.4);
}

.btn-emergency:active {
  transform: translateY(0);
}

/* 主内容区 */
.main-content {
  flex: 1;
  margin-top: 56px;
  margin-bottom: 40px;
  padding: 24px;
  overflow-y: auto;
}

/* 底部状态栏 */
.status-bar {
  display: flex;
  align-items: center;
  height: 40px;
  background: linear-gradient(135deg, #1e293b 0%, #334155 100%);
  color: #fff;
  padding: 0 24px;
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  font-size: 12px;
  z-index: 100;
  box-shadow: 0 -2px 8px rgba(0,0,0,0.1);
}

.status-section {
  display: flex;
  align-items: center;
  gap: 8px;
}

.status-label {
  color: rgba(255,255,255,0.5);
  font-weight: 500;
}

.status-value {
  color: rgba(255,255,255,0.95);
  font-weight: 600;
  font-family: 'Consolas', monospace;
}

.status-ok {
  color: #34d399;
  text-shadow: 0 0 8px rgba(52, 211, 153, 0.4);
}

.status-warn {
  color: #fbbf24;
  text-shadow: 0 0 8px rgba(251, 191, 36, 0.4);
}

.status-error {
  color: #f87171;
  text-shadow: 0 0 8px rgba(248, 113, 113, 0.4);
}

.status-divider {
  width: 1px;
  height: 16px;
  background: rgba(255,255,255,0.2);
  margin: 0 20px;
}

.status-spacer {
  flex: 1;
}

/* 滚动条 */
::-webkit-scrollbar {
  width: 8px;
  height: 8px;
}

::-webkit-scrollbar-track {
  background: #f1f5f9;
  border-radius: 4px;
}

::-webkit-scrollbar-thumb {
  background: linear-gradient(180deg, #cbd5e1 0%, #94a3b8 100%);
  border-radius: 4px;
}

::-webkit-scrollbar-thumb:hover {
  background: linear-gradient(180deg, #94a3b8 0%, #64748b 100%);
}

/* 表单元素基础样式 */
input[type="range"] {
  -webkit-appearance: none;
  height: 6px;
  background: linear-gradient(90deg, #e2e8f0 0%, #cbd5e1 100%);
  border-radius: 3px;
  outline: none;
}

input[type="range"]::-webkit-slider-thumb {
  -webkit-appearance: none;
  width: 18px;
  height: 18px;
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
  border-radius: 50%;
  cursor: pointer;
  box-shadow: 0 2px 6px rgba(99, 102, 241, 0.4);
  transition: all var(--transition-fast);
}

input[type="range"]::-webkit-slider-thumb:hover {
  transform: scale(1.1);
  box-shadow: 0 3px 10px rgba(99, 102, 241, 0.5);
}

input[type="number"],
input[type="text"] {
  padding: 8px 12px;
  border: 2px solid var(--border-color);
  border-radius: 8px;
  font-size: 13px;
  outline: none;
  transition: all var(--transition-fast);
  background: #fff;
}

input[type="number"]:focus,
input[type="text"]:focus {
  border-color: var(--primary-color);
  box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.1);
}

button {
  padding: 10px 18px;
  border: none;
  border-radius: 8px;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: all var(--transition-fast);
}

button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}
</style>
