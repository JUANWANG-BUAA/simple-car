<template>
  <!-- 右侧：关键点检查器 — 桌面端始终在右侧，移动端滑入 -->
  <aside class="right-inspector">
    <div class="inspector-header">
      <h3>关键点 #{{ pointIndex + 1 }}</h3>
      <button class="close-btn" @click="emit('close')">×</button>
    </div>

    <div class="inspector-body">
      <div class="field-group">
        <label>时间 (秒)</label>
        <input
          v-model.number="point.time"
          type="number"
          step="0.1"
          min="0"
          class="field-input"
          @change="emit('sort-timeline')"
        />
      </div>

      <div class="section">
        <div class="section-head"><Icon name="vehicle" size="sm" /><span>车辆</span></div>
        <div class="field-group">
          <label>速度 (m/s)</label>
          <input v-model.number="point.car.speed" type="number" step="0.1" min="0" max="2" class="field-input" />
        </div>
        <div class="field-group">
          <label>方向</label>
          <select v-model="point.car.direction" class="field-input">
            <option value="forward">前进</option>
            <option value="backward">后退</option>
          </select>
        </div>
        <div class="field-group">
          <label>转向 (°)</label>
          <input v-model.number="point.car.steering" type="number" step="1" min="-30" max="30" class="field-input" />
        </div>
      </div>

      <div class="section">
        <div class="section-head"><Icon name="gimbal" size="sm" /><span>云台</span></div>
        <div class="field-group">
          <label>Yaw (°)</label>
          <input v-model.number="point.gimbal.yaw" type="number" step="1" min="-30" max="30" class="field-input" />
        </div>
        <div class="field-group">
          <label>Pitch (°)</label>
          <input v-model.number="point.gimbal.pitch" type="number" step="1" min="-30" max="30" class="field-input" />
        </div>
        <div class="field-group">
          <label>Roll (°)</label>
          <input v-model.number="point.gimbal.roll" type="number" step="1" min="-30" max="30" class="field-input" />
        </div>
      </div>

      <div class="section">
        <div class="section-head"><Icon name="lift" size="sm" /><span>升降</span></div>
        <div class="field-group">
          <label>高度 (mm)</label>
          <input v-model.number="point.lift.height" type="number" step="10" min="0" max="1000" class="field-input" />
        </div>
      </div>
    </div>
  </aside>
</template>

<script setup lang="ts">
import { Icon } from '../ui'
import type { SequenceTimelinePoint } from './types'

defineProps<{
  point: SequenceTimelinePoint
  pointIndex: number
}>()

const emit = defineEmits<{
  (e: 'close'): void
  (e: 'sort-timeline'): void
}>()
</script>

<style scoped lang="scss">
@use '../../styles/design-system.scss' as *;
@use '../../styles/mixins-v2.scss' as *;

// ---- Right Inspector ----
.right-inspector {
  display: flex;
  flex-direction: column;
  border-left: 1px solid var(--separator);
  background: var(--bg-primary);
  overflow: hidden;
}

.inspector-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: var(--space-3) var(--space-4);
  border-bottom: 1px solid var(--separator);
  h3 {
    margin: 0;
    color: var(--text-primary);
    font-size: var(--text-base);
    font-weight: var(--weight-bold);
  }
}

.close-btn {
  width: 28px;
  height: 28px;
  display: flex;
  align-items: center;
  justify-content: center;
  border: none;
  border-radius: var(--radius-sm);
  background: transparent;
  color: var(--text-tertiary);
  font-size: var(--text-base);
  cursor: pointer;
  &:hover {
    background: var(--bg-tertiary);
    color: var(--text-primary);
  }
}

.inspector-body {
  flex: 1;
  overflow-y: auto;
  padding: var(--space-4);
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
}

.field-group {
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
  label {
    color: var(--text-tertiary);
    font-size: var(--text-xs);
    font-weight: var(--weight-semibold);
  }
}

.field-input {
  padding: 6px 10px;
  border: 1px solid var(--separator);
  border-radius: var(--radius-sm);
  background: var(--bg-secondary);
  color: var(--text-primary);
  font-size: var(--text-sm);
  outline: none;
  &:focus {
    border-color: var(--accent);
  }
}

.section {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
  padding-top: var(--space-3);
  border-top: 1px solid var(--separator);
}
.section-head {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  color: var(--text-secondary);
  font-size: var(--text-sm);
  font-weight: var(--weight-semibold);
}

// 窄屏：双栏（侧栏 + 编辑器），检查器从右侧滑入
@media (max-width: 1100px) {
  .right-inspector {
    position: fixed;
    top: var(--nav-height);
    right: 0;
    width: 320px;
    height: calc(100vh - var(--nav-height));
    z-index: var(--z-overlay);
    box-shadow: var(--shadow-hover);
  }
}

// 手机端：检查器从底部滑入
@media (max-width: 768px) {
  .right-inspector {
    display: none;

    &.mobile-open {
      display: flex;
      position: fixed;
      inset: auto 0 0;
      width: 100%;
      max-height: 70vh;
      z-index: var(--z-overlay);
      border-radius: var(--radius-lg) var(--radius-lg) 0 0;
      border-left: none;
      border-top: 1px solid var(--separator);
      box-shadow: var(--shadow-hover);
    }

    .inspector-header {
      padding: var(--space-4);
    }
    .inspector-body {
      padding: var(--space-4);
    }

    .field-input {
      min-height: 44px;
      font-size: var(--text-base);
      padding: 10px 12px;
    }
  }
}
</style>
