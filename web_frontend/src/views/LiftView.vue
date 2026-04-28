<template>
  <div class="lift-view">
    <div class="page-header">
      <p class="eyebrow">LIFT</p>
      <h1 class="page-title">升降控制</h1>
      <p class="page-subtitle">控制升降平台位置与速度</p>
    </div>

    <!-- 顶部操作栏 -->
    <div class="action-bar">
      <div class="action-group">
        <span class="action-label">驱动器控制</span>
        <Button variant="primary" size="sm" @click="enableLift" :disabled="hardware.lift.enabled">
          使能
        </Button>
        <Button variant="secondary" size="sm" @click="disableLift" :disabled="!hardware.lift.enabled">
          失能
        </Button>
        <Button variant="danger" size="sm" @click="stopMove">停止</Button>
      </div>
      <div class="manual-controls-compact">
        <button
          class="btn-manual-compact btn-up"
          @mousedown="startMove('up')"
          @mouseup="stopMove"
          @mouseleave="stopMove"
        >▲</button>
        <button
          class="btn-manual-compact btn-down"
          @mousedown="startMove('down')"
          @mouseup="stopMove"
          @mouseleave="stopMove"
        >▼</button>
      </div>
      <Badge :variant="hardware.lift.enabled ? 'success' : 'danger'" dot>
        {{ hardware.lift.enabled ? '已使能' : '已失能' }}
      </Badge>
    </div>

    <div class="control-grid">
      <!-- 状态显示 -->
      <div class="card">
        <div class="card-header">
          <h3>当前状态</h3>
        </div>
        <div class="card-body">
          <div class="readout">
            <div class="readout-item">
              <span class="readout-label">当前位置</span>
              <span class="readout-value" :class="{ 'negative': hardware.lift.position_mm < 0 }">
                {{ hardware.lift.position_mm.toFixed(1) }} mm
              </span>
            </div>
            <div class="readout-item">
              <span class="readout-label">目标位置</span>
              <span class="readout-value" :class="{ 'negative': hardware.lift.target_mm < 0 }">
                {{ hardware.lift.target_mm.toFixed(1) }} mm
              </span>
            </div>
          </div>
          <div class="progress-section">
            <div class="progress-bar">
              <div class="progress-fill" :style="{
                width: getProgressWidth() + '%',
                marginLeft: getProgressOffset() + '%'
              }"></div>
            </div>
            <div class="progress-labels">
              <span>-500</span>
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
            <label>目标位置 (-500 到 1000mm)</label>
            <div class="input-row">
              <input type="range" min="-500" max="1000" step="1" v-model.number="targetPosition" />
              <input type="number" v-model.number="targetPosition" class="num-input" :class="{ 'negative': targetPosition < 0 }" />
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

          <Button variant="primary" block @click="moveToPosition">移动到目标位置</Button>
        </div>
      </div>

      <!-- 预设位置 -->
      <div class="card">
        <div class="card-header">
          <h3>预设位置</h3>
        </div>
        <div class="card-body">
          <div class="preset-list">
            <Button
              v-for="preset in presets"
              :key="preset.value"
              variant="secondary"
              block
              @click="moveToPreset(preset.value)"
            >
              <span class="preset-name">{{ preset.name }}</span>
              <span class="preset-value">{{ preset.value }}mm</span>
            </Button>
          </div>
          <Button variant="ghost" block @click="goHome">
            <Icon name="home" size="sm" />
            归零 (Home)
          </Button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onUnmounted, watch } from 'vue'
import { useHardwareStore } from '../stores/hardware'
import wsClient from '../utils/websocket'
import { Button, Badge, Icon } from '../components/ui'

const hardware = useHardwareStore()

// 使用localStorage缓存设置值
const STORAGE_KEY = 'lift_settings'

function loadCachedValues() {
  try {
    const cached = localStorage.getItem(STORAGE_KEY)
    if (cached) {
      const values = JSON.parse(cached)
      return {
        position: Number(values.position ?? 0),
        speed: Number(values.speed ?? 1000)
      }
    }
  } catch (e) {
    console.error('Failed to load cached values:', e)
  }
  return { position: 0, speed: 500 }
}

function saveCachedValues(values: { position: number; speed: number }) {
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
  { name: '负极限', value: -500 },
  { name: '最低位', value: 0 },
  { name: '低位', value: 250 },
  { name: '中位', value: 500 },
  { name: '高位', value: 750 },
  { name: '最高位', value: 1000 }
]

function moveToPosition() {
  const pos = Number(targetPosition.value)
  wsClient.send('lift.move_to', {
    position_mm: pos,
    speed: Math.round(speed.value)
  })
}

function moveToPreset(position: number) {
  const pos = Number(position)
  targetPosition.value = pos
  wsClient.send('lift.move_to', {
    position_mm: pos,
    speed: Math.round(speed.value)
  })
}

function goHome() {
  wsClient.send('lift.move_to', { position_mm: 0, speed: Math.round(speed.value) })
  targetPosition.value = 0
}

let moveInterval: ReturnType<typeof setInterval> | null = null

function startMove(direction: string) {
  stopMove()
  const step = direction === 'up' ? 10 : -10
  moveInterval = setInterval(() => {
    // 支持负位置：-500 到 1000
    const newPos = Math.max(-500, Math.min(1000, hardware.lift.position_mm + step))
    wsClient.send('lift.move_to', {
      position_mm: newPos,
      speed: Math.round(speed.value)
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

// 计算进度条宽度（考虑负位置范围）
function getProgressWidth() {
  const pos = hardware.lift.position_mm
  // 总范围 1500mm (-500 到 1000)
  return Math.abs(pos + 500) / 1500 * 100
}

// 计算进度条偏移（负位置时）
function getProgressOffset() {
  const pos = hardware.lift.position_mm
  if (pos >= 0) {
    // 正位置：从33.33%开始（-500到0占33.33%）
    return 33.33
  } else {
    // 负位置：按比例偏移
    return (pos + 500) / 1500 * 100
  }
}

onUnmounted(() => {
  cleanup()
})
</script>

<style scoped>
.lift-view {
  padding: 0 var(--page-padding);
  margin: 0 auto;
}

.page-header {
  margin-bottom: var(--space-6);
}

.page-title {
  font-size: var(--text-3xl);
  font-family: var(--font-heading);
  font-weight: var(--weight-bold);
  color: var(--text-primary);
  letter-spacing: -0.02em;
  margin: 0;
}

.page-subtitle {
  font-size: 17px;
  color: var(--text-tertiary);
  font-family: var(--font-family);
  margin: var(--space-1) 0 0;
  font-weight: var(--weight-normal);
}

.eyebrow {
  margin: 0 0 var(--space-1);
  color: var(--text-tertiary);
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

/* 顶部操作栏 */
.action-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: var(--bg-primary);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-card);
  border: 1px solid var(--separator);
  padding: 16px 20px;
  margin-bottom: var(--space-5);
  gap: var(--space-4);
}

.action-group {
  display: flex;
  align-items: center;
  gap: var(--space-3);
}

.action-label {
  font-size: 13px;
  font-weight: 600;
  color: var(--text-secondary);
  margin-right: 8px;
}

.manual-controls-compact {
  display: flex;
  gap: var(--space-2);
}

.btn-manual-compact {
  width: 40px;
  height: 36px;
  border: none;
  border-radius: 6px;
  font-size: 14px;
  font-weight: 700;
  cursor: pointer;
  transition: transform var(--duration-fast) var(--ease-out);
}

.btn-manual-compact:hover {
  transform: translateY(-1px);
}

.btn-manual-compact.btn-up {
  background: var(--success);
  color: white;
}

.btn-manual-compact.btn-down {
  background: var(--accent-blue);
  color: white;
}

.control-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: var(--space-5);
}

@media (max-width: 1200px) {
  .control-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 768px) {
  .lift-view {
    padding: var(--space-3);
  }

  .page-header {
    margin-bottom: var(--space-3);
  }

  .page-title {
    font-size: var(--text-2xl);
  }

  .control-grid {
    grid-template-columns: 1fr;
    gap: var(--space-3);
  }

  .action-bar {
    flex-direction: column;
    gap: var(--space-3);
    padding: var(--space-3);
  }

  .action-group {
    flex-wrap: wrap;
    justify-content: center;
    gap: var(--space-2);
  }

  .action-label {
    width: 100%;
    text-align: center;
    margin-bottom: 4px;
  }

  .card-header {
    padding: 14px 16px;
  }

  .card-header h3 {
    font-family: var(--font-heading);
    font-size: 15px;
  }

  .card-body {
    padding: 16px;
  }

  .control-group {
    margin-bottom: var(--space-5);
  }

  .control-group label {
    font-size: 14px;
    margin-bottom: 10px;
  }

  .input-row {
    flex-direction: column;
    gap: 10px;
  }

  .input-row input[type="range"] {
    width: 100%;
    accent-color: var(--accent);
  }

  .input-row input[type="number"] {
    width: 100%;
    padding: 12px;
    font-size: 16px;
    text-align: center;
  }
}

.card {
  background: var(--bg-primary);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-card);
  border: 1px solid var(--separator);
  transition: all var(--duration-normal) var(--ease-out);
}

.card:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-card-hover);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
  border-bottom: 1px solid var(--separator);
  background: transparent;
}

.card-header h3 {
  font-family: var(--font-heading);
  font-size: 14px;
  font-weight: 600;
  color: var(--text-secondary);
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.card-body {
  padding: 20px;
}

.readout {
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
  margin-bottom: var(--space-5);
}

.readout-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 14px 16px;
  background: var(--success-subtle);
  border-radius: 10px;
  border: 1px solid var(--separator);
  transition: all var(--duration-fast) var(--ease-out);
}

.readout-item:hover {
  transform: translateX(4px);
}

.readout-label {
  font-family: var(--font-family);
  font-size: 14px;
  color: var(--text-secondary);
  font-weight: 600;
}

.readout-value {
  font-size: 22px;
  font-weight: 700;
  color: var(--success);
  font-family: var(--font-mono);
}

.readout-value.negative {
  color: var(--accent-blue);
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
  background: var(--accent);
  transition: width 0.4s ease;
  border-radius: 7px;
}

.progress-labels {
  display: flex;
  justify-content: space-between;
  font-size: 11px;
  color: var(--text-quaternary);
  margin-top: 8px;
  font-weight: 500;
}

.control-group {
  margin-bottom: var(--space-5);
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
  gap: var(--space-3);
}

.input-row input[type="range"] {
  flex: 1;
  accent-color: var(--accent);
}

.num-input {
  width: 80px;
  text-align: right;
  font-family: var(--font-mono);
  font-weight: 600;
}

.num-input.negative {
  color: var(--accent-blue);
}

.unit {
  font-size: 13px;
  color: var(--text-quaternary);
  min-width: 30px;
  font-weight: 500;
}

.preset-list {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
  margin-bottom: 14px;
}

.preset-name {
  font-weight: 600;
}

.preset-value {
  color: var(--text-quaternary);
  font-size: 12px;
  font-family: var(--font-mono);
}
</style>
