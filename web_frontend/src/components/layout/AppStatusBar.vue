<template>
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
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useHardwareStore } from '@/stores/hardware'
import { useSensorStore } from '@/stores/sensors'
import { apiFetch } from '@/utils/api'
import { formatNumber, clampPercent } from '@/utils/helpers'

defineProps<{ isMobile: boolean }>()

const hardware = useHardwareStore()
const sensorStore = useSensorStore()

const statusExpanded = ref(false)
const localIP = ref('-')
const currentTime = ref('')
let timeTimer: ReturnType<typeof setInterval> | null = null

const systemResources = computed(() => sensorStore.systemResources)

function toggleStatusExpanded() {
  statusExpanded.value = !statusExpanded.value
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

onMounted(() => {
  fetchNetworkInfo()
  updateTime()
  timeTimer = setInterval(updateTime, 1000)
})

onUnmounted(() => {
  if (timeTimer) clearInterval(timeTimer)
})
</script>

<style scoped lang="scss">
@use '../../styles/design-system.scss' as *;
@use '../../styles/mixins-v2.scss' as *;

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
  font-size: var(--text-sm);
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

.status-dot {
  @include status-dot-indicator;
  width: 7px;
  height: 7px;
  background: var(--danger);

  &.connected {
    background: var(--success);
  }
}

/* ---- Battery bar ---- */
.battery-bar {
  position: relative;
  width: 42px;
  height: 6px;
  background: var(--track);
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
  background: var(--track);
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
  font-size: var(--text-sm);
  font-weight: var(--weight-semibold);
  color: var(--text-secondary);
}

.expand-hint {
  font-size: var(--text-sm);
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
  font-size: var(--text-sm);
  color: var(--text-tertiary);
}
</style>
