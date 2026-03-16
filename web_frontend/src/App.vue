<template>
  <div class="app">
    <HeaderBar />
    <main class="main-grid">
      <GimbalPanel />
      <LiftPanel />
      <ChassisPanel />
      <SequencePanel />
      <LogPanel />
    </main>
  </div>
</template>

<script setup>
import { onMounted, onUnmounted } from 'vue'
import { useHardwareStore } from './stores/hardware'
import { useSettingsStore } from './stores/settings'
import wsClient from './utils/websocket'

import HeaderBar from './components/HeaderBar.vue'
import GimbalPanel from './components/GimbalPanel.vue'
import LiftPanel from './components/LiftPanel.vue'
import ChassisPanel from './components/ChassisPanel.vue'
import SequencePanel from './components/SequencePanel.vue'
import LogPanel from './components/LogPanel.vue'

const hardware = useHardwareStore()
const settings = useSettingsStore()

onMounted(() => {
  // Setup WebSocket handlers
  wsClient.on('status', (data) => {
    hardware.updateState(data)
  })
  
  wsClient.on('connected', () => {
    hardware.setConnected(true)
    hardware.addLog('WebSocket connected', 'info')
  })
  
  wsClient.on('disconnected', () => {
    hardware.setConnected(false)
    hardware.addLog('WebSocket disconnected', 'warn')
  })
  
  wsClient.on('emergency_stop', () => {
    hardware.addLog('EMERGENCY STOP triggered!', 'error')
    alert('EMERGENCY STOP triggered!')
  })
  
  wsClient.on('sequence.update', (data) => {
    if (data.status === 'completed') {
      hardware.setSequenceRunning(false)
      hardware.addLog(`Sequence completed: ${data.file}`, 'info')
    } else if (data.status === 'error') {
      hardware.setSequenceRunning(false)
      hardware.addLog(`Sequence error: ${data.error}`, 'error')
    }
  })
  
  wsClient.on('error', (data) => {
    hardware.addLog(`Error: ${data.message}`, 'error')
  })
  
  // Connect
  wsClient.connect()
})

onUnmounted(() => {
  wsClient.disconnect()
})
</script>

<style scoped>
.app {
  padding: 20px;
  max-width: 1600px;
  margin: 0 auto;
  min-height: 100vh;
}

.main-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
}

@media (max-width: 1200px) {
  .main-grid {
    grid-template-columns: 1fr;
  }
}
</style>
