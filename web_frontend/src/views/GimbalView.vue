<template>
  <div class="gimbal-view">
    <h1 class="page-title">云台控制</h1>
    
    <!-- 顶部操作栏 -->
    <div class="action-bar">
      <div class="action-group">
        <span class="action-label">电机控制</span>
        <button class="btn-action btn-enable" @click="enableMotors" :disabled="hardware.gimbal.enabled">
          使能
        </button>
        <button class="btn-action btn-disable" @click="disableMotors" :disabled="!hardware.gimbal.enabled">
          失能
        </button>
        <button class="btn-action btn-stop" @click="stopAll">停止</button>
      </div>
      <div class="status-indicator" :class="hardware.gimbal.enabled ? 'status-on' : 'status-off'">
        {{ hardware.gimbal.enabled ? '已使能' : '已失能' }}
      </div>
    </div>

    <div class="control-grid">
      <!-- 状态显示 -->
      <div class="card">
        <div class="card-header">
          <h3>当前状态</h3>
        </div>
        <div class="card-body">
          <div class="readout">
            <div class="readout-item">
              <span class="readout-label">Yaw</span>
              <span class="readout-value">{{ hardware.gimbal.yaw.toFixed(2) }}°</span>
            </div>
            <div class="readout-item">
              <span class="readout-label">Pitch</span>
              <span class="readout-value">{{ hardware.gimbal.pitch.toFixed(2) }}°</span>
            </div>
            <div class="readout-item">
              <span class="readout-label">Roll</span>
              <span class="readout-value">{{ hardware.gimbal.roll.toFixed(2) }}°</span>
            </div>
          </div>
        </div>
      </div>

      <!-- 位置控制 -->
      <div class="card">
        <div class="card-header">
          <h3>位置设置</h3>
        </div>
        <div class="card-body">
          <div class="control-group">
            <label>Yaw (±30°)</label>
            <div class="input-row">
              <input type="range" min="-30" max="30" step="0.1" v-model.number="yawValue" />
              <input type="number" v-model.number="yawValue" step="0.1" class="num-input" />
            </div>
          </div>
          
          <div class="control-group">
            <label>Pitch (±30°)</label>
            <div class="input-row">
              <input type="range" min="-30" max="30" step="0.1" v-model.number="pitchValue" />
              <input type="number" v-model.number="pitchValue" step="0.1" class="num-input" />
            </div>
          </div>
          
          <div class="control-group">
            <label>Roll (±30°)</label>
            <div class="input-row">
              <input type="range" min="-30" max="30" step="0.1" v-model.number="rollValue" />
              <input type="number" v-model.number="rollValue" step="0.1" class="num-input" />
            </div>
          </div>
          
          <div class="control-group">
            <label>速度 (°/s)</label>
            <div class="input-row">
              <input type="range" min="0.1" max="20" step="0.1" v-model.number="velocity" />
              <span class="unit">{{ velocity }}°/s</span>
            </div>
          </div>
          
          <button class="btn-primary" @click="sendBatch">执行位置设置</button>
        </div>
      </div>

      <!-- 预设位置 -->
      <div class="card">
        <div class="card-header">
          <h3>预设位置</h3>
        </div>
        <div class="card-body">
          <div class="preset-grid">
            <button class="btn-preset" @click="goHome">归零</button>
            <button class="btn-preset" @click="setPreset('level')">水平</button>
            <button class="btn-preset" @click="setPreset('look_up')">仰视</button>
            <button class="btn-preset" @click="setPreset('look_down')">俯视</button>
            <button class="btn-preset" @click="setPreset('look_left')">左转</button>
            <button class="btn-preset" @click="setPreset('look_right')">右转</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'
import { useHardwareStore } from '../stores/hardware'
import wsClient from '../utils/websocket'

const hardware = useHardwareStore()

// 使用localStorage缓存设置值
const STORAGE_KEY = 'gimbal_settings'

function loadCachedValues() {
  try {
    const cached = localStorage.getItem(STORAGE_KEY)
    if (cached) {
      const values = JSON.parse(cached)
      return {
        yaw: values.yaw ?? 0,
        pitch: values.pitch ?? 0,
        roll: values.roll ?? 0,
        velocity: values.velocity ?? 5
      }
    }
  } catch (e) {
    console.error('Failed to load cached values:', e)
  }
  return { yaw: 0, pitch: 0, roll: 0, velocity: 5 }
}

function saveCachedValues(values) {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(values))
  } catch (e) {
    console.error('Failed to save cached values:', e)
  }
}

const cached = loadCachedValues()
const yawValue = ref(cached.yaw)
const pitchValue = ref(cached.pitch)
const rollValue = ref(cached.roll)
const velocity = ref(cached.velocity)

watch([yawValue, pitchValue, rollValue, velocity], ([yaw, pitch, roll, vel]) => {
  saveCachedValues({ yaw, pitch, roll, velocity: vel })
}, { deep: true })

function sendBatch() {
  const yaw = Math.max(-30, Math.min(30, parseFloat(yawValue.value) || 0))
  const pitch = Math.max(-30, Math.min(30, parseFloat(pitchValue.value) || 0))
  const roll = Math.max(-30, Math.min(30, parseFloat(rollValue.value) || 0))
  
  wsClient.send('gimbal.set_multi', {
    positions: { yaw, pitch, roll },
    velocity: parseFloat(velocity.value)
  })
}

function goHome() {
  yawValue.value = 0
  pitchValue.value = 0
  rollValue.value = 0
  wsClient.send('gimbal.home')
}

function setPreset(type) {
  const presets = {
    level: { yaw: 0, pitch: 0, roll: 0 },
    look_up: { yaw: 0, pitch: -30, roll: 0 },
    look_down: { yaw: 0, pitch: 30, roll: 0 },
    look_left: { yaw: -30, pitch: 0, roll: 0 },
    look_right: { yaw: 30, pitch: 0, roll: 0 }
  }
  const preset = presets[type]
  if (preset) {
    yawValue.value = preset.yaw
    pitchValue.value = preset.pitch
    rollValue.value = preset.roll
    wsClient.send('gimbal.set_multi', {
      positions: preset,
      velocity: parseFloat(velocity.value)
    })
  }
}

function stopAll() {
  wsClient.send('gimbal.stop')
}

function enableMotors() {
  wsClient.send('gimbal.enable')
}

function disableMotors() {
  wsClient.send('gimbal.disable')
}
</script>

<style scoped>
.gimbal-view {
  max-width: 1200px;
  margin: 0 auto;
}

.page-title {
  font-size: 24px;
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: 24px;
  position: relative;
  padding-left: 16px;
}

.page-title::before {
  content: '';
  position: absolute;
  left: 0;
  top: 50%;
  transform: translateY(-50%);
  width: 4px;
  height: 24px;
  background: linear-gradient(180deg, #6366f1 0%, #8b5cf6 100%);
  border-radius: 2px;
}

/* 顶部操作栏 */
.action-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: var(--bg-card);
  border-radius: var(--border-radius);
  box-shadow: var(--shadow-sm);
  border: 1px solid var(--border-color);
  padding: 16px 20px;
  margin-bottom: 20px;
}

.action-group {
  display: flex;
  align-items: center;
  gap: 12px;
}

.action-label {
  font-size: 13px;
  font-weight: 600;
  color: var(--text-secondary);
  margin-right: 8px;
}

.btn-action {
  padding: 8px 20px;
  border: none;
  border-radius: 6px;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  transition: all var(--transition-fast);
}

.btn-enable {
  background: #10b981;
  color: white;
}

.btn-enable:hover:not(:disabled) {
  background: #059669;
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(16, 185, 129, 0.3);
}

.btn-disable {
  background: #f59e0b;
  color: white;
}

.btn-disable:hover:not(:disabled) {
  background: #d97706;
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(245, 158, 11, 0.3);
}

.btn-stop {
  background: #ef4444;
  color: white;
}

.btn-stop:hover:not(:disabled) {
  background: #dc2626;
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(239, 68, 68, 0.3);
}

.btn-action:disabled {
  opacity: 0.5;
  cursor: not-allowed;
  transform: none;
  box-shadow: none;
}

.status-indicator {
  padding: 6px 16px;
  border-radius: 20px;
  font-size: 13px;
  font-weight: 600;
}

.status-on {
  background: #d1fae5;
  color: #059669;
}

.status-off {
  background: #fee2e2;
  color: #dc2626;
}

.control-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
}

@media (max-width: 1200px) {
  .control-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 768px) {
  .gimbal-view {
    padding: var(--space-sm);
  }
  
  .page-title {
    font-size: 20px;
    margin-bottom: 12px;
    padding-left: 12px;
  }
  
  .page-title::before {
    height: 20px;
  }
  
  .control-grid {
    grid-template-columns: 1fr;
    gap: 12px;
  }
  
  .action-bar {
    flex-direction: column;
    gap: 12px;
    padding: 12px;
  }
  
  .action-group {
    flex-wrap: wrap;
    justify-content: center;
    gap: 8px;
  }
  
  .action-label {
    width: 100%;
    text-align: center;
    margin-bottom: 4px;
  }
  
  .btn-action {
    flex: 1;
    min-width: 80px;
    padding: 12px 16px;
    font-size: 14px;
  }
  
  .status-indicator {
    width: 100%;
    text-align: center;
    padding: 10px;
    font-size: 14px;
  }
  
  .card-header {
    padding: 14px 16px;
  }
  
  .card-header h3 {
    font-size: 15px;
  }
  
  .card-body {
    padding: 16px;
  }
  
  .readout-item {
    padding: 16px;
  }
  
  .readout-label {
    font-size: 15px;
  }
  
  .readout-value {
    font-size: 20px;
  }
  
  .control-group {
    margin-bottom: 20px;
  }
  
  .control-group label {
    font-size: 14px;
    margin-bottom: 10px;
  }
  
  .input-row {
    flex-direction: column;
    gap: 10px;
  }
  
  .input-row input[type="range"] {
    width: 100%;
  }
  
  .input-row .num-input {
    width: 100%;
    padding: 12px;
    font-size: 16px;
    text-align: center;
  }
  
  .input-row .unit {
    text-align: center;
    font-size: 14px;
  }
  
  .btn-primary {
    width: 100%;
    padding: 14px;
    font-size: 15px;
  }
  
  .preset-grid {
    grid-template-columns: repeat(3, 1fr);
    gap: 10px;
  }
  
  .btn-preset {
    padding: 14px 8px;
    font-size: 14px;
  }
}

.card {
  background: var(--bg-card);
  border-radius: var(--border-radius);
  box-shadow: var(--shadow-sm);
  border: 1px solid var(--border-color);
  transition: all var(--transition-normal);
}

.card:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-md);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
  border-bottom: 1px solid var(--border-color);
  background: linear-gradient(180deg, #fafbfc 0%, #f8fafc 100%);
}

.card-header h3 {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-secondary);
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.status-badge {
  padding: 4px 14px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 600;
}

.badge-on {
  background: var(--success-bg);
  color: var(--success-color);
}

.badge-off {
  background: var(--danger-bg);
  color: var(--danger-color);
}

.card-body {
  padding: 20px;
}

.readout {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.readout-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 14px 16px;
  background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%);
  border-radius: 10px;
  border: 1px solid #bae6fd;
  transition: all var(--transition-fast);
}

.readout-item:hover {
  transform: translateX(4px);
  box-shadow: 0 2px 8px rgba(14, 165, 233, 0.2);
}

.readout-label {
  font-size: 14px;
  color: var(--text-secondary);
  font-weight: 600;
}

.readout-value {
  font-size: 20px;
  font-weight: 700;
  color: var(--primary-color);
  font-family: 'Consolas', monospace;
  text-shadow: 0 0 20px rgba(99, 102, 241, 0.3);
}

.control-group {
  margin-bottom: 20px;
}

.control-group label {
  display: block;
  font-size: 13px;
  color: var(--text-secondary);
  margin-bottom: 10px;
  font-weight: 500;
}

.input-row {
  display: flex;
  align-items: center;
  gap: 12px;
}

.input-row input[type="range"] {
  flex: 1;
}

.num-input {
  width: 80px;
  text-align: right;
  font-family: 'Consolas', monospace;
  font-weight: 600;
}

.unit {
  font-size: 13px;
  color: var(--text-muted);
  min-width: 50px;
  font-weight: 500;
}

.btn-primary {
  width: 100%;
  padding: 14px;
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
  color: #fff;
  font-size: 14px;
  font-weight: 600;
  border-radius: 10px;
  box-shadow: 0 4px 12px rgba(99, 102, 241, 0.3);
}

.btn-primary:hover {
  background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%);
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(99, 102, 241, 0.4);
}

.preset-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 10px;
}

.btn-preset {
  padding: 14px;
  background: var(--bg-primary);
  border: 2px solid var(--border-color);
  border-radius: 10px;
  color: var(--text-secondary);
  font-size: 13px;
  font-weight: 600;
  transition: all var(--transition-fast);
}

.btn-preset:hover {
  background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%);
  border-color: var(--info-color);
  color: var(--info-color);
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(59, 130, 246, 0.2);
}

.action-row {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.btn-secondary {
  padding: 12px;
  background: var(--bg-primary);
  border: 2px solid var(--border-color);
  border-radius: 10px;
  color: var(--text-secondary);
  font-size: 13px;
  font-weight: 600;
  transition: all var(--transition-fast);
}

.btn-secondary:hover {
  background: var(--bg-hover);
  border-color: var(--text-muted);
  transform: translateY(-2px);
}
</style>
