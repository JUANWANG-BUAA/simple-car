<template>
  <div class="lift-view">
    <h1 class="page-title">升降控制</h1>
    
    <div class="control-grid">
      <!-- 状态显示 -->
      <div class="card">
        <div class="card-header">
          <h3>当前状态</h3>
          <span class="status-badge" :class="hardware.lift.enabled ? 'badge-on' : 'badge-off'">
            {{ hardware.lift.enabled ? '已使能' : '已失能' }}
          </span>
        </div>
        <div class="card-body">
          <div class="readout">
            <div class="readout-item">
              <span class="readout-label">当前位置</span>
              <span class="readout-value">{{ hardware.lift.position_mm.toFixed(1) }} mm</span>
            </div>
            <div class="readout-item">
              <span class="readout-label">目标位置</span>
              <span class="readout-value">{{ hardware.lift.target_mm.toFixed(1) }} mm</span>
            </div>
          </div>
          <div class="progress-section">
            <div class="progress-bar">
              <div class="progress-fill" :style="{ width: (hardware.lift.position_mm / 1000 * 100) + '%' }"></div>
            </div>
            <div class="progress-labels">
              <span>0</span>
              <span>500</span>
              <span>1000 mm</span>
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
            <label>目标位置 (0-1000mm)</label>
            <div class="input-row">
              <input type="range" min="0" max="1000" step="1" v-model.number="targetPosition" />
              <input type="number" v-model.number="targetPosition" class="num-input" />
              <span class="unit">mm</span>
            </div>
          </div>
          
          <div class="control-group">
            <label>速度 (1-1200)</label>
            <div class="input-row">
              <input type="range" min="1" max="1200" step="10" v-model.number="speed" />
              <input type="number" v-model.number="speed" class="num-input" />
            </div>
          </div>
          
          <button class="btn-primary" @click="moveToPosition">移动到目标位置</button>
        </div>
      </div>

      <!-- 预设位置 -->
      <div class="card">
        <div class="card-header">
          <h3>预设位置</h3>
        </div>
        <div class="card-body">
          <div class="preset-list">
            <button 
              v-for="preset in presets" 
              :key="preset.value"
              class="btn-preset"
              @click="moveToPreset(preset.value)"
            >
              <span class="preset-name">{{ preset.name }}</span>
              <span class="preset-value">{{ preset.value }}mm</span>
            </button>
          </div>
          <button class="btn-home" @click="goHome">归零 (Home)</button>
        </div>
      </div>

      <!-- 手动控制 -->
      <div class="card">
        <div class="card-header">
          <h3>手动控制</h3>
        </div>
        <div class="card-body">
          <div class="manual-controls">
            <button 
              class="btn-manual btn-up"
              @mousedown="startMove('up')"
              @mouseup="stopMove"
              @mouseleave="stopMove"
            >
              上升
            </button>
            <button class="btn-manual btn-stop" @click="stopMove">停止</button>
            <button 
              class="btn-manual btn-down"
              @mousedown="startMove('down')"
              @mouseup="stopMove"
              @mouseleave="stopMove"
            >
              下降
            </button>
          </div>
          <div class="action-row">
            <button class="btn-secondary" @click="enableLift">使能驱动器</button>
            <button class="btn-secondary" @click="disableLift">失能驱动器</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onUnmounted, watch } from 'vue'
import { useHardwareStore } from '../stores/hardware'
import wsClient from '../utils/websocket'

const hardware = useHardwareStore()

// 使用localStorage缓存设置值
const STORAGE_KEY = 'lift_settings'

function loadCachedValues() {
  try {
    const cached = localStorage.getItem(STORAGE_KEY)
    if (cached) {
      const values = JSON.parse(cached)
      return {
        position: values.position ?? 0,
        speed: values.speed ?? 500
      }
    }
  } catch (e) {
    console.error('Failed to load cached values:', e)
  }
  return { position: 0, speed: 500 }
}

function saveCachedValues(values) {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(values))
  } catch (e) {
    console.error('Failed to save cached values:', e)
  }
}

const cached = loadCachedValues()
const targetPosition = ref(cached.position)
const speed = ref(cached.speed)

watch([targetPosition, speed], ([pos, spd]) => {
  saveCachedValues({ position: pos, speed: spd })
}, { deep: true })

const presets = [
  { name: '最低位', value: 0 },
  { name: '低位', value: 250 },
  { name: '中位', value: 500 },
  { name: '高位', value: 750 },
  { name: '最高位', value: 1000 }
]

function moveToPosition() {
  wsClient.send('lift.move_to', {
    position_mm: parseFloat(targetPosition.value),
    speed: parseInt(speed.value)
  })
}

function moveToPreset(position) {
  targetPosition.value = position
  wsClient.send('lift.move_to', {
    position_mm: position,
    speed: parseInt(speed.value)
  })
}

function goHome() {
  wsClient.send('lift.home')
  targetPosition.value = 0
}

let moveInterval = null

function startMove(direction) {
  stopMove()
  const step = direction === 'up' ? 10 : -10
  moveInterval = setInterval(() => {
    const newPos = Math.max(0, Math.min(1000, hardware.lift.position_mm + step))
    wsClient.send('lift.move_to', {
      position_mm: newPos,
      speed: parseInt(speed.value)
    })
  }, 100)
}

function stopMove() {
  if (moveInterval) {
    clearInterval(moveInterval)
    moveInterval = null
    wsClient.send('lift.stop')
  }
}

// 仅清理定时器，不发送命令（用于页面卸载）
function cleanup() {
  if (moveInterval) {
    clearInterval(moveInterval)
    moveInterval = null
  }
}

function enableLift() {
  wsClient.send('lift.enable')
}

function disableLift() {
  wsClient.send('lift.disable')
}

onUnmounted(() => {
  cleanup()
})
</script>

<style scoped>
.lift-view {
  max-width: 1200px;
  margin: 0 auto;
}

.page-title {
  font-size: 20px;
  font-weight: 600;
  color: #2c3e50;
  margin-bottom: 20px;
}

.control-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 16px;
}

.card {
  background: #fff;
  border-radius: 6px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.1);
  border: 1px solid #e0e0e0;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  border-bottom: 1px solid #eee;
}

.card-header h3 {
  font-size: 14px;
  font-weight: 600;
  color: #555;
}

.status-badge {
  padding: 2px 8px;
  border-radius: 3px;
  font-size: 12px;
  font-weight: 500;
}

.badge-on {
  background: #d4edda;
  color: #155724;
}

.badge-off {
  background: #f8d7da;
  color: #721c24;
}

.card-body {
  padding: 16px;
}

.readout {
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin-bottom: 16px;
}

.readout-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 12px;
  background: #f8f9fa;
  border-radius: 4px;
}

.readout-label {
  font-size: 13px;
  color: #666;
}

.readout-value {
  font-size: 16px;
  font-weight: 600;
  color: #333;
  font-family: 'Consolas', monospace;
}

.progress-section {
  margin-top: 12px;
}

.progress-bar {
  height: 6px;
  background: #eee;
  border-radius: 3px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: #3498db;
  transition: width 0.3s;
}

.progress-labels {
  display: flex;
  justify-content: space-between;
  font-size: 10px;
  color: #999;
  margin-top: 4px;
}

.control-group {
  margin-bottom: 16px;
}

.control-group label {
  display: block;
  font-size: 12px;
  color: #666;
  margin-bottom: 6px;
}

.input-row {
  display: flex;
  align-items: center;
  gap: 10px;
}

.input-row input[type="range"] {
  flex: 1;
}

.num-input {
  width: 70px;
  text-align: right;
}

.unit {
  font-size: 12px;
  color: #999;
  min-width: 30px;
}

.btn-primary {
  width: 100%;
  padding: 10px;
  background: #3498db;
  color: #fff;
  font-size: 13px;
}

.btn-primary:hover {
  background: #2980b9;
}

.preset-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-bottom: 12px;
}

.btn-preset {
  display: flex;
  justify-content: space-between;
  padding: 10px 12px;
  background: #f8f9fa;
  border: 1px solid #e0e0e0;
  color: #555;
  font-size: 13px;
}

.btn-preset:hover {
  background: #e9ecef;
}

.preset-name {
  font-weight: 500;
}

.preset-value {
  color: #999;
  font-size: 12px;
}

.btn-home {
  width: 100%;
  padding: 10px;
  background: #f8f9fa;
  border: 1px solid #e0e0e0;
  color: #555;
  font-size: 13px;
}

.btn-home:hover {
  background: #e9ecef;
}

.manual-controls {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-bottom: 16px;
}

.btn-manual {
  padding: 12px;
  font-size: 13px;
  font-weight: 500;
}

.btn-up {
  background: #d4edda;
  color: #155724;
  border: 1px solid #c3e6cb;
}

.btn-up:hover {
  background: #c3e6cb;
}

.btn-down {
  background: #f8d7da;
  color: #721c24;
  border: 1px solid #f5c6cb;
}

.btn-down:hover {
  background: #f5c6cb;
}

.btn-stop {
  background: #fff3cd;
  color: #856404;
  border: 1px solid #ffeeba;
}

.btn-stop:hover {
  background: #ffeeba;
}

.action-row {
  display: flex;
  gap: 8px;
}

.action-row .btn-secondary {
  flex: 1;
}

.btn-secondary {
  padding: 10px;
  background: #f8f9fa;
  border: 1px solid #e0e0e0;
  color: #555;
  font-size: 13px;
}

.btn-secondary:hover {
  background: #e9ecef;
}
</style>
