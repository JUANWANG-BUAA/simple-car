<template>
  <div class="logs-view">
    <h1 class="page-title">日志浏览器</h1>
    
    <div class="logs-layout">
      <!-- 左侧：日志文件浏览器 -->
      <div class="sidebar">
        <!-- 筛选器 -->
        <div class="filter-section">
          <div class="filter-group">
            <label>时间范围</label>
            <select v-model="selectedDate" class="filter-select">
              <option value="">全部日期</option>
              <option v-for="date in availableDates" :key="date" :value="date">
                {{ formatDate(date) }}
              </option>
            </select>
          </div>
          
          <div class="filter-group">
            <label>模块</label>
            <select v-model="selectedModule" class="filter-select">
              <option value="">全部模块</option>
              <option value="backend">后端 (Backend)</option>
              <option value="chassis">底盘 (Chassis)</option>
              <option value="damiao">云台 (Damiao)</option>
              <option value="hardware">硬件管理 (Hardware)</option>
              <option value="lift">升降 (Lift)</option>
              <option value="orchestrator">序列 (Orchestrator)</option>
              <option value="can">CAN总线</option>
            </select>
          </div>
          
          <div class="filter-group">
            <label>日志类型</label>
            <select v-model="selectedType" class="filter-select">
              <option value="">全部类型</option>
              <option value="app">应用日志 (app.log)</option>
              <option value="state">状态日志 (state.log)</option>
              <option value="sensor">传感器日志 (sensor.log)</option>
              <option value="can">CAN日志 (can/)</option>
            </select>
          </div>
          
          <button class="btn-refresh" @click="fetchLogFiles">
            <span class="icon">↻</span> 刷新
          </button>
          <button class="btn-flush" @click="flushLogFile" :disabled="!selectedFile">
            <span class="icon">💾</span> Flush
          </button>
        </div>
        
        <!-- 文件列表 -->
        <div class="file-list">
          <div class="list-header">
            <span class="header-text">日志文件 ({{ filteredFiles.length }})</span>
          </div>
          <div class="list-body">
            <div v-if="filteredFiles.length === 0" class="empty-state">
              无匹配的日志文件
            </div>
            <div v-else class="file-tree">
              <!-- 按日期分组 -->
              <div 
                v-for="group in groupedFiles" 
                :key="group.date"
                class="date-group"
              >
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
                    :class="{ 
                      active: selectedFile?.path === file.path,
                      'has-error': file.hasError,
                      'has-warn': file.hasWarn 
                    }"
                    @click="selectFile(file)"
                  >
                    <div class="file-icon" :class="'icon-' + file.type">
                      {{ getFileIcon(file.type) }}
                    </div>
                    <div class="file-info">
                      <div class="file-name">{{ file.displayName }}</div>
                      <div class="file-meta">
                        <span class="meta-module">{{ file.module }}</span>
                        <span class="meta-size">{{ formatSize(file.size) }}</span>
                        <span class="meta-time">{{ formatTime(file.mtime) }}</span>
                      </div>
                    </div>
                    <div v-if="file.hasError" class="status-dot error"></div>
                    <div v-else-if="file.hasWarn" class="status-dot warn"></div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 右侧：日志内容 -->
      <div class="content-area">
        <div class="content-header">
          <div class="file-path" v-if="selectedFile">
            <span class="path-label">当前文件:</span>
            <span class="path-value">{{ selectedFile.path }}</span>
          </div>
          <div class="content-actions">
            <div class="search-box">
              <input 
                type="text" 
                v-model="searchKeyword"
                placeholder="搜索日志内容..."
                @keyup.enter="searchInFile"
              />
              <button class="btn-search" @click="searchInFile">搜索</button>
            </div>
            <div class="view-options">
              <label class="checkbox">
                <input type="checkbox" v-model="autoScroll" />
                自动滚动
              </label>
              <label class="checkbox">
                <input type="checkbox" v-model="showTimestamp" />
                显示时间戳
              </label>
            </div>
          </div>
        </div>
        
        <div class="log-viewer" ref="logViewer">
          <div v-if="!selectedFile" class="empty-viewer">
            <div class="empty-icon">📄</div>
            <div class="empty-text">请选择左侧日志文件查看内容</div>
          </div>
          <div v-else-if="loading" class="loading-state">
            加载中...
          </div>
          <div v-else-if="logLines.length === 0" class="empty-viewer">
            <div class="empty-text">日志文件为空</div>
          </div>
          <div v-else class="log-content">
            <div 
              v-for="(line, index) in displayedLines" 
              :key="index"
              class="log-line"
              :class="[getLineLevel(line), { highlight: isHighlighted(line) }]"
              @click="selectLine(index)"
            >
              <span class="line-num">#{{ line.displayNumber || line.number }}</span>
              <span class="line-time" v-if="showTimestamp && line.timestamp">
                {{ line.timestamp }}
              </span>
              <span class="line-level" v-if="line.level">
                {{ line.level }}
              </span>
              <!-- 使用 v-html 显示彩色日志内容 -->
              <span class="line-text" v-html="formatColoredText(line.text)"></span>
            </div>
            
            <!-- 倒序显示时，加载更多按钮在底部 -->
            <div v-if="hasMoreLines" class="load-more">
              <button class="btn-load-more" @click="loadMoreLines">
                加载更多 (还有 {{ logLines.length - displayedLines.length }} 行)
              </button>
            </div>
          </div>
        </div>
        
        <div class="content-footer">
          <div class="footer-stats">
            <span v-if="selectedFile">
              共 {{ logLines.length }} 行 | 
              显示 {{ displayedLines.length }} 行 |
              错误: {{ errorCount }} |
              警告: {{ warnCount }}
            </span>
          </div>
          <div class="footer-actions">
            <button class="btn-footer" @click="downloadLog" :disabled="!selectedFile">
              下载日志
            </button>
            <button class="btn-footer" @click="clearFilters">
              清除筛选
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch, nextTick } from 'vue'
import { useHardwareStore } from '../stores/hardware'

const hardware = useHardwareStore()

// localStorage 缓存键
const STORAGE_KEYS = {
  filters: 'logs_view_filters',
  expandedDates: 'logs_view_expanded',
  lastFile: 'logs_view_last_file'
}

// 从 localStorage 加载状态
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

// 保存状态到 localStorage
function saveCachedState() {
  try {
    localStorage.setItem(STORAGE_KEYS.filters, JSON.stringify({
      date: selectedDate.value,
      module: selectedModule.value,
      type: selectedType.value
    }))
    localStorage.setItem(STORAGE_KEYS.expandedDates, JSON.stringify(expandedDates.value))
    if (selectedFile.value) {
      localStorage.setItem(STORAGE_KEYS.lastFile, selectedFile.value.path)
    }
  } catch (e) {
    console.error('Failed to save cached state:', e)
  }
}

const cached = loadCachedState()

// 筛选状态
const selectedDate = ref(cached.filters.date || '')
const selectedModule = ref(cached.filters.module || '')
const selectedType = ref(cached.filters.type || '')
const searchKeyword = ref('')
const autoScroll = ref(false)
const showTimestamp = ref(true)

// 文件列表
const logFiles = ref([])
const expandedDates = ref(cached.expanded || {})
const selectedFile = ref(null)

// 日志内容
const logLines = ref([])
const displayedCount = ref(200)
const loading = ref(false)
const logViewer = ref(null)

// 可用的日期列表
const availableDates = computed(() => {
  const dates = new Set(logFiles.value.map(f => f.date))
  return Array.from(dates).sort().reverse()
})

// 筛选后的文件列表
const filteredFiles = computed(() => {
  return logFiles.value.filter(file => {
    if (selectedDate.value && file.date !== selectedDate.value) return false
    if (selectedModule.value && file.module !== selectedModule.value) return false
    if (selectedType.value && file.type !== selectedType.value) return false
    return true
  })
})

// 按日期分组的文件
const groupedFiles = computed(() => {
  const groups = {}
  filteredFiles.value.forEach(file => {
    if (!groups[file.date]) {
      groups[file.date] = []
    }
    groups[file.date].push(file)
  })
  
  return Object.entries(groups)
    .sort(([a], [b]) => b.localeCompare(a))
    .map(([date, files]) => ({
      date,
      files: files.sort((a, b) => b.mtime - a.mtime)
    }))
})

// 显示的行数（倒序，最新的在最上面）
const displayedLines = computed(() => {
  const totalLines = logLines.value.length
  const reversed = [...logLines.value].reverse().map((line, idx) => ({
    ...line,
    displayNumber: totalLines - idx  // 倒序行号：最新的显示为最大行号
  }))
  return reversed.slice(0, displayedCount.value)
})

const hasMoreLines = computed(() => {
  return displayedCount.value < logLines.value.length
})

// 统计
const errorCount = computed(() => {
  return logLines.value.filter(l => l.level === 'ERROR').length
})

const warnCount = computed(() => {
  return logLines.value.filter(l => l.level === 'WARN').length
})

// 获取日志文件列表
async function fetchLogFiles() {
  try {
    const response = await fetch('/api/logs')
    const files = await response.json()
    
    // 处理文件信息
    logFiles.value = files.map(file => {
      const parts = file.path.split('/')
      const filename = parts[parts.length - 1]
      const module = parts[parts.length - 2] || 'unknown'
      const date = parts[parts.length - 3] || 'unknown'
      
      return {
        ...file,
        date,
        module,
        type: getFileType(filename),
        displayName: filename,
        hasError: false,
        hasWarn: false
      }
    })
    
    // 如果有缓存的最后文件，尝试选中
    if (cached.lastFile) {
      const lastFile = logFiles.value.find(f => f.path === cached.lastFile)
      if (lastFile) {
        // 确保日期展开
        expandedDates.value[lastFile.date] = true
      }
    }
    
    // 默认展开第一个日期
    if (Object.keys(expandedDates.value).length === 0 && groupedFiles.value.length > 0) {
      expandedDates.value[groupedFiles.value[0].date] = true
    }
  } catch (e) {
    console.error('Failed to fetch log files:', e)
  }
}

// 获取文件类型
function getFileType(filename) {
  if (filename.includes('app')) return 'app'
  if (filename.includes('state')) return 'state'
  if (filename.includes('sensor')) return 'sensor'
  if (filename.includes('can')) return 'can'
  return 'other'
}

// 获取文件图标
function getFileIcon(type) {
  const icons = {
    app: '📝',
    state: '📊',
    sensor: '📈',
    can: '🚌',
    other: '📄'
  }
  return icons[type] || '📄'
}

// 切换日期展开
function toggleDate(date) {
  expandedDates.value[date] = !expandedDates.value[date]
  saveCachedState()
}

// 选择文件
async function selectFile(file) {
  selectedFile.value = file
  displayedCount.value = 200
  logLines.value = []
  loading.value = true
  
  saveCachedState()
  
  await loadLogContent(file)
}

// 加载日志内容
async function loadLogContent(file) {
  try {
    const response = await fetch(`/api/logs/${file.path}?lines=5000`)
    const data = await response.json()
    
    // 解析日志行（保存原始行号用于显示）
    const totalLines = (data.content || []).length
    logLines.value = (data.content || []).map((text, idx) => {
      const line = parseLogLine(text, idx + 1)
      line.originalNumber = idx + 1  // 保存原始行号
      line.displayNumber = totalLines - idx  // 倒序显示的行号
      return line
    })
  } catch (e) {
    console.error('Failed to load log content:', e)
    logLines.value = [{ number: 1, text: 'Error: Failed to load log file', level: 'ERROR' }]
  } finally {
    loading.value = false
  }
}

// Flush 日志文件（刷新并清空缓冲区）
async function flushLogFile() {
  if (!selectedFile.value) return
  
  // 重新加载日志内容
  await loadLogContent(selectedFile.value)
  
  // 滚动到顶部（最新的日志）
  if (logViewer.value) {
    logViewer.value.scrollTop = 0
  }
}

// 解析日志行
function parseLogLine(text, number) {
  const line = { number, text: text, timestamp: '', level: '', original: text }
  
  // 尝试提取时间戳 (支持 HH:MM:SS 格式)
  const timeMatch = text.match(/^(\d{2}:\d{2}:\d{2})/)
  if (timeMatch) {
    line.timestamp = timeMatch[1]
  }
  
  // 尝试提取日志级别
  const levelMatch = text.match(/\b(ERROR|WARN|INFO|DEBUG)\b/)
  if (levelMatch) {
    line.level = levelMatch[1]
  }
  
  // 提取纯文本内容：去掉时间戳、[session.module]、LEVEL
  let cleanText = text
    .replace(/^\d{2}:\d{2}:\d{2}\s*/, '')  // 去掉时间戳
    .replace(/\[\d{8}_\d+\.\w+\]\s*/, '')  // 去掉 [session.module]
    .replace(/\b(ERROR|WARN|INFO|DEBUG)\b\s*/, '')  // 去掉 LEVEL
    .trim()
  
  line.text = cleanText
  
  return line
}

// 获取行级别样式
function getLineLevel(line) {
  return line.level?.toLowerCase() || ''
}

// 格式化彩色文本（将特定内容包裹在带颜色的 span 中）
function formatColoredText(text) {
  if (!text) return ''
  
  let html = escapeHtml(text)
  
  // 模块名着色 [XXX]
  html = html.replace(/\[([A-Z_]+)\]/g, '<span class="log-module">[$1]</span>')
  
  // 数字着色（包括整数、小数、负数）
  html = html.replace(/(-?\d+\.?\d*)/g, '<span class="log-number">$1</span>')
  
  // 状态词着色
  const statusWords = {
    'ARRIVED': 'log-status-arrived',
    'MOVING': 'log-status-moving',
    'IDLE': 'log-status-idle',
    'UP': 'log-status-up',
    'DOWN': 'log-status-down',
    'STOP': 'log-status-stop',
    'FWD': 'log-status-fwd',
    'REV': 'log-status-rev',
    'ON': 'log-status-on',
    'OFF': 'log-status-off'
  }
  
  for (const [word, className] of Object.entries(statusWords)) {
    const regex = new RegExp(`\\b${word}\\b`, 'g')
    html = html.replace(regex, `<span class="${className}">${word}</span>`)
  }
  
  return html
}

// HTML 转义
function escapeHtml(text) {
  const div = document.createElement('div')
  div.textContent = text
  return div.innerHTML
}

// 是否高亮
function isHighlighted(line) {
  if (!searchKeyword.value) return false
  return line.original.toLowerCase().includes(searchKeyword.value.toLowerCase())
}

// 搜索
function searchInFile() {
  if (!searchKeyword.value || !logLines.value.length) return
  
  const matchIndex = logLines.value.findIndex(l => 
    l.original.toLowerCase().includes(searchKeyword.value.toLowerCase())
  )
  
  if (matchIndex >= 0) {
    if (matchIndex >= displayedCount.value) {
      displayedCount.value = matchIndex + 50
    }
    
    nextTick(() => {
      const lineEl = logViewer.value?.querySelector(`.log-line:nth-child(${matchIndex + 1})`)
      lineEl?.scrollIntoView({ behavior: 'smooth', block: 'center' })
      lineEl?.classList.add('flash')
      setTimeout(() => lineEl?.classList.remove('flash'), 1000)
    })
  }
}

// 加载更多行
function loadMoreLines() {
  displayedCount.value += 200
}

// 选择行
function selectLine(index) {
  console.log('Selected line:', index)
}

// 下载日志
function downloadLog() {
  if (!selectedFile.value || !logLines.value.length) return
  
  const content = logLines.value.map(l => l.original).join('\n')
  const blob = new Blob([content], { type: 'text/plain' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = selectedFile.value.name
  a.click()
  URL.revokeObjectURL(url)
}

// 清除筛选
function clearFilters() {
  selectedDate.value = ''
  selectedModule.value = ''
  selectedType.value = ''
  searchKeyword.value = ''
  saveCachedState()
}

// 格式化日期
function formatDate(dateStr) {
  if (!dateStr || dateStr === 'unknown') return '未知日期'
  const str = dateStr.replace(/-/g, '')
  if (str.length === 8) {
    return `${str.slice(0, 4)}-${str.slice(4, 6)}-${str.slice(6, 8)}`
  }
  return dateStr
}

// 格式化时间
function formatTime(timestamp) {
  if (!timestamp) return ''
  const date = new Date(timestamp * 1000)
  return date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
}

// 格式化大小
function formatSize(bytes) {
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB'
  return (bytes / (1024 * 1024)).toFixed(1) + ' MB'
}

// 监听筛选变化
watch([selectedDate, selectedModule, selectedType], () => {
  if (selectedDate.value) {
    expandedDates.value[selectedDate.value] = true
  }
  saveCachedState()
}, { deep: true })

onMounted(() => {
  fetchLogFiles()
})
</script>

<style scoped>
.logs-view {
  max-width: 1600px;
  margin: 0 auto;
  height: calc(100vh - 100px);
  display: flex;
  flex-direction: column;
}

.page-title {
  font-size: 24px;
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: 20px;
  flex-shrink: 0;
  position: relative;
  padding-left: 16px;
}

.page-title::before {
  content: '';
  position: absolute;
  left: 0;
  top: 50%;
  transform: translateY(-50%);
  width: 4px;
  height: 24px;
  background: linear-gradient(180deg, #6366f1 0%, #8b5cf6 100%);
  border-radius: 2px;
}

.logs-layout {
  display: grid;
  grid-template-columns: 280px 1fr;
  gap: 16px;
  flex: 1;
  min-height: 0;
}

/* 侧边栏 */
.sidebar {
  display: flex;
  flex-direction: column;
  background: var(--bg-card);
  border-radius: var(--border-radius);
  box-shadow: var(--shadow-sm);
  border: 1px solid var(--border-color);
  overflow: hidden;
}

.filter-section {
  padding: 12px;
  border-bottom: 1px solid var(--border-color);
  background: linear-gradient(180deg, #fafbfc 0%, #f8fafc 100%);
  flex-shrink: 0;
}

.filter-group {
  margin-bottom: 8px;
}

.filter-group:last-of-type {
  margin-bottom: 8px;
}

.filter-group label {
  display: block;
  font-size: 11px;
  color: var(--text-secondary);
  margin-bottom: 4px;
  font-weight: 500;
}

.filter-select {
  width: 100%;
  padding: 6px 8px;
  border: 1px solid var(--border-color);
  border-radius: 6px;
  font-size: 12px;
  background: #fff;
  transition: all var(--transition-fast);
}

.filter-select:focus {
  border-color: var(--primary-color);
  box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.1);
}

.btn-refresh {
  width: 100%;
  padding: 6px 10px;
  background: var(--bg-primary);
  border: 1px solid var(--border-color);
  border-radius: 6px;
  font-size: 12px;
  font-weight: 500;
  color: var(--text-secondary);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  transition: all var(--transition-fast);
}

.btn-refresh:hover {
  background: var(--primary-color);
  border-color: var(--primary-color);
  color: #fff;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(99, 102, 241, 0.3);
}

.btn-flush {
  width: 100%;
  padding: 6px 10px;
  margin-top: 8px;
  background: var(--bg-primary);
  border: 1px solid var(--border-color);
  border-radius: 6px;
  font-size: 12px;
  font-weight: 500;
  color: var(--text-secondary);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  transition: all var(--transition-fast);
}

.btn-flush:hover:not(:disabled) {
  background: #10b981;
  border-color: #10b981;
  color: #fff;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(16, 185, 129, 0.3);
}

.btn-flush:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.icon {
  font-size: 16px;
}

/* 文件列表 */
.file-list {
  flex: 1;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.list-header {
  padding: 10px 12px;
  background: #fff;
  border-bottom: 1px solid var(--border-color);
  font-size: 11px;
  color: var(--text-muted);
  font-weight: 600;
  flex-shrink: 0;
}

.list-body {
  flex: 1;
  overflow-y: auto;
}

.empty-state {
  padding: 40px;
  text-align: center;
  color: var(--text-muted);
  font-size: 13px;
}

.file-tree {
  padding: 10px 0;
}

.date-group {
  margin-bottom: 2px;
}

.date-header {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  cursor: pointer;
  font-size: 12px;
  color: var(--text-secondary);
  background: var(--bg-primary);
  border-bottom: 1px solid var(--border-color);
  transition: all var(--transition-fast);
}

.date-header:hover {
  background: var(--bg-hover);
  color: var(--text-primary);
}

.toggle-icon {
  font-size: 10px;
  color: var(--text-muted);
  transition: transform var(--transition-fast);
}

.date-label {
  font-weight: 600;
}

.date-count {
  color: var(--text-muted);
  font-size: 11px;
}

.date-files {
  padding: 2px 0;
}

.file-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 6px 12px 6px 24px;
  cursor: pointer;
  border-bottom: 1px solid var(--border-color);
  transition: all var(--transition-fast);
}

.file-item:hover {
  background: var(--bg-hover);
}

.file-item.active {
  background: linear-gradient(135deg, #eef2ff 0%, #e0e7ff 100%);
  border-left: 3px solid var(--primary-color);
}

.file-icon {
  width: 22px;
  height: 22px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 11px;
  background: var(--bg-primary);
  border-radius: 4px;
  flex-shrink: 0;
  border: 1px solid var(--border-color);
}

.icon-app { background: #eef2ff; border-color: #c7d2fe; }
.icon-state { background: #dcfce7; border-color: #bbf7d0; }
.icon-sensor { background: #fef3c7; border-color: #fde68a; }
.icon-can { background: #fce7f3; border-color: #fbcfe8; }

.file-info {
  flex: 1;
  min-width: 0;
}

.file-name {
  font-size: 11px;
  color: var(--text-primary);
  font-weight: 500;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.file-meta {
  display: flex;
  gap: 6px;
  font-size: 9px;
  color: var(--text-muted);
  margin-top: 2px;
}

.meta-module {
  color: var(--primary-color);
  font-weight: 500;
}

.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  flex-shrink: 0;
}

.status-dot.error {
  background: var(--danger-color);
  box-shadow: 0 0 8px rgba(239, 68, 68, 0.5);
}

.status-dot.warn {
  background: var(--warning-color);
  box-shadow: 0 0 8px rgba(245, 158, 11, 0.5);
}

/* 内容区域 */
.content-area {
  display: flex;
  flex-direction: column;
  background: var(--bg-card);
  border-radius: var(--border-radius);
  box-shadow: var(--shadow-sm);
  border: 1px solid var(--border-color);
  overflow: hidden;
}

.content-header {
  padding: 16px 20px;
  border-bottom: 1px solid var(--border-color);
  background: linear-gradient(180deg, #fafbfc 0%, #f8fafc 100%);
}

.file-path {
  margin-bottom: 12px;
  font-size: 12px;
}

.path-label {
  color: var(--text-muted);
  margin-right: 8px;
}

.path-value {
  color: var(--text-secondary);
  font-family: 'Consolas', monospace;
}

.content-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
}

.search-box {
  display: flex;
  gap: 10px;
  flex: 1;
}

.search-box input {
  flex: 1;
  padding: 10px 14px;
  border: 2px solid var(--border-color);
  border-radius: 8px;
  font-size: 13px;
  transition: all var(--transition-fast);
}

.search-box input:focus {
  border-color: var(--primary-color);
  box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.1);
}

.btn-search {
  padding: 10px 20px;
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
  color: #fff;
  border-radius: 8px;
  font-size: 13px;
  font-weight: 500;
  box-shadow: 0 2px 8px rgba(99, 102, 241, 0.3);
}

.btn-search:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(99, 102, 241, 0.4);
}

.view-options {
  display: flex;
  gap: 20px;
}

.checkbox {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12px;
  color: var(--text-secondary);
  cursor: pointer;
  font-weight: 500;
}

.checkbox input {
  cursor: pointer;
  accent-color: var(--primary-color);
}

/* 日志查看器 */
.log-viewer {
  flex: 1;
  overflow: auto;
  font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
  font-size: 12px;
  line-height: 1.7;
  background: #fafbfc;
}

.empty-viewer {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  color: var(--text-muted);
}

.empty-icon {
  font-size: 56px;
  margin-bottom: 20px;
  opacity: 0.5;
}

.empty-text {
  font-size: 14px;
}

.loading-state {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 100%;
  color: var(--text-muted);
}

.log-content {
  padding: 10px 0;
}

.log-line {
  display: flex;
  padding: 4px 20px;
  white-space: pre-wrap;
  word-break: break-all;
  cursor: pointer;
  transition: all var(--transition-fast);
}

.log-line:hover {
  background: var(--bg-hover);
}

.log-line.highlight {
  background: var(--warning-bg);
}

.log-line.flash {
  animation: flash 1s ease;
}

@keyframes flash {
  0%, 100% { background: transparent; }
  50% { background: #fef08a; }
}

.line-num {
  width: 55px;
  color: #cbd5e1;
  text-align: right;
  margin-right: 16px;
  flex-shrink: 0;
  user-select: none;
  font-weight: 500;
}

.line-time {
  color: #94a3b8;
  margin-right: 16px;
  flex-shrink: 0;
  font-weight: 500;
}

.line-level {
  width: 55px;
  margin-right: 16px;
  flex-shrink: 0;
  font-weight: 700;
}

.line-text {
  color: var(--text-primary);
  flex: 1;
}

/* 只有 level 标签显示颜色，日志文字保持默认 */
.log-line.error .line-level {
  color: var(--danger-color);
}

.log-line.warn .line-level {
  color: var(--warning-color);
}

.log-line.info .line-level {
  color: var(--info-color);
}

.log-line.debug .line-level {
  color: #94a3b8;
}

/* 日志内容彩色样式 */
.log-text .log-module {
  color: #8b5cf6;  /* 紫色 */
  font-weight: 600;
}

.log-text .log-number {
  color: #06b6d4;  /* 青色 */
  font-weight: 600;
}

.log-text .log-status-arrived {
  color: #10b981;  /* 绿色 */
  font-weight: 600;
}

.log-text .log-status-moving {
  color: #f59e0b;  /* 橙色 */
  font-weight: 600;
}

.log-text .log-status-idle {
  color: #94a3b8;  /* 灰色 */
}

.log-text .log-status-up,
.log-text .log-status-fwd,
.log-text .log-status-on {
  color: #10b981;  /* 绿色 */
  font-weight: 600;
}

.log-text .log-status-down,
.log-text .log-status-rev,
.log-text .log-status-stop,
.log-text .log-status-off {
  color: #ef4444;  /* 红色 */
  font-weight: 600;
}

.load-more {
  padding: 20px;
  text-align: center;
}

.btn-load-more {
  padding: 12px 24px;
  background: var(--bg-primary);
  border: 2px solid var(--border-color);
  border-radius: 8px;
  font-size: 13px;
  color: var(--text-secondary);
  font-weight: 500;
  transition: all var(--transition-fast);
}

.btn-load-more:hover {
  background: var(--primary-color);
  border-color: var(--primary-color);
  color: #fff;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(99, 102, 241, 0.3);
}

/* 内容底部 */
.content-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 14px 20px;
  border-top: 1px solid var(--border-color);
  background: linear-gradient(180deg, #fafbfc 0%, #f8fafc 100%);
  font-size: 12px;
}

.footer-stats {
  color: var(--text-secondary);
  font-weight: 500;
}

.footer-actions {
  display: flex;
  gap: 10px;
}

.btn-footer {
  padding: 8px 16px;
  background: #fff;
  border: 2px solid var(--border-color);
  border-radius: 8px;
  font-size: 12px;
  color: var(--text-secondary);
  font-weight: 500;
  transition: all var(--transition-fast);
}

.btn-footer:hover:not(:disabled) {
  background: var(--primary-color);
  border-color: var(--primary-color);
  color: #fff;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(99, 102, 241, 0.3);
}

.btn-footer:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.btn-realtime {
  background: var(--info-bg);
  border-color: var(--info-color);
  color: var(--info-color);
}

.btn-realtime:hover {
  background: var(--info-color);
  color: #fff;
}

/* 响应式 */
@media (max-width: 1100px) {
  .logs-layout {
    grid-template-columns: 300px 1fr;
  }
}

@media (max-width: 900px) {
  .logs-layout {
    grid-template-columns: 1fr;
  }

  .sidebar {
    max-height: 400px;
  }
}

/* 移动端适配 */
@media (max-width: 768px) {
  .logs-view {
    height: auto;
    min-height: calc(100vh - 120px);
  }
  
  .page-title {
    font-size: 20px;
    margin-bottom: 12px;
    padding-left: 12px;
  }
  
  .page-title::before {
    height: 20px;
  }
  
  .logs-layout {
    grid-template-columns: 1fr;
    gap: 12px;
  }
  
  .sidebar {
    max-height: none;
    border-radius: 12px;
  }
  
  /* 筛选器横向排列 */
  .filter-section {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 8px;
    padding: 12px;
  }
  
  .filter-group {
    margin-bottom: 0;
  }
  
  .filter-group label {
    font-size: 11px;
    margin-bottom: 4px;
  }
  
  .filter-select {
    padding: 8px;
    font-size: 13px;
  }
  
  .btn-refresh,
  .btn-flush {
    grid-column: span 1;
    margin-top: 0;
    padding: 10px;
    font-size: 13px;
  }
  
  /* 文件列表 */
  .list-header {
    padding: 12px;
    font-size: 13px;
  }
  
  .date-header {
    padding: 10px 12px;
    font-size: 13px;
  }
  
  .file-item {
    padding: 10px 12px 10px 16px;
  }
  
  .file-icon {
    width: 28px;
    height: 28px;
    font-size: 14px;
  }
  
  .file-name {
    font-size: 13px;
  }
  
  .file-meta {
    font-size: 11px;
  }
  
  /* 内容区域 */
  .content-area {
    border-radius: 12px;
    min-height: 400px;
  }
  
  .content-header {
    padding: 12px;
  }
  
  .file-path {
    font-size: 11px;
    margin-bottom: 12px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  
  .content-actions {
    flex-direction: column;
    align-items: stretch;
    gap: 12px;
  }
  
  .search-box {
    width: 100%;
  }
  
  .search-box input {
    padding: 10px 12px;
    font-size: 14px;
  }
  
  .btn-search {
    padding: 10px 16px;
    font-size: 14px;
  }
  
  .view-options {
    justify-content: space-around;
    gap: 12px;
  }
  
  .checkbox {
    font-size: 13px;
  }
  
  /* 日志查看器 */
  .log-viewer {
    font-size: 11px;
    line-height: 1.5;
    min-height: 300px;
  }
  
  .empty-icon {
    font-size: 48px;
  }
  
  .log-line {
    padding: 6px 12px;
    flex-wrap: wrap;
    gap: 4px;
  }
  
  .line-num {
    width: 45px;
    margin-right: 8px;
    font-size: 10px;
  }
  
  .line-time {
    margin-right: 8px;
    font-size: 10px;
  }
  
  .line-level {
    width: 45px;
    margin-right: 8px;
    font-size: 10px;
  }
  
  .line-text {
    flex-basis: 100%;
    margin-top: 2px;
    padding-left: 53px;
  }
  
  /* 底部 */
  .content-footer {
    flex-direction: column;
    gap: 12px;
    padding: 12px;
    text-align: center;
  }
  
  .footer-stats {
    font-size: 12px;
  }
  
  .footer-actions {
    width: 100%;
    justify-content: center;
  }
  
  .btn-footer {
    flex: 1;
    padding: 10px 16px;
    font-size: 13px;
  }
}
</style>
