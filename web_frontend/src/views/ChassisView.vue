<template>
  <div class="chassis-view">
    <h2 class="page-title">🚗 底盘控制</h2>
    
    <div class="control-grid">
      <!-- 状态显示 -->
      <div class="info-card">
        <h3>车辆状态</h3>
        <div class="status-grid">
          <div class="status-box">
            <span class="box-label">档位</span>
            <span class="box-value gear">{{ hardware.chassis.gear }}</span>
          </div>
          <div class="status-box">
            <span class="box-label">速度</span>
            <span class="box-value">{{ hardware.chassis.speed.toFixed(2) }} m/s</span>
          </div>
          <div class="status-box">
            <span class="box-label">转向角</span>
            <span class="box-value">{{ hardware.chassis.steering.toFixed(1) }}°</span>
          </div>
          <div class="status-box">
            <span class="box-label">电池电压</span>
            <span class="box-value">{{ hardware.chassis.battery_voltage.toFixed(1) }}V</span>
          </div>
          <div class="status-box">
            <span class="box-label">电池电量</span>
            <span class="box-value" :class="batteryClass">{{ hardware.chassis.battery_soc.toFixed(1) }}%</span>
          </div>
        </div>
        
        <!-- 里程计 -->
        <div class="odometry">
          <h4>里程计</h4>
          <div class="odom-grid">
            <div class="odom-item">
              <span class="odom-label">X</span>
              <span class="odom-value">{{ hardware.chassis.odom_x.toFixed(3) }} m</span>
            </div>
            <div class="odom-item">
              <span class="odom-label">Y</span>
              <span class="odom-value">{{ hardware.chassis.odom_y.toFixed(3) }} m</span>
            </div>
            <div class="odom-item">
              <span class="odom-label">θ</span>
              <span class="odom-value">{{ hardware.chassis.odom_theta.toFixed(2) }}°</span>
            </div>
          </div>
          <button class="btn-reset" @click="resetOdometry">重置里程计</button>
        </div>
      </div>
      
      <!-- 方向控制 -->
      <div class="control-card">
        <h3>方向控制</h3>
        <div class="direction-pad">
          <div class="dpad-row">
            <button 
              class="dpad-btn"
              :class="{ active: activeDirection === 'forward' }"
              @mousedown="startMove('forward')"
              @mouseup="stopMove"
              @mouseleave="stopMove"
            >
              ⬆️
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
              ⬅️
            </button>
            <button class="dpad-btn stop" @click="stopMove">⏹️</button>
            <button 
              class="dpad-btn"
              :class="{ active: activeDirection === 'right' }"
              @mousedown="startMove('right')"
              @mouseup="stopMove"
              @mouseleave="stopMove"
            >
              ➡️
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
              ⬇️
            </button>
          </div>
        </div>
        
        <!-- 参数设置 -->
        <div class="params">
          <div class="param-row">
            <label>速度 (0-2 m/s)</label>
            <input type="range" min="0" max="2" step="0.1" v-model="speed" />
            <span class="param-value">{{ speed }} m/s</span>
          </div>
          <div class="param-row">
            <label>转向角 (±30°)</label>
            <input type="range" min="-30" max="30" step="1" v-model="steering" />
            <span class="param-value">{{ steering }}°</span>
          </div>
        </div>
      </div>
      
      <!-- 快捷操作 -->
      <div class="control-card">
        <h3>快捷操作</h3>
        <div class="quick-actions">
          <button class="btn-quick" @click="setSpeed(0.1)">🐢 低速 (0.1)</button>
          <button class="btn-quick" @click="setSpeed(0.5)">🚶 中速 (0.5)</button>
          <button class="btn-quick" @click="setSpeed(1.0)">🏃 高速 (1.0)</button>
          <button class="btn-quick" @click="setSpeed(2.0)">🚀 极速 (2.0)</button>
        </div>
        
        <div class="steering-presets">
          <h4>转向预设</h4>
          <div class="steering-buttons">
            <button class="btn-steer" @click="setSteering(-30)">左30°</button>
            <button class="btn-steer" @click="setSteering(-15)">左15°</button>
            <button class="btn-steer" @click="setSteering(0)">直行</button>
            <button class="btn-steer" @click="setSteering(15)">右15°</button>
            <button class="btn-steer" @click="setSteering(30)">右30°</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useHardwareStore } from '../stores/hardware'
import wsClient from '../utils/websocket'

const hardware = useHardwareStore()

const speed = ref(0.5)
const steering = ref(0)
const activeDirection = ref(null)

const batteryClass = computed(() => {
  const soc = hardware.chassis.battery_soc
  if (soc > 50) return 'good'
  if (soc > 20) return 'warning'
  return 'danger'
})

function setSpeed(val) {
  speed.value = val
}

function setSteering(val) {
  steering.value = val
}

function startMove(direction) {
  activeDirection.value = direction
  
  let dir = direction
  let steer = parseFloat(steering.value)
  
  if (direction === 'left') {
    dir = 'forward'
    steer = -Math.abs(steer || 15)
  } else if (direction === 'right') {
    dir = 'forward'
    steer = Math.abs(steer || 15)
  }
  
  wsClient.send('chassis.move', {
    direction: dir,
    speed: parseFloat(speed.value),
    steering: steer
  })
}

function stopMove() {
  activeDirection.value = null
  wsClient.send('chassis.stop')
}

function resetOdometry() {
  wsClient.send('chassis.reset_odometry')
}
</script>

<style scoped>
.chassis-view {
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

/* 状态网格 */
.status-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 10px;
  margin-bottom: 20px;
}

.status-box {
  background: #0a0e17;
  border-radius: 8px;
  padding: 15px;
  text-align: center;
}

.box-label {
  display: block;
  font-size: 12px;
  color: #8899a6;
  margin-bottom: 5px;
}

.box-value {
  display: block;
  font-size: 18px;
  font-weight: 600;
  color: #e0e6ed;
  font-family: 'Consolas', monospace;
}

.box-value.gear {
  color: #00d4ff;
  font-size: 24px;
}

.box-value.good { color: #00d4aa; }
.box-value.warning { color: #ffaa00; }
.box-value.danger { color: #ff4444; }

/* 里程计 */
.odometry {
  background: #0a0e17;
  border-radius: 8px;
  padding: 15px;
}

.odometry h4 {
  margin: 0 0 10px 0;
  font-size: 14px;
  color: #8899a6;
}

.odom-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 10px;
  margin-bottom: 15px;
}

.odom-item {
  text-align: center;
}

.odom-label {
  display: block;
  font-size: 12px;
  color: #8899a6;
}

.odom-value {
  display: block;
  font-size: 16px;
  font-weight: 500;
  color: #00d4ff;
  font-family: 'Consolas', monospace;
}

.btn-reset {
  width: 100%;
  padding: 10px;
  background: #2a3441;
  border: none;
  border-radius: 4px;
  color: #e0e6ed;
  font-size: 12px;
  cursor: pointer;
  transition: background 0.2s;
}

.btn-reset:hover {
  background: #3a4451;
}

/* 方向控制 */
.direction-pad {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
  margin-bottom: 20px;
}

.dpad-row {
  display: flex;
  gap: 10px;
}

.dpad-btn {
  width: 80px;
  height: 80px;
  background: #2a3441;
  border: none;
  border-radius: 12px;
  font-size: 24px;
  cursor: pointer;
  transition: all 0.2s;
  user-select: none;
}

.dpad-btn:hover {
  background: #3a4451;
}

.dpad-btn:active, .dpad-btn.active {
  background: #00d4ff;
  transform: scale(0.95);
}

.dpad-btn.stop {
  background: #ff4444;
}

.dpad-btn.stop:hover {
  background: #ff6666;
}

/* 参数 */
.params {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.param-row {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.param-row label {
  font-size: 12px;
  color: #8899a6;
}

.param-row input[type="range"] {
  width: 100%;
}

.param-value {
  text-align: right;
  font-family: 'Consolas', monospace;
  color: #00d4ff;
}

/* 快捷操作 */
.quick-actions {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 10px;
  margin-bottom: 20px;
}

.btn-quick {
  padding: 15px;
  background: #2a3441;
  border: none;
  border-radius: 8px;
  color: #e0e6ed;
  font-size: 14px;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-quick:hover {
  background: #3a4451;
}

.steering-presets h4 {
  margin: 0 0 10px 0;
  font-size: 14px;
  color: #8899a6;
}

.steering-buttons {
  display: flex;
  gap: 5px;
}

.btn-steer {
  flex: 1;
  padding: 10px 5px;
  background: #2a3441;
  border: none;
  border-radius: 4px;
  color: #e0e6ed;
  font-size: 12px;
  cursor: pointer;
  transition: background 0.2s;
}

.btn-steer:hover {
  background: #3a4451;
}
</style>
