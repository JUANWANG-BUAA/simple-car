<template>
  <div class="logs-view">
    <h2 class="page-title">📜 日志查看</h2>
    
    <div class="logs-layout">
      <!-- 顶部文件选择栏 -->
      <div class="file-selector-bar">
        <div class="selector-group">
          <label>会话:</label>
          <select v-model="selectedSession" @change="onSessionChange">
            <option value="">选择会话...</option>
            <option v-for="session in sessions" :key="session" :value="session">
              {{ session }}
            </option>
          </select>
        </div>
        
        <div class="selector-group">
          <label>模块:</label>
          <select v-model="selectedModule" @change="onModuleChange" :disabled="!selectedSession">
            <option value="">选择模块...</option>
            <option v-for="mod in availableModules" :key="mod" :value="mod">
              {{ mod }}
            </option>
          </select>
        </div>
        
        <div class="selector-group">
          <label>日志类型:</label>
          <select v-model="selectedFile" @change="onFileChange" :disabled="!selectedModule">
            <option value="">选择文件...</option>
            <option v-for="file in availableFiles" :key="file.path" :value="file">
              {{ file.file }} ({{ formatSize(file.size) }})
            </option>
          </select>
        </div>
        
        <div class="selector-actions">
          <button class="btn-icon" @click="fetchLogFiles" title="刷新">🔄</button>
          <button class="btn-icon" @click="restoreLastSelection" title="恢复上次选择" :disabled="!logsStore.lastSession">📌</button>
          <label class="auto-refresh">
            <input type="checkbox" v-model="autoRefresh" />
            自动刷新
          </label>
          <button class="btn-download" :disabled="!currentFile" @click="downloadFile">
            ⬇️ 下载
          </button>
        </div>
      </div>
      
      <!-- 缓存提示 -->
      <div v-if="logsStore.lastSession && !selectedSession" class="cache-hint">
        <span>💡 上次查看: {{ logsStore.lastSession }} / {{ logsStore.lastModule }} / {{ logsStore.lastFilePath?.split('/').pop() }}</span>
        <button class="btn-restore" @click="restoreLastSelection">恢复查看</button>
      </div>
      
      <!-- 内容区 -->
      <div class="content-area">
        <!-- 文件日志 -->
        <div class="file-log-panel">
          <div class="panel-header">
            <h3>{{ currentFile ? `${currentFile.module}/${currentFile.file}` : '文件日志' }}</h3>
            <span v-if="logLines.length > 0" class="line-count">{{ logLines.length }} 行</span>
          </div>
          <div class="log-content" ref="logContainer">
            <div v-if="loading" class="loading">加载中...</div>
            <div v-else-if="!currentFile" class="empty">
              <div v-if="logsStore.lastSession">
                <p>请从上方选择日志文件</p>
                <button class="btn-restore-inline" @click="restoreLastSelection">
                  恢复上次: {{ logsStore.lastSession }}
                </button>
              </div>
              <p v-else>请从上方选择日志文件</p>
            </div>
            <div v-else-if="logLines.length === 0" class="empty">文件为空</div>
            <div v-else class="log-lines">
              <div 
                v-for="(line, i) in logLines" 
                :key="i"
                class="log-line"
                :class="getLineClass(line)"
              >
                <span class="line-num">{{ i + 1 }}</span>
                <span class="line-content">{{ line }}</span>
              </div>
            </div>
          </div>
        </div>
        
        <!-- 实时日志 -->
        <div class="realtime-panel">
          <div class="panel-header">
            <h3>实时日志</h3>
            <button class="btn-clear" @click="clearRealtimeLogs">清空</button>
          </div>
          <div class="realtime-logs" ref="realtimeContainer">
            <div 
              v-for="(log, i) in realtimeLogs" 
              :key="i"
              class="log-line"
              :class="log.level"
            >
              <span class="log-time">{{ log.time }}</span>
              <span class="log-message">{{ log.message }}</span>
            </div>
            <div v-if="realtimeLogs.length === 0" class="log-empty">
              等待日志...
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch, nextTick } from 'vue'
import { useHardwareStore } from '../stores/hardware'
import { useLogsStore } from '../stores/logs'

const hardware = useHardwareStore()
const logsStore = useLogsStore()

// 状态
const loading = ref(false)
const logFiles = ref([])
const selectedSession = ref('')
const selectedModule = ref('')
const selectedFile = ref('')
const currentFile = ref(null)
const logLines = ref([])
const autoRefresh = ref(false)
const autoRefreshInterval = ref(null)
const logContainer = ref(null)
const realtimeContainer = ref(null)
const isRestoring = ref(false)

// 计算属性 - 按session分组
const sessions = computed(() => {
  const set = new Set(logFiles.value.map(f => f.session))
  return Array.from(set).sort().reverse()
})

const availableModules = computed(() => {
  if (!selectedSession.value) return []
  const set = new Set(
    logFiles.value
      .filter(f => f.session === selectedSession.value)
      .map(f => f.module)
  )
  return Array.from(set).sort()
})

const availableFiles = computed(() => {
  if (!selectedSession.value || !selectedModule.value) return []
  return logFiles.value.filter(
    f => f.session === selectedSession.value && f.module === selectedModule.value
  )
})

const realtimeLogs = computed(() => hardware.logs.slice(-50))

// 自动滚动实时日志
watch(() => hardware.logs.length, () => {
  nextTick(() => {
    if (realtimeContainer.value) {
      realtimeContainer.value.scrollTop = realtimeContainer.value.scrollHeight
    }
  })
})

onMounted(() => {
  fetchLogFiles().then(() => {
    // 如果有缓存的选择，自动恢复
    if (logsStore.lastSession && logsStore.lastModule && logsStore.lastFilePath) {
      restoreLastSelection()
    }
  })
})

onUnmounted(() => {
  if (autoRefreshInterval.value) {
    clearInterval(autoRefreshInterval.value)
  }
})

watch(autoRefresh, (val) => {
  if (val && currentFile.value) {
    autoRefreshInterval.value = setInterval(() => {
      loadFileContent(currentFile.value)
    }, 3000)
  } else {
    if (autoRefreshInterval.value) {
      clearInterval(autoRefreshInterval.value)
      autoRefreshInterval.value = null
    }
  }
})

async function fetchLogFiles() {
  try {
    const res = await fetch('/api/logs')
    if (!res.ok) throw new Error('Failed to fetch')
    logFiles.value = await res.json()
  } catch (e) {
    console.error('Failed to fetch log files:', e)
  }
}

function onSessionChange() {
  selectedModule.value = ''
  selectedFile.value = ''
  currentFile.value = null
  logLines.value = []
}

function onModuleChange() {
  selectedFile.value = ''
  currentFile.value = null
  logLines.value = []
}

async function onFileChange() {
  if (!selectedFile.value) {
    currentFile.value = null
    logLines.value = []
    return
  }
  currentFile.value = selectedFile.value
  await loadFileContent(selectedFile.value)
  
  // 保存选择到缓存
  logsStore.saveSelection(
    selectedSession.value,
    selectedModule.value,
    selectedFile.value.path
  )
}

async function restoreLastSelection() {
  const { session, module, filePath } = logsStore.getSelection()
  if (!session || !module || !filePath) return
  
  isRestoring.value = true
  
  // 先刷新文件列表确保有最新数据
  await fetchLogFiles()
  
  // 检查缓存的会话是否存在
  if (!sessions.value.includes(session)) {
    console.warn('Cached session not found:', session)
    isRestoring.value = false
    return
  }
  
  // 设置会话
  selectedSession.value = session
  
  // 检查缓存的模块是否存在
  const modules = availableModules.value
  if (!modules.includes(module)) {
    console.warn('Cached module not found:', module)
    isRestoring.value = false
    return
  }
  
  // 设置模块
  selectedModule.value = module
  
  // 查找文件
  const files = availableFiles.value
  const file = files.find(f => f.path === filePath)
  
  if (file) {
    selectedFile.value = file
    currentFile.value = file
    await loadFileContent(file)
  } else {
    // 如果精确路径没找到，选择该模块下的第一个文件
    if (files.length > 0) {
      selectedFile.value = files[0]
      currentFile.value = files[0]
      await loadFileContent(files[0])
      // 更新缓存
      logsStore.saveSelection(session, module, files[0].path)
    }
  }
  
  isRestoring.value = false
}

async function loadFileContent(file) {
  loading.value = true
  try {
    const encodedPath = encodeURIComponent(file.path)
    const res = await fetch(`/api/logs/${encodedPath}?lines=500`)
    if (!res.ok) throw new Error('Failed to load')
    const data = await res.json()
    logLines.value = data.content || []
    nextTick(() => {
      if (logContainer.value) {
        logContainer.value.scrollTop = logContainer.value.scrollHeight
      }
    })
  } catch (e) {
    console.error('Failed to load log file:', e)
    logLines.value = ['Error loading file: ' + e.message]
  } finally {
    loading.value = false
  }
}

function getLineClass(line) {
  const upper = line.toUpperCase()
  if (upper.includes('ERROR') || upper.includes('ERR') || upper.includes('FAIL')) return 'error'
  if (upper.includes('WARN')) return 'warn'
  if (upper.includes('INFO')) return 'info'
  return ''
}

function formatSize(bytes) {
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB'
  return (bytes / (1024 * 1024)).toFixed(1) + ' MB'
}

function downloadFile() {
  if (!currentFile.value || logLines.value.length === 0) return
  const content = logLines.value.join('\n')
  const blob = new Blob([content], { type: 'text/plain' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = currentFile.value.file
  a.click()
  URL.revokeObjectURL(url)
}

function clearRealtimeLogs() {
  hardware.clearLogs()
}
</script>

<style scoped>
.logs-view {
  padding: 20px;
  height: 100%;
  display: flex;
  flex-direction: column;
}

.page-title {
  margin: 0 0 20px 0;
  font-size: 24px;
  font-weight: 600;
  color: #e0e6ed;
  flex-shrink: 0;
}

.logs-layout {
  display: flex;
  flex-direction: column;
  gap: 15px;
  flex: 1;
  min-height: 0;
}

/* 顶部选择栏 */
.file-selector-bar {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 15px 20px;
  background: linear-gradient(135deg, #1a2332 0%, #0f1419 100%);
  border-radius: 12px;
  border: 1px solid #2a3441;
  flex-wrap: wrap;
}

.selector-group {
  display: flex;
  align-items: center;
  gap: 8px;
}

.selector-group label {
  font-size: 13px;
  color: #8899a6;
  white-space: nowrap;
}

.selector-group select {
  padding: 8px 12px;
  background: #0a0e17;
  border: 1px solid #2a3441;
  border-radius: 6px;
  color: #e0e6ed;
  font-size: 13px;
  min-width: 120px;
  max-width: 200px;
}

.selector-group select:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.selector-actions {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-left: auto;
}

.btn-icon {
  padding: 8px 12px;
  background: #2a3441;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 14px;
  transition: background 0.2s;
}

.btn-icon:hover:not(:disabled) {
  background: #3a4451;
}

.btn-icon:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.auto-refresh {
  display: flex;
  align-items: center;
  gap: 5px;
  font-size: 13px;
  color: #8899a6;
  cursor: pointer;
}

.auto-refresh input {
  cursor: pointer;
}

.btn-download {
  padding: 8px 16px;
  background: linear-gradient(135deg, #00d4ff, #0099cc);
  border: none;
  border-radius: 6px;
  color: #fff;
  font-size: 13px;
  cursor: pointer;
  transition: opacity 0.2s;
}

.btn-download:hover:not(:disabled) {
  opacity: 0.9;
}

.btn-download:disabled {
  background: #2a3441;
  cursor: not-allowed;
}

/* 缓存提示 */
.cache-hint {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 20px;
  background: linear-gradient(135deg, #1a3a5c 0%, #0f1419 100%);
  border-radius: 8px;
  border: 1px solid #00d4ff40;
  font-size: 14px;
  color: #00d4ff;
}

.btn-restore {
  padding: 6px 16px;
  background: #00d4ff;
  border: none;
  border-radius: 4px;
  color: #0a0e17;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: opacity 0.2s;
}

.btn-restore:hover {
  opacity: 0.9;
}

.btn-restore-inline {
  margin-top: 10px;
  padding: 8px 16px;
  background: #00d4ff20;
  border: 1px solid #00d4ff;
  border-radius: 4px;
  color: #00d4ff;
  font-size: 13px;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-restore-inline:hover {
  background: #00d4ff40;
}

/* 内容区 */
.content-area {
  display: flex;
  flex-direction: column;
  gap: 15px;
  flex: 1;
  min-height: 0;
}

/* 文件日志面板 */
.file-log-panel {
  flex: 1;
  background: linear-gradient(135deg, #1a2332 0%, #0f1419 100%);
  border-radius: 12px;
  border: 1px solid #2a3441;
  display: flex;
  flex-direction: column;
  min-height: 0;
}

.panel-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 15px;
  border-bottom: 1px solid #2a3441;
  flex-shrink: 0;
}

.panel-header h3 {
  margin: 0;
  font-size: 14px;
  font-weight: 600;
}

.line-count {
  font-size: 12px;
  color: #8899a6;
}

.log-content {
  flex: 1;
  overflow-y: auto;
  padding: 15px;
  font-family: 'Consolas', monospace;
  font-size: 13px;
  background: #0a0e17;
  border-radius: 0 0 12px 12px;
}

.loading, .empty {
  text-align: center;
  padding: 60px;
  color: #8899a6;
}

.log-lines {
  display: flex;
  flex-direction: column;
}

.log-line {
  display: flex;
  gap: 10px;
  padding: 2px 0;
  border-bottom: 1px solid #1a2332;
}

.line-num {
  color: #8899a6;
  min-width: 50px;
  text-align: right;
  user-select: none;
  flex-shrink: 0;
}

.line-content {
  flex: 1;
  word-break: break-all;
  color: #e0e6ed;
}

.log-line.error .line-content { color: #ff4444; }
.log-line.warn .line-content { color: #ffaa00; }
.log-line.info .line-content { color: #00d4ff; }

/* 实时日志面板 */
.realtime-panel {
  height: 180px;
  background: linear-gradient(135deg, #1a2332 0%, #0f1419 100%);
  border-radius: 12px;
  border: 1px solid #2a3441;
  display: flex;
  flex-direction: column;
  flex-shrink: 0;
}

.btn-clear {
  padding: 4px 12px;
  background: #2a3441;
  border: none;
  border-radius: 4px;
  color: #e0e6ed;
  font-size: 12px;
  cursor: pointer;
  transition: background 0.2s;
}

.btn-clear:hover {
  background: #3a4451;
}

.realtime-logs {
  flex: 1;
  overflow-y: auto;
  padding: 10px 15px;
  font-family: 'Consolas', monospace;
  font-size: 12px;
  background: #0a0e17;
  border-radius: 0 0 12px 12px;
}

.realtime-logs .log-line {
  display: flex;
  gap: 10px;
  padding: 2px 0;
  border-bottom: none;
}

.log-time {
  color: #8899a6;
  flex-shrink: 0;
}

.log-message {
  word-break: break-all;
}

.realtime-logs .log-line.error { color: #ff4444; }
.realtime-logs .log-line.warn { color: #ffaa00; }
.realtime-logs .log-line.info { color: #00d4ff; }

.log-empty {
  text-align: center;
  padding: 40px;
  color: #8899a6;
}
</style>
