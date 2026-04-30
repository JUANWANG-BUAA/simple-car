<template>
  <div class="lift-view">
    <header class="page-heading">
      <div>
        <p class="eyebrow">LIFT</p>
        <h1>升降控制</h1>
        <p class="subtitle">高度 0–1000 mm，支持负位</p>
      </div>
      <div class="heading-actions">
        <Badge :variant="hardware.lift.enabled ? 'success' : 'danger'" dot>
          {{ hardware.lift.enabled ? '已使能' : '已失能' }}
        </Badge>
        <Button variant="secondary" size="sm" @click="enableLift" :disabled="hardware.lift.enabled">使能</Button>
        <Button variant="secondary" size="sm" @click="disableLift" :disabled="!hardware.lift.enabled">失能</Button>
        <Button variant="danger" size="sm" @click="stopMove">
          <Icon name="stop" size="sm" />
          停止
        </Button>
      </div>
    </header>

    <div class="control-grid">
      <section class="panel">
        <div class="panel-header">
          <div>
            <h2>高度反馈</h2>
            <span>当前位置与目标</span>
          </div>
        </div>

        <div class="height-readouts">
          <div class="height-main">
            <span class="readout-label">当前高度</span>
            <strong class="readout-value" :class="{ negative: hardware.lift.position_mm < 0 }">
              {{ hardware.lift.position_mm.toFixed(1) }} mm
            </strong>
          </div>
          <div class="height-target">
            <span class="readout-label">目标高度</span>
            <span class="readout-value-sub" :class="{ negative: hardware.lift.target_mm < 0 }">
              {{ hardware.lift.target_mm.toFixed(1) }} mm
            </span>
          </div>
        </div>

        <div class="height-scale">
          <div class="progress-track">
            <div class="progress-fill" :style="{ width: positionPercent + '%' }"></div>
          </div>
          <div class="scale-row">
            <span>-500</span>
            <span>0</span>
            <span>500</span>
            <span>1000</span>
          </div>
        </div>

        <div class="limit-badges">
          <span class="limit-badge">范围 -500 – 1000 mm</span>
          <span class="limit-badge" v-if="hardware.lift.position_mm < 0">负位置</span>
        </div>
      </section>

      <section class="panel">
        <div class="panel-header">
          <div>
            <h2>控制输入</h2>
            <span>位置与速度设置</span>
          </div>
        </div>

        <div class="control-body">
          <div class="control-group">
            <label>目标位置 (mm)</label>
            <div class="input-row">
              <input type="range" min="-500" max="1000" step="1" v-model.number="targetPosition" />
              <input type="number" v-model.number="targetPosition" class="num-input" :class="{ negative: targetPosition < 0 }" />
            </div>
          </div>

          <div class="control-group">
            <label>速度</label>
            <div class="input-row">
              <input type="range" min="1" max="1200" step="10" v-model.number="speed" />
              <input type="number" v-model.number="speed" class="num-input" />
            </div>
          </div>

          <div class="action-row">
            <div class="manual-controls">
              <button class="btn-manual btn-up" @mousedown="startMove('up')" @mouseup="stopMove" @mouseleave="stopMove">▲ 上升</button>
              <button class="btn-manual btn-down" @mousedown="startMove('down')" @mouseup="stopMove" @mouseleave="stopMove">▼ 下降</button>
            </div>
            <Button variant="primary" @click="moveToPosition">移动到目标</Button>
            <Button variant="ghost" @click="goHome">
              <Icon name="home" size="sm" />
              归零
            </Button>
          </div>
        </div>
      </section>
    </div>

    <section class="panel preset-panel">
      <div class="panel-header">
        <h2>常用高度</h2>
      </div>
      <div class="preset-row">
        <button v-for="preset in presets" :key="preset.value" class="preset-btn" @click="moveToPreset(preset.value)">
          <span>{{ preset.name }}</span>
          <small>{{ preset.value }} mm</small>
        </button>
      </div>
    </section>
  </div>
</template>

<script setup lang="ts">
import { ref, onUnmounted, watch } from 'vue'
import { useHardwareStore } from '../stores/hardware'
import wsClient from '../utils/websocket'
import { Button, Badge, Icon } from '../components/ui'

const hardware = useHardwareStore()

const STORAGE_KEY = 'lift_settings'

function loadCachedValues() {
  try {
    const cached = localStorage.getItem(STORAGE_KEY)
    if (cached) {
      const values = JSON.parse(cached)
      return { position: Number(values.position ?? 0), speed: Number(values.speed ?? 500) }
    }
  } catch (e) { /* ignore */ }
  return { position: 0, speed: 500 }
}

function saveCachedValues(values: { position: number; speed: number }) {
  try { localStorage.setItem(STORAGE_KEY, JSON.stringify(values)) } catch (e) { /* ignore */ }
}

const cached = loadCachedValues()
const targetPosition = ref(cached.position)
const speed = ref(cached.speed)

watch([targetPosition, speed], ([pos, spd]) => {
  saveCachedValues({ position: pos, speed: spd })
})

const positionPercent = () => {
  const clamped = Math.max(-500, Math.min(1000, hardware.lift.position_mm))
  return ((clamped + 500) / 1500) * 100
}

const presets = [
  { name: '最低位', value: 0 },
  { name: '低位', value: 250 },
  { name: '中位', value: 500 },
  { name: '高位', value: 750 },
  { name: '最高位', value: 1000 },
]

function moveToPosition() {
  wsClient.send('lift.move_to', { position_mm: Number(targetPosition.value), speed: Math.round(speed.value) })
}

function moveToPreset(position: number) {
  targetPosition.value = position
  wsClient.send('lift.move_to', { position_mm: position, speed: Math.round(speed.value) })
}

function goHome() {
  targetPosition.value = 0
  wsClient.send('lift.move_to', { position_mm: 0, speed: Math.round(speed.value) })
}

let moveInterval: ReturnType<typeof setInterval> | null = null

function startMove(direction: string) {
  stopMove()
  const step = direction === 'up' ? 10 : -10
  moveInterval = setInterval(() => {
    const newPos = Math.max(-500, Math.min(1000, hardware.lift.position_mm + step))
    wsClient.send('lift.move_to', { position_mm: newPos, speed: Math.round(speed.value) })
  }, 100)
}

function stopMove() {
  if (moveInterval) { clearInterval(moveInterval); moveInterval = null }
  wsClient.send('lift.stop')
}

function enableLift() { wsClient.send('lift.enable') }
function disableLift() { wsClient.send('lift.disable') }

onUnmounted(() => {
  if (moveInterval) { clearInterval(moveInterval); moveInterval = null }
})
</script>

<style scoped lang="scss">
@use '../styles/design-system.scss' as *;
@use '../styles/mixins-v2.scss' as *;

.lift-view {
  @include page-container;
  gap: var(--space-4);
}

.page-heading {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: var(--space-4);
}

.eyebrow {
  margin: 0 0 var(--space-1);
  color: var(--accent);
  font-family: var(--font-mono);
  font-size: 12px;
  font-weight: var(--weight-semibold);
}

h1 {
  margin: 0;
  color: var(--text-primary);
  font-family: var(--font-heading);
  font-size: var(--text-3xl);
  font-weight: var(--weight-bold);
  line-height: var(--leading-tight);
}

.subtitle {
  margin: var(--space-1) 0 0;
  color: var(--text-tertiary);
  font-size: var(--text-sm);
}

.heading-actions {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  flex-wrap: wrap;
}

.control-grid {
  display: grid;
  grid-template-columns: minmax(280px, 0.9fr) minmax(360px, 1.2fr);
  gap: var(--space-4);
}

.panel {
  background: var(--bg-primary);
  border: 1px solid var(--separator);
  border-radius: var(--radius-md);
  box-shadow: var(--shadow-card);
  padding: var(--space-4);

  .panel-header {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: var(--space-3);
    padding-bottom: var(--space-3);
    margin-bottom: var(--space-3);
    border-bottom: 1px solid var(--separator);

    h2 {
      margin: 0;
      color: var(--text-primary);
      font-family: var(--font-heading);
      font-size: var(--text-lg);
      font-weight: var(--weight-bold);
    }

    span {
      display: block;
      margin-top: 2px;
      color: var(--text-tertiary);
      font-size: var(--text-xs);
    }
  }
}

.preset-panel {
  .panel-header h2 {
    font-size: var(--text-base);
  }
}

.height-readouts {
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
  margin-bottom: var(--space-4);
}

.height-main {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  padding: var(--space-4);
  background: var(--bg-tertiary);
  border-radius: var(--radius-md);
  border: 1px solid var(--separator);
}

.height-target {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 var(--space-1);
}

.readout-label {
  color: var(--text-tertiary);
  font-size: var(--text-sm);
  font-weight: var(--weight-semibold);
}

.readout-value {
  color: var(--text-primary);
  font-family: var(--font-mono);
  font-size: var(--text-xl);
  font-weight: var(--weight-bold);

  &.negative { color: var(--accent-blue); }
}

.readout-value-sub {
  color: var(--text-secondary);
  font-family: var(--font-mono);
  font-size: var(--text-lg);
  font-weight: var(--weight-semibold);

  &.negative { color: var(--accent-blue); }
}

.height-scale {
  margin-bottom: var(--space-3);
}

.progress-track {
  height: 8px;
  overflow: hidden;
  border-radius: var(--radius-full);
  background: var(--bg-tertiary);
  border: 1px solid var(--separator);
  margin-bottom: var(--space-1);
}

.progress-fill {
  height: 100%;
  border-radius: var(--radius-full);
  background: var(--accent);
}

.scale-row {
  display: flex;
  justify-content: space-between;
  color: var(--text-tertiary);
  font-size: var(--text-xs);
}

.limit-badges {
  display: flex;
  gap: var(--space-2);
  flex-wrap: wrap;
}

.limit-badge {
  padding: 2px 10px;
  border-radius: var(--radius-sm);
  background: var(--bg-tertiary);
  color: var(--text-tertiary);
  font-size: var(--text-xs);
  border: 1px solid var(--separator);
}

.control-body {
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
}

.control-group {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);

  label {
    color: var(--text-secondary);
    font-size: var(--text-sm);
    font-weight: var(--weight-semibold);
  }
}

.input-row {
  display: flex;
  align-items: center;
  gap: var(--space-3);

  input[type='range'] {
    flex: 1;
    accent-color: var(--accent);
  }
}

.num-input {
  width: 84px;
  height: 38px;
  padding: 0 var(--space-3);
  border: 1px solid var(--separator);
  border-radius: var(--radius-md);
  background: var(--bg-tertiary);
  color: var(--text-primary);
  font-family: var(--font-mono);
  font-size: var(--text-sm);
  font-weight: var(--weight-bold);
  text-align: right;

  &.negative { color: var(--accent-blue); }
}

.action-row {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  padding-top: var(--space-2);
  border-top: 1px solid var(--separator);
}

.manual-controls {
  display: flex;
  gap: var(--space-2);
}

.btn-manual {
  padding: 6px 14px;
  border: none;
  border-radius: var(--radius-md);
  color: white;
  font-size: var(--text-sm);
  font-weight: var(--weight-semibold);
  cursor: pointer;
}

.btn-up { background: var(--success); }
.btn-down { background: var(--accent-blue); }

.preset-row {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: var(--space-2);
}

.preset-btn {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 2px;
  padding: var(--space-2) var(--space-3);
  border: 1px solid var(--separator);
  border-radius: var(--radius-md);
  background: var(--bg-tertiary);
  color: var(--text-primary);
  cursor: pointer;

  &:hover {
    background: var(--accent-subtle);
    border-color: var(--accent);
  }

  span {
    font-size: var(--text-sm);
    font-weight: var(--weight-semibold);
  }

  small {
    color: var(--text-tertiary);
    font-family: var(--font-mono);
    font-size: var(--text-xs);
  }
}

@include tablet {
  .control-grid {
    grid-template-columns: 1fr;
  }
}

@include mobile {
  .page-heading {
    align-items: flex-start;
    flex-direction: column;
  }

  h1 { font-size: var(--text-2xl); }

  .heading-actions { width: 100%; justify-content: flex-start; }

  .input-row { flex-direction: column; align-items: stretch; }

  .num-input {
    width: 100%;
    height: 44px;
    text-align: center;
    font-size: 16px;
  }

  .action-row {
    flex-direction: column;
    align-items: stretch;

    .manual-controls {
      display: grid;
      grid-template-columns: 1fr 1fr;
    }

    button {
      min-height: 44px;
      font-size: var(--text-sm);
    }
  }

  .btn-manual {
    min-height: 44px;
    font-size: var(--text-sm);
    padding: var(--space-3);
  }

  .panel {
    padding: var(--space-3);

    .panel-header {
      padding: var(--space-2) var(--space-3);

      h2 { font-size: var(--text-base); }
    }
  }

  .height-main {
    padding: var(--space-3);
  }

  .readout-value { font-size: var(--text-lg); }

  .preset-row {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: var(--space-2);
  }

  .preset-btn {
    min-height: 52px;
    justify-content: center;

    span { font-size: var(--text-sm); }
    small { font-size: 11px; }
  }
}
</style>
