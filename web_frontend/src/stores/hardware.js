import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const useHardwareStore = defineStore('hardware', () => {
  // ==================== State ====================
  const connected = ref(false)
  const state = ref({
    gimbal: { yaw: 0, pitch: 0, roll: 0, enabled: false },
    lift: { position_mm: 0, target_mm: 0, speed: 0, enabled: false },
    chassis: { 
      speed: 0, steering: 0, gear: 'P',
      battery_voltage: 0, battery_soc: 0,
      odom_x: 0, odom_y: 0, odom_theta: 0
    },
    timestamp: 0
  })
  
  const sequenceRunning = ref(false)
  const logs = ref([])
  
  // ==================== Getters ====================
  const gimbal = computed(() => state.value.gimbal)
  const lift = computed(() => state.value.lift)
  const chassis = computed(() => state.value.chassis)
  
  // ==================== Actions ====================
  function updateState(newState) {
    state.value = { ...state.value, ...newState }
  }
  
  function setConnected(status) {
    connected.value = status
  }
  
  function setSequenceRunning(running) {
    sequenceRunning.value = running
  }
  
  function addLog(message, level = 'info') {
    const time = new Date().toLocaleTimeString()
    logs.value.push({ time, message, level })
    if (logs.value.length > 500) logs.value.shift()
  }
  
  function clearLogs() {
    logs.value = []
  }
  
  return {
    connected,
    state,
    sequenceRunning,
    logs,
    gimbal,
    lift,
    chassis,
    updateState,
    setConnected,
    setSequenceRunning,
    addLog,
    clearLogs
  }
})
