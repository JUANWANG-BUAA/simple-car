<template>
  <div class="logs-view">
    <PageHeader eyebrow="LOGS" title="日志浏览器">
      <template #actions>
        <Button variant="secondary" size="sm" @click="fetchLogFiles">刷新</Button>
        <Button variant="secondary" size="sm" @click="flushLogFile" :disabled="!selectedFile">Flush</Button>
        <Button variant="secondary" size="sm" @click="downloadLog" :disabled="!selectedFile">下载</Button>
      </template>
    </PageHeader>

    <div class="filter-toolbar">
      <select v-model="selectedDate" class="filter-select">
        <option value="">全部日期</option>
        <option v-for="date in availableDates" :key="date" :value="date">{{ formatDate(date) }}</option>
      </select>
      <select v-model="selectedModule" class="filter-select">
        <option value="">全部模块</option>
        <option value="backend">后端</option>
        <option value="chassis">底盘</option>
        <option value="damiao">云台</option>
        <option value="hardware">硬件</option>
        <option value="lift">升降</option>
        <option value="orchestrator">序列</option>
        <option value="can">CAN</option>
      </select>
      <select v-model="selectedType" class="filter-select">
        <option value="">全部类型</option>
        <option value="app">应用日志</option>
        <option value="state">状态日志</option>
        <option value="sensor">传感器</option>
        <option value="can">CAN</option>
      </select>
      <input
        v-model="searchKeyword"
        type="text"
        placeholder="搜索日志..."
        class="search-input"
        @keyup.enter="searchInFile"
      />
      <button class="btn-search" @click="searchInFile">搜索</button>
      <div class="spacer"></div>
      <label class="checkbox-option"> <input type="checkbox" v-model="autoScroll" /> 自动滚动 </label>
      <label class="checkbox-option"> <input type="checkbox" v-model="showTimestamp" /> 时间戳 </label>
    </div>

    <div class="logs-layout">
      <aside class="file-sidebar">
        <div class="file-list-body">
          <div v-if="filteredFiles.length === 0" class="empty-state">无匹配文件</div>
          <div v-else class="file-tree">
            <div v-for="group in groupedFiles" :key="group.date" class="date-group">
              <div class="date-header" @click="toggleDate(group.date)">
                <span class="toggle-icon">{{ expandedDates[group.date] ? '▼' : '▶' }}</span>
                <span class="date-label">{{ formatDate(group.date) }}</span>
                <span class="date-count">({{ group.files.length }})</span>
              </div>
              <div v-show="expandedDates[group.date]" class="date-files">
                <div
                  v-for="file in group.files"
                  :key="file.path"
                  class="file-item"
                  :class="{ active: selectedFile?.path === file.path }"
                  @click="selectFile(file)"
                >
                  <div class="file-icon" :class="'icon-' + file.type">
                    <Icon :name="getFileIcon(file.type)" size="sm" />
                  </div>
                  <div class="file-info">
                    <span class="file-name">{{ file.displayName }}</span>
                    <span class="file-meta">{{ file.module }} · {{ formatSize(file.size) }}</span>
                  </div>
                  <span v-if="file.hasError" class="status-dot error"></span>
                  <span v-else-if="file.hasWarn" class="status-dot warn"></span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </aside>

      <section class="content-area">
        <div class="log-viewer" ref="logViewer">
          <div v-if="!selectedFile" class="empty-viewer">
            <Icon name="terminal" size="lg" />
            <span>选择左侧日志文件查看</span>
          </div>
          <div v-else-if="loading" class="empty-viewer">
            <span>加载中...</span>
          </div>
          <div v-else-if="logLines.length === 0" class="empty-viewer">
            <span>日志文件为空</span>
          </div>
          <div v-else class="log-content">
            <div
              v-for="(line, index) in displayedLines"
              :key="index"
              class="log-line"
              :class="[getLineLevel(line), { highlight: isHighlighted(line) }]"
            >
              <span class="line-num">#{{ line.displayNumber || line.number }}</span>
              <span class="line-time" v-if="showTimestamp && line.timestamp">{{ line.timestamp }}</span>
              <span class="line-level" v-if="line.level">{{ line.level }}</span>
              <span class="line-text" v-html="formatColoredText(line.text)"></span>
            </div>
            <div v-if="hasMoreLines" class="load-more">
              <button class="btn-load-more" @click="loadMoreLines">
                加载更多 ({{ logLines.length - displayedLines.length }} 行)
              </button>
            </div>
          </div>
        </div>

        <div class="content-footer">
          <div class="footer-stats">
            <span v-if="selectedFile">共 {{ logLines.length }} 行 | {{ displayedLines.length }} 显示</span>
            <span class="stat-error">错误: {{ errorCount }}</span>
            <span class="stat-warn">警告: {{ warnCount }}</span>
          </div>
          <button class="btn-clear-filters" @click="clearFilters">清除筛选</button>
        </div>
      </section>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch, nextTick } from 'vue'
import { apiFetch } from '../utils/api'
import { Button, Icon, PageHeader } from '../components/ui'
const STORAGE_KEYS = {
  filters: 'logs_view_filters',
  expandedDates: 'logs_view_expanded',
  lastFile: 'logs_view_last_file'
}

function loadCachedState() {
  try {
    const filters = JSON.parse(localStorage.getItem(STORAGE_KEYS.filters) || '{}')
    const expanded = JSON.parse(localStorage.getItem(STORAGE_KEYS.expandedDates) || '{}')
    const lastFile = localStorage.getItem(STORAGE_KEYS.lastFile)
    return { filters, expanded, lastFile }
  } catch (e) {
    return { filters: {}, expanded: {}, lastFile: null }
  }
}

function saveCachedState() {
  try {
    localStorage.setItem(
      STORAGE_KEYS.filters,
      JSON.stringify({ date: selectedDate.value, module: selectedModule.value, type: selectedType.value })
    )
    localStorage.setItem(STORAGE_KEYS.expandedDates, JSON.stringify(expandedDates.value))
    if (selectedFile.value) localStorage.setItem(STORAGE_KEYS.lastFile, selectedFile.value.path)
  } catch (e) {
    /* ignore */
  }
}

const cached = loadCachedState()
const selectedDate = ref(cached.filters.date || '')
const selectedModule = ref(cached.filters.module || '')
const selectedType = ref(cached.filters.type || '')
const searchKeyword = ref('')
const autoScroll = ref(false)
const showTimestamp = ref(true)

const logFiles = ref<any[]>([])
const expandedDates = ref<Record<string, boolean>>(cached.expanded || {})
const selectedFile = ref<any>(null)
const logLines = ref<any[]>([])
const displayedCount = ref(200)
const loading = ref(false)
const logViewer = ref<HTMLElement | null>(null)

const availableDates = computed(() => {
  const dates = new Set(logFiles.value.map((f) => f.date))
  return Array.from(dates).sort().reverse()
})

const filteredFiles = computed(() => {
  return logFiles.value.filter((file) => {
    if (selectedDate.value && file.date !== selectedDate.value) return false
    if (selectedModule.value && file.module !== selectedModule.value) return false
    if (selectedType.value && file.type !== selectedType.value) return false
    return true
  })
})

const groupedFiles = computed(() => {
  const groups: Record<string, any[]> = {}
  filteredFiles.value.forEach((file) => {
    if (!groups[file.date]) groups[file.date] = []
    groups[file.date].push(file)
  })
  return Object.entries(groups)
    .sort(([a], [b]) => b.localeCompare(a))
    .map(([date, files]) => ({
      date,
      files: files.sort((a: any, b: any) => b.mtime - a.mtime)
    }))
})

const displayedLines = computed(() => {
  const reversed = [...logLines.value]
    .reverse()
    .map((line, idx) => ({ ...line, displayNumber: logLines.value.length - idx }))
  return reversed.slice(0, displayedCount.value)
})

const hasMoreLines = computed(() => displayedCount.value < logLines.value.length)
const errorCount = computed(() => logLines.value.filter((l) => l.level === 'ERROR').length)
const warnCount = computed(() => logLines.value.filter((l) => l.level === 'WARN').length)

async function fetchLogFiles() {
  try {
    const response = await apiFetch('/api/logs')
    const files = await response.json()
    logFiles.value = files.map((file: any) => {
      const parts = file.path.split('/')
      return {
        ...file,
        date: parts[parts.length - 3] || 'unknown',
        module: parts[parts.length - 2] || 'unknown',
        type: getFileType(parts[parts.length - 1] || ''),
        displayName: parts[parts.length - 1] || '',
        hasError: false,
        hasWarn: false
      }
    })
    if (cached.lastFile) {
      const last = logFiles.value.find((f) => f.path === cached.lastFile)
      if (last) expandedDates.value[last.date] = true
    }
    if (Object.keys(expandedDates.value).length === 0 && groupedFiles.value.length > 0) {
      expandedDates.value[groupedFiles.value[0].date] = true
    }
  } catch (e) {
    /* ignore */
  }
}

function getFileType(filename: string) {
  if (filename.includes('app')) return 'app'
  if (filename.includes('state')) return 'state'
  if (filename.includes('sensor')) return 'sensor'
  if (filename.includes('can')) return 'can'
  return 'other'
}

function getFileIcon(type: string) {
  const icons: Record<string, string> = {
    app: 'terminal',
    state: 'dashboard',
    sensor: 'sensors',
    can: 'settings',
    other: 'folder'
  }
  return icons[type] || 'folder'
}

function toggleDate(date: string) {
  expandedDates.value[date] = !expandedDates.value[date]
  saveCachedState()
}

async function selectFile(file: any) {
  selectedFile.value = file
  displayedCount.value = 200
  logLines.value = []
  loading.value = true
  saveCachedState()
  try {
    const response = await apiFetch(`/api/logs/${file.path}?lines=5000`)
    const data = await response.json()
    const total = (data.content || []).length
    logLines.value = (data.content || []).map((text: string, idx: number) => {
      const line = parseLogLine(text, idx + 1)
      line.originalNumber = idx + 1
      line.displayNumber = total - idx
      return line
    })
  } catch (e) {
    logLines.value = [{ number: 1, text: 'Error: Failed to load log file', level: 'ERROR' }]
  } finally {
    loading.value = false
  }
}

async function flushLogFile() {
  if (!selectedFile.value) return
  await selectFile(selectedFile.value)
}

function parseLogLine(text: string, number: number) {
  const line: any = { number, text, timestamp: '', level: '', original: text }
  const timeMatch = text.match(/^(\d{2}:\d{2}:\d{2})/)
  if (timeMatch) line.timestamp = timeMatch[1]
  const levelMatch = text.match(/\b(ERROR|WARN|INFO|DEBUG)\b/)
  if (levelMatch) line.level = levelMatch[1]
  line.text = text
    .replace(/^\d{2}:\d{2}:\d{2}\s*/, '')
    .replace(/\[\d{8}_\d+\.\w+\]\s*/, '')
    .replace(/\b(ERROR|WARN|INFO|DEBUG)\b\s*/, '')
    .trim()
  return line
}

function getLineLevel(line: any) {
  return line.level?.toLowerCase() || ''
}

function formatColoredText(text: string) {
  if (!text) return ''
  let html = escapeHtml(text)
  html = html.replace(/\[([A-Z_]+)\]/g, '<span class="log-module">[$1]</span>')
  html = html.replace(/(-?\d+\.?\d*)/g, '<span class="log-number">$1</span>')
  const statusWords: Record<string, string> = {
    ARRIVED: 'log-status-arrived',
    MOVING: 'log-status-moving',
    IDLE: 'log-status-idle',
    UP: 'log-status-up',
    DOWN: 'log-status-down',
    STOP: 'log-status-stop',
    FWD: 'log-status-fwd',
    REV: 'log-status-rev',
    ON: 'log-status-on',
    OFF: 'log-status-off'
  }
  for (const [word, cls] of Object.entries(statusWords)) {
    html = html.replace(new RegExp(`\\b${word}\\b`, 'g'), `<span class="${cls}">${word}</span>`)
  }
  return html
}

function escapeHtml(text: string) {
  const div = document.createElement('div')
  div.textContent = text
  return div.innerHTML
}

function isHighlighted(line: any) {
  if (!searchKeyword.value) return false
  return line.original.toLowerCase().includes(searchKeyword.value.toLowerCase())
}

function searchInFile() {
  if (!searchKeyword.value || !logLines.value.length) return
  const matchIndex = logLines.value.findIndex((l) =>
    l.original.toLowerCase().includes(searchKeyword.value.toLowerCase())
  )
  if (matchIndex >= 0) {
    if (matchIndex >= displayedCount.value) displayedCount.value = matchIndex + 50
    nextTick(() => {
      const lineEl = logViewer.value?.querySelector(`.log-line:nth-child(${matchIndex + 1})`)
      lineEl?.scrollIntoView({ behavior: 'smooth', block: 'center' })
    })
  }
}

function loadMoreLines() {
  displayedCount.value += 200
}
function downloadLog() {
  if (!selectedFile.value || !logLines.value.length) return
  const content = logLines.value.map((l: any) => l.original).join('\n')
  const blob = new Blob([content], { type: 'text/plain' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = selectedFile.value.name
  a.click()
  URL.revokeObjectURL(url)
}

function clearFilters() {
  selectedDate.value = ''
  selectedModule.value = ''
  selectedType.value = ''
  searchKeyword.value = ''
  saveCachedState()
}
function formatDate(dateStr: string) {
  if (!dateStr || dateStr === 'unknown') return '未知日期'
  const str = dateStr.replace(/-/g, '')
  if (str.length === 8) return `${str.slice(0, 4)}-${str.slice(4, 6)}-${str.slice(6, 8)}`
  return dateStr
}
function formatSize(bytes: number) {
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB'
  return (bytes / (1024 * 1024)).toFixed(1) + ' MB'
}

watch([selectedDate, selectedModule, selectedType], () => {
  if (selectedDate.value) expandedDates.value[selectedDate.value] = true
  saveCachedState()
})

onMounted(() => {
  fetchLogFiles()
})
</script>

<style scoped lang="scss">
@use '../styles/design-system.scss' as *;
@use '../styles/mixins-v2.scss' as *;

.logs-view {
  @include page-container;
  gap: var(--space-3);
  height: calc(100vh - var(--nav-height) - var(--status-bar-height) - var(--space-6));
}

.page-heading {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: var(--space-4);
}

.eyebrow {
  @include section-label;
  color: var(--accent);
  margin-bottom: var(--space-1);
}

h1 {
  margin: 0;
  font-size: clamp(34px, 4vw, var(--text-3xl));
  font-weight: var(--weight-bold);
  line-height: 1.04;
  letter-spacing: 0;
}

.heading-actions {
  display: flex;
  align-items: center;
  gap: var(--space-2);
}

.filter-toolbar {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  flex-wrap: wrap;
}

.filter-select {
  padding: 5px 10px;
  border: 1px solid var(--separator);
  border-radius: var(--radius-sm);
  background: var(--bg-primary);
  color: var(--text-primary);
  font-size: var(--text-xs);
  outline: none;

  &:focus {
    border-color: var(--accent);
  }
}

.search-input {
  padding: 5px 10px;
  border: 1px solid var(--separator);
  border-radius: var(--radius-sm);
  background: var(--bg-primary);
  color: var(--text-primary);
  font-size: var(--text-xs);
  outline: none;
  width: 160px;

  &:focus {
    border-color: var(--accent);
  }
}

.btn-search {
  padding: 5px 14px;
  border: none;
  border-radius: var(--radius-sm);
  background: var(--accent);
  color: var(--text-inverse);
  font-size: var(--text-xs);
  font-weight: var(--weight-semibold);
  cursor: pointer;

  &:hover {
    background: var(--accent-hover);
  }
}

.checkbox-option {
  @include checkbox-option-row;
  gap: var(--space-1);
  font-size: var(--text-xs);
  white-space: nowrap;
}

.spacer {
  @include flex-spacer;
}

.logs-layout {
  display: grid;
  grid-template-columns: 280px 1fr;
  gap: var(--space-3);
  flex: 1;
  min-height: 0;
}

.file-sidebar {
  display: flex;
  flex-direction: column;
  background: var(--bg-primary);
  border: 1px solid var(--separator);
  border-radius: var(--radius-md);
  overflow: hidden;
}

.file-list-body {
  flex: 1;
  overflow-y: auto;
  padding: var(--space-2);
}

.empty-state {
  padding: var(--space-8);
  text-align: center;
  color: var(--text-tertiary);
  font-size: var(--text-sm);
}

.file-tree {
  display: flex;
  flex-direction: column;
}

.date-group {
  margin-bottom: 2px;
}

.date-header {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  padding: var(--space-2) var(--space-3);
  cursor: pointer;
  font-size: var(--text-xs);
  color: var(--text-secondary);
  border-radius: var(--radius-sm);

  &:hover {
    background: var(--bg-tertiary);
  }
}

.toggle-icon {
  font-size: 14px;
  color: var(--text-tertiary);
}
.date-label {
  font-weight: var(--weight-semibold);
}
.date-count {
  color: var(--text-quaternary);
  font-size: 15px;
}

.file-item {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  padding: var(--space-2) var(--space-2) var(--space-2) 24px;
  cursor: pointer;
  border-radius: var(--radius-sm);

  &:hover {
    background: var(--bg-tertiary);
  }

  &.active {
    background: var(--accent-subtle);
    border-left: 2px solid var(--accent);
  }
}

.file-icon {
  width: 24px;
  height: 24px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: var(--radius-sm);
  background: var(--bg-tertiary);
  border: 1px solid var(--separator);
  flex-shrink: 0;
}

.icon-app {
  background: var(--accent-blue-subtle);
  border-color: var(--accent-blue);
}
.icon-state {
  background: var(--success-subtle);
  border-color: var(--success);
}
.icon-sensor {
  background: var(--warning-subtle);
  border-color: var(--warning);
}
.icon-can {
  background: var(--accent-subtle);
  border-color: var(--accent);
}

.file-info {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 1px;
}

.file-name {
  font-size: var(--text-xs);
  color: var(--text-primary);
  font-weight: var(--weight-medium);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.file-meta {
  font-size: 14px;
  color: var(--text-quaternary);
}

.status-dot {
  @include status-dot-indicator;
  width: 6px;
  height: 6px;
  background: transparent;

  &.error {
    background: var(--danger);
  }
  &.warn {
    background: var(--warning);
  }
}

.content-area {
  display: flex;
  flex-direction: column;
  background: var(--bg-primary);
  border: 1px solid var(--separator);
  border-radius: var(--radius-md);
  overflow: hidden;
}

.log-viewer {
  flex: 1;
  overflow: auto;
  font-family: var(--font-mono);
  font-size: 14px;
  line-height: 1.7;
  @include scrollbar-thin;
}

.empty-viewer {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  gap: var(--space-3);
  color: var(--text-tertiary);
  font-family: var(--font-family);
  font-size: var(--text-sm);
}

.log-content {
  padding: var(--space-2) 0;
}

.log-line {
  display: flex;
  padding: 3px var(--space-4);
  white-space: pre-wrap;
  word-break: break-all;
  cursor: default;

  &:hover {
    background: var(--bg-hover);
  }

  &.highlight {
    background: var(--warning-subtle);
  }
}

.line-num {
  width: 50px;
  color: var(--text-quaternary);
  text-align: right;
  margin-right: var(--space-3);
  flex-shrink: 0;
  user-select: none;
}

.line-time {
  color: var(--text-tertiary);
  margin-right: var(--space-3);
  flex-shrink: 0;
}

.line-level {
  width: 50px;
  margin-right: var(--space-3);
  flex-shrink: 0;
  font-weight: var(--weight-bold);
}

.line-text {
  color: var(--text-primary);
  flex: 1;
}

.log-line.error .line-level {
  color: var(--danger);
}
.log-line.warn .line-level {
  color: var(--warning);
}
.log-line.info .line-level {
  color: var(--accent-blue);
}
.log-line.debug .line-level {
  color: var(--text-tertiary);
}

:deep(.log-module) {
  color: var(--accent-blue);
  font-weight: var(--weight-semibold);
}
:deep(.log-number) {
  color: var(--accent-green);
  font-weight: var(--weight-semibold);
}

:deep(.log-status-arrived),
:deep(.log-status-up),
:deep(.log-status-fwd),
:deep(.log-status-on) {
  color: var(--success);
  font-weight: var(--weight-semibold);
}

:deep(.log-status-moving) {
  color: var(--warning);
  font-weight: var(--weight-semibold);
}
:deep(.log-status-idle) {
  color: var(--text-tertiary);
}

:deep(.log-status-down),
:deep(.log-status-rev),
:deep(.log-status-stop),
:deep(.log-status-off) {
  color: var(--danger);
  font-weight: var(--weight-semibold);
}

.load-more {
  padding: var(--space-4);
  text-align: center;
}

.btn-load-more {
  padding: var(--space-2) var(--space-4);
  background: var(--bg-primary);
  border: 1px solid var(--separator);
  border-radius: var(--radius-md);
  color: var(--text-secondary);
  font-size: var(--text-xs);
  cursor: pointer;

  &:hover {
    background: var(--accent);
    border-color: var(--accent);
    color: var(--text-inverse);
  }
}

.content-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: var(--space-2) var(--space-4);
  border-top: 1px solid var(--separator);
  font-size: var(--text-xs);
}

.footer-stats {
  display: flex;
  gap: var(--space-3);
  color: var(--text-secondary);
}

.stat-error {
  color: var(--danger);
  font-weight: var(--weight-semibold);
}
.stat-warn {
  color: var(--warning);
  font-weight: var(--weight-semibold);
}

.btn-clear-filters {
  padding: 4px 12px;
  border: 1px solid var(--separator);
  border-radius: var(--radius-sm);
  background: transparent;
  color: var(--text-secondary);
  font-size: var(--text-xs);
  cursor: pointer;

  &:hover {
    border-color: var(--accent);
    color: var(--accent);
  }
}

@include mobile {
  :deep(.page-heading) {
    align-items: flex-start;
  }

  :deep(.page-heading > div:first-child) {
    width: 100%;
    text-align: left;
  }

  :deep(.page-heading .eyebrow),
  :deep(.page-heading h1),
  :deep(.page-heading .subtitle) {
    text-align: left;
  }

  :deep(.page-heading h1) {
    font-size: var(--text-2xl);
  }

  :deep(.heading-actions) {
    width: 100%;
    justify-content: flex-start;
  }

  .filter-toolbar {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: var(--space-2);
  }

  .filter-select {
    min-width: 0;
    font-size: 14px;
    padding: 8px 10px;
  }

  .search-input {
    grid-column: 1 / 3;
    width: auto;
    min-width: 0;
    font-size: 14px;
    padding: 8px 10px;
  }

  .btn-search {
    grid-column: 3;
  }

  .spacer {
    display: none;
  }

  .checkbox-option {
    justify-self: start;
    font-size: 15px;
  }

  .logs-layout {
    grid-template-columns: 1fr;
    gap: var(--space-2);
  }

  .file-sidebar {
    max-height: 240px;
  }

  .log-line {
    padding: 4px var(--space-3);
    flex-wrap: wrap;
  }

  .line-num {
    width: 40px;
    margin-right: var(--space-2);
    font-size: 14px;
  }
  .line-time {
    margin-right: var(--space-2);
    font-size: 14px;
  }
  .line-level {
    width: 40px;
    margin-right: var(--space-2);
    font-size: 14px;
  }
  .line-text {
    flex-basis: 100%;
    padding-left: 48px;
  }
}
</style>
