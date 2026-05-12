import { defineStore } from 'pinia'
import { computed, ref } from 'vue'

const MAX_LOGS = 5000
const KEEP_LOGS = 4000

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
  const lastVisitTime = ref<number>(Date.now())

  const logCount = computed(() => logs.value.length)
  const hasLogs = computed(() => logs.value.length > 0)

  function addLog(log: string) {
    if (isPaused.value) {
      pendingCount.value += 1
      return
    }
    logs.value = trimNewestFirst([log, ...logs.value])
  }

  function addLogs(newLogs: string[]) {
    if (newLogs.length === 0) return
    if (isPaused.value) {
      pendingCount.value += newLogs.length
      return
    }
    logs.value = trimNewestFirst([...newLogs, ...logs.value])
  }

  function prependHistory(historyLogs: string[]) {
    if (historyLogs.length === 0) return
    logs.value = trimNewestFirst([...historyLogs, ...logs.value])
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
    pendingCount.value = 0
  }

  function setConnected(connected: boolean) {
    isConnected.value = connected
  }

  function setPaused(paused: boolean) {
    isPaused.value = paused
    if (!paused) pendingCount.value = 0
  }

  function togglePause() {
    setPaused(!isPaused.value)
  }

  function setAutoScroll(value: boolean) {
    autoScroll.value = value
  }

  function setPendingCount(count: number) {
    pendingCount.value = count
  }

  function updateLastVisitTime() {
    lastVisitTime.value = Date.now()
  }

  function reset() {
    logs.value = []
    isConnected.value = false
    isPaused.value = false
    autoScroll.value = true
    pendingCount.value = 0
  }

  return {
    logs,
    isConnected,
    isPaused,
    autoScroll,
    pendingCount,
    lastVisitTime,
    logCount,
    hasLogs,
    addLog,
    addLogs,
    prependHistory,
    appendOlderLogs,
    replaceLogs,
    clearLogs,
    setConnected,
    setPaused,
    togglePause,
    setAutoScroll,
    setPendingCount,
    updateLastVisitTime,
    reset,
  }
})
