<template>
  <div class="log-stream-view">
    <!-- 顶部工具栏 -->
    <div class="toolbar">
      <div class="toolbar-left">
        <h2>后端日志实时流</h2>
        <span class="status-badge" :class="{ connected: logStore.isConnected }">
          {{ logStore.isConnected ? '已连接' : '断开' }}
        </span>
      </div>
      <div class="toolbar-right">
        <button class="btn btn-secondary" @click="clearLogs" title="清空">
          <Icon name="trash" size="sm" /> 清空
        </button>
        <button class="btn btn-secondary" @click="togglePause" :title="logStore.isPaused ? '继续' : '暂停'">
          <Icon :name="logStore.isPaused ? 'play' : 'pause'" size="sm" /> {{ logStore.isPaused ? '继续' : '暂停' }}
        </button>
        <button class="btn btn-primary" @click="reconnect" :disabled="logStore.isConnected" title="重新连接">
          <Icon name="power" size="sm" /> 重连
        </button>
        <div class="autoscroll-toggle">
          <label>
            <input type="checkbox" v-model="logStore.autoScroll" />
            自动滚动
          </label>
        </div>
      </div>
    </div>

    <!-- 日志显示区域 -->
    <div class="log-container" ref="logContainer">
      <div v-if="logStore.logs.length === 0" class="empty-state">
        <Icon name="terminal" size="lg" />
        <span class="empty-text">等待日志输出...</span>
      </div>
      <div 
        v-for="(log, index) in logStore.logs" 
        :key="index"
        class="log-line"
        v-html="renderAnsi(log)"
      ></div>
    </div>

    <!-- 底部统计 -->
    <div class="status-bar">
      <span>行数: {{ logStore.logCount }}</span>
      <span v-if="logStore.pendingCount > 0" class="pending-badge">待处理: {{ logStore.pendingCount }}</span>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch, nextTick } from 'vue'
import { useLogStreamStore } from '../stores/logStream'
import { Icon } from '../components/ui'

// Store
const logStore = useLogStreamStore()

// 本地状态
const logContainer = ref(null)

// WebSocket
let ws = null
let reconnectTimer = null
let heartbeatTimer = null
let reconnectAttempts = 0
let intentionallyClosed = false
const RECONNECT_BASE_MS = 1000
const RECONNECT_MAX_MS = 30000

// ANSI 颜色代码映射到 CSS 类
const ansiToCss = {
  // 重置
  '\x1b[0m': '</span>',
  '\x1b[m': '</span>',
  
  // 颜色
  '\x1b[30m': '<span class="ansi-black">',
  '\x1b[31m': '<span class="ansi-red">',
  '\x1b[32m': '<span class="ansi-green">',
  '\x1b[33m': '<span class="ansi-yellow">',
  '\x1b[34m': '<span class="ansi-blue">',
  '\x1b[35m': '<span class="ansi-magenta">',
  '\x1b[36m': '<span class="ansi-cyan">',
  '\x1b[37m': '<span class="ansi-white">',
  
  // 亮色
  '\x1b[90m': '<span class="ansi-bright-black">',
  '\x1b[91m': '<span class="ansi-bright-red">',
  '\x1b[92m': '<span class="ansi-bright-green">',
  '\x1b[93m': '<span class="ansi-bright-yellow">',
  '\x1b[94m': '<span class="ansi-bright-blue">',
  '\x1b[95m': '<span class="ansi-bright-magenta">',
  '\x1b[96m': '<span class="ansi-bright-cyan">',
  '\x1b[97m': '<span class="ansi-bright-white">',
  
  // 样式
  '\x1b[1m': '<span class="ansi-bold">',
  '\x1b[2m': '<span class="ansi-dim">',
}

// 将 ANSI 转义序列转换为 HTML
function renderAnsi(text) {
  if (!text) return ''
  
  // 转义 HTML 特殊字符
  let html = text
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
  
  // 转换 ANSI 代码
  for (const [ansi, css] of Object.entries(ansiToCss)) {
    html = html.split(ansi).join(css)
  }
  
  // 处理未关闭的标签
  const openTags = (html.match(/<span class="ansi-/g) || []).length
  const closeTags = (html.match(/<\/span>/g) || []).length
  for (let i = 0; i < openTags - closeTags; i++) {
    html += '</span>'
  }
  
  return html
}

// 滚动到顶部（因为日志是倒序显示的）
function scrollToTop() {
  if (logStore.autoScroll && logContainer.value) {
    logContainer.value.scrollTop = 0
  }
}

// 连接 WebSocket
function connect() {
  // Avoid stacking sockets when re-entering connect() before previous attempt resolved
  if (ws?.readyState === WebSocket.OPEN || ws?.readyState === WebSocket.CONNECTING) {
    return
  }
  // Defensively clear any orphan heartbeat from a previous session — onclose
  // may not have fired (network drop, browser tab throttle).
  if (heartbeatTimer) {
    clearInterval(heartbeatTimer)
    heartbeatTimer = null
  }
  intentionallyClosed = false

  const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
  const wsUrl = `${protocol}//${window.location.host}/ws/logs`

  ws = new WebSocket(wsUrl)

  ws.onopen = () => {
    logStore.setConnected(true)
    logStore.setPendingCount(0)
    reconnectAttempts = 0
    heartbeatTimer = setInterval(() => {
      if (ws?.readyState === WebSocket.OPEN) {
        ws.send('ping')
      }
    }, 30000)
  }

  ws.onmessage = (event) => {
    if (event.data === 'pong') return

    logStore.addLog(event.data)

    nextTick(() => {
      scrollToTop()
    })
  }

  ws.onclose = () => {
    logStore.setConnected(false)
    if (heartbeatTimer) {
      clearInterval(heartbeatTimer)
      heartbeatTimer = null
    }
    if (intentionallyClosed) {
      return
    }
    // Exponential backoff: 1s, 2s, 4s, 8s, 16s, 30s (capped)
    const delay = Math.min(
      RECONNECT_BASE_MS * 2 ** reconnectAttempts,
      RECONNECT_MAX_MS,
    )
    reconnectAttempts += 1
    if (reconnectTimer) clearTimeout(reconnectTimer)
    reconnectTimer = setTimeout(() => {
      if (!logStore.isConnected) {
        connect()
      }
    }, delay)
  }

  ws.onerror = (error) => {
    console.error('Log stream WebSocket error:', error)
  }
}

// 断开连接
function disconnect() {
  intentionallyClosed = true
  if (heartbeatTimer) {
    clearInterval(heartbeatTimer)
    heartbeatTimer = null
  }
  if (reconnectTimer) {
    clearTimeout(reconnectTimer)
    reconnectTimer = null
  }
  reconnectAttempts = 0
  if (ws) {
    ws.close()
    ws = null
  }
}

// 重新连接
function reconnect() {
  disconnect()
  logStore.clearLogs()
  connect()
}

// 清空日志
function clearLogs() {
  logStore.clearLogs()
}

// 暂停/继续
function togglePause() {
  logStore.togglePause()
}

// 监听暂停状态变化
watch(() => logStore.isPaused, (paused) => {
  if (!paused && logStore.pendingCount > 0) {
    // 恢复时清除待处理计数
    logStore.setPendingCount(0)
    nextTick(() => {
      scrollToTop()
    })
  }
})

onMounted(() => {
  // 更新最后访问时间
  logStore.updateLastVisitTime()
  
  // 连接 WebSocket
  connect()
  
  // 如果有现有日志且开启了自动滚动，滚动到顶部
  if (logStore.logs.length > 0 && logStore.autoScroll) {
    nextTick(() => {
      scrollToTop()
    })
  }
})

onUnmounted(() => {
  disconnect()
})
</script>

<style scoped>
.log-stream-view {
  display: flex;
  flex-direction: column;
  height: calc(100vh - 140px);
  background: var(--bg-primary);
  border: 1px solid var(--separator);
  border-radius: 12px;
  overflow: hidden;
}

/* 工具栏 */
.toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 16px;
  background: var(--bg-secondary);
  border-bottom: 1px solid var(--separator);
}

.toolbar-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.toolbar-left h2 {
  margin: 0;
  font-size: 16px;
  color: var(--text-primary);
}

.status-badge {
  padding: 4px 10px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 500;
  background: var(--danger);
  color: white;
}

.status-badge.connected {
  background: var(--success);
}

.toolbar-right {
  display: flex;
  align-items: center;
  gap: 8px;
}

.btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 14px;
  border: none;
  border-radius: 6px;
  font-size: 13px;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-primary {
  background: var(--accent);
  color: white;
}

.btn-primary:hover:not(:disabled) {
  background: var(--accent-active);
}

.btn-primary:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.btn-secondary {
  background: var(--bg-tertiary);
  color: var(--text-primary);
}

.btn-secondary:hover {
  background: var(--bg-hover);
}

.icon {
  font-size: 14px;
}

.autoscroll-toggle {
  display: flex;
  align-items: center;
  margin-left: 8px;
  padding-left: 12px;
  border-left: 1px solid var(--separator);
}

.autoscroll-toggle label {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  color: var(--text-tertiary);
  cursor: pointer;
}

.autoscroll-toggle input[type="checkbox"] {
  cursor: pointer;
}

/* 日志容器 */
.log-container {
  flex: 1;
  overflow-y: auto;
  padding: 12px 16px;
  font-family: var(--font-mono);
  font-size: 13px;
  line-height: 1.6;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  color: var(--text-tertiary);
}

.empty-icon {
  font-size: 48px;
  margin-bottom: 12px;
}

.empty-text {
  font-size: 14px;
}

.log-line {
  white-space: pre-wrap;
  word-break: break-all;
  padding: 2px 0;
  color: var(--text-primary);
}

.log-end {
  height: 1px;
}

/* 状态栏 */
.status-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 8px 16px;
  background: var(--bg-secondary);
  border-top: 1px solid var(--separator);
  font-size: 12px;
  color: var(--text-tertiary);
}

.pending-badge {
  padding: 2px 8px;
  border-radius: 10px;
  background: var(--warning);
  color: white;
}

/* ANSI 颜色样式 */
:deep(.ansi-black) { color: #000000; }
:deep(.ansi-red) { color: #cd3131; }
:deep(.ansi-green) { color: #0dbc79; }
:deep(.ansi-yellow) { color: var(--accent); }
:deep(.ansi-blue) { color: #2472c8; }
:deep(.ansi-magenta) { color: #bc3fbc; }
:deep(.ansi-cyan) { color: #11a8cd; }
:deep(.ansi-white) { color: var(--text-primary); }

:deep(.ansi-bright-black) { color: #666666; }
:deep(.ansi-bright-red) { color: #f14c4c; }
:deep(.ansi-bright-green) { color: #23d18b; }
:deep(.ansi-bright-yellow) { color: var(--accent-hover); }
:deep(.ansi-bright-blue) { color: #3b8eea; }
:deep(.ansi-bright-magenta) { color: #d670d6; }
:deep(.ansi-bright-cyan) { color: #29b8db; }
:deep(.ansi-bright-white) { color: #ffffff; }

:deep(.ansi-bold) { font-weight: bold; }
:deep(.ansi-dim) { opacity: 0.6; }

/* 移动端适配 */
@media (max-width: 768px) {
  .log-stream-view {
    border-radius: 0;
    height: calc(100vh - 120px);
  }
  
  .toolbar {
    flex-direction: column;
    align-items: stretch;
    gap: 12px;
    padding: 12px;
  }
  
  .toolbar-left {
    justify-content: space-between;
  }
  
  .toolbar-left h2 {
    font-size: 15px;
    font-weight: 600;
  }
  
  .toolbar-right {
    flex-wrap: wrap;
    gap: 8px;
  }
  
  .btn {
    flex: 1;
    min-width: 70px;
    padding: 10px 12px;
    font-size: 13px;
    justify-content: center;
    min-height: 40px;
  }
  
  .btn .icon {
    font-size: 16px;
  }
  
  .autoscroll-toggle {
    margin-left: 0;
    padding-left: 0;
    border-left: none;
    flex-basis: 100%;
    justify-content: center;
    padding-top: 8px;
    border-top: 1px solid var(--separator);
  }
  
  .log-container {
    padding: 8px 12px;
    font-size: 12px;
    line-height: 1.5;
  }
  
  .status-bar {
    padding: 8px 12px;
    font-size: 11px;
  }
}

/* 小屏手机 */
@media (max-width: 480px) {
  .toolbar {
    padding: 10px;
    gap: 10px;
  }
  
  .toolbar-left h2 {
    font-size: 14px;
  }
  
  .status-badge {
    font-size: 11px;
    padding: 3px 8px;
  }
  
  .btn {
    padding: 8px 10px;
    font-size: 12px;
    min-height: 38px;
  }
  
  .btn .icon {
    font-size: 14px;
  }
  
  .log-container {
    padding: 6px 10px;
    font-size: 11px;
  }
}

/* 滚动条 */
.log-container::-webkit-scrollbar {
  width: 10px;
}

.log-container::-webkit-scrollbar-track {
  background: var(--bg-primary);
  border: 1px solid var(--separator);
}

.log-container::-webkit-scrollbar-thumb {
  background: var(--bg-hover);
  border-radius: 5px;
}

.log-container::-webkit-scrollbar-thumb:hover {
  background: var(--bg-hover);
}
</style>
