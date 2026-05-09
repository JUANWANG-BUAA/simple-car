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

    <section class="summary-strip">
      <div class="strip-item">
        <span class="status-dot" :class="{ online: hardware.connected }"></span>
        <span class="strip-label">连接</span>
        <strong>{{ hardware.connected ? '已连接' : '未连接' }}</strong>
      </div>
      <div class="strip-item">
        <span class="strip-label">电池</span>
        <strong>{{ formatNumber(hardware.chassis.battery_soc, 0) }}%</strong>
        <span class="strip-meta">{{ formatNumber(hardware.chassis.battery_voltage, 1) }}V</span>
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
      <article v-for="stat in stats" :key="stat.label" class="summary-tile">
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
          <router-link to="/gimbal" class="panel-link">控制</router-link>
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
          <router-link to="/lift" class="panel-link">控制</router-link>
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
          <router-link to="/chassis" class="panel-link">控制</router-link>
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
          <router-link to="/sequence" class="panel-link">管理</router-link>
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
  gap: var(--space-5);
}

// ---- Page header ----
.dashboard-header {
  display: grid;
  grid-template-columns: minmax(0, 1.2fr) auto;
  gap: var(--space-4);
  align-items: end;
}

.eyebrow {
  @include section-label;
  color: var(--text-faint);
  margin-bottom: var(--space-1);
}

h1 {
  margin: 0;
  font-family: var(--sans);
  font-size: clamp(32px, 5vw, var(--text-3xl));
  font-weight: var(--weight-bold);
  line-height: 0.96;
  letter-spacing: -0.03em;
}

.subtitle {
  margin: var(--space-2) 0 0;
  color: var(--text-soft);
  font-family: var(--sans);
  font-size: var(--text-base);
  line-height: 1.45;
  max-width: 580px;
}

.header-links {
  display: flex;
  align-items: center;
  gap: var(--space-2);
}

.quick-link,
.text-button,
.panel-link {
  display: inline-flex;
  align-items: center;
  gap: var(--space-1);
  min-height: 34px;
  padding: 0 var(--space-3);
  border: 1px solid var(--line);
  border-radius: var(--radius-sm);
  background: var(--surface-soft);
  color: var(--text);
  font-family: var(--sans);
  font-size: var(--text-sm);
  font-weight: var(--weight-semibold);
  text-decoration: none;
  cursor: pointer;
  transition:
    transform var(--duration-fast) ease,
    border-color var(--duration-fast) ease;

  &:hover {
    border-color: var(--line-strong);
    transform: translateY(-1px);
  }
}

// ---- Summary strip (control-room: active line) ----
.summary-strip {
  display: grid;
  grid-template-columns: 1.3fr repeat(3, 1fr);
  gap: var(--space-2);
}

.summary-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: var(--space-2);
}

.summary-tile {
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background: var(--surface-card);
  box-shadow: var(--shadow);
  padding: var(--card-padding);
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
  transition:
    transform var(--duration-slow) ease,
    border-color var(--duration-normal) ease,
    box-shadow var(--duration-shadow) ease;

  &:hover {
    transform: translateY(-2px);
    border-color: var(--line-strong);
    box-shadow: var(--shadow-hover);
  }

  .tile-icon {
    display: none;
  }

  .tile-main {
    display: contents;
  }

  .tile-main span {
    font-family: var(--sans);
    font-size: 12px;
    font-weight: var(--weight-semibold);
    letter-spacing: 0.02em;
    color: var(--text-soft);
    order: -1;
  }

  .tile-main strong {
    display: block;
    font-family: var(--mono);
    font-size: 26px;
    line-height: 1;
    letter-spacing: -0.04em;
    color: var(--text);
    font-weight: var(--weight-semibold);
  }

  :deep(.badge),
  .tile-meta {
    margin-top: var(--space-1);
  }

  .tile-meta {
    font-family: var(--mono-compact);
    color: var(--text-soft);
    font-size: var(--text-xs);
  }
}

.summary-strip .strip-item {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  padding: var(--space-3) var(--card-padding);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background: var(--surface-card);
  box-shadow: var(--shadow);
  min-width: 0;
  font-size: var(--text-sm);
  font-family: var(--sans);
  transition:
    transform var(--duration-slow) ease,
    border-color var(--duration-normal) ease,
    box-shadow var(--duration-shadow) ease;

  &:hover {
    transform: translateY(-1px);
    border-color: var(--line-strong);
    box-shadow: var(--shadow-hover);
  }
}

.strip-label,
.muted,
.scale-row {
  color: var(--text-faint);
}

.strip-item strong {
  color: var(--text);
  font-family: var(--mono);
  font-weight: var(--weight-semibold);
}

.strip-meta {
  font-family: var(--mono-compact);
  color: var(--text-faint);
  font-size: var(--text-xs);
}

.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--signal-danger);
  flex: 0 0 auto;

  &.online {
    background: var(--signal-green);
  }
}

// ---- Console grid ----
.console-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: var(--space-3);
}

.panel,
.log-panel {
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background: var(--surface-card);
  box-shadow: var(--shadow);
  padding: var(--card-padding);
  transition:
    transform var(--duration-slow) ease,
    border-color var(--duration-normal) ease,
    box-shadow var(--duration-shadow) ease;

  &:hover {
    transform: translateY(-2px);
    border-color: var(--line-strong);
    box-shadow: var(--shadow-hover);
  }
}

.panel-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: var(--space-3);
  padding-bottom: var(--space-3);
  margin-bottom: var(--space-3);
  border-bottom: 1px solid var(--line);

  h2 {
    margin: 0;
    font-family: var(--sans);
    font-size: 20px;
    font-weight: var(--weight-bold);
    line-height: 1.1;
    letter-spacing: -0.02em;
  }

  span {
    display: block;
    margin-top: 3px;
    font-family: var(--mono);
    font-size: 11px;
    letter-spacing: 0.04em;
    color: var(--text-faint);
  }

  a,
  button {
    white-space: nowrap;
    font-family: var(--sans);
  }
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
  border-radius: var(--radius-sm);
  border: 1px solid var(--line);
  background: var(--surface-soft);

  span {
    font-family: var(--mono-compact);
    font-size: 11px;
    letter-spacing: 0.04em;
    color: var(--text-faint);
    text-transform: uppercase;
  }

  strong {
    font-family: var(--mono);
    font-size: var(--text-lg);
    color: var(--text);
    font-weight: var(--weight-semibold);
  }
}

.data-cell.wide {
  grid-column: span 3;
}

// ---- Progress ----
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

  span {
    font-family: var(--mono-compact);
    color: var(--text-faint);
    font-size: 11px;
  }

  strong {
    font-family: var(--mono);
    color: var(--text);
    font-weight: var(--weight-semibold);
  }
}

.progress-track {
  height: 6px;
  border-radius: var(--radius-full);
  background: var(--track);
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  border-radius: inherit;
  background: var(--accent);

  &.indeterminate {
    width: 38%;
    animation: indeterminate 1.6s ease-in-out infinite;
  }
}

// ---- Log ----
.log-container {
  min-height: 160px;
  max-height: 240px;
  overflow-y: auto;
  @include scrollbar-thin;
}

.log-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: var(--space-2);
  min-height: 160px;
  color: var(--text-faint);
}

.log-list {
  display: grid;
  gap: 0;
}

.log-item {
  display: grid;
  grid-template-columns: 88px 1fr;
  gap: var(--space-3);
  align-items: start;
  padding: var(--space-2) 0;
  border-bottom: 1px solid var(--line);
  font-size: var(--text-sm);

  .log-time {
    font-family: var(--mono);
    font-size: 11px;
    letter-spacing: 0.04em;
    color: var(--text-faint);
  }

  .log-message {
    color: var(--text-soft);
  }
}

.log-warn .log-message { color: var(--signal-amber); }
.log-error .log-message { color: var(--signal-danger); }

@keyframes indeterminate {
  0%   { transform: translateX(-110%); }
  55%  { transform: translateX(230%); }
  100% { transform: translateX(230%); }
}

// ---- Responsive ----
@include tablet {
  .dashboard-header,
  .summary-strip,
  .summary-grid,
  .console-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@include mobile {
  .dashboard-header {
    grid-template-columns: 1fr;
    align-items: start;
  }

  h1 { font-size: 26px; }

  .header-links { width: 100%; }
  .quick-link { flex: 1; justify-content: center; }

  .summary-strip,
  .summary-grid,
  .console-grid,
  .axis-grid,
  .data-grid {
    grid-template-columns: 1fr;
  }

  .data-cell.wide { grid-column: auto; }
}
</style>
