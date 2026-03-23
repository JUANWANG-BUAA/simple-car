import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

// 日志条目限制
const MAX_LOGS = 5000
const KEEP_LOGS = 4000

export const useLogStreamStore = defineStore('logStream', () => {
  // ==================== State ====================
  const logs = ref<string[]>([])
  const isConnected = ref(false)
  const isPaused = ref(false)
  const autoScroll = ref(true)
  const pendingCount = ref(0)
  const lastVisitTime = ref<number>(Date.now())

  // ==================== Getters ====================
  const logCount = computed(() => logs.value.length)
  
  const hasLogs = computed(() => logs.value.length > 0)

  // ==================== Actions ====================
  
  // 添加日志
  function addLog(log: string) {
    if (isPaused.value) {
      pendingCount.value++
      return
    }
    
    // 新日志插入到最前面（倒序显示）
    logs.value.unshift(log)
    
    // 限制日志数量
    if (logs.value.length > MAX_LOGS) {
      logs.value = logs.value.slice(0, KEEP_LOGS)
    }
  }
  
  // 添加多条日志
  function addLogs(newLogs: string[]) {
    if (newLogs.length === 0) return
    
    if (isPaused.value) {
      pendingCount.value += newLogs.length
      return
    }
    
    // 新日志插入到最前面
    logs.value.unshift(...newLogs)
    
    // 限制日志数量
    if (logs.value.length > MAX_LOGS) {
      logs.value = logs.value.slice(0, KEEP_LOGS)
    }
  }
  
  // 清空日志
  function clearLogs() {
    logs.value = []
    pendingCount.value = 0
  }
  
  // 设置连接状态
  function setConnected(connected: boolean) {
    isConnected.value = connected
  }
  
  // 暂停/继续
  function setPaused(paused: boolean) {
    isPaused.value = paused
    if (!paused) {
      // 恢复时清除待处理计数
      pendingCount.value = 0
    }
  }
  
  // 切换暂停状态
  function togglePause() {
    setPaused(!isPaused.value)
  }
  
  // 设置自动滚动
  function setAutoScroll(value: boolean) {
    autoScroll.value = value
  }
  
  // 设置待处理计数
  function setPendingCount(count: number) {
    pendingCount.value = count
  }
  
  // 更新最后访问时间
  function updateLastVisitTime() {
    lastVisitTime.value = Date.now()
  }
  
  // 重置所有状态
  function reset() {
    logs.value = []
    isConnected.value = false
    isPaused.value = false
    autoScroll.value = true
    pendingCount.value = 0
  }

  return {
    // state
    logs,
    isConnected,
    isPaused,
    autoScroll,
    pendingCount,
    lastVisitTime,
    // getters
    logCount,
    hasLogs,
    // actions
    addLog,
    addLogs,
    clearLogs,
    setConnected,
    setPaused,
    togglePause,
    setAutoScroll,
    setPendingCount,
    updateLastVisitTime,
    reset
  }
})
