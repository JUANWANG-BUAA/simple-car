<template>
  <div class="card chassis">
    <div class="card-header">
      <div class="card-title">
        <div class="card-icon">🚗</div>
        Chassis Control
      </div>
    </div>
    
    <!-- Status Display -->
    <div class="value-display">
      <div class="value-row">
        <span class="value-label">Speed</span>
        <span class="value-number">{{ hardware.chassis.speed.toFixed(2) }} m/s</span>
      </div>
      <div class="value-row">
        <span class="value-label">Steering</span>
        <span class="value-number">{{ hardware.chassis.steering.toFixed(1) }}°</span>
      </div>
      <div class="value-row">
        <span class="value-label">Gear</span>
        <span class="value-number">{{ hardware.chassis.gear }}</span>
      </div>
      <div class="value-row">
        <span class="value-label">Battery</span>
        <span class="value-number">{{ hardware.chassis.battery_voltage.toFixed(1) }}V / {{ hardware.chassis.battery_soc.toFixed(0) }}%</span>
      </div>
      <div class="value-row">
        <span class="value-label">Odometry</span>
        <span class="value-number">X:{{ hardware.chassis.odom_x.toFixed(2) }} Y:{{ hardware.chassis.odom_y.toFixed(2) }}</span>
      </div>
    </div>
    
    <!-- Direction Control -->
    <div class="control-section">
      <h4>Direction Control</h4>
      <div class="direction-pad">
        <button 
          class="dir-btn" 
          @mousedown="move('forward', -settings.chassis.steering)"
          @mouseup="stop"
          @mouseleave="stop"
        >↖️</button>
        <button 
          class="dir-btn primary"
          @mousedown="move('forward', 0)"
          @mouseup="stop"
          @mouseleave="stop"
        >⬆️</button>
        <button 
          class="dir-btn"
          @mousedown="move('forward', settings.chassis.steering)"
          @mouseup="stop"
          @mouseleave="stop"
        >↗️</button>
        
        <button 
          class="dir-btn"
          @mousedown="move('forward', -30)"
          @mouseup="stop"
          @mouseleave="stop"
        >⬅️</button>
        <button class="dir-btn stop" @click="stop">⏹️</button>
        <button 
          class="dir-btn"
          @mousedown="move('forward', 30)"
          @mouseup="stop"
          @mouseleave="stop"
        >➡️</button>
        
        <button 
          class="dir-btn"
          @mousedown="move('backward', settings.chassis.steering)"
          @mouseup="stop"
          @mouseleave="stop"
        >↙️</button>
        <button 
          class="dir-btn primary"
          @mousedown="move('backward', 0)"
          @mouseup="stop"
          @mouseleave="stop"
        >⬇️</button>
        <button 
          class="dir-btn"
          @mousedown="move('backward', -settings.chassis.steering)"
          @mouseup="stop"
          @mouseleave="stop"
        >↘️</button>
      </div>
    </div>
    
    <!-- Settings -->
    <div class="control-section">
      <h4>Settings</h4>
      <div class="slider-group">
        <div class="slider-header">
          <span>Speed (m/s)</span>
          <span class="slider-value">{{ settings.chassis.speed }}</span>
        </div>
        <input 
          type="range" 
          v-model.number="settings.chassis.speed" 
          min="0.1" max="2.0" step="0.1"
        />
      </div>
      <div class="slider-group">
        <div class="slider-header">
          <span>Steering Angle</span>
          <span class="slider-value">{{ settings.chassis.steering }}°</span>
        </div>
        <input 
          type="range" 
          v-model.number="settings.chassis.steering" 
          min="0" max="30" step="1"
        />
      </div>
    </div>
    
    <div class="button-group">
      <button class="btn btn-secondary" @click="resetOdometry">Reset Odometry</button>
    </div>
  </div>
</template>

<script setup>
import { useHardwareStore } from '../stores/hardware'
import { useSettingsStore } from '../stores/settings'
import wsClient from '../utils/websocket'

const hardware = useHardwareStore()
const settings = useSettingsStore()

function move(direction, steering) {
  wsClient.send('chassis.move', {
    direction,
    speed: settings.chassis.speed,
    steering
  })
}

function stop() {
  wsClient.send('chassis.stop')
}

function resetOdometry() {
  wsClient.send('chassis.reset_odometry')
  hardware.addLog('Odometry reset', 'info')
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
  background: linear-gradient(135deg, #ff6b35, #f7931e);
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

.direction-pad {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 10px;
  margin-bottom: 20px;
}

.dir-btn {
  aspect-ratio: 1;
  font-size: 24px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #2a3441;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
}

.dir-btn:hover {
  background: #3a4451;
  transform: scale(1.05);
}

.dir-btn.primary {
  background: linear-gradient(135deg, #ff6b35, #f7931e);
}

.dir-btn.stop {
  background: #ff4444;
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
}

.btn {
  padding: 10px 20px;
  border: none;
  border-radius: 6px;
  font-size: 14px;
  cursor: pointer;
  transition: all 0.2s;
  font-weight: 500;
  background: #2a3441;
  color: #e0e6ed;
}

.btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
}
</style>
