<template>
  <!-- 中央：编辑器 — 桌面端始终可见，移动端作为编辑视图 -->
  <section class="center-workspace">
    <template v-if="sequenceData">
      <div class="workspace-toolbar">
        <button class="mobile-back-btn" @click="emit('back-to-library')">← 序列库</button>
        <div class="toolbar-info">
          <span class="toolbar-stat">{{ sequenceData.timeline?.length || 0 }} 个关键点</span>
          <span class="toolbar-stat">{{ totalDuration }}s</span>
        </div>
        <div class="toolbar-chips">
          <span class="chip" :class="{ on: hasCarControl }"><Icon name="vehicle" size="sm" /> 车辆</span>
          <span class="chip" :class="{ on: hasGimbalControl }"><Icon name="gimbal" size="sm" /> 云台</span>
          <span class="chip" :class="{ on: hasLiftControl }"><Icon name="lift" size="sm" /> 升降</span>
        </div>
        <button class="btn-add" @click="emit('add-point')">+ 添加关键点</button>
      </div>

      <div class="sequence-meta">
        <input v-model="sequenceData.name" type="text" class="title-input" placeholder="序列名称" />
        <input :value="fileName" type="text" class="filename-input" placeholder="文件名" @input="onFileNameInput" />
      </div>

      <div v-if="!sequenceData.timeline?.length" class="workspace-empty">
        <Icon name="plus" size="lg" />
        <span>点击"添加关键点"开始构建序列</span>
      </div>

      <div v-else class="timeline-track">
        <div
          v-for="(point, index) in sequenceData.timeline"
          :key="index"
          class="tl-point"
          :class="{ selected: selectedPointIndex === index }"
          @click="emit('select-point', index)"
        >
          <span class="tl-index">{{ index + 1 }}</span>
          <div class="tl-time">
            <input
              v-model.number="point.time"
              type="number"
              step="0.1"
              class="tl-time-input"
              @click.stop
              @change="emit('sort-timeline')"
            />
            <span>s</span>
          </div>
          <div class="tl-dots">
            <span v-if="point.car?.speed > 0" class="dot car"></span>
            <span v-if="hasGimbalAction(point.gimbal)" class="dot gimbal"></span>
            <span v-if="point.lift?.height > 0" class="dot lift"></span>
          </div>
          <div class="tl-controls" @click.stop>
            <button class="ctrl-btn" @click="emit('move-point', index, -1)" :disabled="index === 0">↑</button>
            <button
              class="ctrl-btn"
              @click="emit('move-point', index, 1)"
              :disabled="index === sequenceData.timeline.length - 1"
            >
              ↓
            </button>
            <button class="ctrl-btn del" @click="emit('remove-point', index)">×</button>
          </div>
        </div>
      </div>

      <div class="workspace-footer">
        <Button variant="danger" size="sm" @click="emit('stop')" :disabled="!hardware.sequenceRunning">
          <Icon name="stop" size="sm" /> 停止
        </Button>
        <Button variant="primary" size="sm" @click="emit('save')" :disabled="!canSave">保存</Button>
      </div>
    </template>

    <div v-else class="workspace-empty-large">
      <Icon name="sequence" size="lg" />
      <h2>选择或创建序列</h2>
      <span>从左侧序列库选择，或点击右上角新建</span>
    </div>
  </section>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useHardwareStore } from '../../stores/hardware'
import { Button, Icon } from '../ui'
import type { SequenceData } from './types'

const props = defineProps<{
  sequenceData: SequenceData | null
  fileName: string
  selectedPointIndex: number
  canSave: boolean
}>()

const emit = defineEmits<{
  (e: 'add-point'): void
  (e: 'remove-point', index: number): void
  (e: 'move-point', index: number, dir: number): void
  (e: 'sort-timeline'): void
  (e: 'select-point', index: number): void
  (e: 'stop'): void
  (e: 'save'): void
  (e: 'back-to-library'): void
  (e: 'update:fileName', value: string): void
}>()

const hardware = useHardwareStore()

const totalDuration = computed((): number => {
  if (!props.sequenceData?.timeline?.length) return 0
  return props.sequenceData.timeline[props.sequenceData.timeline.length - 1]?.time || 0
})

const hasCarControl = computed(() => props.sequenceData?.timeline?.some((p) => p.car && p.car.speed > 0))
const hasGimbalControl = computed(() =>
  props.sequenceData?.timeline?.some(
    (p) => p.gimbal && (p.gimbal.yaw !== 0 || p.gimbal.pitch !== 0 || p.gimbal.roll !== 0)
  )
)
const hasLiftControl = computed(() => props.sequenceData?.timeline?.some((p) => p.lift && p.lift.height > 0))

function hasGimbalAction(gimbal: { yaw: number; pitch: number; roll: number }): boolean {
  return gimbal && (gimbal.yaw !== 0 || gimbal.pitch !== 0 || gimbal.roll !== 0)
}

function onFileNameInput(event: Event) {
  emit('update:fileName', (event.target as HTMLInputElement).value)
}
</script>

<style scoped lang="scss">
@use '../../styles/design-system.scss' as *;
@use '../../styles/mixins-v2.scss' as *;

// ---- Center Workspace ----
.center-workspace {
  display: flex;
  flex-direction: column;
  overflow: hidden;
  background: var(--bg-secondary);
}

.mobile-back-btn {
  display: none;
  padding: 4px 10px;
  border: 1px solid var(--separator);
  border-radius: var(--radius-sm);
  background: transparent;
  color: var(--accent);
  font-size: var(--text-xs);
  cursor: pointer;
}

.workspace-toolbar {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  padding: var(--space-3);
  border-bottom: 1px solid var(--separator);
  background: var(--bg-primary);
  flex-shrink: 0;
}

.toolbar-info {
  display: flex;
  gap: var(--space-3);
}
.toolbar-stat {
  color: var(--text-secondary);
  font-size: var(--text-sm);
  font-weight: var(--weight-semibold);
}
.toolbar-chips {
  display: flex;
  gap: var(--space-2);
  flex: 1;
}

.chip {
  padding: 2px 10px;
  border-radius: var(--radius-sm);
  background: var(--bg-tertiary);
  color: var(--text-tertiary);
  font-size: var(--text-xs);
  border: 1px solid var(--separator);
  &.on {
    color: var(--accent);
    background: var(--accent-subtle);
    border-color: var(--accent);
  }
}

.btn-add {
  padding: 6px 14px;
  border: 1px solid var(--accent);
  border-radius: var(--radius-md);
  background: var(--accent-subtle);
  color: var(--accent);
  font-size: var(--text-sm);
  font-weight: var(--weight-semibold);
  cursor: pointer;
  white-space: nowrap;
  &:hover {
    background: var(--accent);
    color: var(--text-inverse);
  }
}

.sequence-meta {
  display: flex;
  gap: var(--space-2);
  padding: var(--space-3);
  background: var(--bg-primary);
  border-bottom: 1px solid var(--separator);
}

.title-input {
  flex: 1;
  padding: 6px 10px;
  border: 1px solid var(--separator);
  border-radius: var(--radius-sm);
  background: var(--bg-secondary);
  color: var(--text-primary);
  font-size: var(--text-sm);
  font-weight: var(--weight-semibold);
  outline: none;
  &:focus {
    border-color: var(--accent);
  }
}

.filename-input {
  width: 180px;
  padding: 6px 10px;
  border: 1px solid var(--separator);
  border-radius: var(--radius-sm);
  background: var(--bg-secondary);
  color: var(--text-tertiary);
  font-family: var(--font-mono);
  font-size: var(--text-xs);
  outline: none;
  &:focus {
    border-color: var(--accent);
  }
}

.workspace-empty {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: var(--space-2);
  color: var(--text-tertiary);
  font-size: var(--text-sm);
}

.workspace-empty-large {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: var(--space-3);
  color: var(--text-tertiary);
  h2 {
    margin: 0;
    color: var(--text-primary);
    font-family: var(--font-heading);
    font-size: var(--text-xl);
    font-weight: var(--weight-bold);
  }
  span {
    font-size: var(--text-sm);
  }
}

// ---- Timeline ----
.timeline-track {
  flex: 1;
  overflow-y: auto;
  padding: var(--space-3);
}

.tl-point {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  padding: var(--space-2) var(--space-3);
  margin-bottom: var(--space-2);
  background: var(--bg-primary);
  border: 1px solid var(--separator);
  border-radius: var(--radius-md);
  cursor: pointer;
  &:hover {
    border-color: var(--accent);
  }
  &.selected {
    border-color: var(--accent);
    box-shadow: 0 0 0 1px var(--accent);
  }
}

.tl-index {
  width: 24px;
  height: 24px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--accent);
  color: var(--text-inverse);
  border-radius: 50%;
  font-size: var(--text-xs);
  font-weight: var(--weight-bold);
  flex-shrink: 0;
}
.tl-time {
  display: flex;
  align-items: center;
  gap: 4px;
}

.tl-time-input {
  width: 64px;
  padding: 4px 8px;
  border: 1px solid var(--separator);
  border-radius: var(--radius-sm);
  background: var(--bg-secondary);
  color: var(--text-primary);
  font-family: var(--font-mono);
  font-size: var(--text-sm);
  font-weight: var(--weight-bold);
  text-align: right;
  outline: none;
  &:focus {
    border-color: var(--accent);
  }
}

.tl-dots {
  flex: 1;
  display: flex;
  gap: 6px;
  justify-content: center;
}

.dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  &.car {
    background: var(--success);
  }
  &.gimbal {
    background: var(--accent);
  }
  &.lift {
    background: var(--warning);
  }
}

.tl-controls {
  display: flex;
  gap: 2px;
}

.ctrl-btn {
  width: 26px;
  height: 26px;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 1px solid var(--separator);
  border-radius: var(--radius-sm);
  background: var(--bg-tertiary);
  color: var(--text-tertiary);
  font-size: var(--text-xs);
  cursor: pointer;
  &:hover:not(:disabled) {
    border-color: var(--accent);
    color: var(--text-primary);
  }
  &:disabled {
    opacity: 0.3;
    cursor: not-allowed;
  }
  &.del:hover {
    background: var(--danger);
    color: var(--text-inverse);
    border-color: var(--danger);
  }
}

.workspace-footer {
  display: flex;
  justify-content: flex-end;
  gap: var(--space-2);
  padding: var(--space-3);
  border-top: 1px solid var(--separator);
  background: var(--bg-primary);
}

// 手机端：视图切换模式（library / editor），不使用 fixed overlay
@media (max-width: 768px) {
  .center-workspace {
    &.mobile-hidden {
      display: none;
    }
  }

  // 手机端返回按钮可见
  .mobile-back-btn {
    display: inline-flex;
    font-size: var(--text-sm);
    padding: 6px 12px;
    min-height: 36px;
  }

  // 工具栏
  .workspace-toolbar {
    flex-wrap: wrap;
    padding: var(--space-3);
    gap: var(--space-2);
  }
  .toolbar-chips {
    display: none;
  }

  .sequence-meta {
    flex-direction: column;
    padding: var(--space-3);
  }
  .filename-input {
    width: 100%;
  }

  // 时间线关键点
  .tl-point {
    padding: var(--space-3);
    min-height: 52px;
    gap: var(--space-2);
  }
  .tl-index {
    width: 28px;
    height: 28px;
    font-size: var(--text-sm);
  }
  .tl-time-input {
    width: 72px;
    height: 36px;
    font-size: var(--text-base);
  }
  .ctrl-btn {
    width: 32px;
    height: 32px;
    font-size: var(--text-xs);
  }

  // 底部操作栏
  .workspace-footer {
    padding: var(--space-3);
    position: sticky;
    bottom: 0;
    button {
      flex: 1;
      min-height: 44px;
    }
  }
}
</style>
