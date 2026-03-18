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

.dashboard-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 20px;
  margin-bottom: 20px;
}

.card {
  background: var(--bg-card);
  border-radius: var(--border-radius);
  box-shadow: var(--shadow-sm);
  border: 1px solid var(--border-color);
  transition: all var(--transition-normal);
  overflow: hidden;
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

.link {
  font-size: 12px;
  color: var(--primary-color);
  text-decoration: none;
  font-weight: 500;
  transition: all var(--transition-fast);
}

.link:hover {
  color: var(--primary-hover);
  text-decoration: underline;
}

.card-body {
  padding: 20px;
}

.status-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.status-name {
  font-size: 13px;
  color: var(--text-secondary);
}

.status-badge {
  padding: 4px 12px;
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

.param-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
}

.param {
  text-align: center;
  padding: 12px;
  background: var(--bg-primary);
  border-radius: 8px;
  transition: all var(--transition-fast);
}

.param:hover {
  background: var(--bg-hover);
  transform: scale(1.02);
}

.param-label {
  display: block;
  font-size: 11px;
  color: var(--text-muted);
  margin-bottom: 6px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.param-value {
  display: block;
  font-size: 18px;
  font-weight: 700;
  color: var(--text-primary);
  font-family: 'Consolas', monospace;
}

.progress-section {
  margin-top: 12px;
}

.progress-header {
  display: flex;
  justify-content: space-between;
  font-size: 12px;
  color: var(--text-secondary);
  margin-bottom: 8px;
  font-weight: 500;
}

.progress-bar {
  height: 10px;
  background: var(--bg-primary);
  border-radius: 5px;
  overflow: hidden;
  box-shadow: inset 0 1px 3px rgba(0,0,0,0.1);
}

.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, #6366f1 0%, #8b5cf6 50%, #a78bfa 100%);
  transition: width 0.3s ease;
  border-radius: 5px;
  box-shadow: 0 0 10px rgba(99, 102, 241, 0.4);
}

.progress-labels {
  display: flex;
  justify-content: space-between;
  font-size: 10px;
  color: var(--text-muted);
  margin-top: 6px;
  font-weight: 500;
}

.odom-row {
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid var(--border-color);
  font-size: 12px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.odom-label {
  color: var(--text-muted);
  font-weight: 500;
}

.odom-value {
  color: var(--text-secondary);
  font-family: 'Consolas', monospace;
  font-weight: 500;
}

.log-card {
  grid-column: 1 / -1;
}

.btn-text {
  padding: 6px 12px;
  background: transparent;
  color: var(--text-muted);
  font-size: 12px;
  font-weight: 500;
  border-radius: 6px;
}

.btn-text:hover {
  background: var(--bg-hover);
  color: var(--text-secondary);
}

.log-body {
  padding: 0;
  max-height: 220px;
  overflow-y: auto;
}

.log-empty {
  padding: 40px;
  text-align: center;
  color: var(--text-muted);
  font-size: 13px;
}

.log-list {
  padding: 8px 0;
}

.log-item {
  display: flex;
  gap: 16px;
  padding: 10px 20px;
  font-size: 12px;
  border-bottom: 1px solid var(--border-color);
  transition: all var(--transition-fast);
}

.log-item:hover {
  background: var(--bg-hover);
}

.log-item:last-child {
  border-bottom: none;
}

.log-time {
  color: var(--text-muted);
  font-family: 'Consolas', monospace;
  white-space: nowrap;
  font-weight: 500;
}

.log-message {
  color: var(--text-secondary);
}

.log-info .log-message {
  color: var(--text-primary);
}

.log-warn .log-message {
  color: var(--warning-color);
}

.log-error .log-message {
  color: var(--danger-color);
}
</style>
