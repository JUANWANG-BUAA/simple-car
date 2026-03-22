<template>
  <div class="app">
    <!-- 顶部导航栏 -->
    <header class="top-bar">
      <div class="brand">
        <div class="brand-icon">
          <span class="icon-diamond">◆</span>
        </div>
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
          <span class="nav-icon">{{ route.meta.icon }}</span>
          <span class="nav-title">{{ route.meta.title }}</span>
        </router-link>
      </nav>
      
      <div class="top-actions">
        <div class="connection-status" :class="{ connected: hardware.connected }">
          <span class="status-dot"></span>
          <span class="status-text">{{ hardware.connected ? '已连接' : '未连接' }}</span>
        </div>
        <button class="btn-emergency" @click="emergencyStop">
          <span class="btn-icon">🛑</span>
          <span class="btn-text">紧急停止</span>
        </button>
      </div>
    </header>

    <!-- 主内容区 -->
    <main class="main-content">
      <router-view />
    </main>

    <!-- 底部状态栏 -->
    <footer class="status-bar">
      <div class="status-group">
        <div class="status-item">
          <span class="status-label">电池</span>
          <div class="battery-indicator" :class="batteryStatusClass">
            <div class="battery-icon">
              <div class="battery-level" :style="{ width: hardware.chassis.battery_soc + '%' }"></div>
            </div>
            <span class="status-value">{{ hardware.chassis.battery_soc.toFixed(0) }}%</span>
          </div>
        </div>
        
        <div class="status-item">
          <span class="status-label">电压</span>
          <span class="status-value">{{ hardware.chassis.battery_voltage.toFixed(1) }}V</span>
        </div>
        
        <div class="status-item">
          <span class="status-label">网络</span>
          <span class="status-value" :class="{ 'status-ok': networkStatus === '正常' }">{{ networkStatus }}</span>
        </div>
        
        <div class="status-item">
          <span class="status-label">IP</span>
          <span class="status-value ip">{{ localIP }}</span>
        </div>
      </div>
      
      <div class="status-item time">
        <span class="status-label">时间</span>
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
    else networkStatus.value = effectiveType || '正常'
  } else {
    networkStatus.value = navigator.onLine ? '正常' : '离线'
  }
}

// 获取本地IP
function getLocalIP() {
  localIP.value = window.location.hostname
}

// 当前时间
const currentTime = ref('')
let timeTimer = null

function updateTime() {
  const now = new Date()
  currentTime.value = now.toLocaleString('zh-CN', {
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
  if (soc > 50) return 'high'
  if (soc > 20) return 'medium'
  return 'low'
})

// 紧急停止
function emergencyStop() {
  wsClient.send('emergency_stop')
}

// WebSocket 处理器
const handlers = {}

onMounted(() => {
  checkNetwork()
  getLocalIP()
  updateTime()
  timeTimer = setInterval(updateTime, 1000)
  
  window.addEventListener('online', checkNetwork)
  window.addEventListener('offline', checkNetwork)
  
  handlers.status = (data) => hardware.updateState(data)
  handlers.connected = () => hardware.setConnected(true)
  handlers.disconnected = () => hardware.setConnected(false)
  handlers.emergency_stop = () => alert('EMERGENCY STOP triggered!')
  
  Object.entries(handlers).forEach(([type, handler]) => {
    wsClient.on(type, handler)
  })
  
  wsClient.connect()
})

onUnmounted(() => {
  if (timeTimer) clearInterval(timeTimer)
  window.removeEventListener('online', checkNetwork)
  window.removeEventListener('offline', checkNetwork)
  
  Object.entries(handlers).forEach(([type, handler]) => {
    wsClient.off(type, handler)
  })
  
  wsClient.disconnect()
})
</script>

<style lang="scss">
@use './styles/variables.scss' as *;
@use './styles/mixins.scss' as *;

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
}

// 顶部导航栏
.top-bar {
  display: flex;
  align-items: center;
  height: $nav-height;
  padding: 0 var(--space-lg);
  background: linear-gradient(135deg, #1e293b 0%, #334155 100%);
  color: var(--text-inverse);
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 100;
  box-shadow: var(--shadow);
}

.brand {
  display: flex;
  align-items: center;
  gap: var(--space-sm);
  margin-right: var(--space-xl);
}

.brand-icon {
  width: 36px;
  height: 36px;
  background: linear-gradient(135deg, $primary 0%, #8b5cf6 100%);
  border-radius: var(--border-radius-sm);
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 2px 8px rgba($primary, 0.4);
  
  .icon-diamond {
    font-size: 18px;
    color: white;
  }
}

.brand-text {
  font-size: 18px;
  font-weight: 700;
  letter-spacing: 0.5px;
  background: linear-gradient(135deg, #fff 0%, #e2e8f0 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}

// 导航菜单
.top-nav {
  display: flex;
  gap: var(--space-xs);
  flex: 1;
  overflow-x: auto;
  @include scrollbar;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 16px;
  border-radius: var(--border-radius-sm);
  color: rgba(255, 255, 255, 0.7);
  text-decoration: none;
  font-size: 13px;
  font-weight: 500;
  transition: all var(--transition-fast);
  white-space: nowrap;
  
  &:hover {
    color: white;
    background: rgba(255, 255, 255, 0.1);
  }
  
  &.active {
    color: white;
    background: rgba(255, 255, 255, 0.15);
    box-shadow: inset 0 1px 2px rgba(0, 0, 0, 0.2);
  }
  
  .nav-icon {
    font-size: 16px;
  }
  
  .nav-title {
    @include mobile {
      display: none;
    }
  }
}

// 顶部操作区
.top-actions {
  display: flex;
  align-items: center;
  gap: var(--space);
  margin-left: auto;
}

.connection-status {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 4px 10px;
  border-radius: 20px;
  background: rgba(239, 68, 68, 0.2);
  font-size: 12px;
  font-weight: 500;
  
  &.connected {
    background: rgba(16, 185, 129, 0.2);
  }
  
  .status-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #ef4444;
    animation: pulse 2s infinite;
    
    .connected & {
      background: #10b981;
    }
  }
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

.btn-emergency {
  @include button-base;
  @include button-gradient(#ef4444, #dc2626);
  padding: 8px 16px;
  font-size: 13px;
  
  .btn-icon {
    font-size: 14px;
  }
  
  @include mobile {
    .btn-text {
      display: none;
    }
  }
}

// 主内容区
.main-content {
  flex: 1;
  margin-top: $nav-height;
  margin-bottom: $status-bar-height;
  overflow-y: auto;
  @include scrollbar;
}

// 底部状态栏
.status-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: $status-bar-height;
  padding: 0 var(--space-lg);
  background: linear-gradient(135deg, #1e293b 0%, #334155 100%);
  color: var(--text-inverse);
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  font-size: 12px;
  z-index: 100;
  box-shadow: 0 -2px 8px rgba(0, 0, 0, 0.1);
}

.status-group {
  display: flex;
  align-items: center;
  gap: var(--space-lg);
}

.status-item {
  display: flex;
  align-items: center;
  gap: 8px;
}

.status-label {
  color: rgba(255, 255, 255, 0.5);
  font-weight: 500;
}

.status-value {
  color: rgba(255, 255, 255, 0.9);
  font-weight: 600;
  font-family: 'Consolas', monospace;
  
  &.status-ok {
    color: #34d399;
  }
  
  &.ip {
    color: #60a5fa;
  }
}

// 电池指示器
.battery-indicator {
  display: flex;
  align-items: center;
  gap: 6px;
  
  .battery-icon {
    width: 24px;
    height: 12px;
    border: 2px solid rgba(255, 255, 255, 0.3);
    border-radius: 2px;
    position: relative;
    padding: 1px;
    
    &::after {
      content: '';
      position: absolute;
      right: -4px;
      top: 50%;
      transform: translateY(-50%);
      width: 2px;
      height: 6px;
      background: rgba(255, 255, 255, 0.3);
      border-radius: 0 1px 1px 0;
    }
    
    .battery-level {
      height: 100%;
      background: #10b981;
      border-radius: 1px;
      transition: width var(--transition-fast);
    }
  }
  
  &.medium .battery-level {
    background: #f59e0b;
  }
  
  &.low .battery-level {
    background: #ef4444;
  }
}

.status-item.time {
  margin-left: auto;
}
</style>
