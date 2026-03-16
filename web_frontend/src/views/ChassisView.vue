<template>
  <div class="chassis-view">
    <h1 class="page-title">底盘控制</h1>
    
    <div class="control-grid">
      <!-- 状态显示 -->
      <div class="card">
        <div class="card-header">
          <h3>车辆状态</h3>
        </div>
        <div class="card-body">
          <div class="status-grid">
            <div class="status-item">
              <span class="status-label">档位</span>
              <span class="status-value gear">{{ hardware.chassis.gear }}</span>
            </div>
            <div class="status-item">
              <span class="status-label">速度</span>
              <span class="status-value">{{ hardware.chassis.speed.toFixed(2) }} m/s</span>
            </div>
            <div class="status-item">
              <span class="status-label">转向角</span>
              <span class="status-value">{{ hardware.chassis.steering.toFixed(1) }}°</span>
            </div>
          </div>
          <div class="odom-section">
            <span class="odom-label">里程计</span>
            <span class="odom-value">
              X: {{ hardware.chassis.odom_x.toFixed(3) }} 
              Y: {{ hardware.chassis.odom_y.toFixed(3) }} 
              θ: {{ hardware.chassis.odom_theta.toFixed(2) }}°
            </span>
            <button class="btn-text" @click="resetOdometry">重置</button>
          </div>
        </div>
      </div>

      <!-- 方向控制 -->
      <div class="card">
        <div class="card-header">
          <h3>方向控制</h3>
        </div>
        <div class="card-body">
          <div class="dpad">
            <div class="dpad-row">
              <button 
                class="dpad-btn"
                :class="{ active: activeDirection === 'forward' }"
                @mousedown="startMove('forward')"
                @mouseup="stopMove"
                @mouseleave="stopMove"
              >
                ▲
              </button>
            </div>
            <div class="dpad-row">
              <button 
                class="dpad-btn"
                :class="{ active: activeDirection === 'left' }"
                @mousedown="startMove('left')"
                @mouseup="stopMove"
                @mouseleave="stopMove"
              >
                ◀
              </button>
              <button class="dpad-btn stop" @click="stopMove">■</button>
              <button 
                class="dpad-btn"
                :class="{ active: activeDirection === 'right' }"
                @mousedown="startMove('right')"
                @mouseup="stopMove"
                @mouseleave="stopMove"
              >
                ▶
              </button>
            </div>
            <div class="dpad-row">
              <button 
                class="dpad-btn"
                :class="{ active: activeDirection === 'backward' }"
                @mousedown="startMove('backward')"
                @mouseup="stopMove"
                @mouseleave="stopMove"
              >
                ▼
              </button>
            </div>
          </div>
        </div>
      </div>

      <!-- 参数设置 -->
      <div class="card">
        <div class="card-header">
          <h3>参数设置</h3>
        </div>
        <div class="card-body">
          <div class="control-group">
            <label>速度 (0-2 m/s)</label>
            <div class="input-row">
              <input type="range" min="0" max="2" step="0.1" v-model.number="speed" />
              <span class="unit">{{ speed.toFixed(1) }} m/s</span>
            </div>
          </div>
          <div class="control-group">
            <label>转向角 (±30°)</label>
            <div class="input-row">
              <input type="range" min="-30" max="30" step="1" v-model.number="steering" />
              <span class="unit">{{ steering }}°</span>
            </div>
          </div>
          <div class="preset-row">
            <button class="btn-preset" @click="setSpeed(0.1)">低速</button>
            <button class="btn-preset" @click="setSpeed(0.5)">中速</button>
            <button class="btn-preset" @click="setSpeed(1.0)">高速</button>
            <button class="btn-preset" @click="setSpeed(2.0)">极速</button>
          </div>
          <div class="steering-presets">
            <span class="preset-label">转向:</span>
            <button class="btn-steer" @click="setSteering(-30)">-30°</button>
            <button class="btn-steer" @click="setSteering(-15)">-15°</button>
            <button class="btn-steer" @click="setSteering(0)">0°</button>
            <button class="btn-steer" @click="setSteering(15)">+15°</button>
            <button class="btn-steer" @click="setSteering(30)">+30°</button>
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
const STORAGE_KEY = 'chassis_settings'

function loadCachedValues() {
  try {
    const cached = localStorage.getItem(STORAGE_KEY)
    if (cached) {
      const values = JSON.parse(cached)
      return {
        speed: values.speed ?? 0.5,
        steering: values.steering ?? 0
      }
    }
  } catch (e) {
    console.error('Failed to load cached values:', e)
  }
  return { speed: 0.5, steering: 0 }
}

function saveCachedValues(values) {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(values))
  } catch (e) {
    console.error('Failed to save cached values:', e)
  }
}

const cached = loadCachedValues()
const speed = ref(cached.speed)
const steering = ref(cached.steering)
const activeDirection = ref(null)

watch([speed, steering], ([spd, str]) => {
  saveCachedValues({ speed: spd, steering: str })
}, { deep: true })

function startMove(direction) {
  activeDirection.value = direction
  let moveSteering = 0
  
  if (direction === 'left') moveSteering = -steering.value
  else if (direction === 'right') moveSteering = steering.value
  
  wsClient.send('chassis.move', {
    direction: direction === 'forward' ? 'forward' : direction === 'backward' ? 'backward' : 'forward',
    speed: speed.value,
    steering: moveSteering
  })
}

function stopMove() {
  activeDirection.value = null
  wsClient.send('chassis.stop')
}

function setSpeed(val) {
  speed.value = val
}

function setSteering(val) {
  steering.value = val
}

function resetOdometry() {
  wsClient.send('chassis.reset_odometry')
}
</script>

<style scoped>
.chassis-view {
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
  padding: 12px 16px;
  border-bottom: 1px solid #eee;
}

.card-header h3 {
  font-size: 14px;
  font-weight: 600;
  color: #555;
}

.card-body {
  padding: 16px;
}

.status-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
  margin-bottom: 16px;
}

.status-item {
  text-align: center;
  padding: 12px;
  background: #f8f9fa;
  border-radius: 4px;
}

.status-label {
  display: block;
  font-size: 11px;
  color: #999;
  margin-bottom: 6px;
}

.status-value {
  display: block;
  font-size: 16px;
  font-weight: 600;
  color: #333;
  font-family: 'Consolas', monospace;
}

.gear {
  font-size: 20px;
}

.odom-section {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px;
  background: #f8f9fa;
  border-radius: 4px;
  font-size: 12px;
}

.odom-label {
  color: #999;
}

.odom-value {
  color: #666;
  font-family: 'Consolas', monospace;
  flex: 1;
}

.btn-text {
  padding: 4px 8px;
  background: transparent;
  color: #3498db;
  font-size: 12px;
}

.btn-text:hover {
  text-decoration: underline;
}

.dpad {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
}

.dpad-row {
  display: flex;
  gap: 8px;
}

.dpad-btn {
  width: 60px;
  height: 60px;
  background: #f8f9fa;
  border: 1px solid #e0e0e0;
  border-radius: 4px;
  font-size: 20px;
  color: #555;
}

.dpad-btn:hover {
  background: #e9ecef;
}

.dpad-btn.active {
  background: #3498db;
  color: #fff;
  border-color: #3498db;
}

.dpad-btn.stop {
  background: #fff3cd;
  color: #856404;
  border-color: #ffeeba;
}

.dpad-btn.stop:hover {
  background: #ffeeba;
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

.unit {
  font-size: 12px;
  color: #666;
  min-width: 80px;
  text-align: right;
}

.preset-row {
  display: flex;
  gap: 8px;
  margin-bottom: 16px;
}

.btn-preset {
  flex: 1;
  padding: 8px;
  background: #f8f9fa;
  border: 1px solid #e0e0e0;
  color: #555;
  font-size: 12px;
}

.btn-preset:hover {
  background: #e9ecef;
}

.steering-presets {
  display: flex;
  align-items: center;
  gap: 8px;
}

.preset-label {
  font-size: 12px;
  color: #666;
}

.btn-steer {
  padding: 6px 10px;
  background: #f8f9fa;
  border: 1px solid #e0e0e0;
  color: #555;
  font-size: 12px;
}

.btn-steer:hover {
  background: #e9ecef;
}
</style>
