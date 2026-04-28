<template>
  <div class="dashboard" :class="{ 'page-entering': isEntering }">
    <!-- 页面标题 - Apple 风格大标题 -->
    <div class="page-header">
      <h1 class="page-title">系统概览</h1>
      <p class="page-subtitle">实时监控车辆各子系统状态</p>
    </div>

    <!-- 统计卡片网格 - Apple 风格大圆角卡片 -->
    <div class="stats-grid">
      <div class="stat-card" v-for="(stat, index) in stats" :key="index" :style="{ animationDelay: index * 50 + 'ms' }">
        <div class="stat-icon-wrapper" :class="stat.color">
          <Icon :name="stat.icon" size="lg" />
        </div>
        <div class="stat-content">
          <span class="stat-label">{{ stat.label }}</span>
          <span class="stat-value">{{ stat.value }}</span>
          <div class="stat-footer">
            <Badge :variant="stat.badgeVariant" dot v-if="stat.badge">
              {{ stat.badge }}
            </Badge>
            <span v-else class="stat-meta">{{ stat.meta }}</span>
          </div>
        </div>
      </div>
    </div>

    <!-- 详细状态卡片网格 -->
    <div class="cards-grid">
      <!-- 云台状态 -->
      <Card class="system-card">
        <template #header>
          <div class="card-title-section">
            <h3>云台姿态</h3>
            <p class="subtitle">实时角度数据</p>
          </div>
        </template>
        <template #actions>
          <router-link to="/gimbal" class="link-arrow">
            控制 <span class="arrow">→</span>
          </router-link>
        </template>
        <div class="params-row">
          <div class="param-item" v-for="axis in ['Yaw', 'Pitch', 'Roll']" :key="axis">
            <span class="param-label">{{ axis }}</span>
            <span class="param-value font-mono">
              {{ hardware.gimbal[axis.toLowerCase()].toFixed(1) }}°
            </span>
          </div>
        </div>
      </Card>

      <!-- 升降位置 -->
      <Card class="system-card">
        <template #header>
          <div class="card-title-section">
            <h3>升降位置</h3>
            <p class="subtitle">高度控制</p>
          </div>
        </template>
        <template #actions>
          <router-link to="/lift" class="link-arrow">
            控制 <span class="arrow">→</span>
          </router-link>
        </template>
        <div class="progress-section">
          <div class="progress-header">
            <span class="text-secondary">当前高度</span>
            <span class="font-mono text-primary font-semibold">
              {{ hardware.lift.position_mm.toFixed(0) }} mm
            </span>
          </div>
          <div class="progress-track">
            <div
              class="progress-fill"
              :style="{ width: Math.min((hardware.lift.position_mm / 1000) * 100, 100) + '%' }"
            ></div>
          </div>
          <div class="progress-labels">
            <span class="text-tertiary text-sm">0</span>
            <span class="text-tertiary text-sm">500</span>
            <span class="text-tertiary text-sm">1000 mm</span>
          </div>
        </div>
      </Card>

      <!-- 底盘状态 -->
      <Card class="system-card">
        <template #header>
          <div class="card-title-section">
            <h3>底盘状态</h3>
            <p class="subtitle">车辆运动数据</p>
          </div>
        </template>
        <template #actions>
          <router-link to="/chassis" class="link-arrow">
            控制 <span class="arrow">→</span>
          </router-link>
        </template>
        <div class="chassis-content">
          <div class="chassis-row">
            <div class="chassis-item">
              <span class="chassis-label">档位</span>
              <Badge variant="accent">{{ hardware.chassis.gear }}</Badge>
            </div>
            <div class="chassis-item">
              <span class="chassis-label">速度</span>
              <span class="font-mono">{{ hardware.chassis.speed.toFixed(2) }} m/s</span>
            </div>
            <div class="chassis-item">
              <span class="chassis-label">转向</span>
              <span class="font-mono">{{ hardware.chassis.steering.toFixed(1) }}°</span>
            </div>
          </div>
          <div class="odom-section">
            <span class="odom-label">里程</span>
            <div class="odom-values">
              <span class="odom-value">
                <span class="odom-axis">X</span>
                <span class="font-mono">{{ hardware.chassis.odom_x.toFixed(2) }}</span>
              </span>
              <span class="odom-value">
                <span class="odom-axis">Y</span>
                <span class="font-mono">{{ hardware.chassis.odom_y.toFixed(2) }}</span>
              </span>
            </div>
          </div>
        </div>
      </Card>

      <!-- 序列状态 -->
      <Card class="system-card">
        <template #header>
          <div class="card-title-section">
            <h3>序列执行</h3>
            <p class="subtitle">自动化任务</p>
          </div>
        </template>
        <template #actions>
          <router-link to="/sequence" class="link-arrow">
            管理 <span class="arrow">→</span>
          </router-link>
        </template>
        <div class="sequence-content">
          <div class="sequence-status-row">
            <span class="text-secondary">当前状态</span>
            <Badge
              :variant="hardware.sequenceRunning ? 'success' : 'default'"
              dot
            >
              {{ hardware.sequenceRunning ? '运行中' : '空闲' }}
            </Badge>
          </div>
          <div v-if="hardware.sequenceRunning" class="sequence-progress">
            <div class="progress-track">
              <div class="progress-fill indeterminate"></div>
            </div>
            <span class="text-tertiary text-sm">正在执行序列...</span>
          </div>
        </div>
      </Card>
    </div>

    <!-- 系统日志 -->
    <Card class="log-card">
      <template #header>
        <div class="card-title-section">
          <h3>系统日志</h3>
          <p class="subtitle">实时运行日志</p>
        </div>
      </template>
      <template #actions>
        <Button variant="ghost" size="sm" @click="clearLogs">
          清空日志
        </Button>
      </template>
      <div class="log-container">
        <div v-if="hardware.logs.length === 0" class="log-empty">
          <div class="empty-icon"><Icon name="terminal" size="lg" /></div>
          <span class="empty-text">暂无日志</span>
        </div>
        <div v-else class="log-list">
          <div
            v-for="(log, index) in recentLogs"
            :key="index"
            class="log-item"
            :class="'log-' + log.level"
          >
            <span class="log-time font-mono">{{ log.time }}</span>
            <span class="log-message">{{ log.message }}</span>
          </div>
        </div>
      </div>
    </Card>
  </div>
</template>

<script setup>
import { computed, ref, onMounted } from 'vue'
import { useHardwareStore } from '../stores/hardware'
import { Card, Badge, Button, Icon } from '../components/ui'

const hardware = useHardwareStore()
const isEntering = ref(true)

onMounted(() => {
  // 页面进入动画完成后移除标记
  setTimeout(() => {
    isEntering.value = false
  }, 300)
})

const recentLogs = computed(() => {
  return hardware.logs.slice(-20).reverse()
})

// 统计数据
const stats = computed(() => [
  {
    icon: 'gimbal',
    label: '云台状态',
    value: hardware.gimbal.enabled ? '运行中' : '已停止',
    badge: hardware.gimbal.enabled ? '在线' : '离线',
    badgeVariant: hardware.gimbal.enabled ? 'success' : 'default',
    color: 'purple'
  },
  {
    icon: 'lift',
    label: '升降平台',
    value: hardware.lift.position_mm.toFixed(0) + ' mm',
    badge: hardware.lift.enabled ? '运行' : '停止',
    badgeVariant: hardware.lift.enabled ? 'success' : 'default',
    color: 'blue'
  },
  {
    icon: 'vehicle',
    label: '底盘速度',
    value: hardware.chassis.speed.toFixed(2) + ' m/s',
    meta: '档位: ' + hardware.chassis.gear,
    color: 'green'
  },
  {
    icon: 'battery',
    label: '电池电量',
    value: hardware.chassis.battery_soc.toFixed(0) + '%',
    meta: hardware.chassis.battery_voltage.toFixed(1) + 'V',
    color: 'orange'
  }
])

function clearLogs() {
  hardware.clearLogs()
}
</script>

<style scoped lang="scss">
@use '../styles/design-system.scss' as *;
@use '../styles/mixins-v2.scss' as *;

.dashboard {
  @include page-container;
}

// 页面标题 - Apple 风格
.page-header {
  margin-bottom: var(--space-2);
}

.page-title {
  font-size: 34px;
  font-family: "Poppins", Arial, sans-serif; font-weight: 700;
  color: var(--text-primary);
  letter-spacing: -0.02em;
  margin: 0;
}

.page-subtitle {
  font-size: 17px;
  color: var(--text-tertiary); font-family: "Lora", Georgia, serif;
  margin: var(--space-1) 0 0;
  font-weight: 400;
}

// 移动端标题优化
@include mobile {
  .page-header {
    margin-bottom: var(--space-3);
  }
  
  .page-title {
    font-size: 28px;
  }
  
  .page-subtitle {
    font-size: 15px;
  }
  
  .stat-card {
    padding: var(--space-4);
  }
  
  .stat-icon-wrapper {
    width: 44px;
    height: 44px;
    
    .stat-icon {
      font-size: 22px;
    }
  }
  
  .stat-value {
    font-size: 20px;
  }
  
  .card-title-section {
    h3 {
      font-size: 18px;
    }
    
    .subtitle {
      font-size: 13px;
    }
  }
}

// 统计网格 - Apple 风格卡片
.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: var(--space-4);

  @include tablet {
    grid-template-columns: repeat(2, 1fr);
  }

  @include mobile {
    grid-template-columns: 1fr;
  }
}

.stat-card {
  background: var(--bg-primary);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-card);
  @include flex(row, flex-start, flex-start, var(--space-4));
  padding: var(--space-5);
  animation: slideUp var(--duration-normal) var(--ease-spring) backwards;
}

.stat-icon-wrapper {
  width: 48px;
  height: 48px;
  border-radius: var(--radius-xl);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;

  &.purple {
    background: var(--accent-subtle); color: var(--accent);
  }

  &.blue {
    background: var(--accent-blue-subtle); color: var(--accent-blue);
  }

  &.green {
    background: var(--accent-green-subtle); color: var(--accent-green);
  }

  &.orange {
    background: var(--accent-subtle); color: var(--accent);
  }

  .stat-icon {
    font-size: 24px;
  }
}

.stat-content {
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
  min-width: 0;
}

.stat-label {
  font-size: 13px;
  color: var(--text-tertiary); font-family: "Lora", Georgia, serif;
  font-weight: 500; font-family: "Poppins", Arial, sans-serif;
}

.stat-value {
  font-size: 22px;
  font-family: "Poppins", Arial, sans-serif; font-weight: 700;
  color: var(--text-primary);
  letter-spacing: -0.01em;
}

.stat-footer {
  margin-top: var(--space-1);
}

.stat-meta {
  font-size: 13px;
  color: var(--text-tertiary); font-family: "Lora", Georgia, serif;
}

// 卡片网格
.cards-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: var(--space-4);

  @include mobile {
    grid-template-columns: 1fr;
  }
}

.system-card {
  animation: slideUp var(--duration-normal) var(--ease-spring) backwards;
  animation-delay: 200ms;
}

.card-title-section {
  h3 {
    font-size: 20px;
    font-family: "Poppins", Arial, sans-serif; font-weight: 700;
    color: var(--text-primary);
    margin: 0;
    letter-spacing: -0.02em;
  }

  .subtitle {
    font-size: 14px;
    color: var(--text-tertiary); font-family: "Lora", Georgia, serif;
    margin: var(--space-1) 0 0;
  }
}

// 链接箭头
.link-arrow {
  @include flex(row, center, center, var(--space-1));
  font-size: 15px;
  font-weight: 500; font-family: "Poppins", Arial, sans-serif;
  color: var(--accent);
  transition: all var(--duration-fast) var(--ease-out);

  &:hover {
    color: var(--accent-hover);

    .arrow {
      transform: translateX(3px);
    }
  }

  .arrow {
    transition: transform var(--duration-fast) var(--ease-out);
  }
}

// 参数行
.params-row {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: var(--space-3);
}

.param-item {
  @include flex(column, center, center, var(--space-1));
  padding: var(--space-4);
  background: var(--bg-tertiary);
  border-radius: var(--radius-lg);
  transition: all var(--duration-fast) var(--ease-out);

  &:hover {
    background: var(--bg-primary);
    transform: scale(1.02);
  }
}

.param-label {
  font-size: 12px;
  font-weight: 600; font-family: "Poppins", Arial, sans-serif;
  color: var(--text-tertiary); font-family: "Lora", Georgia, serif;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.param-value {
  font-size: 22px;
  font-family: "Poppins", Arial, sans-serif; font-weight: 700;
  color: var(--text-primary);
}

// 进度条 - Apple 风格
.progress-section {
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
}

.progress-header {
  @include flex(row, center, space-between);
  font-size: 15px;
}

.progress-track {
  height: 8px;
  background: var(--bg-tertiary);
  border-radius: var(--radius-full);
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: var(--accent);
  border-radius: var(--radius-full);
  transition: width var(--duration-normal) var(--ease-out);

  &.indeterminate {
    width: 30%;
    animation: indeterminate 1.5s ease-in-out infinite;
  }
}

@keyframes indeterminate {
  0% { transform: translateX(-100%); }
  50% { transform: translateX(233%); }
  100% { transform: translateX(-100%); }
}

.progress-labels {
  @include flex(row, center, space-between);
}

// 底盘内容
.chassis-content {
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
}

.chassis-row {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: var(--space-3);
}

.chassis-item {
  @include flex(column, flex-start, flex-start, var(--space-1));
  padding: var(--space-3);
  background: var(--bg-tertiary);
  border-radius: var(--radius-lg);
}

.chassis-label {
  font-size: 12px;
  font-weight: 600; font-family: "Poppins", Arial, sans-serif;
  color: var(--text-tertiary); font-family: "Lora", Georgia, serif;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

// 里程
.odom-section {
  @include flex(row, center, space-between);
  padding: var(--space-3);
  background: var(--bg-tertiary);
  border-radius: var(--radius-lg);
}

.odom-label {
  font-size: 12px;
  font-weight: 600; font-family: "Poppins", Arial, sans-serif;
  color: var(--text-tertiary); font-family: "Lora", Georgia, serif;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.odom-values {
  @include flex(row, center, flex-end, var(--space-4));
}

.odom-value {
  @include flex(row, center, flex-start, var(--space-1));
}

.odom-axis {
  font-size: 12px;
  font-weight: 600; font-family: "Poppins", Arial, sans-serif;
  color: var(--accent);
}

// 序列内容
.sequence-content {
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
}

.sequence-status-row {
  @include flex(row, center, space-between);
}

.sequence-progress {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
}

// 日志卡片
.log-card {
  grid-column: 1 / -1;
  animation: slideUp var(--duration-normal) var(--ease-spring) backwards;
  animation-delay: 300ms;
}

.log-container {
  max-height: 280px;
  overflow-y: auto;
  @include scrollbar-thin;
}

.log-empty {
  @include flex(column, center, center, var(--space-3));
  padding: var(--space-10);
  color: var(--text-tertiary); font-family: "Lora", Georgia, serif;
}

.empty-icon {
  font-size: 40px;
  opacity: 0.5;
}

.empty-text {
  font-size: 15px;
}

.log-list {
  display: flex;
  flex-direction: column;
}

.log-item {
  @include flex(row, center, flex-start, var(--space-4));
  padding: var(--space-2) var(--space-3);
  font-size: 14px;
  border-bottom: 0.5px solid var(--separator);
  transition: background var(--duration-fast) var(--ease-out);

  &:last-child {
    border-bottom: none;
  }

  &:hover {
    background: var(--bg-tertiary);
    border-radius: var(--radius-md);
  }
}

.log-time {
  font-size: 13px;
  color: var(--text-tertiary); font-family: "Lora", Georgia, serif;
  white-space: nowrap;
}

.log-message {
  color: var(--text-secondary);
}

.log-info .log-message {
  color: var(--text-primary);
}

.log-warn .log-message {
  color: var(--warning);
}

.log-error .log-message {
  color: var(--danger);
}

// 入场动画
@keyframes slideUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
</style>
