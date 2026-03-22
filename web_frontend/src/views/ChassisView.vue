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

.card-body {
  padding: 20px;
}

.status-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
  margin-bottom: 16px;
}

.status-item {
  text-align: center;
  padding: 16px 12px;
  background: var(--bg-primary);
  border-radius: 10px;
  transition: all var(--transition-fast);
}

.status-item:hover {
  background: var(--bg-hover);
  transform: translateY(-2px);
}

.status-label {
  display: block;
  font-size: 11px;
  color: var(--text-muted);
  margin-bottom: 8px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.status-value {
  display: block;
  font-size: 20px;
  font-weight: 700;
  color: var(--text-primary);
  font-family: 'Consolas', monospace;
}

.gear {
  font-size: 24px;
  color: var(--primary-color);
}

.odom-section {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px;
  background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%);
  border-radius: 10px;
  font-size: 12px;
  border: 1px solid #bae6fd;
}

.odom-label {
  color: var(--text-muted);
  font-weight: 600;
}

.odom-value {
  color: var(--text-secondary);
  font-family: 'Consolas', monospace;
  flex: 1;
  font-weight: 500;
}

.btn-text {
  padding: 6px 12px;
  background: var(--info-bg);
  color: var(--info-color);
  font-size: 12px;
  font-weight: 500;
  border-radius: 6px;
}

.btn-text:hover {
  background: #bfdbfe;
}

.dpad {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
}

.dpad-row {
  display: flex;
  gap: 10px;
}

.dpad-btn {
  width: 70px;
  height: 70px;
  background: var(--bg-primary);
  border: 2px solid var(--border-color);
  border-radius: 12px;
  font-size: 24px;
  color: var(--text-secondary);
  transition: all var(--transition-fast);
}

.dpad-btn:hover {
  background: var(--bg-hover);
  border-color: var(--primary-color);
  transform: scale(1.05);
}

.dpad-btn.active {
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
  color: #fff;
  border-color: transparent;
  box-shadow: 0 4px 12px rgba(99, 102, 241, 0.4);
  transform: scale(1.05);
}

.dpad-btn.stop {
  background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%);
  color: #b45309;
  border-color: #fcd34d;
}

.dpad-btn.stop:hover {
  background: linear-gradient(135deg, #fde68a 0%, #fcd34d 100%);
  box-shadow: 0 4px 12px rgba(245, 158, 11, 0.3);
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

.unit {
  font-size: 13px;
  color: var(--text-secondary);
  min-width: 80px;
  text-align: right;
  font-weight: 600;
}

.preset-row {
  display: flex;
  gap: 10px;
  margin-bottom: 20px;
}

.btn-preset {
  flex: 1;
  padding: 12px;
  background: var(--bg-primary);
  border: 2px solid var(--border-color);
  border-radius: 10px;
  color: var(--text-secondary);
  font-size: 12px;
  font-weight: 600;
  transition: all var(--transition-fast);
}

.btn-preset:hover {
  background: var(--primary-color);
  border-color: var(--primary-color);
  color: #fff;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(99, 102, 241, 0.3);
}

.steering-presets {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.preset-label {
  font-size: 13px;
  color: var(--text-secondary);
  font-weight: 500;
}

.btn-steer {
  padding: 8px 14px;
  background: var(--bg-primary);
  border: 2px solid var(--border-color);
  border-radius: 8px;
  color: var(--text-secondary);
  font-size: 12px;
  font-weight: 600;
  transition: all var(--transition-fast);
}

.btn-steer:hover {
  background: var(--info-color);
  border-color: var(--info-color);
  color: #fff;
  transform: translateY(-2px);
}

/* 移动端适配 */
@media (max-width: 768px) {
  .chassis-view {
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
  
  .card-header {
    padding: 14px 16px;
  }
  
  .card-header h3 {
    font-size: 15px;
  }
  
  .card-body {
    padding: 16px;
  }
  
  .status-grid {
    grid-template-columns: repeat(3, 1fr);
    gap: 8px;
    margin-bottom: 12px;
  }
  
  .status-item {
    padding: 12px 8px;
  }
  
  .status-label {
    font-size: 10px;
    margin-bottom: 6px;
  }
  
  .status-value {
    font-size: 16px;
  }
  
  .gear {
    font-size: 20px;
  }
  
  .odom-section {
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
    padding: 12px;
    font-size: 12px;
  }
  
  .odom-value {
    font-size: 11px;
    word-break: break-all;
  }
  
  .btn-text {
    align-self: flex-end;
  }
  
  /* 方向控制优化 */
  .dpad {
    gap: 12px;
  }
  
  .dpad-row {
    gap: 12px;
  }
  
  .dpad-btn {
    width: 80px;
    height: 80px;
    font-size: 28px;
    border-radius: 16px;
  }
  
  /* 参数设置优化 */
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
    align-items: stretch;
  }
  
  .input-row input[type="range"] {
    width: 100%;
  }
  
  .unit {
    text-align: center;
    font-size: 14px;
    min-width: auto;
  }
  
  /* 预设按钮优化 */
  .preset-row {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 8px;
    margin-bottom: 16px;
  }
  
  .btn-preset {
    padding: 14px 8px;
    font-size: 13px;
  }
  
  /* 转向预设优化 */
  .steering-presets {
    justify-content: center;
  }
  
  .preset-label {
    width: 100%;
    text-align: center;
    margin-bottom: 8px;
  }
  
  .btn-steer {
    flex: 1;
    min-width: 60px;
    padding: 12px 8px;
    font-size: 13px;
  }
}
</style>
