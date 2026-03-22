<template>
  <div class="app">
    <!-- 顶部导航栏 - Liquid Glass 效果 -->
    <header class="top-bar">
      <div class="top-bar-content">
        <!-- Brand - Apple 风格 -->
        <div class="brand">
          <div class="brand-icon">
            <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
              <rect x="3" y="3" width="18" height="18" rx="5" fill="url(#brand-gradient)"/>
              <path d="M8 12L11 15L16 9" stroke="white" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
              <defs>
                <linearGradient id="brand-gradient" x1="3" y1="3" x2="21" y2="21">
                  <stop stop-color="#5856D6"/>
                  <stop offset="1" stop-color="#AF52DE"/>
                </linearGradient>
              </defs>
            </svg>
          </div>
          <span class="brand-text">SimpleCar</span>
        </div>

        <!-- Navigation - iOS 风格 -->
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

        <!-- Actions -->
        <div class="top-actions">
          <button class="btn-emergency" @click="emergencyStop">
            <svg class="btn-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
              <circle cx="12" cy="12" r="10"/>
              <rect x="9" y="9" width="6" height="6" rx="1" fill="currentColor"/>
            </svg>
            <span class="btn-text">紧急停止</span>
          </button>
        </div>
      </div>
    </header>

    <!-- 主内容区 -->
    <main class="main-content">
      <router-view v-slot="{ Component }">
        <transition name="page" mode="out-in">
          <component :is="Component" />
        </transition>
      </router-view>
    </main>

    <!-- 底部状态栏 - Liquid Glass -->
    <footer class="status-bar">
      <div class="status-bar-content">
        <div class="status-group">
          <!-- 连接状态 -->
          <div class="status-item">
            <span class="status-label">连接</span>
            <div class="connection-status" :class="{ connected: hardware.connected }">
              <span class="status-dot"></span>
              <span class="status-value">{{ hardware.connected ? '已连接' : '未连接' }}</span>
            </div>
          </div>

          <!-- 电池状态 -->
          <div class="status-item">
            <span class="status-label">电池</span>
            <div class="battery-indicator" :class="batteryStatusClass">
              <div class="battery-icon">
                <div class="battery-level" :style="{ width: hardware.chassis.battery_soc + '%' }"></div>
              </div>
              <span class="status-value">{{ hardware.chassis.battery_soc.toFixed(0) }}%</span>
            </div>
          </div>

          <!-- 电压 -->
          <div class="status-item">
            <span class="status-label">电压</span>
            <span class="status-value font-mono">{{ hardware.chassis.battery_voltage.toFixed(1) }}V</span>
          </div>

          <!-- 网络 -->
          <div class="status-item">
            <span class="status-label">网络</span>
            <span class="status-value" :class="{ 'status-ok': networkStatus === '正常' }">{{ networkStatus }}</span>
          </div>

          <!-- IP -->
          <div class="status-item hide-mobile">
            <span class="status-label">IP</span>
            <span class="status-value font-mono text-accent">{{ localIP }}</span>
          </div>
        </div>

        <!-- 时间 -->
        <div class="status-item time">
          <span class="status-label">时间</span>
          <span class="status-value font-mono">{{ currentTime }}</span>
        </div>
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

async function fetchNetworkInfo() {
  try {
    const response = await fetch('/api/network')
    if (response.ok) {
      const data = await response.json()
      // 优先显示 Tailscale IP，然后是主 IP，最后是 hostname
      localIP.value = data.tailscale_ip || data.primary_ip || window.location.hostname
    } else {
      localIP.value = window.location.hostname
    }
  } catch (e) {
    localIP.value = window.location.hostname
  }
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
  fetchNetworkInfo()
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
// 导入新设计系统
@use './styles/design-system.scss' as *;
@use './styles/mixins-v2.scss' as *;
@use './styles/global.scss';

.app {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
  background: var(--bg-primary);
}

// ============================================
// 顶部导航栏 - Liquid Glass 效果
// ============================================

.top-bar {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: var(--z-fixed);
  height: var(--nav-height);
  @include liquid-glass(0.72, 24px);
  border-bottom: 0.5px solid var(--separator);
}

.top-bar-content {
  display: flex;
  align-items: center;
  height: 100%;
  max-width: var(--content-max-width);
  margin: 0 auto;
  padding: 0 var(--page-padding);
  gap: var(--space-6);
}

// Brand - Apple 风格
.brand {
  @include flex(row, center, flex-start, var(--space-2));
  flex-shrink: 0;
}

.brand-icon {
  width: 36px;
  height: 36px;
  border-radius: var(--radius-lg);
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 2px 8px rgba(88, 86, 214, 0.3);

  svg {
    width: 100%;
    height: 100%;
  }
}

.brand-text {
  font-size: 20px;
  font-weight: 700;
  letter-spacing: -0.02em;
  color: var(--text-primary);
}

// Navigation - iOS 风格
.top-nav {
  @include flex(row, center, flex-start, var(--space-1));
  flex: 1;
  overflow-x: auto;
  @include scrollbar-thin;
}

.nav-item {
  @include flex(row, center, center, var(--space-1));
  padding: var(--space-2) var(--space-3);
  border-radius: var(--radius-md);
  color: var(--text-secondary);
  text-decoration: none;
  font-size: 15px;
  font-weight: 500;
  white-space: nowrap;
  transition: 
    background var(--duration-fast) var(--ease-out),
    color var(--duration-fast) var(--ease-out);

  &:hover {
    color: var(--text-primary);
    background: rgba(0, 0, 0, 0.04);
  }

  &.active {
    color: var(--accent);
    background: var(--accent-subtle);
  }

  .nav-icon {
    font-size: 18px;
  }

  @include mobile {
    .nav-title {
      display: none;
    }
    padding: var(--space-2);
  }
}

// Actions
.top-actions {
  @include flex(row, center, flex-end, var(--space-3));
  flex-shrink: 0;
}

.connection-status {
  @include flex(row, center, center, var(--space-1));
  padding: var(--space-1) var(--space-3);
  border-radius: var(--radius-full);
  background: var(--danger-subtle);
  font-size: 13px;
  font-weight: 500;
  color: var(--danger);
  transition: 
    background var(--duration-fast) var(--ease-out),
    color var(--duration-fast) var(--ease-out);

  &.connected {
    background: var(--success-subtle);
    color: var(--success);
  }

  .status-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: currentColor;
  }
}

.btn-emergency {
  @include btn-danger;
  padding: var(--space-2) var(--space-3);
  font-size: 14px;
  border-radius: var(--radius-md);

  .btn-icon {
    width: 16px;
    height: 16px;
  }

  @include mobile {
    .btn-text {
      display: none;
    }
    padding: var(--space-2);
  }
}

// ============================================
// 主内容区
// ============================================

.main-content {
  flex: 1;
  margin-top: var(--nav-height);
  margin-bottom: var(--status-bar-height);
  overflow-y: auto;
  @include scrollbar;
}

// ============================================
// 底部状态栏 - Liquid Glass
// ============================================

.status-bar {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  z-index: var(--z-fixed);
  height: var(--status-bar-height);
  @include liquid-glass(0.72, 20px);
  border-top: 0.5px solid var(--separator);
}

.status-bar-content {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 100%;
  max-width: var(--content-max-width);
  margin: 0 auto;
  padding: 0 var(--page-padding);
}

.status-group {
  @include flex(row, center, flex-start, var(--space-6));
}

.status-item {
  @include flex(row, center, flex-start, var(--space-2));
  font-size: 13px;
}

.status-label {
  color: var(--text-tertiary);
  font-weight: 500;
}

.status-value {
  color: var(--text-secondary);
  font-weight: 600;

  &.status-ok {
    color: var(--success);
  }

  &.text-accent {
    color: var(--accent);
  }
}

// 电池指示器 - iOS 风格
.battery-indicator {
  @include flex(row, center, flex-start, var(--space-1));

  .battery-icon {
    width: 27px;
    height: 13px;
    border: 1.5px solid var(--text-tertiary);
    border-radius: 3px;
    position: relative;
    padding: 2px;

    &::after {
      content: '';
      position: absolute;
      right: -4px;
      top: 50%;
      transform: translateY(-50%);
      width: 2px;
      height: 5px;
      background: var(--text-tertiary);
      border-radius: 0 1px 1px 0;
    }

    .battery-level {
      height: 100%;
      background: var(--success);
      border-radius: 1px;
      transition: width var(--duration-fast) var(--ease-out);
    }
  }

  &.medium .battery-level {
    background: var(--warning);
  }

  &.low .battery-level {
    background: var(--danger);
  }
}

.status-item.time {
  margin-left: auto;
}

// ============================================
// 页面切换动画 - Apple 风格
// ============================================

.page-enter-active,
.page-leave-active {
  transition: 
    opacity var(--duration-normal) var(--ease-out),
    transform var(--duration-normal) var(--ease-spring);
}

.page-enter-from {
  opacity: 0;
  transform: translateY(12px) scale(0.98);
}

.page-leave-to {
  opacity: 0;
  transform: translateY(-12px) scale(0.98);
}

// 确保页面内容在动画期间不会溢出
.page-enter-active .dashboard,
.page-leave-active .dashboard {
  overflow: hidden;
}
</style>
