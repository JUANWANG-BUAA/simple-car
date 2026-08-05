<template>
  <!-- 左侧：序列库 — 桌面端始终可见，移动端作为独立视图 -->
  <aside class="left-sidebar">
    <div class="sidebar-search">
      <input v-model="searchQuery" type="text" placeholder="搜索序列..." class="search-input" />
    </div>
    <div class="sidebar-list">
      <div v-if="filteredSequences.length === 0" class="sidebar-empty">
        <Icon name="folder" size="lg" />
        <span>暂无序列</span>
      </div>
      <div
        v-for="seq in filteredSequences"
        :key="seq.file"
        class="seq-item"
        :class="{
          active: selectedFile === seq.file,
          running: hardware.sequenceRunning && hardware.selectedSequenceFile === seq.file
        }"
        role="button"
        tabindex="0"
        @click="emit('select', seq)"
        @keydown.enter.prevent="emit('select', seq)"
        @keydown.space.prevent="emit('select', seq)"
      >
        <div class="seq-item-main">
          <span class="seq-name">{{ seq.name }}</span>
          <span class="seq-meta">{{ seq.steps }}步 · {{ seq.duration }}s</span>
        </div>
        <div class="seq-item-actions" @click.stop>
          <button
            v-if="!hardware.sequenceRunning || hardware.selectedSequenceFile !== seq.file"
            class="mini-btn run"
            @click="emit('run', seq.file)"
            title="运行"
          >
            <Icon name="play" size="sm" />
          </button>
          <button v-else class="mini-btn stop" @click="emit('stop')" title="停止">
            <Icon name="stop" size="sm" />
          </button>
        </div>
      </div>
    </div>
  </aside>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { useHardwareStore } from '../../stores/hardware'
import { Icon } from '../ui'
import type { SequenceListItem } from './types'

const props = defineProps<{
  sequences: SequenceListItem[]
  selectedFile: string
}>()

const emit = defineEmits<{
  (e: 'select', seq: SequenceListItem): void
  (e: 'run', file: string): void
  (e: 'stop'): void
}>()

const hardware = useHardwareStore()
const searchQuery = ref('')

const filteredSequences = computed((): SequenceListItem[] => {
  if (!searchQuery.value) return props.sequences
  const q = searchQuery.value.toLowerCase()
  return props.sequences.filter((s) => s.name.toLowerCase().includes(q) || s.file.toLowerCase().includes(q))
})
</script>

<style scoped lang="scss">
@use '../../styles/design-system.scss' as *;
@use '../../styles/mixins-v2.scss' as *;

// ---- Left Sidebar ----
.left-sidebar {
  display: flex;
  flex-direction: column;
  border-right: 1px solid var(--separator);
  background: var(--bg-primary);
  overflow: hidden;
}

.sidebar-search {
  padding: var(--space-3);
  border-bottom: 1px solid var(--separator);
}

.search-input {
  width: 100%;
  padding: 8px 12px;
  border: 1px solid var(--separator);
  border-radius: var(--radius-md);
  background: var(--bg-secondary);
  color: var(--text-primary);
  font-size: var(--text-sm);
  outline: none;
  &:focus {
    border-color: var(--accent);
  }
}

.sidebar-list {
  flex: 1;
  overflow-y: auto;
  padding: var(--space-2);
}

.sidebar-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--space-2);
  padding: var(--space-8);
  color: var(--text-tertiary);
  font-size: var(--text-sm);
}

.seq-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: var(--space-2) var(--space-3);
  border-radius: var(--radius-md);
  cursor: pointer;
  &:hover {
    background: var(--bg-tertiary);
  }
  &.active {
    background: var(--accent-subtle);
    border-color: var(--accent);
  }
  &.running .seq-name {
    color: var(--success);
  }
}

.seq-item-main {
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 2px;
}
.seq-name {
  font-size: var(--text-sm);
  font-weight: var(--weight-semibold);
  color: var(--text-primary);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.seq-meta {
  font-size: var(--text-xs);
  color: var(--text-tertiary);
}

.seq-item-actions {
  display: flex;
  gap: 4px;
  opacity: 0;
  .seq-item:hover & {
    opacity: 1;
  }
}

.mini-btn {
  width: 28px;
  height: 28px;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 1px solid var(--separator);
  border-radius: var(--radius-sm);
  background: var(--bg-tertiary);
  cursor: pointer;
  &.run:hover {
    background: var(--success);
    color: var(--text-inverse);
    border-color: var(--success);
  }
  &.stop {
    background: var(--danger);
    color: var(--text-inverse);
    border-color: var(--danger);
  }
}

// 手机端：普通流式布局 + 加大触控区
@media (max-width: 768px) {
  .left-sidebar {
    border-right: none;
    &.mobile-hidden {
      display: none;
    }
  }

  .seq-item {
    padding: var(--space-3);
    min-height: 52px;
  }
  .seq-name {
    font-size: var(--text-base);
  }
  .seq-item-actions {
    opacity: 1;
  }
  .mini-btn {
    width: 36px;
    height: 36px;
  }
}
</style>
