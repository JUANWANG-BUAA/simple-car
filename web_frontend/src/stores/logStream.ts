import { defineStore } from 'pinia'
import { computed, ref } from 'vue'

const MAX_LOGS = 5000
const KEEP_LOGS = 4000
// 暂停期间的缓冲上限，超出丢弃最旧条目，防止长时间暂停撑爆内存
const MAX_BUFFERED = 2000

function trimNewestFirst(logs: string[]) {
  if (logs.length <= MAX_LOGS) return logs
  return logs.slice(0, KEEP_LOGS)
}

export const useLogStreamStore = defineStore('logStream', () => {
  const logs = ref<string[]>([])
  const isConnected = ref(false)
  const isPaused = ref(false)
  const autoScroll = ref(true)
  const pendingCount = ref(0)
  // 暂停期间缓存新日志（最新在前），恢复时补回，不再静默丢弃
  const bufferedLogs = ref<string[]>([])

  const logCount = computed(() => logs.value.length)

  function bufferWhilePaused(newLogs: string[]) {
    bufferedLogs.value = [...newLogs, ...bufferedLogs.value].slice(0, MAX_BUFFERED)
    pendingCount.value = bufferedLogs.value.length
  }

  function addLog(log: string) {
    if (isPaused.value) {
      bufferWhilePaused([log])
      return
    }
    logs.value = trimNewestFirst([log, ...logs.value])
  }

  function appendOlderLogs(olderLogs: string[]) {
    if (olderLogs.length === 0) return
    logs.value = trimNewestFirst([...logs.value, ...olderLogs])
  }

  function replaceLogs(newLogs: string[]) {
    logs.value = trimNewestFirst([...newLogs])
  }

  function clearLogs() {
    logs.value = []
    bufferedLogs.value = []
    pendingCount.value = 0
  }

  function setConnected(connected: boolean) {
    isConnected.value = connected
  }

  function setPaused(paused: boolean) {
    isPaused.value = paused
    if (!paused) {
      // 恢复时把暂停期间缓存的日志补回列表头部
      if (bufferedLogs.value.length > 0) {
        logs.value = trimNewestFirst([...bufferedLogs.value, ...logs.value])
        bufferedLogs.value = []
      }
      pendingCount.value = 0
    }
  }

  function togglePause() {
    setPaused(!isPaused.value)
  }

  function setPendingCount(count: number) {
    pendingCount.value = count
  }

  return {
    logs,
    isConnected,
    isPaused,
    autoScroll,
    pendingCount,
    logCount,
    addLog,
    appendOlderLogs,
    replaceLogs,
    clearLogs,
    setConnected,
    setPaused,
    togglePause,
    setPendingCount
  }
})
