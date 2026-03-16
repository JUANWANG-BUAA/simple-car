<template>
  <div class="dashboard">
    <h1 class="page-title">系统概览</h1>
    
    <div class="dashboard-grid">
      <!-- 云台状态卡片 -->
      <div class="card">
        <div class="card-header">
          <h3>云台</h3>
          <router-link to="/gimbal" class="link">控制 &rarr;</router-link>
        </div>
        <div class="card-body">
          <div class="status-row">
            <span class="status-name">状态</span>
            <span class="status-badge" :class="hardware.gimbal.enabled ? 'badge-on' : 'badge-off'">
              {{ hardware.gimbal.enabled ? '运行' : '停止' }}
            </span>
          </div>
          <div class="param-grid">
            <div class="param">
              <span class="param-label">Yaw</span>
              <span class="param-value">{{ hardware.gimbal.yaw.toFixed(1) }}°</span>
            </div>
            <div class="param">
              <span class="param-label">Pitch</span>
              <span class="param-value">{{ hardware.gimbal.pitch.toFixed(1) }}°</span>
            </div>
            <div class="param">
              <span class="param-label">Roll</span>
              <span class="param-value">{{ hardware.gimbal.roll.toFixed(1) }}°</span>
            </div>
          </div>
        </div>
      </div>

      <!-- 升降状态卡片 -->
      <div class="card">
        <div class="card-header">
          <h3>升降平台</h3>
          <router-link to="/lift" class="link">控制 &rarr;</router-link>
        </div>
        <div class="card-body">
          <div class="status-row">
            <span class="status-name">状态</span>
            <span class="status-badge" :class="hardware.lift.enabled ? 'badge-on' : 'badge-off'">
              {{ hardware.lift.enabled ? '运行' : '停止' }}
            </span>
          </div>
          <div class="progress-section">
            <div class="progress-header">
              <span>当前位置</span>
              <span>{{ hardware.lift.position_mm.toFixed(0) }} mm</span>
            </div>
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

      <!-- 底盘状态卡片 -->
      <div class="card">
        <div class="card-header">
          <h3>底盘</h3>
          <router-link to="/chassis" class="link">控制 &rarr;</router-link>
        </div>
        <div class="card-body">
          <div class="param-grid">
            <div class="param">
              <span class="param-label">档位</span>
              <span class="param-value">{{ hardware.chassis.gear }}</span>
            </div>
            <div class="param">
              <span class="param-label">速度</span>
              <span class="param-value">{{ hardware.chassis.speed.toFixed(2) }} m/s</span>
            </div>
            <div class="param">
              <span class="param-label">转向角</span>
              <span class="param-value">{{ hardware.chassis.steering.toFixed(1) }}°</span>
            </div>
          </div>
          <div class="odom-row">
            <span class="odom-label">里程:</span>
            <span class="odom-value">
              X:{{ hardware.chassis.odom_x.toFixed(2) }} 
              Y:{{ hardware.chassis.odom_y.toFixed(2) }}
            </span>
          </div>
        </div>
      </div>

      <!-- 序列状态卡片 -->
      <div class="card">
        <div class="card-header">
          <h3>序列执行</h3>
          <router-link to="/sequence" class="link">管理 &rarr;</router-link>
        </div>
        <div class="card-body">
          <div class="status-row">
            <span class="status-name">状态</span>
            <span class="status-badge" :class="hardware.sequenceRunning ? 'badge-on' : 'badge-off'">
              {{ hardware.sequenceRunning ? '运行中' : '空闲' }}
            </span>
          </div>
        </div>
      </div>
    </div>

    <!-- 日志区域 -->
    <div class="card log-card">
      <div class="card-header">
        <h3>系统日志</h3>
        <button class="btn-text" @click="clearLogs">清空</button>
      </div>
      <div class="log-body">
        <div v-if="hardware.logs.length === 0" class="log-empty">
          暂无日志
        </div>
        <div v-else class="log-list">
          <div 
            v-for="(log, index) in recentLogs" 
            :key="index"
            class="log-item"
            :class="'log-' + log.level"
          >
            <span class="log-time">{{ log.time }}</span>
            <span class="log-message">{{ log.message }}</span>
          </div>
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
  return hardware.logs.slice(-20).reverse()
})

function clearLogs() {
  hardware.clearLogs()
}
</script>

<style scoped>
.dashboard {
  max-width: 1200px;
  margin: 0 auto;
}

.page-title {
  font-size: 20px;
  font-weight: 600;
  color: #2c3e50;
  margin-bottom: 20px;
}

.dashboard-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 16px;
  margin-bottom: 16px;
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

.link {
  font-size: 12px;
  color: #3498db;
  text-decoration: none;
}

.link:hover {
  text-decoration: underline;
}

.card-body {
  padding: 16px;
}

.status-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.status-name {
  font-size: 13px;
  color: #666;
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

.param-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
}

.param {
  text-align: center;
}

.param-label {
  display: block;
  font-size: 11px;
  color: #999;
  margin-bottom: 4px;
}

.param-value {
  display: block;
  font-size: 16px;
  font-weight: 600;
  color: #333;
  font-family: 'Consolas', monospace;
}

.progress-section {
  margin-top: 8px;
}

.progress-header {
  display: flex;
  justify-content: space-between;
  font-size: 12px;
  color: #666;
  margin-bottom: 6px;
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

.odom-row {
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px solid #eee;
  font-size: 12px;
}

.odom-label {
  color: #999;
  margin-right: 8px;
}

.odom-value {
  color: #666;
  font-family: 'Consolas', monospace;
}

.log-card {
  grid-column: 1 / -1;
}

.btn-text {
  padding: 4px 8px;
  background: transparent;
  color: #999;
  font-size: 12px;
}

.btn-text:hover {
  color: #666;
}

.log-body {
  padding: 0;
  max-height: 200px;
  overflow-y: auto;
}

.log-empty {
  padding: 32px;
  text-align: center;
  color: #999;
  font-size: 13px;
}

.log-list {
  padding: 8px 0;
}

.log-item {
  display: flex;
  gap: 12px;
  padding: 6px 16px;
  font-size: 12px;
  border-bottom: 1px solid #f5f5f5;
}

.log-item:last-child {
  border-bottom: none;
}

.log-time {
  color: #999;
  font-family: 'Consolas', monospace;
  white-space: nowrap;
}

.log-message {
  color: #555;
}

.log-info .log-message {
  color: #333;
}

.log-warn .log-message {
  color: #f39c12;
}

.log-error .log-message {
  color: #e74c3c;
}
</style>
