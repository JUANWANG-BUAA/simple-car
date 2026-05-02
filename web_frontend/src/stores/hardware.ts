import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { SystemState, GimbalState, LiftState, ChassisState } from '@/types'

type HardwareStateUpdate = Partial<SystemState> & {
  sequence_running?: boolean
  selected_sequence_file?: string | null
}

export const useHardwareStore = defineStore(
  'hardware',
  () => {
    // ==================== State ====================
    const connected = ref(false)
    const state = ref<SystemState>({
      gimbal: { yaw: 0, pitch: 0, roll: 0, enabled: false },
      lift: { position_mm: 0, target_mm: 0, enabled: false },
      chassis: {
        speed: 0,
        steering: 0,
        gear: 'P',
        battery_voltage: 0,
        battery_soc: 0,
        odom_x: 0,
        odom_y: 0,
        odom_theta: 0
      },
      timestamp: 0
    })

    const sequenceRunning = ref(false)
    const selectedSequenceFile = ref<string | null>(null)
    const logs = ref<Array<{ time: string; message: string; level: string }>>([])

    // ==================== Getters ====================
    const gimbal = computed<GimbalState>(() => state.value.gimbal)
    const lift = computed<LiftState>(() => state.value.lift)
    const chassis = computed<ChassisState>(() => state.value.chassis)

    // ==================== Actions ====================
    function updateState(newState: HardwareStateUpdate) {
      const { sequence_running, selected_sequence_file, ...stateUpdate } = newState

      state.value = { ...state.value, ...stateUpdate }

      if (typeof sequence_running === 'boolean') {
        sequenceRunning.value = sequence_running
      }

      if (selected_sequence_file !== undefined) {
        selectedSequenceFile.value = selected_sequence_file ?? null
      }
    }

    function setConnected(status: boolean) {
      connected.value = status
    }

    function setSequenceRunning(running: boolean) {
      sequenceRunning.value = running
    }

    function setSelectedSequenceFile(file: string | null) {
      selectedSequenceFile.value = file
    }

    function addLog(message: string, level: string = 'info') {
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
      selectedSequenceFile,
      logs,
      gimbal,
      lift,
      chassis,
      updateState,
      setConnected,
      setSequenceRunning,
      setSelectedSequenceFile,
      addLog,
      clearLogs
    }
  },
  {
    persist: {
      paths: ['selectedSequenceFile']
    }
  }
)
