<template>
  <header class="header">
    <h1 class="title">
      <span class="icon">🔧</span>
      SimpleCar Control System
    </h1>
    <div class="status-bar">
      <div class="connection-status">
        <span>WebSocket</span>
        <div class="status-dot" :class="hardware.connected ? 'connected' : 'disconnected'"></div>
      </div>
      <button class="emergency-btn" @click="emergencyStop">
        🛑 EMERGENCY STOP
      </button>
    </div>
  </header>
</template>

<script setup>
import { useHardwareStore } from '../stores/hardware'
import wsClient from '../utils/websocket'

const hardware = useHardwareStore()

function emergencyStop() {
  if (confirm('Are you sure to trigger EMERGENCY STOP?')) {
    wsClient.send('emergency_stop')
  }
}
</script>

<style scoped>
.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px 20px;
  background: linear-gradient(135deg, #1a2332 0%, #0f1419 100%);
  border-radius: 12px;
  margin-bottom: 20px;
  border: 1px solid #2a3441;
}

.title {
  font-size: 24px;
  background: linear-gradient(90deg, #00d4ff, #7b2cbf);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  display: flex;
  align-items: center;
  gap: 10px;
}

.icon {
  -webkit-text-fill-color: initial;
}

.status-bar {
  display: flex;
  align-items: center;
  gap: 20px;
}

.connection-status {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  color: #8899a6;
}

.status-dot {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  animation: pulse 2s infinite;
}

.status-dot.connected {
  background: #00ff88;
  box-shadow: 0 0 10px #00ff88;
}

.status-dot.disconnected {
  background: #ff4444;
  box-shadow: 0 0 10px #ff4444;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

.emergency-btn {
  background: linear-gradient(135deg, #ff4444, #cc0000);
  color: white;
  border: none;
  padding: 12px 24px;
  border-radius: 8px;
  font-size: 14px;
  font-weight: bold;
  cursor: pointer;
  transition: all 0.3s;
}

.emergency-btn:hover {
  transform: scale(1.05);
  box-shadow: 0 0 20px rgba(255, 68, 68, 0.5);
}
</style>
