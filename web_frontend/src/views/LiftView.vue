<template>
  <div class="lift-view">
    <h2 class="page-title">⬆️ 升降控制</h2>
    
    <div class="control-grid">
      <!-- 位置显示 -->
      <div class="info-card">
        <h3>当前状态</h3>
        <div class="status-display">
          <div class="status-item">
            <span class="status-label">当前位置</span>
            <span class="status-value">{{ hardware.lift.position_mm.toFixed(1) }} mm</span>
          </div>
          <div class="status-item">
            <span class="status-label">目标位置</span>
            <span class="status-value">{{ hardware.lift.target_mm.toFixed(1) }} mm</span>
          </div>
          <div class="progress-bar">
            <div 
              class="progress-fill" 
              :style="{ width: positionPercent + '%' }"
            ></div>
          </div>
          <div class="range-labels">
            <span>0 mm</span>
            <span>500 mm</span>
            <span>1000 mm</span>
          </div>
        </div>
      </div>
      
      <!-- 位置控制 -->
      <div class="control-card">
        <h3>位置控制</h3>
        <div class="position-control">
          <div class="slider-row">
            <label>目标位置 (0-1000mm)</label>
            <input 
              type="range" 
              min="0" 
              max="1000" 
              step="1"
              v-model="targetPosition"
            />
            <div class="input-with-unit">
              <input 
                type="number" 
                v-model="targetPosition"
                min="0"
                max="1000"
              />
              <span class="unit">mm</span>
            </div>
          </div>
          
          <div class="slider-row">
            <label>速度 (1-1200)</label>
            <input 
              type="range" 
              min="1" 
              max="1200" 
              step="10"
              v-model="speed"
            />
            <div class="input-with-unit">
              <input type="number" v-model="speed" min="1" max="1200" />
              <span class="unit">unit</span>
            </div>
          </div>
          
          <button class="btn-primary" @click="moveToPosition">
            移动到目标位置
          </button>
        </div>
      </div>
      
      <!-- 预设位置 -->
      <div class="control-card">
        <h3>预设位置</h3>
        <div class="presets">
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
        
        <div class="quick-buttons">
          <button class="btn-home" @click="goHome">
            🏠 归零 (Home)
          </button>
        </div>
      </div>
      
      <!-- 手动控制 -->
      <div class="control-card">
        <h3>手动控制</h3>
        <div class="manual-control">
          <button 
            class="btn-manual btn-up"
            @mousedown="startMove('up')"
            @mouseup="stopMove"
            @mouseleave="stopMove"
            @touchstart="startMove('up')"
            @touchend="stopMove"
          >
            ⬆️ 上升
          </button>
          <button 
            class="btn-manual btn-down"
            @mousedown="startMove('down')"
            @mouseup="stopMove"
            @mouseleave="stopMove"
            @touchstart="startMove('down')"
            @touchend="stopMove"
          >
            ⬇️ 下降
          </button>
          <button class="btn-manual btn-stop" @click="stopMove">
            ⏹️ 停止
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onUnmounted } from 'vue'
import { useHardwareStore } from '../stores/hardware'
import wsClient from '../utils/websocket'

const hardware = useHardwareStore()

const targetPosition = ref(0)
const speed = ref(500)

const positionPercent = computed(() => {
  return Math.min(100, Math.max(0, (hardware.lift.position_mm / 1000) * 100))
})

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
  }
  wsClient.send('lift.stop')
}

// 组件卸载时清理定时器，防止内存泄漏
onUnmounted(() => {
  stopMove()
})
</script>

<style scoped>
.lift-view {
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

/* 状态显示 */
.status-display {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.status-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px;
  background: #0a0e17;
  border-radius: 8px;
}

.status-label {
  color: #8899a6;
  font-size: 14px;
}

.status-value {
  font-size: 20px;
  font-weight: 600;
  color: #00d4ff;
  font-family: 'Consolas', monospace;
}

.progress-bar {
  height: 20px;
  background: #0a0e17;
  border-radius: 10px;
  overflow: hidden;
  border: 1px solid #2a3441;
}

.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, #00d4ff, #0099cc);
  transition: width 0.3s;
}

.range-labels {
  display: flex;
  justify-content: space-between;
  font-size: 12px;
  color: #8899a6;
}

/* 位置控制 */
.position-control {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.slider-row {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.slider-row label {
  font-size: 12px;
  color: #8899a6;
}

.slider-row input[type="range"] {
  width: 100%;
}

.input-with-unit {
  display: flex;
  align-items: center;
  gap: 10px;
}

.input-with-unit input {
  flex: 1;
  padding: 10px;
  background: #0a0e17;
  border: 1px solid #2a3441;
  border-radius: 4px;
  color: #e0e6ed;
  font-family: 'Consolas', monospace;
}

.unit {
  color: #8899a6;
  font-size: 14px;
}

.btn-primary {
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
  margin-bottom: 20px;
}

.btn-preset {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 15px;
  background: #2a3441;
  border: none;
  border-radius: 8px;
  color: #e0e6ed;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-preset:hover {
  background: #3a4451;
}

.preset-name {
  font-size: 14px;
  margin-bottom: 5px;
}

.preset-value {
  font-size: 12px;
  color: #8899a6;
}

.btn-home {
  width: 100%;
  padding: 15px;
  background: linear-gradient(135deg, #ffaa00, #ff8800);
  border: none;
  border-radius: 8px;
  color: #fff;
  font-size: 16px;
  font-weight: 500;
  cursor: pointer;
  transition: opacity 0.2s;
}

.btn-home:hover {
  opacity: 0.9;
}

/* 手动控制 */
.manual-control {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.btn-manual {
  padding: 20px;
  border: none;
  border-radius: 8px;
  font-size: 18px;
  font-weight: 500;
  cursor: pointer;
  transition: opacity 0.2s;
  user-select: none;
}

.btn-up {
  background: linear-gradient(135deg, #00d4aa, #00aa88);
  color: #fff;
}

.btn-down {
  background: linear-gradient(135deg, #ff6b35, #f7931e);
  color: #fff;
}

.btn-stop {
  background: linear-gradient(135deg, #ff4444, #cc0000);
  color: #fff;
}

.btn-manual:hover {
  opacity: 0.9;
}

.btn-manual:active {
  transform: scale(0.98);
}
</style>
