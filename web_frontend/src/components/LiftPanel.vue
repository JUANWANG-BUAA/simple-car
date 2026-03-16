<template>
  <div class="card lift">
    <div class="card-header">
      <div class="card-title">
        <div class="card-icon">⬆️</div>
        Lift Control (mm)
      </div>
    </div>
    
    <!-- Status Display -->
    <div class="value-display">
      <div class="value-row">
        <span class="value-label">Position</span>
        <span class="value-number">{{ hardware.lift.position_mm.toFixed(1) }} mm</span>
      </div>
      <div class="value-row">
        <span class="value-label">Target</span>
        <span class="value-number">{{ hardware.lift.target_mm.toFixed(1) }} mm</span>
      </div>
      <div class="value-row">
        <span class="value-label">Progress</span>
        <span class="value-number">{{ progressPercent }}%</span>
      </div>
    </div>
    
    <!-- Controls -->
    <div class="control-section">
      <h4>Position (0-1000 mm)</h4>
      
      <div class="slider-group">
        <div class="slider-header">
          <span>Target Position</span>
          <span class="slider-value">{{ settings.lift.position_mm }} mm</span>
        </div>
        <input 
          type="range" 
          v-model.number="settings.lift.position_mm" 
          min="0" max="1000" step="1"
        />
      </div>
      
      <div class="slider-group">
        <div class="slider-header">
          <span>Speed (0-1200)</span>
          <span class="slider-value">{{ settings.lift.speed }}</span>
        </div>
        <input 
          type="range" 
          v-model.number="settings.lift.speed" 
          min="100" max="1200" step="10"
        />
      </div>
    </div>
    
    <!-- Quick Buttons -->
    <div class="control-section">
      <h4>Quick Position</h4>
      <div class="button-group">
        <button class="btn btn-secondary" @click="moveTo(0)">0%</button>
        <button class="btn btn-secondary" @click="moveTo(250)">25%</button>
        <button class="btn btn-secondary" @click="moveTo(500)">50%</button>
        <button class="btn btn-secondary" @click="moveTo(750)">75%</button>
        <button class="btn btn-secondary" @click="moveTo(1000)">100%</button>
      </div>
    </div>
    
    <!-- Main Buttons -->
    <div class="button-group">
      <button class="btn btn-primary" @click="setPosition">Move to Target</button>
      <button class="btn btn-secondary" @click="goHome">Home</button>
      <button class="btn btn-secondary" @click="stop">Stop</button>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useHardwareStore } from '../stores/hardware'
import { useSettingsStore } from '../stores/settings'
import wsClient from '../utils/websocket'

const hardware = useHardwareStore()
const settings = useSettingsStore()

const progressPercent = computed(() => {
  return ((hardware.lift.position_mm / 1000) * 100).toFixed(1)
})

function setPosition() {
  wsClient.send('lift.move_to', {
    position_mm: settings.lift.position_mm,
    speed: settings.lift.speed
  })
  hardware.addLog(`Lift: Move to ${settings.lift.position_mm}mm at speed ${settings.lift.speed}`, 'info')
}

function moveTo(pos) {
  settings.lift.position_mm = pos
  setPosition()
}

function goHome() {
  settings.lift.position_mm = 0
  wsClient.send('lift.home')
  hardware.addLog('Lift homing...', 'info')
}

function stop() {
  wsClient.send('lift.stop')
  hardware.addLog('Lift stopped', 'info')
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
  background: linear-gradient(135deg, #00d4ff, #0099cc);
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
  margin-bottom: 15px;
}

.button-group:last-child {
  margin-bottom: 0;
}

.btn {
  padding: 10px 16px;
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
