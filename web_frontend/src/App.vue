<template>
  <div class="app" :class="{ 'is-mobile': isMobile }">
    <header class="top-bar">
      <div class="top-bar-inner">
        <router-link to="/" class="brand" @click="closeMenu">
          <span class="brand-text">SimpleCar</span>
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
          <button class="theme-toggle-btn" @click="toggleTheme" :aria-pressed="isDark" :title="isDark ? '切换亮色' : '切换暗色'">
            <span class="theme-label">{{ isDark ? '暗' : '亮' }}</span>
          </button>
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
      <div class="status-bar-inner">
        <div class="status-group">
          <div class="status-item">
            <span class="status-dot" :class="{ connected: hardware.connected }"></span>
            <span>{{ hardware.connected ? '已连接' : '未连接' }}</span>
          </div>

          <span class="status-sep">·</span>

          <div class="status-item">
            <span>电池</span>
            <div class="battery-bar">
              <div class="battery-fill" :style="{ width: clampPercent(hardware.chassis.battery_soc) + '%' }"></div>
            </div>
            <span class="status-value">{{ formatNumber(hardware.chassis.battery_soc, 0) }}%</span>
          </div>

          <span class="status-sep">·</span>

          <div class="status-item">
            <span class="status-value">{{ formatNumber(hardware.chassis.battery_voltage, 1) }}V</span>
          </div>

          <template v-if="systemResources">
            <span class="status-sep">·</span>

            <div class="status-item">
              <span>CPU</span>
              <div class="mini-bar">
                <div class="mini-fill" :style="{ width: clampPercent(systemResources.cpu_percent) + '%' }"></div>
              </div>
              <span class="status-value">{{ formatNumber(systemResources.cpu_percent, 0) }}%</span>
            </div>

            <span class="status-sep">·</span>

            <div class="status-item">
              <span>内存</span>
              <div class="mini-bar">
                <div class="mini-fill" :style="{ width: clampPercent(systemResources.memory_percent) + '%' }"></div>
              </div>
              <span class="status-value">{{ formatNumber(systemResources.memory_used_gb, 1) }}G</span>
            </div>
          </template>
        </div>

        <div class="status-item">
          <span class="status-value font-mono">{{ currentTime }}</span>
        </div>
      </div>
    </footer>

    <footer v-else class="status-bar-mobile">
      <div class="status-bar-mobile-inner" @click="toggleStatusExpanded">
        <div class="status-compact">
          <span class="status-dot" :class="{ connected: hardware.connected }"></span>
          <span class="battery-compact">{{ formatNumber(hardware.chassis.battery_soc, 0) }}%</span>
          <span class="expand-hint">{{ statusExpanded ? '收起' : '详情' }}</span>
        </div>
        <div v-if="statusExpanded" class="status-expanded">
          <div class="status-row">
            <span>电压</span><span>{{ formatNumber(hardware.chassis.battery_voltage, 1) }}V</span>
          </div>
          <div class="status-row">
            <span>IP</span><span class="font-mono">{{ localIP }}</span>
          </div>
          <div class="status-row">
            <span>时间</span><span>{{ currentTime }}</span>
          </div>
        </div>
      </div>
    </footer>

    <!-- Mobile nav drawer -->
    <Teleport to="body">
      <Transition name="fade">
        <div v-if="isMobile && menuOpen" class="menu-overlay" @click="closeMenu"></div>
      </Transition>
      <Transition name="slide">
        <nav v-if="isMobile && menuOpen" class="mobile-drawer">
          <div class="drawer-header">
            <span class="drawer-title">SimpleCar</span>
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
import { useToastStore } from './stores/toast'
import wsClient from './utils/websocket'
import { apiFetch } from './utils/api'
import { fetchAuthStatus, getToken, promptForToken } from './utils/auth'
import router from './router'
import ToastContainer from './components/ui/ToastContainer.vue'
import { Icon } from './components/ui'
import { getCurrentTheme, toggleTheme as toggleAppTheme } from './utils/theme'

const hardware = useHardwareStore()
const sensorStore = useSensorStore()
const toastStore = useToastStore()
const routes = router.getRoutes().filter((r) => r.meta?.title)

const isMobile = ref(false)
const isDark = ref(getCurrentTheme() === 'dark')
const statusExpanded = ref(false)
const menuOpen = ref(false)
const localIP = ref('-')
const currentTime = ref('')
let timeTimer: ReturnType<typeof setInterval> | null = null

const handlers: Record<string, (data?: unknown) => void> = {
  status: (data) => hardware.updateState(data as Record<string, unknown>),
  connected: () => hardware.setConnected(true),
  disconnected: () => hardware.setConnected(false),
  emergency_stop: () => hardware.addLog('急停已触发', 'warn'),
  'sequence.update': (data) => syncSequenceState(data),
  'sequence.run.result': (data) => {
    const payload = (data || {}) as { success?: boolean; error?: string }
    if (payload.success === false) {
      hardware.setSequenceRunning(false)
      toastStore.error('序列未启动', payload.error || '请检查当前序列状态')
    }
  },
  'sequence.stop.result': (data) => {
    const payload = (data || {}) as { success?: boolean }
    if (payload.success) {
      hardware.setSequenceRunning(false)
    }
  },
  error: (data) => handleBackendError(data),
  'send-failed': (data) => handleSendFailed(data),
  message: (data) => handleGenericCommandResult(data),
  'auth.required': () => retryWebSocketAuth('请输入访问 token'),
  'auth.result': (data) => {
    const payload = (data || {}) as { success?: boolean; error?: string }
    if (payload.success === false) {
      retryWebSocketAuth(payload.error || 'Token 已失效，请重新输入')
    }
  }
}

const currentRouteTitle = computed(() => {
  const current = routes.find((r) => r.path === router.currentRoute.value.path)
  return String(current?.meta?.title || 'SimpleCar')
})

const systemResources = computed(() => sensorStore.systemResources)

function syncSequenceState(data?: unknown) {
  const payload = (data || {}) as {
    running?: boolean
    file?: string | null
    status?: string
  }

  if (typeof payload.running === 'boolean') {
    hardware.setSequenceRunning(payload.running)
  }

  if (payload.file !== undefined) {
    hardware.setSelectedSequenceFile(payload.file ?? null)
  }

  if (payload.status === 'completed' || payload.status === 'stopped') {
    hardware.setSequenceRunning(false)
  }
}

function retryWebSocketAuth(message: string) {
  const token = promptForToken(message)
  if (token) {
    wsClient.send('auth', { token })
  }
}

function handleBackendError(data?: unknown) {
  const payload = (data || {}) as { message?: string }
  const message = payload.message || '后端未返回详细错误信息'
  hardware.addLog(message, 'error')
  toastStore.error('命令执行失败', message)
}

function handleSendFailed(data?: unknown) {
  const payload = (data || {}) as { commandType?: string; reason?: string }
  const commandType = payload.commandType || 'unknown'
  const reason = payload.reason || 'WebSocket not connected'
  hardware.addLog(`${commandType} 发送失败：${reason}`, 'error')
}

function handleGenericCommandResult(data?: unknown) {
  const payload = (data || {}) as {
    type?: string
    data?: { success?: boolean; error?: string; message?: string }
  }
  const messageType = payload.type || ''
  if (!messageType.endsWith('.result')) {
    return
  }

  if (
    messageType === 'auth.result' ||
    messageType === 'sequence.run.result' ||
    messageType === 'sequence.stop.result' ||
    messageType.startsWith('sensor.')
  ) {
    return
  }

  if (payload.data?.success !== false) {
    return
  }

  const message = payload.data.error || payload.data.message || '命令执行失败'
  hardware.addLog(`${messageType} 失败：${message}`, 'error')
  toastStore.error('命令执行失败', message)
}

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

async function fetchNetworkInfo() {
  try {
    const response = await apiFetch('/api/network')
    if (response.ok) {
      const data = await response.json()
      localIP.value = data.tailscale_ip || data.primary_ip || window.location.hostname
      return
    }
  } catch (e) {
    /* fall through */
  }
  localIP.value = window.location.hostname
}

async function initializeAuth() {
  const status = await fetchAuthStatus()
  wsClient.setAuthRequired(status.required)

  if (status.required && !getToken()) {
    promptForToken()
  }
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

function toggleTheme() {
  toggleAppTheme()
  isDark.value = getCurrentTheme() === 'dark'
}

function emergencyStop() {
  if (!wsClient.send('emergency_stop')) {
    hardware.addLog('急停命令发送失败：WebSocket 未连接', 'error')
  }
}

onMounted(async () => {
  checkMobile()
  window.addEventListener('resize', checkMobile)
  await initializeAuth()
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
@use './styles/global';

.app {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
  background: transparent;
}

/* ---- Top bar ---- */
.top-bar {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: var(--z-fixed);
  height: var(--nav-height);
  background: var(--surface-card);
  border-bottom: 1px solid var(--line);
  backdrop-filter: blur(12px);

  @include mobile {
    height: var(--mobile-header-height);
  }
}

.top-bar-inner {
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
  min-width: 120px;
  color: var(--text);
  text-decoration: none;
}

.brand-text {
  font-family: var(--mono);
  font-size: 13px;
  font-weight: var(--weight-semibold);
  letter-spacing: 0.06em;
}

/* ---- Nav ---- */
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
  font-family: var(--font-heading);
  display: inline-flex;
  align-items: center;
  gap: var(--space-2);
  padding: 6px 10px;
  border-radius: var(--radius-md);
  color: var(--text-tertiary);
  font-size: var(--text-base);
  font-weight: var(--weight-medium);
  white-space: nowrap;
  transition:
    background var(--duration-fast),
    color var(--duration-fast);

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
  font-weight: var(--weight-bold);
  color: var(--text-primary);
}

/* ---- Top actions ---- */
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
  width: 36px;
  height: 36px;
  border: none;
  border-radius: var(--radius-md);
  color: var(--text-tertiary);
  background: transparent;
  cursor: pointer;

  &:hover,
  &.active {
    color: var(--accent);
    background: var(--accent-subtle);
  }
}

.theme-toggle-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  height: 36px;
  padding: 0 12px;
  border: 1px solid var(--line);
  border-radius: var(--radius-full);
  background: var(--surface-soft);
  color: var(--text);
  cursor: pointer;
  font-family: var(--sans);
  font-size: 12px;
  font-weight: 600;
  transition:
    transform var(--duration-fast) var(--ease-out),
    border-color var(--duration-fast) var(--ease-out);

  &:hover {
    transform: translateY(-1px);
    border-color: var(--line-strong);
  }

  .theme-label {
    font-family: var(--mono);
    font-size: 11px;
    letter-spacing: 0.08em;
    text-transform: uppercase;
  }
}

.btn-emergency {
  @include btn-danger;
  min-height: 36px;
  padding: 0 var(--space-4);
  font-size: 14px;

  @include mobile {
    width: 36px;
    padding: 0;
    .btn-text {
      display: none;
    }
  }
}

/* ---- Main content ---- */
.main-content {
  flex: 1;
  margin-top: var(--nav-height);
  padding-bottom: var(--status-bar-height);

  @include mobile {
    margin-top: var(--mobile-header-height);
    padding-bottom: var(--mobile-status-height);
  }
}

/* ---- Status bar (desktop) ---- */
.status-bar {
  position: fixed;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: var(--z-fixed);
  height: var(--status-bar-height);
  background: var(--surface-card);
  border-top: 1px solid var(--line);
  backdrop-filter: blur(12px);
}

.status-bar-inner {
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
  gap: var(--space-1);
  min-width: 0;
  font-size: var(--text-xs);
  font-weight: var(--weight-medium);
  color: var(--text-tertiary);
}

.status-item {
  display: inline-flex;
  align-items: center;
  gap: var(--space-1);
  white-space: nowrap;
}

.status-sep {
  color: var(--text-quaternary);
  margin: 0 var(--space-1);
  user-select: none;
}

.status-value {
  color: var(--text-secondary);
  font-weight: var(--weight-semibold);
}

.font-mono {
  font-family: var(--font-mono);
  font-size: var(--text-sm);
}

.status-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--danger);
  flex-shrink: 0;

  &.connected {
    background: var(--success);
  }
}

/* ---- Battery bar ---- */
.battery-bar {
  position: relative;
  width: 42px;
  height: 6px;
  background: rgba(0, 0, 0, 0.06);
  border-radius: 3px;
  overflow: hidden;
}

.battery-fill {
  height: 100%;
  border-radius: 3px;
  background: var(--success);
  transition: width var(--duration-normal) var(--ease-out);
}

.mini-bar {
  width: 32px;
  height: 4px;
  background: rgba(0, 0, 0, 0.06);
  border-radius: 2px;
  overflow: hidden;
}

.mini-fill {
  height: 100%;
  border-radius: 2px;
  background: var(--text-quaternary);
  transition: width var(--duration-normal) var(--ease-out);
}

.battery-compact {
  font-size: var(--text-xs);
  font-weight: var(--weight-semibold);
  color: var(--text-secondary);
}

.expand-hint {
  font-size: var(--text-xs);
  color: var(--text-quaternary);
}

/* ---- Mobile status ---- */
.status-bar-mobile {
  position: fixed;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: var(--z-fixed);
  background: var(--surface-card);
  border-top: 1px solid var(--line);
  backdrop-filter: blur(12px);
  padding-bottom: env(safe-area-inset-bottom, 0);
}

.status-bar-mobile-inner {
  padding: var(--space-2) var(--space-4);
}

.status-compact {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-3);
}

.status-expanded {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: var(--space-1);
  margin-top: var(--space-2);
  padding-top: var(--space-2);
  border-top: 1px solid var(--separator);
}

.status-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: var(--text-xs);
  color: var(--text-tertiary);
}

/* ---- Mobile drawer ---- */
.menu-overlay {
  position: fixed;
  inset: 0;
  z-index: var(--z-overlay);
  background: rgba(0, 0, 0, 0.2);
}

.mobile-drawer {
  position: fixed;
  top: 0;
  right: 0;
  bottom: 0;
  z-index: var(--z-modal);
  display: flex;
  flex-direction: column;
  width: 280px;
  max-width: 82vw;
  background: var(--bg-primary);
  border-left: 1px solid var(--separator);
  box-shadow: -8px 0 24px rgba(0, 0, 0, 0.06);
}

.drawer-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: var(--space-4) var(--space-5);
  border-bottom: 1px solid var(--separator);
}

.drawer-title {
  font-size: 18px;
  font-weight: var(--weight-bold);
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
  font-weight: var(--weight-semibold);

  &:hover {
    color: var(--text-primary);
    background: var(--bg-secondary);
  }
  &.active {
    color: var(--accent);
    background: var(--accent-subtle);
  }
}

/* ---- Transitions ---- */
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
  transition: transform var(--duration-normal) var(--ease-out);
}
.slide-enter-from,
.slide-leave-to {
  transform: translateX(100%);
}

.page-enter-active,
.page-leave-active {
  transition:
    opacity var(--duration-normal) var(--ease-out),
    transform var(--duration-normal) var(--ease-out);
}
.page-enter-from {
  opacity: 0;
  transform: translateY(4px);
}
.page-leave-to {
  opacity: 0;
}
</style>
