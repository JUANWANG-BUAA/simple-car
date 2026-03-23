<template>
  <div class="app" :class="{ 'is-mobile': isMobile }">
    <!-- 顶部导航栏 - 响应式设计 -->
    <header class="top-bar">
      <div class="top-bar-content">
        <!-- Brand -->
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

        <!-- Desktop: 完整导航 -->
        <nav v-if="!isMobile" class="top-nav">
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

        <!-- Mobile: 当前页面标题 -->
        <div v-else class="page-title-mobile">
          {{ currentRouteTitle }}
        </div>

        <!-- Actions -->
        <div class="top-actions">
          <!-- Mobile: 菜单按钮 -->
          <button v-if="isMobile" class="btn-menu" @click="toggleMenu" :class="{ active: menuOpen }">
            <svg class="btn-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <line x1="3" y1="6" x2="21" y2="6"/>
              <line x1="3" y1="12" x2="21" y2="12"/>
              <line x1="3" y1="18" x2="21" y2="18"/>
            </svg>
          </button>
          <button class="btn-emergency" @click="emergencyStop">
            <svg class="btn-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
              <circle cx="12" cy="12" r="10"/>
              <rect x="9" y="9" width="6" height="6" rx="1" fill="currentColor"/>
            </svg>
            <span class="btn-text">紧急</span>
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

    <!-- Desktop: 底部状态栏 -->
    <footer v-if="!isMobile" class="status-bar">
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

          <!-- CPU -->
          <div class="status-item" v-if="systemResources">
            <span class="status-label">CPU</span>
            <div class="resource-bar">
              <div class="resource-fill" :style="{ width: systemResources.cpu_percent + '%', background: getResourceColor(systemResources.cpu_percent) }"></div>
              <span class="resource-text">{{ systemResources.cpu_percent.toFixed(0) }}%</span>
            </div>
          </div>

          <!-- 内存 -->
          <div class="status-item" v-if="systemResources">
            <span class="status-label">内存</span>
            <div class="resource-bar">
              <div class="resource-fill" :style="{ width: systemResources.memory_percent + '%', background: getResourceColor(systemResources.memory_percent) }"></div>
              <span class="resource-text">{{ systemResources.memory_used_gb.toFixed(1) }}G</span>
            </div>
          </div>

          <!-- 磁盘 -->
          <div class="status-item" v-if="systemResources">
            <span class="status-label">磁盘</span>
            <div class="resource-bar">
              <div class="resource-fill" :style="{ width: systemResources.disk_percent + '%', background: getResourceColor(systemResources.disk_percent) }"></div>
              <span class="resource-text">{{ systemResources.disk_percent.toFixed(0) }}%</span>
            </div>
          </div>

          <!-- 网络 -->
          <div class="status-item">
            <span class="status-label">网络</span>
            <span class="status-value" :class="{ 'status-ok': networkStatus === '正常' }">{{ networkStatus }}</span>
          </div>

          <!-- IP -->
          <div class="status-item">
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

    <!-- Mobile: 简化状态栏（可展开） -->
    <footer v-else class="status-bar-mobile">
      <div class="status-bar-mobile-content" @click="toggleStatusExpanded">
        <!-- 始终显示：连接状态 + 电池 -->
        <div class="status-compact">
          <div class="connection-status" :class="{ connected: hardware.connected }">
            <span class="status-dot"></span>
            <span class="status-text">{{ hardware.connected ? '已连' : '断连' }}</span>
          </div>
          <div class="battery-compact">
            <span class="battery-icon-small">
              <span class="battery-level-small" :style="{ width: hardware.chassis.battery_soc + '%' }"></span>
            </span>
            <span class="battery-text">{{ hardware.chassis.battery_soc.toFixed(0) }}%</span>
          </div>
          <span class="expand-hint">{{ statusExpanded ? '▼' : '▲' }}</span>
        </div>
        
        <!-- 展开后显示更多信息 -->
        <div v-if="statusExpanded" class="status-expanded">
          <div class="status-row">
            <span class="status-label">电压</span>
            <span class="status-value">{{ hardware.chassis.battery_voltage.toFixed(1) }}V</span>
          </div>
          <div class="status-row">
            <span class="status-label">网络</span>
            <span class="status-value">{{ networkStatus }}</span>
          </div>
          <div class="status-row">
            <span class="status-label">IP</span>
            <span class="status-value font-mono">{{ localIP }}</span>
          </div>
          <div class="status-row">
            <span class="status-label">时间</span>
            <span class="status-value">{{ currentTime }}</span>
          </div>
        </div>
      </div>
    </footer>

    <!-- Mobile: 抽屉式导航菜单 -->
    <Teleport to="body">
      <!-- 遮罩层 -->
      <Transition name="fade">
        <div v-if="isMobile && menuOpen" class="menu-overlay" @click="closeMenu"></div>
      </Transition>
      <!-- 抽屉 -->
      <Transition name="slide">
        <nav v-if="isMobile && menuOpen" class="mobile-drawer">
          <div class="drawer-header">
            <span class="drawer-title">导航菜单</span>
            <button class="drawer-close" @click="closeMenu">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <line x1="18" y1="6" x2="6" y2="18"/>
                <line x1="6" y1="6" x2="18" y2="18"/>
              </svg>
            </button>
          </div>
          <div class="drawer-content">
            <router-link
              v-for="route in routes"
              :key="route.path"
              :to="route.path"
              class="drawer-item"
              :class="{ active: $route.path === route.path }"
              @click="closeMenu"
            >
              <span class="drawer-icon">{{ route.meta.icon }}</span>
              <span class="drawer-label">{{ route.meta.title }}</span>
              <span v-if="$route.path === route.path" class="drawer-indicator"></span>
            </router-link>
          </div>
        </nav>
      </Transition>
    </Teleport>

    <!-- Toast 通知容器 -->
    <ToastContainer />
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, computed } from 'vue'
import { useHardwareStore } from './stores/hardware'
import { useSensorStore } from './stores/sensors'
import { useToastStore } from './stores/toast'
import wsClient from './utils/websocket'
import router from './router'
import { Teleport } from 'vue'
import ToastContainer from './components/ui/ToastContainer.vue'

const hardware = useHardwareStore()
const sensorStore = useSensorStore()
const routes = router.getRoutes().filter(r => r.meta?.title)

// 移动端检测
const isMobile = ref(false)
const statusExpanded = ref(false)
const menuOpen = ref(false)

function checkMobile() {
  isMobile.value = window.innerWidth <= 768
}

function toggleStatusExpanded() {
  statusExpanded.value = !statusExpanded.value
}

function toggleMenu() {
  menuOpen.value = !menuOpen.value
}

function closeMenu() {
  menuOpen.value = false
}

// 当前页面标题
const currentRouteTitle = computed(() => {
  const current = routes.find(r => r.path === router.currentRoute.value.path)
  return current?.meta?.title || 'SimpleCar'
})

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

// 系统资源信息
const systemResources = computed(() => sensorStore.systemResources)

// 获取资源使用率颜色
function getResourceColor(percent: number): string {
  if (percent < 50) return '#34c759'  // 绿色
  if (percent < 80) return '#ff9500'  // 橙色
  return '#ff3b30'  // 红色
}

// 紧急停止
function emergencyStop() {
  wsClient.send('emergency_stop')
}

// WebSocket 处理器
const handlers = {}
const toast = useToastStore()

onMounted(() => {
  checkMobile()
  window.addEventListener('resize', checkMobile)
  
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
  
  // 后端错误消息处理器
  handlers.error = (data) => {
    console.error('[Server Error]', data)
    const message = data?.message || data?.error || '服务器错误'
    toast.error('服务器错误', message)
  }
  
  // 发送失败处理器
  handlers['send-failed'] = (data) => {
    console.warn('[Send Failed]', data)
    toast.warning('命令未发送', `命令 "${data?.type}" 因连接断开被丢弃`)
  }

  Object.entries(handlers).forEach(([type, handler]) => {
    wsClient.on(type, handler)
  })

  wsClient.connect()
})

onUnmounted(() => {
  window.removeEventListener('resize', checkMobile)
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
@use './styles/design-system.scss' as *;
@use './styles/mixins-v2.scss' as *;
@use './styles/global.scss';

.app {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
  background: var(--bg-primary);
  
  // 手机端不需要底部导航栏空间
  &.is-mobile {
    padding-bottom: 0;
  }
}

// ============================================
// 顶部导航栏 - 响应式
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
  
  @include mobile {
    height: var(--mobile-header-height);
  }
}

.top-bar-content {
  display: flex;
  align-items: center;
  height: 100%;
  max-width: var(--content-max-width);
  margin: 0 auto;
  padding: 0 var(--page-padding);
  gap: var(--space-6);
  
  @include mobile {
    padding: 0 var(--space-4);
    gap: var(--space-3);
    justify-content: space-between;
  }
}

// Brand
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
  
  @include mobile {
    width: 32px;
    height: 32px;
  }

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
  
  @include mobile {
    font-size: 18px;
  }
}

// Desktop Navigation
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
}

// Mobile Page Title
.page-title-mobile {
  flex: 1;
  text-align: center;
  font-size: 17px;
  font-weight: 600;
  color: var(--text-primary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  padding: 0 var(--space-2);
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
  
  @include mobile {
    padding: var(--space-1) var(--space-2);
    font-size: 12px;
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
    padding: var(--space-2);
    
    .btn-text {
      display: none;
    }
  }
}

// ============================================
// 主内容区
// ============================================

.main-content {
  flex: 1;
  margin-top: var(--nav-height);
  overflow-y: auto;
  @include scrollbar;
  
  @include mobile {
    margin-top: var(--mobile-header-height);
    margin-bottom: var(--mobile-status-height);
  }
}

// ============================================
// Desktop 底部状态栏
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

// 电池指示器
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

// 资源使用率条（CPU/内存/磁盘）
.resource-bar {
  position: relative;
  width: 50px;
  height: 16px;
  background: var(--bg-tertiary);
  border-radius: 4px;
  overflow: hidden;
  
  .resource-fill {
    height: 100%;
    border-radius: 4px;
    transition: width 0.3s ease, background 0.3s ease;
  }
  
  .resource-text {
    position: absolute;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    font-size: 10px;
    font-weight: 600;
    color: var(--text-primary);
    text-shadow: 0 0 2px rgba(255,255,255,0.8);
    white-space: nowrap;
  }
}

// ============================================
// Mobile 简化状态栏
// ============================================

.status-bar-mobile {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  z-index: var(--z-fixed);
  background: var(--bg-secondary);
  border-top: 0.5px solid var(--separator);
  box-shadow: 0 -2px 10px rgba(0, 0, 0, 0.05);
  padding-bottom: env(safe-area-inset-bottom, 0px);
}

.status-bar-mobile-content {
  padding: var(--space-2) var(--space-4);
}

.status-compact {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-3);
}

.battery-compact {
  display: flex;
  align-items: center;
  gap: var(--space-1);
  flex: 1;
  justify-content: center;
}

.battery-icon-small {
  width: 22px;
  height: 10px;
  border: 1px solid var(--text-tertiary);
  border-radius: 2px;
  padding: 1px;
  position: relative;
  
  &::after {
    content: '';
    position: absolute;
    right: -3px;
    top: 50%;
    transform: translateY(-50%);
    width: 1.5px;
    height: 4px;
    background: var(--text-tertiary);
    border-radius: 0 1px 1px 0;
  }
}

.battery-level-small {
  display: block;
  height: 100%;
  background: var(--success);
  border-radius: 1px;
  min-width: 2px;
}

.battery-text {
  font-size: 12px;
  font-weight: 600;
  color: var(--text-secondary);
}

.expand-hint {
  font-size: 10px;
  color: var(--text-tertiary);
  padding: var(--space-1);
}

.status-expanded {
  margin-top: var(--space-2);
  padding-top: var(--space-2);
  border-top: 0.5px solid var(--separator);
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: var(--space-2);
}

.status-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 12px;
  
  .status-label {
    color: var(--text-tertiary);
  }
  
  .status-value {
    color: var(--text-secondary);
    font-weight: 500;
  }
}

// ============================================
// Mobile 菜单按钮
// ============================================

.btn-menu {
  @include btn-secondary;
  padding: var(--space-2);
  border-radius: var(--radius-md);
  min-width: 40px;
  min-height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  
  .btn-icon {
    width: 20px;
    height: 20px;
  }
  
  &.active {
    background: var(--accent-subtle);
    color: var(--accent);
  }
}

// ============================================
// Mobile 抽屉式导航菜单
// ============================================

.menu-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.4);
  backdrop-filter: blur(4px);
  z-index: var(--z-modal-backdrop);
}

.mobile-drawer {
  position: fixed;
  top: 0;
  right: 0;
  bottom: 0;
  width: 280px;
  max-width: 80vw;
  background: var(--bg-primary);
  z-index: var(--z-modal);
  display: flex;
  flex-direction: column;
  box-shadow: -4px 0 24px rgba(0, 0, 0, 0.15);
}

.drawer-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: var(--space-4) var(--space-5);
  border-bottom: 0.5px solid var(--separator);
  background: var(--bg-secondary);
}

.drawer-title {
  font-size: 18px;
  font-weight: 700;
  color: var(--text-primary);
}

.drawer-close {
  width: 36px;
  height: 36px;
  border-radius: var(--radius-md);
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--text-secondary);
  background: transparent;
  border: none;
  cursor: pointer;
  transition: all var(--duration-fast) var(--ease-out);
  
  &:hover {
    background: var(--bg-tertiary);
    color: var(--text-primary);
  }
  
  svg {
    width: 20px;
    height: 20px;
  }
}

.drawer-content {
  flex: 1;
  overflow-y: auto;
  padding: var(--space-3);
}

.drawer-item {
  display: flex;
  align-items: center;
  gap: var(--space-4);
  padding: var(--space-4) var(--space-4);
  border-radius: var(--radius-lg);
  color: var(--text-secondary);
  text-decoration: none;
  font-size: 16px;
  font-weight: 500;
  transition: all var(--duration-fast) var(--ease-out);
  position: relative;
  margin-bottom: var(--space-1);
  
  &:hover {
    background: var(--bg-secondary);
    color: var(--text-primary);
  }
  
  &.active {
    background: var(--accent-subtle);
    color: var(--accent);
  }
  
  .drawer-icon {
    font-size: 22px;
    width: 32px;
    text-align: center;
  }
  
  .drawer-label {
    flex: 1;
  }
  
  .drawer-indicator {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: var(--accent);
  }
}

// 抽屉动画
.fade-enter-active,
.fade-leave-active {
  transition: opacity var(--duration-fast) var(--ease-out);
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

.slide-enter-active,
.slide-leave-active {
  transition: transform var(--duration-normal) var(--ease-spring);
}

.slide-enter-from,
.slide-leave-to {
  transform: translateX(100%);
}

// 移动端状态栏调整
.status-bar-mobile {
  bottom: 0;
}

// ============================================
// 页面切换动画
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
</style>
