<template>
  <!-- 操作按钮区 -->
  <div class="action-bar">
    <!-- 传感器控制组 -->
    <div class="btn-group">
      <Button
        variant="primary"
        class="btn-start"
        @click="emit('start-sensors')"
        :disabled="sensorStore.hasAnyRunning || sensorStore.loading"
      >
        <Icon name="play" size="sm" />
        <span class="btn-label">打开传感器</span>
      </Button>
      <Button
        variant="danger"
        @click="emit('stop-sensors')"
        :disabled="!sensorStore.hasAnyRunning || sensorStore.loading"
      >
        <Icon name="stop" size="sm" />
        <span class="btn-label">关闭传感器</span>
      </Button>
    </div>

    <!-- 录制控制组 -->
    <div class="btn-group">
      <Button
        variant="primary"
        class="btn-record"
        :class="{ recording: sensorStore.isRecording }"
        @click="emit('start-record')"
        :disabled="!sensorStore.hasAnyRunning || sensorStore.isRecording || sensorStore.loading"
      >
        <Icon name="record" size="sm" />
        <span class="btn-label">开始录制</span>
      </Button>
      <Button
        variant="secondary"
        @click="emit('stop-record')"
        :disabled="!sensorStore.isRecording || sensorStore.loading"
      >
        <Icon name="stop" size="sm" />
        <span class="btn-label">停止录制</span>
      </Button>
    </div>

    <!-- 回放控制组 -->
    <div class="btn-group">
      <Button
        variant="primary"
        @click="emit('start-replay')"
        :disabled="
          sensorStore.hasAnyRunning || sensorStore.loading || sensorStore.bagFiles.length === 0 || !selectedBagFile
        "
      >
        <Icon name="play" size="sm" />
        <span class="btn-label">开始回放</span>
      </Button>
      <Button
        variant="secondary"
        @click="emit('stop-replay')"
        :disabled="!sensorStore.isReplaying || sensorStore.loading"
      >
        <Icon name="stop" size="sm" />
        <span class="btn-label">停止回放</span>
      </Button>
    </div>

    <div class="spacer"></div>

    <!-- 强制停止 -->
    <Button variant="primary" class="btn-kill" @click="emit('kill-all')" :disabled="sensorStore.loading">
      <Icon name="alert" size="sm" />
      <span class="btn-label">强制停止</span>
    </Button>
  </div>
</template>

<script setup lang="ts">
import { useSensorStore } from '../../stores/sensors'
import { Button, Icon } from '../ui'

defineProps<{
  selectedBagFile: string | null
}>()

const emit = defineEmits<{
  (e: 'start-sensors'): void
  (e: 'stop-sensors'): void
  (e: 'start-record'): void
  (e: 'stop-record'): void
  (e: 'start-replay'): void
  (e: 'stop-replay'): void
  (e: 'kill-all'): void
}>()

const sensorStore = useSensorStore()
</script>

<style scoped lang="scss">
@use '../../styles/design-system.scss' as *;
@use '../../styles/mixins-v2.scss' as *;

/* 操作栏 */
.action-bar {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  padding: var(--space-3) var(--space-4);
  background: var(--bg-primary);
  border: 1px solid var(--separator);
  border-radius: var(--radius-md);
  box-shadow: var(--shadow-card);
  flex-wrap: wrap;
}

/* 按钮组 */
.btn-group {
  display: flex;
  gap: 2px;
  background: transparent;
  padding: 3px;
  border-radius: var(--radius-md);
  border: 1px solid var(--separator);
}

.spacer {
  flex: 1;
}

.btn-label {
  font-size: var(--text-xs);
}

/* ui/Button 在操作栏内的尺寸与页面既有密度对齐（ Button 根元素即 .btn ） */
.action-bar .btn {
  height: auto;
  min-height: 38px;
  padding: var(--space-2) 14px;
  border-radius: var(--radius-md);
  font-size: var(--text-xs);
  font-weight: var(--weight-medium);
  gap: 6px;
}

.btn-group .btn {
  padding: 10px var(--space-4);
  border-radius: var(--radius-xs);
}

/* 本页操作按钮不做悬浮位移/投影（控制台密度约定） */
.action-bar .btn:hover {
  transform: none;
  box-shadow: none;
}

:global(html[data-theme='dark']) .action-bar .btn:hover {
  box-shadow: none;
}

/* 打开传感器：绿色启动语义 */
.action-bar .btn.btn-start {
  background: var(--success);
  border-color: var(--success);
  color: var(--text-inverse);

  &:hover:not(:disabled) {
    background: var(--success);
    border-color: var(--success);
  }
}

/* 录制：琥珀色警示语义，录制中转红 */
.action-bar .btn.btn-record {
  background: var(--warning);
  border-color: var(--warning);
  color: var(--text-inverse);

  &:hover:not(:disabled) {
    background: var(--warning);
    border-color: var(--warning);
  }

  &.recording {
    background: var(--danger);
    border-color: var(--danger);
    box-shadow: inset 0 0 0 1px var(--danger-strong);
  }
}

/* 强制停止：琥珀色警示语义 */
.action-bar .btn.btn-kill {
  background: var(--warning);
  border-color: var(--warning);
  color: var(--text-inverse);

  &:hover:not(:disabled) {
    background: var(--accent-hover);
    border-color: var(--accent-hover);
  }
}

@include mobile {
  /* 操作栏优化 - 重新设计为网格布局 */
  .action-bar {
    display: grid;
    grid-template-columns: 1fr;
    gap: 10px;
    padding: var(--space-3);
    justify-content: stretch;
  }

  .btn-group {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 2px;
    padding: 3px;
    border-radius: var(--radius-sm);
  }

  .btn-group .btn {
    padding: var(--space-3) var(--space-1);
    font-size: var(--text-xs);
    min-height: 56px;
    border-radius: var(--radius-xs);
    flex-direction: row;
    gap: var(--space-1);
    justify-content: center;
  }

  .btn-label {
    font-size: var(--text-xs);
    font-weight: var(--weight-semibold);
    white-space: nowrap;
  }

  .btn-kill {
    grid-column: span 1;
    flex-direction: row;
    padding: 14px var(--space-5);
    justify-content: center;
    gap: var(--space-2);
  }

  .btn-kill .btn-label {
    font-size: var(--text-sm);
  }

  .spacer {
    display: none;
  }
}

/* 小屏手机额外优化 */
@media (max-width: 480px) {
  /* 操作栏 - 更紧凑的布局 */
  .action-bar {
    grid-template-columns: 1fr;
    gap: var(--space-2);
    padding: 10px;
  }

  .btn-group {
    border-radius: var(--radius-sm);
    padding: 2px;
  }

  .btn-group .btn {
    padding: 10px 2px;
    font-size: var(--text-sm);
    min-height: 48px;
    flex-direction: row;
    gap: 3px;
  }

  .btn-label {
    font-size: var(--text-sm);
  }

  .btn-kill {
    grid-column: span 1;
    padding: var(--space-3) var(--space-4);
  }
}
</style>
