<template>
  <div class="dashboard">
    <h2 class="page-title">系统总览</h2>
    
    <div class="status-grid">
      <!-- 连接状态 -->
      <div class="status-card" :class="{ connected: hardware.connected }">
        <div class="status-icon">{{ hardware.connected ? '✅' : '❌' }}</div>
        <div class="status-label">WebSocket</div>
        <div class="status-value">{{ hardware.connected ? '已连接' : '未连接' }}</div>
      </div>
      
      <!-- 序列状态 -->
      <div class="status-card" :class="{ running: hardware.sequenceRunning }">
        <div class="status-icon">{{ hardware.sequenceRunning ? '▶️' : '⏹️' }}</div>
        <div class="status-label">序列执行</div>
        <div class="status-value">{{ hardware.sequenceRunning ? '运行中' : '空闲' }}</div>
      </div>
      
      <!-- 电池状态 -->
      <div class="status-card">
        <div class="status-icon">🔋</div>
        <div class="status-label">电池电量</div>
        <div class="status-value">{{ hardware.chassis.battery_soc.toFixed(1) }}%</div>
        <div class="status-sub">{{ hardware.chassis.battery_voltage.toFixed(1) }}V</div>
      </div>
    </div>
    
    <!-- 实时状态卡片 -->
    <div class="data-grid">
      <!-- 云台状态 -->
      <div class="data-card">
        <div class="card-header">
          <span class="card-icon">🎥</span>
          <span>云台状态</span>
          <router-link to="/gimbal" class="card-link">控制 →</router-link>
        </div>
        <div class="data-row">
          <span class="data-label">偏航角 (Yaw)</span>
          <span class="data-value">{{ hardware.gimbal.yaw.toFixed(2) }}°</span>
        </div>
        <div class="data-row">
          <span class="data-label">俯仰角 (Pitch)</span>
          <span class="data-value">{{ hardware.gimbal.pitch.toFixed(2) }}°</span>
        </div>
        <div class="data-row">
          <span class="data-label">翻滚角 (Roll)</span>
          <span class="data-value">{{ hardware.gimbal.roll.toFixed(2) }}°</span>
        </div>
      </div>
      
      <!-- 升降状态 -->
      <div class="data-card">
        <div class="card-header">
          <span class="card-icon">⬆️</span>
          <span>升降状态</span>
          <router-link to="/lift" class="card-link">控制 →</router-link>
        </div>
        <div class="data-row">
          <span class="data-label">当前位置</span>
          <span class="data-value">{{ hardware.lift.position_mm.toFixed(1) }} mm</span>
        </div>
        <div class="data-row">
          <span class="data-label">目标位置</span>
          <span class="data-value">{{ hardware.lift.target_mm.toFixed(1) }} mm</span>
        </div>
      </div>
      
      <!-- 底盘状态 -->
      <div class="data-card">
        <div class="card-header">
          <span class="card-icon">🚗</span>
          <span>底盘状态</span>
          <router-link to="/chassis" class="card-link">控制 →</router-link>
        </div>
        <div class="data-row">
          <span class="data-label">档位</span>
          <span class="data-value">{{ hardware.chassis.gear }}</span>
        </div>
        <div class="data-row">
          <span class="data-label">速度</span>
          <span class="data-value">{{ hardware.chassis.speed.toFixed(2) }} m/s</span>
        </div>
        <div class="data-row">
          <span class="data-label">转向角</span>
          <span class="data-value">{{ hardware.chassis.steering.toFixed(1) }}°</span>
        </div>
        <div class="data-row">
          <span class="data-label">里程计</span>
          <span class="data-value">X:{{ hardware.chassis.odom_x.toFixed(2) }} Y:{{ hardware.chassis.odom_y.toFixed(2) }}</span>
        </div>
      </div>
    </div>
    
    <!-- 实时日志 -->
    <div class="log-section">
      <div class="section-header">
        <h3>📜 实时日志</h3>
        <router-link to="/logs" class="view-more">查看全部 →</router-link>
      </div>
      <div class="log-preview">
        <div 
          v-for="(log, i) in recentLogs" 
          :key="i"
          class="log-line"
          :class="log.level"
        >
          <span class="log-time">{{ log.time }}</span>
          <span class="log-message">{{ log.message }}</span>
        </div>
        <div v-if="hardware.logs.length === 0" class="log-empty">
          暂无日志...
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useHardwareStore } from '../stores/hardware'

const hardware = useHardwareStore()

const recentLogs = computed(() => {
  return hardware.logs.slice(-10).reverse()
})
</script>

<style scoped>
.dashboard {
  padding: 20px;
}

.page-title {
  margin: 0 0 20px 0;
  font-size: 24px;
  font-weight: 600;
  color: #e0e6ed;
}

/* 状态网格 */
.status-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 15px;
  margin-bottom: 20px;
}

.status-card {
  background: linear-gradient(135deg, #1a2332 0%, #0f1419 100%);
  border-radius: 12px;
  padding: 20px;
  border: 1px solid #2a3441;
  text-align: center;
  transition: all 0.3s;
}

.status-card.connected {
  border-color: #00d4aa;
  background: linear-gradient(135deg, #0a2a1f 0%, #0f1419 100%);
}

.status-card.running {
  border-color: #ff6b35;
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.8; }
}

.status-icon {
  font-size: 32px;
  margin-bottom: 10px;
}

.status-label {
  font-size: 12px;
  color: #8899a6;
  margin-bottom: 5px;
}

.status-value {
  font-size: 18px;
  font-weight: 600;
  color: #e0e6ed;
}

.status-sub {
  font-size: 12px;
  color: #8899a6;
  margin-top: 5px;
}

/* 数据网格 */
.data-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 15px;
  margin-bottom: 20px;
}

.data-card {
  background: linear-gradient(135deg, #1a2332 0%, #0f1419 100%);
  border-radius: 12px;
  padding: 20px;
  border: 1px solid #2a3441;
}

.card-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 15px;
  padding-bottom: 15px;
  border-bottom: 1px solid #2a3441;
  font-size: 16px;
  font-weight: 600;
}

.card-icon {
  font-size: 20px;
}

.card-link {
  margin-left: auto;
  font-size: 12px;
  color: #00d4ff;
  text-decoration: none;
}

.card-link:hover {
  text-decoration: underline;
}

.data-row {
  display: flex;
  justify-content: space-between;
  padding: 10px 0;
  border-bottom: 1px solid #1a2332;
}

.data-row:last-child {
  border-bottom: none;
}

.data-label {
  color: #8899a6;
  font-size: 14px;
}

.data-value {
  color: #e0e6ed;
  font-weight: 500;
  font-family: 'Consolas', monospace;
}

/* 日志区域 */
.log-section {
  background: linear-gradient(135deg, #1a2332 0%, #0f1419 100%);
  border-radius: 12px;
  padding: 20px;
  border: 1px solid #2a3441;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 15px;
  padding-bottom: 15px;
  border-bottom: 1px solid #2a3441;
}

.section-header h3 {
  margin: 0;
  font-size: 16px;
  font-weight: 600;
}

.view-more {
  font-size: 12px;
  color: #00d4ff;
  text-decoration: none;
}

.view-more:hover {
  text-decoration: underline;
}

.log-preview {
  background: #0a0e17;
  border-radius: 8px;
  padding: 15px;
  font-family: 'Consolas', monospace;
  font-size: 12px;
  height: 200px;
  overflow-y: auto;
}

.log-line {
  display: flex;
  gap: 10px;
  margin-bottom: 4px;
  padding: 2px 0;
}

.log-time {
  color: #8899a6;
  flex-shrink: 0;
}

.log-message {
  word-break: break-all;
}

.log-line.error { color: #ff4444; }
.log-line.warn { color: #ffaa00; }
.log-line.info { color: #00d4ff; }

.log-empty {
  color: #8899a6;
  text-align: center;
  padding: 40px;
}
</style>
