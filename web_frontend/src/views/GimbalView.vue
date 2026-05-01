<template>
  <div class="gimbal-view">
    <section class="page-heading">
      <div>
        <p class="eyebrow">GIMBAL</p>
        <h1>云台控制</h1>
        <p class="page-subtitle">三轴姿态控制与预设位置</p>
      </div>
      <div class="heading-actions">
        <Badge :variant="hardware.gimbal.enabled ? 'success' : 'danger'" dot>
          {{ hardware.gimbal.enabled ? '已使能' : '未使能' }}
        </Badge>
        <Button variant="secondary" size="sm" @click="enableMotors" :disabled="hardware.gimbal.enabled">
          使能
        </Button>
        <Button variant="secondary" size="sm" @click="disableMotors" :disabled="!hardware.gimbal.enabled">
          失能
        </Button>
        <Button variant="danger" size="sm" @click="stopAll">
          <Icon name="stop" size="sm" />
          停止
        </Button>
      </div>
    </section>

    <section class="console-grid">
      <Card class="readout-card">
        <template #header>
          <div class="section-title">
            <h3>实时姿态</h3>
            <p>Yaw / Pitch / Roll feedback</p>
          </div>
        </template>

        <div class="attitude-3d">
          <AttitudeBall
            :yaw="hardware.gimbal.yaw"
            :pitch="hardware.gimbal.pitch"
            :roll="hardware.gimbal.roll"
          />
        </div>

        <div class="attitude-stack">
          <div v-for="axis in axisReadouts" :key="axis.key" class="attitude-row">
            <div class="axis-label">
              <span class="axis-dot" :class="axis.key"></span>
              <span>{{ axis.label }}</span>
            </div>
            <div class="axis-value font-mono">{{ axis.value.toFixed(2) }}°</div>
            <div class="axis-track">
              <span :style="{ width: axisPercent(axis.value) + '%' }"></span>
            </div>
          </div>
        </div>
      </Card>

      <div class="control-column">
        <Card class="control-card">
          <template #header>
            <div class="section-title">
              <h3>目标位置</h3>
              <p>设置云台三轴目标角度</p>
            </div>
          </template>

          <div class="control-stack">
            <div v-for="axis in axisControls" :key="axis.key" class="control-group">
              <div class="control-header">
                <span class="axis-indicator" :class="axis.key"></span>
                <span class="axis-name">{{ axis.label }}</span>
                <input
                  type="number"
                  min="-30"
                  max="30"
                  step="0.1"
                  v-model.number="axis.model.value"
                  class="axis-input"
                />
              </div>
              <input
                type="range"
                min="-30"
                max="30"
                step="0.1"
                v-model.number="axis.model.value"
                class="axis-slider"
                :class="axis.key"
              />
            </div>

            <div class="control-group velocity-group">
              <div class="control-header">
                <span class="velocity-label">运动速度</span>
                <span class="velocity-value">{{ velocity.toFixed(1) }}°/s</span>
              </div>
              <input
                type="range"
                min="0.1"
                max="20"
                step="0.1"
                v-model.number="velocity"
                class="velocity-slider"
              />
            </div>
          </div>

          <template #footer>
            <div class="footer-actions">
              <Button variant="ghost" size="sm" @click="goHome">归零</Button>
              <Button variant="primary" @click="sendBatch">执行位置设置</Button>
            </div>
          </template>
        </Card>

        <Card class="preset-card">
          <template #header>
            <div class="section-title">
              <h3>预设位置</h3>
              <p>快速切换常用姿态</p>
            </div>
          </template>

          <div class="preset-grid">
            <button
              v-for="preset in presets"
              :key="preset.key"
              class="preset-button"
              @click="setPreset(preset.key)"
            >
              <span class="preset-name">{{ preset.label }}</span>
              <span class="preset-desc">{{ preset.description }}</span>
            </button>
          </div>
        </Card>
      </div>
    </section>
  </div>
</template>

<script setup lang="ts">
import { computed, defineAsyncComponent, ref, watch } from 'vue'
import { useHardwareStore } from '../stores/hardware'
import wsClient from '../utils/websocket'
import { Badge, Button, Card, Icon } from '../components/ui'

const AttitudeBall = defineAsyncComponent(() => import('../components/ui/AttitudeBall.vue'))

type PresetKey = 'level' | 'look_up' | 'look_down' | 'look_left' | 'look_right'

const hardware = useHardwareStore()
const STORAGE_KEY = 'gimbal_settings'

function loadCachedValues() {
  try {
    const cached = localStorage.getItem(STORAGE_KEY)
    if (cached) {
      const values = JSON.parse(cached)
      return {
        yaw: Number(values.yaw ?? 0),
        pitch: Number(values.pitch ?? 0),
        roll: Number(values.roll ?? 0),
        velocity: Number(values.velocity ?? 5)
      }
    }
  } catch (e) {
    console.error('Failed to load gimbal settings:', e)
  }
  return { yaw: 0, pitch: 0, roll: 0, velocity: 5 }
}

function saveCachedValues(values: { yaw: number; pitch: number; roll: number; velocity: number }) {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(values))
  } catch (e) {
    console.error('Failed to save gimbal settings:', e)
  }
}

const cached = loadCachedValues()
const yawValue = ref(cached.yaw)
const pitchValue = ref(cached.pitch)
const rollValue = ref(cached.roll)
const velocity = ref(cached.velocity)

const presets: Array<{ key: PresetKey | 'home'; label: string; description: string }> = [
  { key: 'home', label: '归零', description: '0 / 0 / 0' },
  { key: 'level', label: '水平', description: '保持水平' },
  { key: 'look_up', label: '仰视', description: 'Pitch -30°' },
  { key: 'look_down', label: '俯视', description: 'Pitch 30°' },
  { key: 'look_left', label: '左转', description: 'Yaw -30°' },
  { key: 'look_right', label: '右转', description: 'Yaw 30°' }
]

const axisReadouts = computed(() => [
  { key: 'yaw', label: 'Yaw', value: hardware.gimbal.yaw },
  { key: 'pitch', label: 'Pitch', value: hardware.gimbal.pitch },
  { key: 'roll', label: 'Roll', value: hardware.gimbal.roll }
])

const axisControls = computed(() => [
  { key: 'yaw', label: 'Yaw', model: yawValue },
  { key: 'pitch', label: 'Pitch', model: pitchValue },
  { key: 'roll', label: 'Roll', model: rollValue }
])

watch([yawValue, pitchValue, rollValue, velocity], ([yaw, pitch, roll, vel]) => {
  saveCachedValues({ yaw, pitch, roll, velocity: vel })
})

function clampAngle(value: number) {
  return Math.max(-30, Math.min(30, Number.isFinite(value) ? value : 0))
}

function axisPercent(value: number) {
  return ((clampAngle(value) + 30) / 60) * 100
}

function sendCommand(type: string, payload?: Record<string, unknown>) {
  if (!wsClient.send(type, payload)) {
    hardware.addLog(`${type} 发送失败：WebSocket 未连接`, 'error')
  }
}

function sendBatch() {
  const yaw = clampAngle(yawValue.value)
  const pitch = clampAngle(pitchValue.value)
  const roll = clampAngle(rollValue.value)
  yawValue.value = yaw
  pitchValue.value = pitch
  rollValue.value = roll

  sendCommand('gimbal.set_multi', {
    positions: { yaw, pitch, roll },
    velocity: Number(velocity.value) || 5
  })
}

function goHome() {
  yawValue.value = 0
  pitchValue.value = 0
  rollValue.value = 0
  sendCommand('gimbal.home')
}

function setPreset(type: PresetKey | 'home') {
  if (type === 'home') {
    goHome()
    return
  }

  const values: Record<PresetKey, { yaw: number; pitch: number; roll: number }> = {
    level: { yaw: 0, pitch: 0, roll: 0 },
    look_up: { yaw: 0, pitch: -30, roll: 0 },
    look_down: { yaw: 0, pitch: 30, roll: 0 },
    look_left: { yaw: -30, pitch: 0, roll: 0 },
    look_right: { yaw: 30, pitch: 0, roll: 0 }
  }

  const preset = values[type]
  yawValue.value = preset.yaw
  pitchValue.value = preset.pitch
  rollValue.value = preset.roll
  sendCommand('gimbal.set_multi', {
    positions: preset,
    velocity: Number(velocity.value) || 5
  })
}

function stopAll() {
  sendCommand('gimbal.stop')
}

function enableMotors() {
  sendCommand('gimbal.enable')
}

function disableMotors() {
  sendCommand('gimbal.disable')
}
</script>

<style scoped lang="scss">
@use '../styles/design-system.scss' as *;
@use '../styles/mixins-v2.scss' as *;

.gimbal-view {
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

.page-subtitle {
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

.console-grid {
  display: grid;
  grid-template-columns: minmax(280px, 0.9fr) minmax(360px, 1.4fr);
  gap: var(--space-4);
  align-items: start;
}

.control-column {
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
}

.section-title {
  h3 {
    margin: 0;
    color: var(--text-primary);
    font-family: var(--font-heading);
    font-size: var(--text-lg);
    font-weight: var(--weight-bold);
  }

  p {
    margin: var(--space-1) 0 0;
    color: var(--text-tertiary);
    font-size: var(--text-xs);
  }
}

.attitude-3d {
  margin-bottom: var(--space-4);
  height: 320px;
  border-radius: var(--radius-lg);
  overflow: hidden;
}

.attitude-stack {
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
}

.attitude-row {
  display: grid;
  grid-template-columns: 84px 92px 1fr;
  align-items: center;
  gap: var(--space-3);
  min-height: 48px;
  padding: var(--space-3);
  background: var(--bg-tertiary);
  border-radius: var(--radius-md);
}

.axis-label {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  color: var(--text-secondary);
  font-size: var(--text-sm);
  font-weight: var(--weight-semibold);
}

.axis-dot {
  width: 9px;
  height: 9px;
  border-radius: 50%;
  background: var(--accent);

  &.pitch {
    background: var(--success);
  }

  &.roll {
    background: var(--warning);
  }
}

.axis-value {
  color: var(--text-primary);
  font-family: var(--font-mono);
  font-size: var(--text-lg);
  font-weight: var(--weight-bold);
  text-align: right;
}

.axis-track {
  height: 8px;
  background: var(--bg-secondary);
  border-radius: var(--radius-full);
  overflow: hidden;

  span {
    display: block;
    height: 100%;
    background: var(--accent);
    border-radius: inherit;
  }
}

.control-stack {
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
}

.control-group {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
}

.control-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-3);
}

.axis-indicator {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  flex-shrink: 0;

  &.yaw {
    background: #3498db;
  }

  &.pitch {
    background: #27ae60;
  }

  &.roll {
    background: #e74c3c;
  }
}

.axis-name {
  flex: 1;
  color: var(--text-secondary);
  font-family: var(--font-sans);
  font-size: var(--text-sm);
  font-weight: var(--weight-semibold);
}

.axis-input {
  width: 84px;
  height: 36px;
  padding: 0 var(--space-3);
  border: 1px solid var(--separator);
  border-radius: var(--radius-md);
  background: var(--bg-tertiary);
  color: var(--text-primary);
  font-family: var(--font-mono);
  font-size: var(--text-sm);
  font-weight: var(--weight-bold);
  text-align: right;
  transition: all 0.15s ease;

  &:focus {
    outline: none;
    border-color: var(--accent);
    background: var(--bg-primary);
  }
}

.axis-slider {
  width: 100%;
  height: 6px;
  -webkit-appearance: none;
  appearance: none;
  background: var(--bg-tertiary);
  border-radius: var(--radius-full);
  outline: none;

  &::-webkit-slider-thumb {
    -webkit-appearance: none;
    appearance: none;
    width: 18px;
    height: 18px;
    border-radius: 50%;
    background: var(--accent);
    cursor: pointer;
    transition: all 0.15s ease;

    &:hover {
      transform: scale(1.1);
    }
  }

  &::-moz-range-thumb {
    width: 18px;
    height: 18px;
    border: none;
    border-radius: 50%;
    background: var(--accent);
    cursor: pointer;
    transition: all 0.15s ease;

    &:hover {
      transform: scale(1.1);
    }
  }

  &.yaw::-webkit-slider-thumb {
    background: #3498db;
  }

  &.yaw::-moz-range-thumb {
    background: #3498db;
  }

  &.pitch::-webkit-slider-thumb {
    background: #27ae60;
  }

  &.pitch::-moz-range-thumb {
    background: #27ae60;
  }

  &.roll::-webkit-slider-thumb {
    background: #e74c3c;
  }

  &.roll::-moz-range-thumb {
    background: #e74c3c;
  }
}

.velocity-group {
  padding-top: var(--space-3);
  border-top: 1px solid var(--separator);
}

.velocity-label {
  color: var(--text-secondary);
  font-family: var(--font-sans);
  font-size: var(--text-sm);
  font-weight: var(--weight-semibold);
}

.velocity-value {
  color: var(--text-primary);
  font-family: var(--font-mono);
  font-size: var(--text-sm);
  font-weight: var(--weight-bold);
}

.velocity-slider {
  width: 100%;
  height: 6px;
  -webkit-appearance: none;
  appearance: none;
  background: var(--bg-tertiary);
  border-radius: var(--radius-full);
  outline: none;

  &::-webkit-slider-thumb {
    -webkit-appearance: none;
    appearance: none;
    width: 18px;
    height: 18px;
    border-radius: 50%;
    background: var(--accent);
    cursor: pointer;
    transition: all 0.15s ease;

    &:hover {
      transform: scale(1.1);
    }
  }

  &::-moz-range-thumb {
    width: 18px;
    height: 18px;
    border: none;
    border-radius: 50%;
    background: var(--accent);
    cursor: pointer;
    transition: all 0.15s ease;

    &:hover {
      transform: scale(1.1);
    }
  }
}

.footer-actions {
  display: flex;
  justify-content: flex-end;
  gap: var(--space-2);
}

.preset-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: var(--space-3);
}

.preset-button {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: var(--space-1);
  min-height: 72px;
  padding: var(--space-3);
  border: 1px solid var(--separator);
  border-radius: var(--radius-md);
  background: var(--bg-tertiary);
  color: var(--text-primary);
  cursor: pointer;
  transition: all 0.15s ease;

  &:hover {
    background: var(--accent-subtle);
    border-color: var(--accent);
    transform: translateY(-1px);
  }

  &:active {
    transform: translateY(0);
  }
}

.preset-name {
  color: var(--text-primary);
  font-family: var(--font-sans);
  font-size: var(--text-sm);
  font-weight: var(--weight-bold);
}

.preset-desc {
  color: var(--text-tertiary);
  font-family: var(--font-mono);
  font-size: var(--text-xs);
  font-weight: var(--weight-medium);
}

@include tablet {
  .console-grid {
    grid-template-columns: 1fr;
  }

  .preset-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@include mobile {
  .gimbal-view {
    padding: var(--space-4);
  }

  .page-heading {
    align-items: flex-start;
    flex-direction: column;
  }

  h1 {
    font-size: 28px;
  }

  .heading-actions {
    width: 100%;
    justify-content: flex-start;
  }

  .attitude-row {
    grid-template-columns: 1fr;
  }

  .axis-value {
    text-align: left;
  }

  .preset-grid {
    grid-template-columns: 1fr;
  }
}
</style>
