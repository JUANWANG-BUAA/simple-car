<template>
  <div class="app">
    <nav class="sidebar">
      <div class="logo">
        <span class="logo-icon">🚗</span>
        <span class="logo-text">SimpleCar</span>
      </div>
      
      <div class="nav-links">
        <router-link 
          v-for="route in routes" 
          :key="route.path"
          :to="route.path"
          class="nav-link"
          :class="{ active: $route.path === route.path }"
        >
          <span class="nav-icon">{{ route.meta.icon }}</span>
          <span class="nav-text">{{ route.meta.title }}</span>
        </router-link>
      </div>
      
      <div class="nav-footer">
        <div class="connection-status" :class="{ connected: hardware.connected }">
          <span class="status-dot"></span>
          <span class="status-text">{{ hardware.connected ? '已连接' : '未连接' }}</span>
        </div>
      </div>
    </nav>
    
    <main class="main-content">
      <router-view />
    </main>
  </div>
</template>

<script setup>
import { onMounted, onUnmounted } from 'vue'
import { useHardwareStore } from './stores/hardware'
import wsClient from './utils/websocket'
import router from './router'

const hardware = useHardwareStore()

const routes = router.getRoutes().filter(r => r.meta?.title)

// 保存处理器引用以便清理
const handlers = {
  status: null,
  connected: null,
  disconnected: null,
  emergency_stop: null,
  sequence_update: null,
  error: null
}

onMounted(() => {
  // Setup WebSocket handlers - 保存引用以便清理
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
  
  // 注册处理器
  wsClient.on('status', handlers.status)
  wsClient.on('connected', handlers.connected)
  wsClient.on('disconnected', handlers.disconnected)
  wsClient.on('emergency_stop', handlers.emergency_stop)
  wsClient.on('sequence.update', handlers.sequence_update)
  wsClient.on('error', handlers.error)
  
  // Connect
  wsClient.connect()
})

onUnmounted(() => {
  // 清理事件处理器，防止内存泄漏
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
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif;
  background: #0a0e17;
  color: #e0e6ed;
}

.app {
  display: flex;
  min-height: 100vh;
}

/* 侧边栏 */
.sidebar {
  width: 220px;
  background: linear-gradient(180deg, #1a2332 0%, #0f1419 100%);
  border-right: 1px solid #2a3441;
  display: flex;
  flex-direction: column;
  position: fixed;
  left: 0;
  top: 0;
  bottom: 0;
  z-index: 100;
}

.logo {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 20px;
  border-bottom: 1px solid #2a3441;
}

.logo-icon {
  font-size: 28px;
}

.logo-text {
  font-size: 20px;
  font-weight: 700;
  background: linear-gradient(135deg, #00d4ff, #00d4aa);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}

.nav-links {
  flex: 1;
  padding: 15px 10px;
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.nav-link {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 15px;
  border-radius: 8px;
  color: #8899a6;
  text-decoration: none;
  transition: all 0.2s;
}

.nav-link:hover {
  background: #2a3441;
  color: #e0e6ed;
}

.nav-link.active {
  background: linear-gradient(135deg, #00d4ff20, #00d4aa20);
  color: #00d4ff;
  border-left: 3px solid #00d4ff;
}

.nav-icon {
  font-size: 20px;
}

.nav-text {
  font-size: 14px;
  font-weight: 500;
}

.nav-footer {
  padding: 15px;
  border-top: 1px solid #2a3441;
}

.connection-status {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px;
  background: #0a0e17;
  border-radius: 8px;
}

.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #ff4444;
  transition: background 0.3s;
}

.connection-status.connected .status-dot {
  background: #00d4aa;
  box-shadow: 0 0 8px #00d4aa;
}

.status-text {
  font-size: 12px;
  color: #8899a6;
}

.connection-status.connected .status-text {
  color: #00d4aa;
}

/* 主内容区 */
.main-content {
  flex: 1;
  margin-left: 220px;
  min-height: 100vh;
  overflow-y: auto;
}

/* 滚动条样式 */
::-webkit-scrollbar {
  width: 8px;
  height: 8px;
}

::-webkit-scrollbar-track {
  background: #0a0e17;
}

::-webkit-scrollbar-thumb {
  background: #2a3441;
  border-radius: 4px;
}

::-webkit-scrollbar-thumb:hover {
  background: #3a4451;
}

/* Range input 样式 */
input[type="range"] {
  -webkit-appearance: none;
  height: 6px;
  background: #2a3441;
  border-radius: 3px;
  outline: none;
}

input[type="range"]::-webkit-slider-thumb {
  -webkit-appearance: none;
  width: 16px;
  height: 16px;
  background: #00d4ff;
  border-radius: 50%;
  cursor: pointer;
  transition: transform 0.2s;
}

input[type="range"]::-webkit-slider-thumb:hover {
  transform: scale(1.2);
}
</style>
