<template>
  <div class="log-stream-view">
    <PageHeader eyebrow="STREAM" title="实时日志">
      <template #actions>
        <Badge :variant="logStore.isConnected ? 'success' : 'danger'" dot>
          {{ logStore.isConnected ? '已连接' : '断开' }}
        </Badge>
        <Button variant="secondary" size="sm" @click="clearLogs">清空</Button>
        <Button variant="secondary" size="sm" @click="togglePause">
          {{ logStore.isPaused ? '继续' : '暂停' }}
        </Button>
        <Button variant="primary" size="sm" @click="reconnect" :disabled="logStore.isConnected">重连</Button>
      </template>
    </PageHeader>

    <div class="toolbar">
      <label class="checkbox-option">
        <input type="checkbox" v-model="logStore.autoScroll" />
        自动滚动
      </label>
      <span class="history-hint">首屏仅加载最新日志，历史按需分页加载</span>
      <div class="spacer"></div>
      <Button variant="secondary" size="sm" @click="loadOlderLogs" :disabled="loadingHistory || !hasOlderLogs">
        {{ loadingHistory ? '加载中...' : hasOlderLogs ? '加载更早日志' : '无更多历史' }}
      </Button>
    </div>

    <div class="log-container" ref="logContainer">
      <div v-if="logStore.logs.length === 0" class="empty-state">
        <Icon name="terminal" size="lg" />
        <span>等待日志输出...</span>
      </div>
      <div v-for="(log, index) in logStore.logs" :key="index" class="log-line" v-html="renderAnsi(log)"></div>
    </div>

    <div class="status-bar">
      <span>行数: {{ logStore.logCount }}</span>
      <span v-if="logStore.pendingCount > 0" class="pending-badge">待处理: {{ logStore.pendingCount }}</span>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, watch, nextTick } from 'vue'
import { useLogStreamStore } from '../stores/logStream'
import { useToastStore } from '../stores/toast'
import { Button, Badge, Icon, PageHeader } from '../components/ui'
import { getToken } from '../utils/auth'
import { apiFetch } from '../utils/api'
import { escapeHtml } from '../utils/logFormat'

const logStore = useLogStreamStore()
const toastStore = useToastStore()
const logContainer = ref<HTMLElement | null>(null)
const loadingHistory = ref(false)
const hasOlderLogs = ref(false)
const historyOffset = ref(0)

let ws: WebSocket | null = null
let reconnectTimer: ReturnType<typeof setTimeout> | null = null
let heartbeatTimer: ReturnType<typeof setInterval> | null = null
let reconnectAttempts = 0
let intentionallyClosed = false
const RECONNECT_BASE_MS = 1000
const RECONNECT_MAX_MS = 30000
const HISTORY_PAGE_SIZE = 200

const ansiToCss: Record<string, string> = {
  '\x1b[0m': '</span>',
  '\x1b[m': '</span>',
  '\x1b[30m': '<span class="ansi-black">',
  '\x1b[31m': '<span class="ansi-red">',
  '\x1b[32m': '<span class="ansi-green">',
  '\x1b[33m': '<span class="ansi-yellow">',
  '\x1b[34m': '<span class="ansi-blue">',
  '\x1b[35m': '<span class="ansi-magenta">',
  '\x1b[36m': '<span class="ansi-cyan">',
  '\x1b[37m': '<span class="ansi-white">',
  '\x1b[90m': '<span class="ansi-bright-black">',
  '\x1b[91m': '<span class="ansi-bright-red">',
  '\x1b[92m': '<span class="ansi-bright-green">',
  '\x1b[93m': '<span class="ansi-bright-yellow">',
  '\x1b[94m': '<span class="ansi-bright-blue">',
  '\x1b[95m': '<span class="ansi-bright-magenta">',
  '\x1b[96m': '<span class="ansi-bright-cyan">',
  '\x1b[97m': '<span class="ansi-bright-white">',
  '\x1b[1m': '<span class="ansi-bold">',
  '\x1b[2m': '<span class="ansi-dim">'
}

function renderAnsi(text: string) {
  if (!text) return ''
  let html = escapeHtml(text)
  for (const [ansi, css] of Object.entries(ansiToCss)) {
    html = html.split(ansi).join(css)
  }
  const openTags = (html.match(/<span class="ansi-/g) || []).length
  const closeTags = (html.match(/<\/span>/g) || []).length
  for (let i = 0; i < openTags - closeTags; i++) {
    html += '</span>'
  }
  return html
}

function scrollToTop() {
  if (logStore.autoScroll && logContainer.value) {
    logContainer.value.scrollTop = 0
  }
}

async function loadHistoryPage(reset = false) {
  if (loadingHistory.value) return
  loadingHistory.value = true

  try {
    const offset = reset ? 0 : historyOffset.value
    const response = await apiFetch(`/api/log-stream?lines=${HISTORY_PAGE_SIZE}&offset=${offset}`)
    const data = await response.json()
    const content = Array.isArray(data.content) ? data.content : []

    if (reset) {
      logStore.replaceLogs(content)
      historyOffset.value = content.length
      nextTick(() => scrollToTop())
    } else {
      logStore.appendOlderLogs(content)
      historyOffset.value += content.length
    }

    hasOlderLogs.value = Boolean(data.has_more)
  } catch (error) {
    // 历史加载失败时复位分页游标，避免下一次“加载更早日志”基于错误偏移继续请求
    console.error('Failed to load log history:', error)
    if (reset) {
      logStore.replaceLogs([])
      historyOffset.value = 0
      hasOlderLogs.value = false
    }
  } finally {
    loadingHistory.value = false
  }
}

async function loadOlderLogs() {
  if (!hasOlderLogs.value) return
  await loadHistoryPage(false)
}

function connect() {
  if (ws?.readyState === WebSocket.OPEN || ws?.readyState === WebSocket.CONNECTING) return
  if (heartbeatTimer) {
    clearInterval(heartbeatTimer)
    heartbeatTimer = null
  }
  intentionallyClosed = false

  const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
  const token = getToken()
  const params = new URLSearchParams()
  params.set('history_limit', '0')
  if (token) {
    params.set('token', token)
  }
  const qs = `?${params.toString()}`
  const wsUrl = `${protocol}//${window.location.host}/ws/logs${qs}`
  ws = new WebSocket(wsUrl)

  ws.onopen = () => {
    logStore.setConnected(true)
    logStore.setPendingCount(0)
    reconnectAttempts = 0
    heartbeatTimer = setInterval(() => {
      if (ws?.readyState === WebSocket.OPEN) ws.send('ping')
    }, 30000)
  }

  ws.onmessage = (event) => {
    if (event.data === 'pong') return
    logStore.addLog(event.data)
    nextTick(() => scrollToTop())
  }

  ws.onclose = (event) => {
    logStore.setConnected(false)
    if (heartbeatTimer) {
      clearInterval(heartbeatTimer)
      heartbeatTimer = null
    }
    if (intentionallyClosed) return
    // 1008 = 后端策略关闭（token 无效/缺失）：重连只会再次被拒，停止重试
    if (event.code === 1008) {
      toastStore.error('日志连接被拒绝', '认证失败，请重新输入访问 token 后手动重连')
      return
    }
    const delay = Math.min(RECONNECT_BASE_MS * 2 ** reconnectAttempts, RECONNECT_MAX_MS)
    reconnectAttempts += 1
    if (reconnectTimer) clearTimeout(reconnectTimer)
    reconnectTimer = setTimeout(() => {
      if (!logStore.isConnected) connect()
    }, delay)
  }

  ws.onerror = () => {}
}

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

async function reconnect() {
  disconnect()
  await loadHistoryPage(true)
  connect()
}
function clearLogs() {
  logStore.clearLogs()
  historyOffset.value = 0
  hasOlderLogs.value = false
}
function togglePause() {
  logStore.togglePause()
}

watch(
  () => logStore.isPaused,
  (paused) => {
    if (!paused && logStore.pendingCount > 0) {
      logStore.setPendingCount(0)
      nextTick(() => scrollToTop())
    }
  }
)

onMounted(async () => {
  await loadHistoryPage(true)
  connect()
})

onUnmounted(() => {
  disconnect()
})
</script>

<style scoped lang="scss">
@use '../styles/design-system.scss' as *;
@use '../styles/mixins-v2.scss' as *;

.log-stream-view {
  @include page-container;
  gap: var(--space-3);
  height: calc(100vh - var(--nav-height) - var(--status-bar-height) - var(--space-6));
}

.toolbar {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  padding: var(--space-2) 0;
}

.history-hint {
  color: var(--text-tertiary);
  font-size: var(--text-xs);
}

.checkbox-option {
  @include checkbox-option-row;
}

.spacer {
  @include flex-spacer;
}

.log-container {
  flex: 1;
  overflow-y: auto;
  padding: var(--space-4);
  background: var(--bg-primary);
  border: 1px solid var(--separator);
  border-radius: var(--radius-md);
  font-family: var(--font-mono);
  font-size: var(--text-sm);
  line-height: 1.6;
  @include scrollbar-thin;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  gap: var(--space-2);
  color: var(--text-tertiary);
  font-family: var(--font-family);
  font-size: var(--text-sm);
}

.log-line {
  white-space: pre-wrap;
  word-break: break-all;
  padding: 1px 0;
  color: var(--text-primary);
}

.status-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: var(--space-2) 0;
  color: var(--text-tertiary);
  font-size: var(--text-xs);
  flex-shrink: 0;
}

.pending-badge {
  padding: 2px 10px;
  border-radius: var(--radius-sm);
  background: var(--warning);
  color: var(--text-inverse);
  font-weight: var(--weight-semibold);
}

:deep(.ansi-black) {
  /* 终端“黑”需随主题取色，暗色背景下 #333 不可见 */
  color: var(--text-secondary);
}
:deep(.ansi-red) {
  color: var(--danger);
}
:deep(.ansi-green) {
  color: var(--success);
}
:deep(.ansi-yellow) {
  color: var(--warning);
}
:deep(.ansi-blue) {
  color: var(--accent-blue);
}
:deep(.ansi-magenta) {
  color: var(--ansi-magenta);
}
:deep(.ansi-cyan) {
  color: var(--ansi-cyan);
}
:deep(.ansi-white) {
  color: var(--text-primary);
}
:deep(.ansi-bright-black) {
  color: var(--text-tertiary);
}
:deep(.ansi-bright-red) {
  color: var(--danger-hover);
}
:deep(.ansi-bright-green) {
  color: var(--success);
}
:deep(.ansi-bright-yellow) {
  color: var(--warning);
}
:deep(.ansi-bright-blue) {
  color: var(--accent-blue);
}
:deep(.ansi-bright-magenta) {
  color: var(--ansi-bright-magenta);
}
:deep(.ansi-bright-cyan) {
  color: var(--ansi-bright-cyan);
}
:deep(.ansi-bright-white) {
  /* 亮白走主题前景色，浅色主题下 #f8fafc 不可见 */
  color: var(--text-primary);
}
:deep(.ansi-bold) {
  font-weight: var(--weight-bold);
}
:deep(.ansi-dim) {
  opacity: 0.6;
}

@include mobile {
  .log-container {
    padding: var(--space-3);
  }
}
</style>
