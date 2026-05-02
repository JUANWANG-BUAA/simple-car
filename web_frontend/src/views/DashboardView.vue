<template>
  <div class="dashboard">
    <header class="dashboard-header">
      <div>
        <p class="eyebrow">CONTROL CONSOLE</p>
        <h1>系统总控台</h1>
        <p class="subtitle">车辆、云台、升降、传感器与序列执行状态</p>
      </div>
      <div class="header-links">
        <router-link to="/sequence" class="quick-link">
          <Icon name="sequence" size="sm" />
          序列
        </router-link>
        <router-link to="/logs" class="quick-link">
          <Icon name="logs" size="sm" />
          日志
        </router-link>
      </div>
    </header>

    <section class="command-strip">
      <div class="strip-item">
        <span class="status-dot" :class="{ online: hardware.connected }"></span>
        <span class="strip-label">连接</span>
        <strong>{{ hardware.connected ? '已连接' : '未连接' }}</strong>
      </div>
      <div class="strip-item">
        <span class="strip-label">电池</span>
        <strong>{{ formatNumber(hardware.chassis.battery_soc, 0) }}%</strong>
        <span class="muted">{{ formatNumber(hardware.chassis.battery_voltage, 1) }}V</span>
      </div>
      <div class="strip-item">
        <span class="strip-label">档位</span>
        <strong>{{ hardware.chassis.gear }}</strong>
      </div>
      <div class="strip-item">
        <span class="strip-label">序列</span>
        <strong>{{ hardware.sequenceRunning ? '运行中' : '空闲' }}</strong>
      </div>
    </section>

    <section class="summary-grid">
      <article v-for="stat in stats" :key="stat.label" class="summary-tile" :class="stat.color">
        <div class="tile-icon">
          <Icon :name="stat.icon" size="md" />
        </div>
        <div class="tile-main">
          <span>{{ stat.label }}</span>
          <strong>{{ stat.value }}</strong>
        </div>
        <Badge :variant="stat.badgeVariant" dot v-if="stat.badge">
          {{ stat.badge }}
        </Badge>
        <span v-else class="tile-meta">{{ stat.meta }}</span>
      </article>
    </section>

    <section class="console-grid">
      <article class="panel">
        <div class="panel-header">
          <div>
            <h2>云台姿态</h2>
            <span>Yaw / Pitch / Roll</span>
          </div>
          <router-link to="/gimbal">控制</router-link>
        </div>
        <div class="axis-grid">
          <div v-for="axis in axes" :key="axis.key" class="axis-cell">
            <span>{{ axis.label }}</span>
            <strong>{{ formatNumber(hardware.gimbal[axis.key], 1) }}°</strong>
          </div>
        </div>
      </article>

      <article class="panel">
        <div class="panel-header">
          <div>
            <h2>升降位置</h2>
            <span>0 - 1000 mm</span>
          </div>
          <router-link to="/lift">控制</router-link>
        </div>
        <div class="progress-block">
          <div class="progress-row">
            <span>当前高度</span>
            <strong>{{ formatNumber(hardware.lift.position_mm, 0) }} mm</strong>
          </div>
          <div class="progress-track">
            <div class="progress-fill" :style="{ width: liftPercent + '%' }"></div>
          </div>
          <div class="scale-row">
            <span>0</span>
            <span>500</span>
            <span>1000</span>
          </div>
        </div>
      </article>

      <article class="panel">
        <div class="panel-header">
          <div>
            <h2>底盘状态</h2>
            <span>速度 / 转向 / 里程</span>
          </div>
          <router-link to="/chassis">控制</router-link>
        </div>
        <div class="data-grid">
          <div class="data-cell">
            <span>速度</span>
            <strong>{{ formatNumber(hardware.chassis.speed, 2) }} m/s</strong>
          </div>
          <div class="data-cell">
            <span>转向</span>
            <strong>{{ formatNumber(hardware.chassis.steering, 1) }}°</strong>
          </div>
          <div class="data-cell wide">
            <span>里程</span>
            <strong
              >X {{ formatNumber(hardware.chassis.odom_x, 2) }} / Y
              {{ formatNumber(hardware.chassis.odom_y, 2) }}</strong
            >
          </div>
        </div>
      </article>

      <article class="panel">
        <div class="panel-header">
          <div>
            <h2>序列执行</h2>
            <span>自动化任务状态</span>
          </div>
          <router-link to="/sequence">管理</router-link>
        </div>
        <div class="sequence-state">
          <Badge :variant="hardware.sequenceRunning ? 'success' : 'default'" dot>
            {{ hardware.sequenceRunning ? '运行中' : '空闲' }}
          </Badge>
          <div v-if="hardware.sequenceRunning" class="progress-track">
            <div class="progress-fill indeterminate"></div>
          </div>
          <span v-else class="muted">当前没有运行中的序列</span>
        </div>
      </article>
    </section>

    <section class="log-panel">
      <div class="panel-header">
        <div>
          <h2>系统日志</h2>
          <span>最近 20 条运行信息</span>
        </div>
        <button class="text-button" @click="clearLogs">清空</button>
      </div>
      <div class="log-container">
        <div v-if="hardware.logs.length === 0" class="log-empty">
          <Icon name="terminal" size="lg" />
          <span>暂无日志</span>
        </div>
        <div v-else class="log-list">
          <div v-for="(log, index) in recentLogs" :key="index" class="log-item" :class="'log-' + log.level">
            <span class="log-time">{{ log.time }}</span>
            <span class="log-message">{{ log.message }}</span>
          </div>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useHardwareStore } from '../stores/hardware'
import { Badge, Icon } from '../components/ui'

const hardware = useHardwareStore()

const axes = [
  { key: 'yaw', label: 'Yaw' },
  { key: 'pitch', label: 'Pitch' },
  { key: 'roll', label: 'Roll' }
]

const recentLogs = computed(() => {
  return hardware.logs.slice(-20).reverse()
})

const liftPercent = computed(() => {
  return clampPercent((hardware.lift.position_mm / 1000) * 100)
})

const stats = computed(() => [
  {
    icon: 'gimbal',
    label: '云台',
    value: hardware.gimbal.enabled ? '运行中' : '已停止',
    badge: hardware.gimbal.enabled ? '在线' : '离线',
    badgeVariant: hardware.gimbal.enabled ? 'success' : 'default',
    color: 'accent'
  },
  {
    icon: 'lift',
    label: '升降',
    value: hardware.lift.position_mm.toFixed(0) + ' mm',
    badge: hardware.lift.enabled ? '运行' : '停止',
    badgeVariant: hardware.lift.enabled ? 'success' : 'default',
    color: 'blue'
  },
  {
    icon: 'vehicle',
    label: '底盘',
    value: hardware.chassis.speed.toFixed(2) + ' m/s',
    meta: '档位 ' + hardware.chassis.gear,
    color: 'green'
  },
  {
    icon: 'battery',
    label: '电池',
    value: hardware.chassis.battery_soc.toFixed(0) + '%',
    meta: hardware.chassis.battery_voltage.toFixed(1) + 'V',
    color: 'accent'
  }
])

function clampPercent(value) {
  return Math.max(0, Math.min(100, Number.isFinite(value) ? value : 0))
}

function formatNumber(value, digits = 0) {
  return (Number.isFinite(value) ? value : 0).toFixed(digits)
}

function clearLogs() {
  hardware.clearLogs()
}
</script>

<style scoped lang="scss">
@use '../styles/design-system.scss' as *;
@use '../styles/mixins-v2.scss' as *;

.dashboard {
  @include page-container;
  gap: var(--space-4);
}

.dashboard-header {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: var(--space-4);
}

.eyebrow {
  margin: 0 0 var(--space-1);
  color: var(--accent);
  font-family: var(--font-mono);
  font-size: 12px;
  font-weight: var(--weight-semibold);
}

h1 {
  margin: 0;
  color: var(--text-primary);
  font-family: var(--font-heading);
  font-size: var(--text-3xl);
  font-weight: var(--weight-bold);
  line-height: var(--leading-tight);
}

.subtitle {
  margin: var(--space-1) 0 0;
  color: var(--text-tertiary);
  font-size: var(--text-sm);
}

.header-links {
  display: flex;
  align-items: center;
  gap: var(--space-2);
}

.quick-link,
.text-button,
.panel-header a {
  display: inline-flex;
  align-items: center;
  gap: var(--space-1);
  min-height: 32px;
  padding: 0 var(--space-3);
  border: 1px solid var(--separator);
  border-radius: var(--radius-md);
  background: var(--bg-primary);
  color: var(--text-secondary);
  font-size: var(--text-sm);
  font-weight: var(--weight-semibold);
}

.quick-link:hover,
.text-button:hover,
.panel-header a:hover {
  color: var(--accent);
  background: var(--accent-subtle);
}

.command-strip {
  display: grid;
  grid-template-columns: 1.3fr repeat(3, 1fr);
  gap: var(--space-2);
  padding: var(--space-3);
  border: 1px solid var(--separator);
  border-radius: var(--radius-md);
  background: var(--bg-primary);
}

.strip-item {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  min-width: 0;
  color: var(--text-secondary);
  font-size: var(--text-sm);
}

.strip-label,
.muted,
.tile-meta,
.scale-row {
  color: var(--text-tertiary);
}

.strip-item strong,
.tile-main strong,
.axis-cell strong,
.data-cell strong,
.progress-row strong {
  color: var(--text-primary);
  font-family: var(--font-mono);
  font-weight: var(--weight-bold);
}

.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--danger);
  flex: 0 0 auto;
}

.status-dot.online {
  background: var(--success);
}

.summary-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: var(--space-3);
}

.summary-tile,
.panel,
.log-panel {
  border: 1px solid var(--separator);
  border-radius: var(--radius-md);
  background: var(--bg-primary);
  box-shadow: var(--shadow-card);
}

.summary-tile {
  display: grid;
  grid-template-columns: 36px minmax(0, 1fr) auto;
  align-items: center;
  gap: var(--space-3);
  min-height: 82px;
  padding: var(--space-4);
}

.tile-icon {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  border-radius: var(--radius-md);
}

.summary-tile.accent .tile-icon {
  color: var(--accent);
  background: var(--accent-subtle);
}

.summary-tile.blue .tile-icon {
  color: var(--accent-blue);
  background: var(--accent-blue-subtle);
}

.summary-tile.green .tile-icon {
  color: var(--accent-green);
  background: var(--accent-green-subtle);
}

.tile-main {
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 0;
}

.tile-main span {
  color: var(--text-tertiary);
  font-size: var(--text-xs);
}

.tile-main strong {
  font-size: var(--text-lg);
}

.console-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: var(--space-3);
}

.panel,
.log-panel {
  padding: var(--space-4);
}

.panel-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: var(--space-3);
  padding-bottom: var(--space-3);
  margin-bottom: var(--space-3);
  border-bottom: 1px solid var(--separator);
}

.panel-header h2 {
  margin: 0;
  color: var(--text-primary);
  font-family: var(--font-heading);
  font-size: var(--text-lg);
  font-weight: var(--weight-bold);
  line-height: var(--leading-tight);
}

.panel-header span {
  display: block;
  margin-top: 2px;
  color: var(--text-tertiary);
  font-size: var(--text-xs);
}

.axis-grid,
.data-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: var(--space-2);
}

.axis-cell,
.data-cell {
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
  padding: var(--space-3);
  border-radius: var(--radius-md);
  background: var(--bg-tertiary);
}

.axis-cell span,
.data-cell span,
.progress-row span {
  color: var(--text-tertiary);
  font-size: var(--text-xs);
  font-weight: var(--weight-semibold);
}

.axis-cell strong,
.data-cell strong {
  font-size: var(--text-base);
}

.data-cell.wide {
  grid-column: span 3;
}

.progress-block,
.sequence-state {
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
}

.progress-row,
.scale-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.progress-track {
  position: relative;
  height: 8px;
  overflow: hidden;
  border-radius: var(--radius-full);
  background: var(--bg-tertiary);
}

.progress-fill {
  height: 100%;
  border-radius: var(--radius-full);
  background: var(--accent);
}

.progress-fill.indeterminate {
  width: 38%;
  animation: indeterminate 1.6s ease-in-out infinite;
}

.log-container {
  min-height: 180px;
  max-height: 260px;
  overflow-y: auto;
  @include scrollbar-thin;
}

.log-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: var(--space-2);
  min-height: 180px;
  color: var(--text-tertiary);
}

.log-list {
  display: flex;
  flex-direction: column;
}

.log-item {
  display: grid;
  grid-template-columns: 88px minmax(0, 1fr);
  gap: var(--space-3);
  padding: var(--space-2) 0;
  border-bottom: 1px solid var(--separator);
  font-size: var(--text-sm);
}

.log-time {
  color: var(--text-tertiary);
  font-family: var(--font-mono);
}

.log-message {
  color: var(--text-secondary);
}

.log-warn .log-message {
  color: var(--warning);
}
.log-error .log-message {
  color: var(--danger);
}

@keyframes indeterminate {
  0% {
    transform: translateX(-110%);
  }
  55% {
    transform: translateX(230%);
  }
  100% {
    transform: translateX(230%);
  }
}

@include tablet {
  .command-strip,
  .summary-grid,
  .console-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@include mobile {
  .dashboard-header {
    align-items: flex-start;
    flex-direction: column;
  }

  h1 {
    font-size: var(--text-2xl);
  }

  .header-links {
    width: 100%;
  }

  .quick-link {
    flex: 1;
    justify-content: center;
  }

  .command-strip,
  .summary-grid,
  .console-grid,
  .axis-grid,
  .data-grid {
    grid-template-columns: 1fr;
  }

  .summary-tile {
    grid-template-columns: 36px minmax(0, 1fr);
  }

  .summary-tile :deep(.badge),
  .tile-meta {
    grid-column: 2;
  }

  .data-cell.wide {
    grid-column: auto;
  }
}
</style>
