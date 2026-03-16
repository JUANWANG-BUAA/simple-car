<template>
  <div class="card gimbal">
    <div class="card-header">
      <div class="card-title">
        <div class="card-icon">📷</div>
        Gimbal Control (Degree)
      </div>
    </div>
    
    <!-- Status Display -->
    <div class="value-display">
      <div class="value-row">
        <span class="value-label">Yaw</span>
        <span class="value-number">{{ hardware.gimbal.yaw.toFixed(2) }}°</span>
      </div>
      <div class="value-row">
        <span class="value-label">Pitch</span>
        <span class="value-number">{{ hardware.gimbal.pitch.toFixed(2) }}°</span>
      </div>
      <div class="value-row">
        <span class="value-label">Roll</span>
        <span class="value-number">{{ hardware.gimbal.roll.toFixed(2) }}°</span>
      </div>
    </div>
    
    <!-- Controls -->
    <div class="control-section">
      <h4>Position Settings (Degree)</h4>
      
      <div class="slider-group">
        <div class="slider-header">
          <span>Yaw</span>
          <span class="slider-value">{{ settings.gimbal.yaw }}°</span>
        </div>
        <input 
          type="range" 
          v-model.number="settings.gimbal.yaw" 
          min="-45" max="45" step="0.1"
        />
      </div>
      
      <div class="slider-group">
        <div class="slider-header">
          <span>Pitch</span>
          <span class="slider-value">{{ settings.gimbal.pitch }}°</span>
        </div>
        <input 
          type="range" 
          v-model.number="settings.gimbal.pitch" 
          min="-45" max="45" step="0.1"
        />
      </div>
      
      <div class="slider-group">
        <div class="slider-header">
          <span>Roll</span>
          <span class="slider-value">{{ settings.gimbal.roll }}°</span>
        </div>
        <input 
          type="range" 
          v-model.number="settings.gimbal.roll" 
          min="-45" max="45" step="0.1"
        />
      </div>
      
      <div class="slider-group">
        <div class="slider-header">
          <span>Velocity</span>
          <span class="slider-value">{{ settings.gimbal.velocity }}°/s</span>
        </div>
        <input 
          type="range" 
          v-model.number="settings.gimbal.velocity" 
          min="1" max="50" step="1"
        />
      </div>
    </div>
    
    <!-- Buttons -->
    <div class="button-group">
      <button class="btn btn-primary" @click="setPosition">Set Position</button>
      <button class="btn btn-secondary" @click="goHome">Home</button>
      <button class="btn btn-secondary" @click="stop">Stop</button>
    </div>
  </div>
</template>

<script setup>
import { useHardwareStore } from '../stores/hardware'
import { useSettingsStore } from '../stores/settings'
import wsClient from '../utils/websocket'

const hardware = useHardwareStore()
const settings = useSettingsStore()

function setPosition() {
  wsClient.send('gimbal.set_multi', {
    positions: {
      yaw: settings.gimbal.yaw,
      pitch: settings.gimbal.pitch,
      roll: settings.gimbal.roll
    },
    velocity: settings.gimbal.velocity
  })
  hardware.addLog(`Gimbal: Y=${settings.gimbal.yaw}° P=${settings.gimbal.pitch}° R=${settings.gimbal.roll}°`, 'info')
}

function goHome() {
  wsClient.send('gimbal.home')
  settings.gimbal.yaw = 0
  settings.gimbal.pitch = 0
  settings.gimbal.roll = 0
  hardware.addLog('Gimbal homing...', 'info')
}

function stop() {
  wsClient.send('gimbal.stop')
  hardware.addLog('Gimbal stopped', 'info')
}
</script>

<style scoped>
.card {
  background: linear-gradient(135deg, #1a2332 0%, #0f1419 100%);
  border-radius: 12px;
  padding: 20px;
  border: 1px solid #2a3441;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  padding-bottom: 15px;
  border-bottom: 1px solid #2a3441;
}

.card-title {
  font-size: 18px;
  font-weight: 600;
  display: flex;
  align-items: center;
  gap: 10px;
}

.card-icon {
  width: 36px;
  height: 36px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
  background: linear-gradient(135deg, #7b2cbf, #9d4edd);
}

.value-display {
  background: #0a0e17;
  border-radius: 8px;
  padding: 15px;
  margin-bottom: 20px;
}

.value-row {
  display: flex;
  justify-content: space-between;
  margin-bottom: 8px;
}

.value-row:last-child {
  margin-bottom: 0;
}

.value-label {
  color: #8899a6;
  font-size: 13px;
}

.value-number {
  font-family: 'Consolas', monospace;
  font-size: 16px;
  font-weight: 600;
  color: #00d4ff;
}

.control-section h4 {
  font-size: 14px;
  color: #8899a6;
  margin-bottom: 15px;
  text-transform: uppercase;
  letter-spacing: 1px;
}

.slider-group {
  margin-bottom: 15px;
}

.slider-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 8px;
  font-size: 13px;
  color: #8899a6;
}

.slider-value {
  font-family: 'Consolas', monospace;
  color: #00d4ff;
}

input[type="range"] {
  width: 100%;
  height: 6px;
  border-radius: 3px;
  background: #2a3441;
  outline: none;
  -webkit-appearance: none;
}

input[type="range"]::-webkit-slider-thumb {
  -webkit-appearance: none;
  width: 18px;
  height: 18px;
  border-radius: 50%;
  background: #00d4ff;
  cursor: pointer;
  box-shadow: 0 0 10px rgba(0, 212, 255, 0.5);
}

.button-group {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.btn {
  padding: 10px 20px;
  border: none;
  border-radius: 6px;
  font-size: 14px;
  cursor: pointer;
  transition: all 0.2s;
  font-weight: 500;
}

.btn-primary {
  background: linear-gradient(135deg, #00d4ff, #0099cc);
  color: #0a0e17;
}

.btn-secondary {
  background: #2a3441;
  color: #e0e6ed;
}

.btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
}
</style>
