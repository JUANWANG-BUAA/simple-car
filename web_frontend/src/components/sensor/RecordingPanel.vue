<template>
  <!-- 录制文件浏览器 -->
  <div class="panel recording-browser-panel">
    <div class="panel-header">
      <h3>录制文件</h3>
      <button class="btn-refresh" @click="emit('refresh')" :disabled="loadingFolders" aria-label="刷新录制文件">
        <Icon name="chevron-down" size="sm" :class="{ spin: loadingFolders }" />
      </button>
    </div>
    <div class="panel-content recording-browser">
      <!-- 文件夹选择 - 下拉框版本 -->
      <div class="folder-select folder-select-dropdown">
        <select v-model="selectedFolderName" @change="onFolderSelect" class="folder-dropdown">
          <option value="">选择录制时间...</option>
          <option v-for="folder in sensorStore.recordingFolders" :key="folder.name" :value="folder.name">
            {{ folder.created_str }} - {{ folder.name }}
          </option>
        </select>
      </div>

      <!-- 文件夹选择 - 卡片列表版本（仅移动端显示） -->
      <div class="folder-select-cards">
        <div
          v-for="folder in sensorStore.recordingFolders"
          :key="folder.name"
          class="folder-card"
          :class="{ active: selectedFolderName === folder.name }"
          role="button"
          tabindex="0"
          @click="selectFolderCard(folder.name)"
          @keydown.enter.prevent="selectFolderCard(folder.name)"
          @keydown.space.prevent="selectFolderCard(folder.name)"
        >
          <span class="folder-card-date">{{ folder.created_str }}</span>
          <span class="folder-card-name">{{ folder.name }}</span>
        </div>
        <div v-if="sensorStore.recordingFolders.length === 0" class="folder-card-empty">暂无录制文件</div>
      </div>

      <!-- 文件夹内容 -->
      <div v-if="sensorStore.folderContents" class="folder-contents">
        <div class="folder-info">
          <span class="folder-total">总计: {{ sensorStore.folderContents.total_size_str }}</span>
        </div>
        <div class="contents-list">
          <div
            v-for="item in sensorStore.folderContents.contents"
            :key="item.name"
            class="content-item"
            :class="{ rosbag: item.name === 'rosbag', active: item.bag_files?.some((f) => f.is_active) }"
          >
            <div class="content-main" @click="toggleExpand(item.name)">
              <span class="content-icon">
                <Icon :name="item.name === 'rosbag' ? 'record' : 'folder'" size="sm" />
              </span>
              <div class="content-info">
                <span class="content-name">{{ item.name }}</span>
                <span class="content-meta">{{ item.size_str }}</span>
              </div>
              <span v-if="item.bag_files?.some((f) => f.is_active)" class="recording-badge">● 录制中</span>
              <span class="expand-icon">{{ expandedContents.has(item.name) ? '▼' : '▶' }}</span>
            </div>

            <!-- Bag文件列表 -->
            <div v-if="expandedContents.has(item.name) && item.bag_files" class="bag-files">
              <div
                v-for="bag in item.bag_files"
                :key="bag.name"
                class="bag-file-item"
                :class="{ active: bag.is_active, selected: selectedBagFile === bag.name }"
                @click.stop="selectBagFile(bag.name)"
              >
                <span class="bag-status" :class="{ active: bag.is_active }"></span>
                <div class="bag-file-info">
                  <span class="bag-file-name">{{ formatBagName(bag.name) }}</span>
                  <span class="bag-file-size">{{ bag.size_str }}</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div v-else-if="!selectedFolderName" class="empty-state">
        <Icon name="folder" size="lg" />
        <span class="empty-text">请选择录制文件夹</span>
      </div>
      <div v-else class="empty-state">
        <Icon name="clock" size="lg" />
        <span class="empty-text">加载中...</span>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useSensorStore } from '../../stores/sensors'
import { Icon } from '../ui'

defineProps<{
  selectedBagFile: string | null
  loadingFolders: boolean
}>()

const emit = defineEmits<{
  (e: 'update:selectedBagFile', value: string): void
  (e: 'refresh'): void
}>()

const sensorStore = useSensorStore()

// 录制文件浏览器状态
const selectedFolderName = ref('')
const expandedContents = ref(new Set<string>())

function onFolderSelect() {
  if (selectedFolderName.value) {
    sensorStore.selectFolder(selectedFolderName.value)
  } else {
    sensorStore.selectFolder(null)
  }
}

function selectFolderCard(folderName: string) {
  selectedFolderName.value = folderName
  sensorStore.selectFolder(folderName)
}

function toggleExpand(itemName: string) {
  if (expandedContents.value.has(itemName)) {
    expandedContents.value.delete(itemName)
  } else {
    expandedContents.value.add(itemName)
  }
}

// 格式化bag文件名
function formatBagName(path: string | null | undefined): string {
  if (!path) return ''
  const parts = path.split('/')
  return parts[parts.length - 1]
}

// 选择bag文件
function selectBagFile(file: string) {
  emit('update:selectedBagFile', file)
}
</script>

<style scoped lang="scss">
@use '../../styles/design-system.scss' as *;
@use '../../styles/mixins-v2.scss' as *;

/* 面板 */
.panel {
  @include panel-card;
}

.panel-header {
  @include panel-header;
}

.panel-content {
  @include panel-content;
}

/* 录制文件浏览器 */
.recording-browser-panel {
  flex: 1;
  min-height: 200px;
}

.recording-browser {
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
  min-width: 0;
}

.folder-select {
  padding: var(--space-1);
}

.folder-dropdown {
  width: 100%;
  padding: var(--space-2) var(--space-3);
  border-radius: var(--radius-xs);
  border: 1px solid var(--separator);
  background: var(--bg-primary);
  color: var(--text-primary);
  font-size: var(--text-sm);
  cursor: pointer;
}

.folder-dropdown option {
  background: var(--bg-primary);
  color: var(--text-primary);
}

:global(html[data-theme='dark']) .folder-dropdown,
:global(html[data-theme='dark']) .folder-dropdown option {
  background: var(--panel);
  color: var(--text);
}

.folder-dropdown:focus {
  outline: none;
  border-color: var(--accent);
}

/* 文件夹卡片列表 - 默认隐藏 */
.folder-select-cards {
  display: none;
  gap: var(--space-2);
  overflow-x: auto;
  overflow-y: hidden;
  padding: var(--space-1);
  -webkit-overflow-scrolling: touch;
  scrollbar-width: none;

  /* 关键：确保容器不会撑宽父元素 */
  width: 100%;
  max-width: 100%;
  box-sizing: border-box;
}

.folder-select-cards::-webkit-scrollbar {
  display: none;
}

.folder-card {
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
  padding: 10px 14px;
  background: var(--bg-tertiary);
  border: 1px solid var(--separator);
  border-radius: var(--radius-sm);
  cursor: pointer;
  transition:
    background var(--duration-fast) ease,
    border-color var(--duration-fast) ease;

  /* 关键：限制最大宽度，防止内容溢出 */
  width: 140px;
  max-width: 140px;
  min-width: 140px;
  -webkit-tap-highlight-color: transparent;

  /* 关键：确保内容不会撑开卡片 */
  overflow: hidden;
  box-sizing: border-box;

  &:hover {
    border-color: var(--accent);
    background: var(--bg-hover);
  }

  &.active {
    border-color: var(--accent);
    background: var(--accent-subtle);
  }
}

.folder-card-date {
  font-size: var(--text-sm);
  color: var(--text-secondary);
  font-weight: var(--weight-medium);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.folder-card-name {
  display: block;
  font-size: var(--text-xs);
  color: var(--text-primary);
  font-weight: var(--weight-semibold);
  font-family: var(--font-mono);
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  max-width: 100%;
}

.folder-card-empty {
  flex-shrink: 0;
  padding: var(--space-3) var(--space-4);
  background: var(--bg-tertiary);
  border: 1px dashed var(--separator);
  border-radius: var(--radius-sm);
  font-size: var(--text-sm);
  color: var(--text-secondary);
  text-align: center;
}

.btn-refresh {
  background: none;
  border: none;
  cursor: pointer;
  font-size: 16px;
  padding: var(--space-1);
  border-radius: var(--radius-xs);
  transition: background var(--duration-fast) ease;

  &:hover:not(:disabled) {
    background: var(--bg-hover);
  }

  &:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }
}

.spin {
  display: inline-block;
  transform: rotate(180deg);
  transition: transform var(--duration-slow) var(--ease-out);
}

.folder-contents {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
  min-width: 0;
}

.folder-info {
  display: flex;
  justify-content: flex-end;
  padding: var(--space-1) var(--space-2);
  font-size: var(--text-xs);
  color: var(--text-secondary);
  border-bottom: 1px solid var(--border-subtle);
}

.contents-list {
  display: flex;
  flex-direction: column;
  gap: 6px;
  min-width: 0;
}

.content-item {
  border-radius: var(--radius-xs);
  background: var(--bg-tertiary);
  overflow: hidden;
  min-width: 0;

  &.rosbag {
    background: var(--warning-subtle);
    border: 1px solid var(--separator);
  }

  &.rosbag.active {
    background: var(--danger-subtle);
    border: 1px solid var(--danger);
  }
}

.content-main {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px var(--space-3);
  cursor: pointer;
  transition: background var(--duration-fast) ease;
  -webkit-tap-highlight-color: transparent;
  user-select: none;
  min-width: 0;

  &:hover {
    background: var(--bg-hover);
  }

  &:active {
    background: var(--bg-hover);
  }
}

.content-icon {
  font-size: 18px;
  flex-shrink: 0;
}

.content-info {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 0;
}

.content-name {
  font-size: var(--text-xs);
  font-weight: var(--weight-medium);
  color: var(--text-primary);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.content-meta {
  font-size: var(--text-sm);
  color: var(--text-secondary);
  font-family: var(--font-mono);
}

.recording-badge {
  font-size: var(--text-sm);
  color: var(--danger);
  font-weight: var(--weight-semibold);
  flex-shrink: 0;
  white-space: nowrap;
}

.expand-icon {
  font-size: var(--text-xs);
  color: var(--text-tertiary);
  width: 16px;
  text-align: center;
}

.bag-files {
  border-top: 1px solid var(--line);
  background: color-mix(in srgb, var(--panel) 50%, transparent);
  min-width: 0;
}

.bag-file-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px var(--space-3) 10px var(--space-10);
  cursor: pointer;
  transition: background var(--duration-fast) ease;
  border-bottom: 1px solid var(--line);
  -webkit-tap-highlight-color: transparent;
  user-select: none;
  min-width: 0;

  &:last-child {
    border-bottom: none;
  }

  &:hover {
    background: var(--bg-hover);
  }

  &:active {
    background: var(--bg-hover);
  }

  &.selected {
    background: var(--accent-blue-subtle);
  }

  &.active {
    background: var(--danger-subtle);
  }
}

.bag-status {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: var(--text-tertiary);
  flex-shrink: 0;

  &.active {
    background: var(--danger);
  }
}

.bag-file-info {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 0;
}

.bag-file-name {
  display: block;
  font-size: var(--text-sm);
  font-family: var(--font-mono);
  color: var(--text-primary);
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.bag-file-size {
  font-size: var(--text-sm);
  color: var(--text-secondary);
  font-family: var(--font-mono);
}

/* 空状态 */
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: var(--space-12) var(--space-8);
  color: var(--text-quaternary);
}

.empty-text {
  font-size: var(--text-xs);
  font-weight: var(--weight-medium);
  margin-bottom: var(--space-1);
}

@include mobile {
  /* 录制文件浏览器手机优化 */
  .recording-browser-panel {
    min-height: auto;
  }

  .panel-header {
    padding: 10px var(--space-3);
    flex-wrap: wrap;
    align-items: flex-start;

    h3 {
      font-size: var(--text-sm);
    }
  }

  .panel-content {
    padding: 10px;
  }

  /* 文件夹选择下拉框优化 - 隐藏下拉框，显示卡片 */
  .folder-select-dropdown {
    display: none;
  }

  .folder-select-cards {
    display: grid;
    grid-template-columns: 1fr;
    max-width: 100%;
    overflow-x: hidden;
    overflow-y: auto;
    max-height: 320px;
    scrollbar-width: thin;
    scrollbar-color: var(--accent) transparent;
    padding-right: var(--space-1);
  }

  .folder-select-cards::-webkit-scrollbar {
    display: block;
    width: 6px;
  }

  .folder-select-cards::-webkit-scrollbar-thumb {
    background: var(--accent);
    border-radius: var(--radius-full);
  }

  .folder-select-cards::-webkit-scrollbar-track {
    background: transparent;
  }

  .folder-card {
    width: 100%;
    min-width: 0;
    max-width: none;
    padding: var(--space-3) 14px;
    box-sizing: border-box;
    min-height: 72px;
    justify-content: center;
  }

  .folder-card-date {
    font-size: var(--text-sm);
    color: var(--text-primary);
    font-family: var(--font-mono);
    font-weight: var(--weight-semibold);
  }

  .folder-card-name {
    font-size: var(--text-xs);
    line-height: 1.35;
    color: var(--text-secondary);
    max-width: 100%;
    white-space: normal;
    display: -webkit-box;
    -webkit-box-orient: vertical;
    -webkit-line-clamp: 1;
  }

  /* 文件夹内容列表优化 */
  .contents-list {
    gap: 10px;
  }

  .content-item {
    border-radius: var(--radius-sm);
  }

  .content-main {
    padding: 14px var(--space-3);
    min-height: 56px;
  }

  .content-icon {
    font-size: 22px;
  }

  .content-name {
    font-size: var(--text-sm);
  }

  .content-meta {
    font-size: var(--text-xs);
  }

  .expand-icon {
    font-size: var(--text-xs);
    width: 24px;
  }

  .recording-badge {
    font-size: var(--text-xs);
    padding: 3px var(--space-2);
    border-radius: var(--radius-sm);
    background: var(--danger-subtle);
  }

  /* Bag文件列表优化 */
  .bag-files {
    background: color-mix(in srgb, var(--panel) 70%, transparent);
  }

  .bag-file-item {
    padding: 14px var(--space-3) 14px var(--space-12);
    min-height: 52px;
  }

  .bag-file-name {
    font-size: var(--text-xs);
  }

  .bag-file-size {
    font-size: var(--text-xs);
  }

  .bag-status {
    font-size: var(--text-xs);
  }

  /* 空状态优化 */
  .empty-state {
    padding: var(--space-8) var(--space-5);
  }

  .empty-text {
    font-size: var(--text-sm);
  }
}

/* 小屏手机额外优化 */
@media (max-width: 480px) {
  .panel-content {
    padding: var(--space-2);
  }

  .folder-card {
    padding: 10px var(--space-3);
  }

  .folder-card-date {
    font-size: var(--text-sm);
  }

  .folder-card-name {
    font-size: var(--text-xs);
    max-width: 100%;
  }

  .content-main {
    padding: var(--space-3) 10px;
    min-height: 52px;
    gap: var(--space-2);
  }

  .content-icon {
    font-size: 20px;
  }

  .content-name {
    font-size: var(--text-xs);
  }

  .bag-file-item {
    padding: var(--space-3) 10px var(--space-3) var(--space-10);
    min-height: 48px;
  }

  .bag-file-name {
    font-size: var(--text-sm);
  }
}
</style>
