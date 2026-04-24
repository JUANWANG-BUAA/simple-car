<template>
  <div class="app" :class="{ 'is-mobile': isMobile }">
    <header class="top-bar">
      <div class="top-bar-content">
        <router-link to="/" class="brand" @click="closeMenu">
          <div class="brand-mark">
            <Icon name="chassis" size="sm" />
          </div>
          <div class="brand-copy">
            <span class="brand-text">SimpleCar</span>
            <span class="brand-subtitle">Control Console</span>
          </div>
        </router-link>

        <nav v-if="!isMobile" class="top-nav" aria-label="Primary">
          <router-link
            v-for="route in routes"
            :key="route.path"
            :to="route.path"
            class="nav-item"
            :class="{ active: $route.path === route.path }"
          >
            <Icon :name="String(route.meta.icon)" size="sm" />
            <span>{{ route.meta.shortTitle || route.meta.title }}</span>
          </router-link>
        </nav>

        <div v-else class="page-title-mobile">
          {{ currentRouteTitle }}
        </div>

        <div class="top-actions">
          <button v-if="isMobile" class="icon-button" :class="{ active: menuOpen }" @click="toggleMenu">
            <Icon name="menu" />
          </button>
          <button class="btn-emergency" @click="emergencyStop">
            <Icon name="stop" size="sm" />
            <span class="btn-text">急停</span>
          </button>
        </div>
      </div>
    </header>

    <main class="main-content">
      <router-view v-slot="{ Component }">
        <transition name="page" mode="out-in">
          <component :is="Component" />
        </transition>
      </router-view>
    </main>

    <footer v-if="!isMobile" class="status-bar">
      <div class="status-bar-content">
        <div class="status-group">
          <div class="status-item">
            <span class="status-label">连接</span>
            <div class="connection-status" :class="{ connected: hardware.connected }">
              <span class="status-dot"></span>
              <span>{{ hardware.connected ? '已连接' : '未连接' }}</span>
            </div>
          </div>

          <div class="status-item">
            <span class="status-label">电池</span>
            <div class="battery-indicator" :class="batteryStatusClass">
              <div class="battery-icon">
                <div class="battery-level" :style="{ width: clampPercent(hardware.chassis.battery_soc) + '%' }"></div>
              </div>
              <span class="status-value">{{ formatNumber(hardware.chassis.battery_soc, 0) }}%</span>
            </div>
          </div>

          <div class="status-item">
            <span class="status-label">电压</span>
            <span class="status-value font-mono">{{ formatNumber(hardware.chassis.battery_voltage, 1) }}V</span>
          </div>

          <div class="status-item" v-if="systemResources">
            <span class="status-label">CPU</span>
            <div class="resource-bar">
              <div class="resource-fill" :style="{ width: clampPercent(systemResources.cpu_percent) + '%', background: getResourceColor(systemResources.cpu_percent) }"></div>
              <span class="resource-text">{{ formatNumber(systemResources.cpu_percent, 0) }}%</span>
            </div>
          </div>

          <div class="status-item" v-if="systemResources">
            <span class="status-label">内存</span>
            <div class="resource-bar">
              <div class="resource-fill" :style="{ width: clampPercent(systemResources.memory_percent) + '%', background: getResourceColor(systemResources.memory_percent) }"></div>
              <span class="resource-text">{{ formatNumber(systemResources.memory_used_gb, 1) }}G</span>
            </div>
          </div>

          <div class="status-item">
            <span class="status-label">网络</span>
            <span class="status-value" :class="{ 'status-ok': networkStatus === '正常' }">{{ networkStatus }}</span>
          </div>

          <div class="status-item">
            <span class="status-label">IP</span>
            <span class="status-value font-mono text-accent">{{ localIP }}</span>
          </div>
        </div>

        <div class="status-item time">
          <span class="status-label">时间</span>
          <span class="status-value font-mono">{{ currentTime }}</span>
        </div>
      </div>
    </footer>

    <footer v-else class="status-bar-mobile">
      <div class="status-bar-mobile-content" @click="toggleStatusExpanded">
        <div class="status-compact">
          <div class="connection-status" :class="{ connected: hardware.connected }">
            <span class="status-dot"></span>
            <span>{{ hardware.connected ? '已连' : '断连' }}</span>
          </div>
          <div class="battery-compact">
            <span class="battery-icon-small">
              <span class="battery-level-small" :style="{ width: clampPercent(hardware.chassis.battery_soc) + '%' }"></span>
            </span>
            <span class="battery-text">{{ formatNumber(hardware.chassis.battery_soc, 0) }}%</span>
          </div>
          <span class="expand-hint">{{ statusExpanded ? '收起' : '详情' }}</span>
        </div>

        <div v-if="statusExpanded" class="status-expanded">
          <div class="status-row">
            <span class="status-label">电压</span>
            <span class="status-value">{{ formatNumber(hardware.chassis.battery_voltage, 1) }}V</span>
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

    <Teleport to="body">
      <Transition name="fade">
        <div v-if="isMobile && menuOpen" class="menu-overlay" @click="closeMenu"></div>
      </Transition>
      <Transition name="slide">
        <nav v-if="isMobile && menuOpen" class="mobile-drawer">
          <div class="drawer-header">
            <span class="drawer-title">导航</span>
            <button class="drawer-close" @click="closeMenu">
              <Icon name="close" />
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
              <Icon :name="String(route.meta.icon)" />
              <span>{{ route.meta.title }}</span>
            </router-link>
          </div>
        </nav>
      </Transition>
    </Teleport>

    <ToastContainer />
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, computed } from 'vue'
import { useHardwareStore } from './stores/hardware'
import { useSensorStore } from './stores/sensors'
import wsClient from './utils/websocket'
import router from './router'
import ToastContainer from './components/ui/ToastContainer.vue'
import { Icon } from './components/ui'

const hardware = useHardwareStore()
const sensorStore = useSensorStore()
const routes = router.getRoutes().filter((r) => r.meta?.title)

const isMobile = ref(false)
const statusExpanded = ref(false)
const menuOpen = ref(false)
const networkStatus = ref('检测中')
const localIP = ref('-')
const currentTime = ref('')
let timeTimer: ReturnType<typeof setInterval> | null = null

const handlers: Record<string, (data?: unknown) => void> = {
  status: (data) => hardware.updateState(data as Record<string, unknown>),
  connected: () => hardware.setConnected(true),
  disconnected: () => hardware.setConnected(false),
  emergency_stop: () => hardware.addLog('急停已触发', 'warn')
}

const currentRouteTitle = computed(() => {
  const current = routes.find((r) => r.path === router.currentRoute.value.path)
  return String(current?.meta?.title || 'SimpleCar')
})

const batteryStatusClass = computed(() => {
  const soc = hardware.chassis.battery_soc
  if (soc > 50) return 'high'
  if (soc > 20) return 'medium'
  return 'low'
})

const systemResources = computed(() => sensorStore.systemResources)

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

function clampPercent(value: number) {
  return Math.max(0, Math.min(100, Number.isFinite(value) ? value : 0))
}

function formatNumber(value: number, digits = 0) {
  return (Number.isFinite(value) ? value : 0).toFixed(digits)
}

function checkNetwork() {
  networkStatus.value = navigator.onLine ? '正常' : '离线'
}

async function fetchNetworkInfo() {
  try {
    const response = await fetch('/api/network')
    if (response.ok) {
      const data = await response.json()
      localIP.value = data.tailscale_ip || data.primary_ip || window.location.hostname
      return
    }
  } catch (e) {
    // Fall back to the current host below.
  }
  localIP.value = window.location.hostname
}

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

function getResourceColor(percent: number): string {
  if (percent < 50) return 'var(--success)'
  if (percent < 80) return 'var(--warning)'
  return 'var(--danger)'
}

function emergencyStop() {
  if (!wsClient.send('emergency_stop')) {
    hardware.addLog('急停命令发送失败：WebSocket 未连接', 'error')
  }
}

onMounted(() => {
  checkMobile()
  window.addEventListener('resize', checkMobile)
  window.addEventListener('online', checkNetwork)
  window.addEventListener('offline', checkNetwork)

  checkNetwork()
  fetchNetworkInfo()
  updateTime()
  timeTimer = setInterval(updateTime, 1000)

  Object.entries(handlers).forEach(([type, handler]) => {
    wsClient.on(type, handler)
  })

  wsClient.connect()
})

onUnmounted(() => {
  window.removeEventListener('resize', checkMobile)
  window.removeEventListener('online', checkNetwork)
  window.removeEventListener('offline', checkNetwork)
  if (timeTimer) clearInterval(timeTimer)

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
  background:
    linear-gradient(180deg, rgba(255, 255, 255, 0.85), rgba(245, 245, 247, 0.9) 220px),
    var(--bg-primary);
}

.top-bar {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: var(--z-fixed);
  height: var(--nav-height);
  @include liquid-glass(0.82, 22px);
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
  gap: var(--space-5);

  @include mobile {
    padding: 0 var(--space-4);
    gap: var(--space-3);
  }
}

.brand {
  display: inline-flex;
  align-items: center;
  gap: var(--space-3);
  color: var(--text-primary);
  min-width: 176px;
}

.brand-mark {
  display: grid;
  place-items: center;
  width: 34px;
  height: 34px;
  color: var(--accent);
  background: var(--accent-subtle);
  border: 0.5px solid rgba(0, 122, 255, 0.16);
  border-radius: var(--radius-lg);
}

.brand-copy {
  display: flex;
  flex-direction: column;
  line-height: 1.1;

  @include mobile {
    display: none;
  }
}

.brand-text {
  font-size: 17px;
  font-weight: 700;
}

.brand-subtitle {
  margin-top: 2px;
  font-size: 11px;
  font-weight: 600;
  color: var(--text-tertiary);
  text-transform: uppercase;
  letter-spacing: 0.08em;
}

.top-nav {
  display: flex;
  align-items: center;
  gap: var(--space-1);
  flex: 1;
  min-width: 0;
  overflow-x: auto;
  @include scrollbar-thin;
}

.nav-item {
  display: inline-flex;
  align-items: center;
  gap: var(--space-2);
  padding: 7px 11px;
  border-radius: var(--radius-md);
  color: var(--text-tertiary);
  font-size: 14px;
  font-weight: 600;
  white-space: nowrap;
  transition: background var(--duration-fast) var(--ease-out), color var(--duration-fast) var(--ease-out);

  &:hover {
    background: var(--bg-hover);
    color: var(--text-primary);
  }

  &.active {
    background: var(--accent-subtle);
    color: var(--accent);
  }
}

.page-title-mobile {
  flex: 1;
  text-align: center;
  font-size: 17px;
  font-weight: 700;
  color: var(--text-primary);
}

.top-actions {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: var(--space-2);
}

.icon-button,
.drawer-close {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 38px;
  height: 38px;
  border: 0.5px solid var(--border-subtle);
  border-radius: var(--radius-md);
  color: var(--text-secondary);
  background: var(--bg-tertiary);
  cursor: pointer;

  &.active,
  &:hover {
    color: var(--accent);
    background: var(--accent-subtle);
  }
}

.btn-emergency {
  @include btn-danger;
  min-height: 38px;
  padding: 0 var(--space-3);
  font-size: 14px;

  @include mobile {
    width: 38px;
    padding: 0;

    .btn-text {
      display: none;
    }
  }
}

.main-content {
  flex: 1;
  margin-top: var(--nav-height);
  padding-bottom: var(--status-bar-height);

  @include mobile {
    margin-top: var(--mobile-header-height);
    padding-bottom: var(--mobile-status-height);
  }
}

.status-bar,
.status-bar-mobile {
  position: fixed;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: var(--z-fixed);
  @include liquid-glass(0.86, 20px);
  border-top: 0.5px solid var(--separator);
}

.status-bar {
  height: var(--status-bar-height);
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
  display: flex;
  align-items: center;
  gap: var(--space-5);
  min-width: 0;
}

.status-item {
  display: inline-flex;
  align-items: center;
  gap: var(--space-2);
  font-size: 12px;
  white-space: nowrap;
}

.status-label {
  color: var(--text-tertiary);
  font-weight: 600;
}

.status-value {
  color: var(--text-secondary);
  font-weight: 700;

  &.status-ok,
  &.text-accent {
    color: var(--accent);
  }
}

.connection-status {
  display: inline-flex;
  align-items: center;
  gap: var(--space-1);
  padding: 3px 8px;
  border-radius: var(--radius-full);
  color: var(--danger);
  background: var(--danger-subtle);
  font-weight: 700;

  &.connected {
    color: var(--success);
    background: var(--success-subtle);
  }
}

.status-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: currentColor;
}

.battery-indicator,
.battery-compact {
  display: inline-flex;
  align-items: center;
  gap: var(--space-2);
}

.battery-icon,
.battery-icon-small {
  position: relative;
  border: 1.5px solid var(--text-quaternary);
  padding: 2px;

  &::after {
    content: '';
    position: absolute;
    right: -4px;
    top: 50%;
    transform: translateY(-50%);
    width: 2px;
    height: 5px;
    background: var(--text-quaternary);
    border-radius: 0 1px 1px 0;
  }
}

.battery-icon {
  width: 27px;
  height: 13px;
  border-radius: 3px;
}

.battery-icon-small {
  width: 23px;
  height: 11px;
  border-radius: 3px;
}

.battery-level,
.battery-level-small {
  display: block;
  height: 100%;
  min-width: 2px;
  border-radius: 1px;
  background: var(--success);
}

.battery-indicator.medium .battery-level {
  background: var(--warning);
}

.battery-indicator.low .battery-level {
  background: var(--danger);
}

.resource-bar {
  position: relative;
  width: 54px;
  height: 16px;
  background: var(--bg-tertiary);
  border-radius: var(--radius-xs);
  overflow: hidden;
}

.resource-fill {
  height: 100%;
  transition: width var(--duration-normal) var(--ease-out);
}

.resource-text {
  position: absolute;
  inset: 0;
  display: grid;
  place-items: center;
  color: var(--text-primary);
  font-size: 10px;
  font-weight: 700;
}

.status-item.time {
  margin-left: auto;
}

.status-bar-mobile {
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

.battery-text,
.expand-hint {
  font-size: 12px;
  font-weight: 700;
  color: var(--text-secondary);
}

.status-expanded {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: var(--space-2);
  margin-top: var(--space-2);
  padding-top: var(--space-2);
  border-top: 0.5px solid var(--separator);
}

.status-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: var(--space-2);
  font-size: 12px;
}

.menu-overlay {
  position: fixed;
  inset: 0;
  z-index: var(--z-modal-backdrop);
  background: rgba(0, 0, 0, 0.28);
  backdrop-filter: blur(6px);
}

.mobile-drawer {
  position: fixed;
  top: 0;
  right: 0;
  bottom: 0;
  z-index: var(--z-modal);
  display: flex;
  flex-direction: column;
  width: 286px;
  max-width: 82vw;
  background: var(--bg-primary);
  border-left: 0.5px solid var(--separator);
  box-shadow: -12px 0 32px rgba(0, 0, 0, 0.14);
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
}

.drawer-content {
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
  padding: var(--space-3);
}

.drawer-item {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  padding: var(--space-3) var(--space-4);
  border-radius: var(--radius-lg);
  color: var(--text-secondary);
  font-size: 15px;
  font-weight: 700;

  &:hover {
    color: var(--text-primary);
    background: var(--bg-secondary);
  }

  &.active {
    color: var(--accent);
    background: var(--accent-subtle);
  }
}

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

.page-enter-active,
.page-leave-active {
  transition: opacity var(--duration-fast) var(--ease-out), transform var(--duration-fast) var(--ease-out);
}

.page-enter-from,
.page-leave-to {
  opacity: 0;
  transform: translateY(8px);
}
</style>
