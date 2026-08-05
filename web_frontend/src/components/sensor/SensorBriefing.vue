<template>
  <!-- 顶部状态简报 -->
  <section class="sensor-briefing" aria-label="传感器状态简报">
    <div class="briefing-main">
      <div>
        <div class="briefing-eyebrow">SENSOR ARRAY</div>
        <h2>传感器运行控制</h2>
      </div>
      <div class="briefing-status">
        <div class="mode-badge" :class="sensorStore.mode">
          <Icon :name="modeIcon" size="sm" />
          <span class="mode-text">{{ modeText }}</span>
        </div>

        <div class="status-info" :class="sensorStore.statusClass">
          <span class="status-dot"></span>
          <span class="status-text">{{ sensorStore.statusText }}</span>
        </div>
      </div>
    </div>

    <div class="status-header">
      <div class="node-count">
        <span class="count-value">{{ sensorStore.runningNodesCount }}/{{ sensorStore.totalNodesCount }}</span>
        <span class="count-label">节点运行中</span>
      </div>

      <!-- 录制时长显示 -->
      <div
        v-if="sensorStore.recordingDurationText"
        class="recording-duration"
        :class="{ recording: sensorStore.isRecording }"
      >
        <Icon name="clock" size="sm" />
        <span class="duration-label">{{ sensorStore.isRecording ? '录制中' : '已录制' }}</span>
        <span class="duration-value">{{ sensorStore.recordingDurationText }}</span>
      </div>

      <div class="ros-stats">
        <span class="ros-stat">
          <Icon name="sensors" size="sm" />
          <span class="stat-value">{{ sensorStore.runningRosNodesCount }}</span>
          <span class="stat-label">ROS节点</span>
        </span>
        <span class="ros-stat">
          <Icon name="sensors" size="sm" />
          <span class="stat-value">{{ sensorStore.activeTopicsCount }}</span>
          <span class="stat-label">Topics</span>
        </span>
      </div>
    </div>

    <div v-if="resourceCards.length" class="resource-strip" aria-label="系统资源">
      <div v-for="resource in resourceCards" :key="resource.key" class="resource-tile">
        <div class="resource-meta">
          <span class="resource-label">{{ resource.label }}</span>
          <span class="resource-value">{{ resource.value }}</span>
        </div>
        <div class="resource-track">
          <span :style="{ width: resource.percent + '%' }"></span>
        </div>
      </div>
    </div>
  </section>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useSensorStore } from '../../stores/sensors'
import { Icon } from '../ui'
import { clampPercent } from '../../utils/helpers'

const sensorStore = useSensorStore()

// 计算属性
const modeIcon = computed((): string => {
  return sensorStore.isSimulation ? 'settings' : 'power'
})

const modeText = computed((): string => {
  return sensorStore.isSimulation ? '模拟模式' : '真实模式'
})

function formatResourceValue(used: unknown, total: unknown): string {
  const usedNumber = Number(used)
  const totalNumber = Number(total)
  if (!Number.isFinite(usedNumber) || !Number.isFinite(totalNumber) || totalNumber <= 0) {
    return '无数据'
  }
  return `${usedNumber.toFixed(1)} / ${totalNumber.toFixed(1)} GB`
}

interface ResourceCard {
  key: string
  label: string
  value: string
  percent: number
}

const resourceCards = computed((): ResourceCard[] => {
  const resources = sensorStore.systemResources
  if (!resources) return []
  return [
    {
      key: 'cpu',
      label: 'CPU',
      value: `${clampPercent(resources.cpu_percent).toFixed(0)}%`,
      percent: clampPercent(resources.cpu_percent)
    },
    {
      key: 'memory',
      label: '内存',
      value: formatResourceValue(resources.memory_used_gb, resources.memory_total_gb),
      percent: clampPercent(resources.memory_percent)
    },
    {
      key: 'disk',
      label: '磁盘',
      value: formatResourceValue(resources.disk_used_gb, resources.disk_total_gb),
      percent: clampPercent(resources.disk_percent)
    }
  ]
})
</script>

<style scoped lang="scss">
@use '../../styles/design-system.scss' as *;
@use '../../styles/mixins-v2.scss' as *;

/* 状态简报 */
.sensor-briefing {
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
  padding: var(--space-4);
  background: var(--bg-primary);
  border: 1px solid var(--separator);
  border-radius: var(--radius-md);
  box-shadow: var(--shadow-card);
}

.briefing-main {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: var(--space-4);
  min-width: 0;

  h2 {
    margin: 0;
    color: var(--text-primary);
    font-size: var(--text-lg);
    line-height: 1.18;
    font-weight: var(--weight-bold);
  }
}

.briefing-eyebrow {
  margin: 0 0 var(--space-1);
  font-size: var(--text-sm);
  line-height: 1;
  letter-spacing: 0;
  color: var(--text-secondary);
  font-family: var(--font-mono);
  font-weight: var(--weight-semibold);
}

.briefing-status {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  flex-wrap: wrap;
  justify-content: flex-end;
}

.status-header {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  min-width: 0;
  flex-wrap: wrap;
}

.mode-badge {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px var(--space-3);
  border-radius: var(--radius-md);
  font-size: var(--text-sm);
  font-weight: var(--weight-medium);

  &.simulation {
    background: var(--warning-subtle);
    color: var(--warning);
  }

  &.real {
    background: var(--success-subtle);
    color: var(--success);
  }
}

.status-info {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  padding: 6px var(--space-3);
  border-radius: var(--radius-md);
  font-size: var(--text-sm);
  font-weight: var(--weight-semibold);

  &.status-stopped {
    background: var(--bg-tertiary);
    color: var(--text-tertiary);
  }

  &.status-running {
    background: var(--accent-blue-subtle);
    color: var(--accent-blue);
  }

  &.status-recording {
    background: var(--danger-subtle);
    color: var(--danger);
  }

  &.status-replaying {
    background: var(--accent-blue-subtle);
    color: var(--accent-blue);
  }
}

.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: currentColor;
}

.node-count {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: var(--text-sm);
}

.count-value {
  font-weight: var(--weight-bold);
  color: var(--accent);
}

.count-label {
  color: var(--text-secondary);
}

/* 录制时长显示 */
.recording-duration {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px var(--space-3);
  border-radius: var(--radius-md);
  font-size: var(--text-sm);
  background: var(--bg-tertiary);
  color: var(--text-tertiary);
  transition:
    background var(--duration-normal) ease,
    color var(--duration-normal) ease,
    box-shadow var(--duration-normal) ease;

  &.recording {
    background: var(--danger-subtle);
    color: var(--danger);
    box-shadow: inset 0 0 0 1px var(--danger);
  }
}

.duration-label {
  font-weight: var(--weight-medium);
}

.duration-value {
  font-weight: var(--weight-bold);
  font-family: var(--font-mono);
  font-size: var(--text-xs);
  letter-spacing: 0;
}

/* ROS统计 */
.ros-stats {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-left: 0;
}

.ros-stat {
  display: flex;
  align-items: center;
  gap: var(--space-1);
  font-size: var(--text-xs);
}

.stat-value {
  font-weight: var(--weight-bold);
  color: var(--accent);
}

.stat-label {
  color: var(--text-secondary);
}

.resource-strip {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 10px;
}

.resource-tile {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
  min-width: 0;
  padding: 10px var(--space-3);
  border: 1px solid var(--separator);
  border-radius: var(--radius-xs);
  background: var(--surface-soft);
}

.resource-meta {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 10px;
  min-width: 0;
}

.resource-label {
  font-size: var(--text-sm);
  color: var(--text-secondary);
  font-weight: var(--weight-semibold);
}

.resource-value {
  font-family: var(--font-mono);
  font-size: var(--text-xs);
  color: var(--text-primary);
  font-weight: var(--weight-semibold);
  text-align: right;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.resource-track {
  height: 5px;
  overflow: hidden;
  border-radius: var(--radius-full);
  background: var(--track);

  span {
    display: block;
    height: 100%;
    border-radius: inherit;
    background: var(--accent-blue);
    transition: width var(--duration-normal) var(--ease-out);
  }
}

@include mobile {
  .sensor-briefing {
    padding: var(--space-3);
  }

  .briefing-main {
    flex-direction: column;
    gap: 10px;
  }

  .briefing-status {
    justify-content: flex-start;
  }

  .resource-strip {
    grid-template-columns: 1fr;
  }

  /* 状态栏优化 */
  .status-header {
    flex-wrap: wrap;
    gap: var(--space-2);
  }

  .mode-badge {
    font-size: var(--text-xs);
    padding: var(--space-1) 10px;
  }

  .status-info {
    font-size: var(--text-xs);
    padding: var(--space-1) 10px;
  }

  .node-count {
    font-size: var(--text-xs);
  }

  .recording-duration {
    font-size: var(--text-xs);
    padding: var(--space-1) 10px;
  }

  .ros-stats {
    display: none;
  }
}

/* 小屏手机额外优化 */
@media (max-width: 480px) {
  .sensor-briefing {
    padding: 10px;
  }

  .briefing-main h2 {
    font-size: 20px;
  }

  .mode-badge,
  .status-info {
    font-size: var(--text-sm);
    padding: 3px var(--space-2);
  }

  .recording-duration {
    font-size: var(--text-sm);
    padding: 3px var(--space-2);
  }

  .duration-value {
    font-size: var(--text-xs);
  }
}
</style>
