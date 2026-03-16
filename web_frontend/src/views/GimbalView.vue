<template>
  <div class="gimbal-view">
    <h2 class="page-title">🎥 云台控制</h2>
    
    <div class="control-grid">
      <!-- 当前位置显示 -->
      <div class="info-card">
        <h3>当前位置</h3>
        <div class="position-display">
          <div class="pos-item">
            <span class="pos-label">偏航角 (Yaw)</span>
            <span class="pos-value">{{ hardware.gimbal.yaw.toFixed(2) }}°</span>
          </div>
          <div class="pos-item">
            <span class="pos-label">俯仰角 (Pitch)</span>
            <span class="pos-value">{{ hardware.gimbal.pitch.toFixed(2) }}°</span>
          </div>
          <div class="pos-item">
            <span class="pos-label">翻滚角 (Roll)</span>
            <span class="pos-value">{{ hardware.gimbal.roll.toFixed(2) }}°</span>
          </div>
        </div>
      </div>
      
      <!-- 三轴控制 -->
      <div class="control-card">
        <h3>位置控制</h3>
        <div class="axis-control">
          <div class="axis-row">
            <label>Yaw (±60°)</label>
            <input 
              type="range" 
              min="-60" 
              max="60" 
              step="0.1"
              v-model="yawValue"
            />
            <input 
              type="number" 
              v-model="yawValue"
              class="num-input"
              step="0.1"
              min="-60"
              max="60"
            />
          </div>
          
          <div class="axis-row">
            <label>Pitch (±60°)</label>
            <input 
              type="range" 
              min="-60" 
              max="60" 
              step="0.1"
              v-model="pitchValue"
            />
            <input 
              type="number" 
              v-model="pitchValue"
              class="num-input"
              step="0.1"
              min="-60"
              max="60"
            />
          </div>
          
          <div class="axis-row">
            <label>Roll (±60°)</label>
            <input 
              type="range" 
              min="-60" 
              max="60" 
              step="0.1"
              v-model="rollValue"
            />
            <input 
              type="number" 
              v-model="rollValue"
              class="num-input"
              step="0.1"
              min="-60"
              max="60"
            />
          </div>
          
          <div class="velocity-row">
            <label>速度 (°/s)</label>
            <input 
              type="range" 
              min="0.1" 
              max="20" 
              step="0.1"
              v-model="velocity"
            />
            <span class="vel-value">{{ velocity }}°/s</span>
          </div>
          
          <button class="btn-primary" @click="sendBatch">
            执行位置设置
          </button>
        </div>
      </div>
      
      <!-- 预设位置 -->
      <div class="control-card">
        <h3>预设位置</h3>
        <div class="presets">
          <button class="btn-preset" @click="goHome">🏠 归零 (0,0,0)</button>
          <button class="btn-preset" @click="setPreset('level')">📐 水平 (0,0,0)</button>
          <button class="btn-preset" @click="setPreset('look_up')">⬆️ 仰视 (0,-45,0)</button>
          <button class="btn-preset" @click="setPreset('look_down')">⬇️ 俯视 (0,45,0)</button>
          <button class="btn-preset" @click="setPreset('look_left')">⬅️ 左转 (-45,0,0)</button>
          <button class="btn-preset" @click="setPreset('look_right')">➡️ 右转 (45,0,0)</button>
        </div>
      </div>
      
      <!-- 快捷操作 -->
      <div class="control-card">
        <h3>快捷操作</h3>
        <div class="quick-actions">
          <button class="btn-action btn-stop" @click="stopAll">
            ⏹️ 停止运动
          </button>
          <button class="btn-action btn-emergency" @click="emergencyStop">
            🚨 紧急停止
          </button>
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

// 控制值
const yawValue = ref(0)
const pitchValue = ref(0)
const rollValue = ref(0)
const velocity = ref(5)

// 同步当前值（保持数字类型，避免toFixed返回字符串）
watch(() => hardware.gimbal.yaw, (v) => { 
  yawValue.value = Math.round(Number(v) * 100) / 100 
}, { immediate: true })
watch(() => hardware.gimbal.pitch, (v) => { 
  pitchValue.value = Math.round(Number(v) * 100) / 100 
}, { immediate: true })
watch(() => hardware.gimbal.roll, (v) => { 
  rollValue.value = Math.round(Number(v) * 100) / 100 
}, { immediate: true })

function sendBatch() {
  // 限幅检查
  const yaw = Math.max(-60, Math.min(60, parseFloat(yawValue.value) || 0))
  const pitch = Math.max(-60, Math.min(60, parseFloat(pitchValue.value) || 0))
  const roll = Math.max(-60, Math.min(60, parseFloat(rollValue.value) || 0))
  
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
    look_up: { yaw: 0, pitch: -45, roll: 0 },
    look_down: { yaw: 0, pitch: 45, roll: 0 },
    look_left: { yaw: -45, pitch: 0, roll: 0 },
    look_right: { yaw: 45, pitch: 0, roll: 0 }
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

function emergencyStop() {
  wsClient.send('emergency_stop')
}
</script>

<style scoped>
.gimbal-view {
  padding: 20px;
}

.page-title {
  margin: 0 0 20px 0;
  font-size: 24px;
  font-weight: 600;
  color: #e0e6ed;
}

.control-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
  gap: 20px;
}

.info-card, .control-card {
  background: linear-gradient(135deg, #1a2332 0%, #0f1419 100%);
  border-radius: 12px;
  padding: 20px;
  border: 1px solid #2a3441;
}

.info-card h3, .control-card h3 {
  margin: 0 0 15px 0;
  font-size: 16px;
  font-weight: 600;
  color: #e0e6ed;
  padding-bottom: 10px;
  border-bottom: 1px solid #2a3441;
}

/* 位置显示 */
.position-display {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.pos-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px;
  background: #0a0e17;
  border-radius: 8px;
}

.pos-label {
  color: #8899a6;
  font-size: 14px;
}

.pos-value {
  font-size: 24px;
  font-weight: 600;
  color: #00d4ff;
  font-family: 'Consolas', monospace;
}

/* 轴控制 */
.axis-control {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.axis-row {
  display: flex;
  align-items: center;
  gap: 10px;
}

.axis-row label {
  width: 90px;
  font-size: 12px;
  color: #8899a6;
}

.axis-row input[type="range"] {
  flex: 1;
}

.num-input {
  width: 70px;
  padding: 6px 10px;
  background: #0a0e17;
  border: 1px solid #2a3441;
  border-radius: 4px;
  color: #e0e6ed;
  font-family: 'Consolas', monospace;
}

.velocity-row {
  display: flex;
  align-items: center;
  gap: 10px;
  padding-top: 15px;
  border-top: 1px solid #2a3441;
  margin-top: 5px;
}

.velocity-row label {
  width: 90px;
  font-size: 12px;
  color: #8899a6;
}

.velocity-row input[type="range"] {
  flex: 1;
}

.vel-value {
  width: 70px;
  text-align: right;
  font-family: 'Consolas', monospace;
  color: #00d4ff;
}

.btn-primary {
  margin-top: 10px;
  padding: 15px;
  background: linear-gradient(135deg, #00d4ff, #0099cc);
  border: none;
  border-radius: 8px;
  color: #fff;
  font-size: 16px;
  font-weight: 500;
  cursor: pointer;
  transition: opacity 0.2s;
}

.btn-primary:hover {
  opacity: 0.9;
}

/* 预设 */
.presets {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 10px;
}

.btn-preset {
  padding: 15px;
  background: #2a3441;
  border: none;
  border-radius: 8px;
  color: #e0e6ed;
  font-size: 14px;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-preset:hover {
  background: #3a4451;
}

/* 快捷操作 */
.quick-actions {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.btn-action {
  padding: 15px;
  border: none;
  border-radius: 8px;
  font-size: 16px;
  font-weight: 500;
  cursor: pointer;
  transition: opacity 0.2s;
}

.btn-stop {
  background: linear-gradient(135deg, #ffaa00, #ff8800);
  color: #fff;
}

.btn-emergency {
  background: linear-gradient(135deg, #ff4444, #cc0000);
  color: #fff;
}

.btn-action:hover {
  opacity: 0.9;
}
</style>
