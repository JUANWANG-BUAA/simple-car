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
          <button
            class="theme-toggle-btn"
            @click="toggleTheme"
            :aria-pressed="isDark"
            :title="isDark ? '切换亮色' : '切换暗色'"
          >
            <span class="theme-label">{{ isDark ? '暗' : '亮' }}</span>
          </button>
          <button v-if="isMobile" class="icon-button" :class="{ active: menuOpen }" @click="toggleMenu">
            <Icon name="menu" />
          </button>
          <button class="btn-emergency" aria-label="紧急停止" @click="emergencyStop">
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

    <AppStatusBar :is-mobile="isMobile" />

    <AppMobileDrawer :open="isMobile && menuOpen" :routes="routes" @close="closeMenu" />

    <ToastContainer />
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, computed } from 'vue'
import { useHardwareStore } from './stores/hardware'
import { useSensorStore } from './stores/sensors'
import { useToastStore } from './stores/toast'
import wsClient from './utils/websocket'
import { fetchAuthStatus, getToken, promptForToken } from './utils/auth'
import router from './router'
import ToastContainer from './components/ui/ToastContainer.vue'
import AppStatusBar from './components/layout/AppStatusBar.vue'
import AppMobileDrawer from './components/layout/AppMobileDrawer.vue'
import { useAppWebSocket } from './composables/useAppWebSocket'
import { Icon } from './components/ui'
import { getCurrentTheme, toggleTheme as toggleAppTheme } from './utils/theme'

const hardware = useHardwareStore()
const sensorStore = useSensorStore()
const toastStore = useToastStore()
const routes = router.getRoutes().filter((r) => r.meta?.title && r.name)

const isMobile = ref(false)
const isDark = ref(getCurrentTheme() === 'dark')
const menuOpen = ref(false)

// 传感器命令的错误由 SensorView 的 error handler 认领，App 不重复弹
const { registerHandlers, unregisterHandlers } = useAppWebSocket(
  hardware,
  toastStore,
  wsClient,
  () => sensorStore.pendingCommand?.startsWith('sensor.') ?? false
)

const currentRouteTitle = computed(() => {
  const current = routes.find((r) => r.path === router.currentRoute.value.path)
  return String(current?.meta?.title || 'SimpleCar')
})

function checkMobile() {
  isMobile.value = window.innerWidth <= 768
}

function toggleMenu() {
  menuOpen.value = !menuOpen.value
}

function closeMenu() {
  menuOpen.value = false
}

async function initializeAuth() {
  const status = await fetchAuthStatus()
  wsClient.setAuthRequired(status.required)

  if (status.required && !getToken()) {
    promptForToken()
  }
}

function toggleTheme() {
  toggleAppTheme()
  isDark.value = getCurrentTheme() === 'dark'
}

function emergencyStop() {
  if (!wsClient.send('emergency_stop')) {
    toastStore.error('急停发送失败', 'WebSocket 未连接，命令未发送')
  }
}

onMounted(async () => {
  checkMobile()
  window.addEventListener('resize', checkMobile)
  await initializeAuth()
  registerHandlers()
  wsClient.connect()
})

onUnmounted(() => {
  window.removeEventListener('resize', checkMobile)
  unregisterHandlers()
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
  min-width: 136px;
  color: var(--text);
  text-decoration: none;
}

.brand-text {
  font-family: var(--serif);
  font-size: var(--text-lg);
  font-weight: var(--weight-normal);
  letter-spacing: 0;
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
  min-height: 42px;
  padding: 8px 12px;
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
  font-size: var(--text-base);
  font-weight: var(--weight-bold);
  color: var(--text-primary);

  /* 防止页面名在窄屏被挤压逐字换行 */
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  min-width: 0;
}

/* ---- Top actions ---- */
.top-actions {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: var(--space-2);
}

.icon-button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 40px;
  height: 40px;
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
  height: 40px;
  padding: 0 14px;
  border: 1px solid var(--line);
  border-radius: var(--radius-full);
  background: var(--surface-soft);
  color: var(--text);
  cursor: pointer;
  font-family: var(--sans);
  font-size: var(--text-sm);
  font-weight: 600;
  transition:
    border-color var(--duration-fast) var(--ease-out),
    background var(--duration-fast) var(--ease-out);

  &:hover {
    border-color: var(--line-strong);
  }

  .theme-label {
    font-family: var(--mono);
    font-size: var(--text-sm);
    letter-spacing: 0;
    text-transform: uppercase;
  }
}

.btn-emergency {
  @include btn-danger;
  min-height: 40px;
  padding: 0 var(--space-4);
  font-size: var(--text-sm);

  @include mobile {
    width: 40px;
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

/* ---- Transitions ---- */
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
