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

.control-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 20px;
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
  margin-bottom: 20px;
}

.readout-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 14px 16px;
  background: linear-gradient(135deg, #f0fdf4 0%, #dcfce7 100%);
  border-radius: 10px;
  border: 1px solid #bbf7d0;
  transition: all var(--transition-fast);
}

.readout-item:hover {
  transform: translateX(4px);
  box-shadow: 0 2px 8px rgba(16, 185, 129, 0.2);
}

.readout-label {
  font-size: 14px;
  color: var(--text-secondary);
  font-weight: 600;
}

.readout-value {
  font-size: 22px;
  font-weight: 700;
  color: var(--success-color);
  font-family: 'Consolas', monospace;
  text-shadow: 0 0 20px rgba(16, 185, 129, 0.3);
}

.progress-section {
  margin-top: 16px;
}

.progress-bar {
  height: 14px;
  background: var(--bg-primary);
  border-radius: 7px;
  overflow: hidden;
  box-shadow: inset 0 1px 3px rgba(0,0,0,0.1);
}

.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, #10b981 0%, #34d399 50%, #6ee7b7 100%);
  transition: width 0.4s ease;
  border-radius: 7px;
  box-shadow: 0 0 15px rgba(16, 185, 129, 0.4);
}

.progress-labels {
  display: flex;
  justify-content: space-between;
  font-size: 11px;
  color: var(--text-muted);
  margin-top: 8px;
  font-weight: 500;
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
  min-width: 30px;
  font-weight: 500;
}

.btn-primary {
  width: 100%;
  padding: 14px;
  background: linear-gradient(135deg, #10b981 0%, #34d399 100%);
  color: #fff;
  font-size: 14px;
  font-weight: 600;
  border-radius: 10px;
  box-shadow: 0 4px 12px rgba(16, 185, 129, 0.3);
}

.btn-primary:hover {
  background: linear-gradient(135deg, #059669 0%, #10b981 100%);
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(16, 185, 129, 0.4);
}

.preset-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin-bottom: 14px;
}

.btn-preset {
  display: flex;
  justify-content: space-between;
  padding: 14px 16px;
  background: var(--bg-primary);
  border: 2px solid var(--border-color);
  border-radius: 10px;
  color: var(--text-secondary);
  font-size: 13px;
  transition: all var(--transition-fast);
}

.btn-preset:hover {
  background: linear-gradient(135deg, #f0fdf4 0%, #dcfce7 100%);
  border-color: var(--success-color);
  color: var(--success-color);
  transform: translateX(4px);
  box-shadow: 0 4px 12px rgba(16, 185, 129, 0.2);
}

.preset-name {
  font-weight: 600;
}

.preset-value {
  color: var(--text-muted);
  font-size: 12px;
  font-family: 'Consolas', monospace;
}

.btn-home {
  width: 100%;
  padding: 14px;
  background: var(--bg-primary);
  border: 2px solid var(--border-color);
  border-radius: 10px;
  color: var(--text-secondary);
  font-size: 14px;
  font-weight: 600;
  transition: all var(--transition-fast);
}

.btn-home:hover {
  background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%);
  border-color: var(--warning-color);
  color: #b45309;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(245, 158, 11, 0.2);
}

.manual-controls {
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin-bottom: 20px;
}

.btn-manual {
  padding: 16px;
  font-size: 14px;
  font-weight: 600;
  border-radius: 10px;
}

.btn-up {
  background: linear-gradient(135deg, #d1fae5 0%, #a7f3d0 100%);
  color: #047857;
  border: 2px solid #6ee7b7;
}

.btn-up:hover {
  background: linear-gradient(135deg, #a7f3d0 0%, #6ee7b7 100%);
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(16, 185, 129, 0.3);
}

.btn-down {
  background: linear-gradient(135deg, #fee2e2 0%, #fecaca 100%);
  color: #b91c1c;
  border: 2px solid #fca5a5;
}

.btn-down:hover {
  background: linear-gradient(135deg, #fecaca 0%, #f87171 100%);
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(239, 68, 68, 0.3);
}

.btn-stop {
  background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%);
  color: #b45309;
  border: 2px solid #fcd34d;
}

.btn-stop:hover {
  background: linear-gradient(135deg, #fde68a 0%, #fcd34d 100%);
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(245, 158, 11, 0.3);
}

.action-row {
  display: flex;
  gap: 10px;
}

.action-row .btn-secondary {
  flex: 1;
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
