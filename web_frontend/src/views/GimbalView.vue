<template>
  <div class="gimbal-view">
    <PageHeader eyebrow="GIMBAL" title="云台控制" subtitle="三轴姿态控制与预设位置">
      <template #actions>
        <Badge :variant="hardware.gimbal.enabled ? 'success' : 'danger'" dot>
          {{ hardware.gimbal.enabled ? '已使能' : '未使能' }}
        </Badge>
        <Button variant="secondary" size="sm" @click="enableMotors" :disabled="hardware.gimbal.enabled"> 使能 </Button>
        <Button variant="secondary" size="sm" @click="disableMotors" :disabled="!hardware.gimbal.enabled">
          失能
        </Button>
        <Button variant="secondary" size="sm" @click="recoverGimbal('driver')" :disabled="recovering">
          驱动恢复
        </Button>
        <Button variant="secondary" size="sm" @click="recoverGimbal('bus')" :disabled="recovering">
          CAN重连
        </Button>
        <Button variant="danger" size="sm" @click="stopAll">
          <Icon name="stop" size="sm" />
          停止
        </Button>
      </template>
    </PageHeader>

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
            :show-overlay="false"
          />
        </div>

        <div class="attitude-inline-mobile font-mono">
          Yaw {{ hardware.gimbal.yaw.toFixed(1) }}° / Pitch {{ hardware.gimbal.pitch.toFixed(1) }}° / Roll
          {{ hardware.gimbal.roll.toFixed(1) }}°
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
              <input type="number" min="-30" max="30" step="0.1" v-model.number="axis.model.value" class="axis-input" />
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
            <input type="range" min="0.1" max="20" step="0.1" v-model.number="velocity" class="velocity-slider" />
          </div>
        </div>

        <template #footer>
          <div class="footer-actions">
            <Button variant="ghost" size="sm" @click="goHome">归零</Button>
            <Button variant="primary" @click="sendBatch">执行位置设置</Button>
          </div>
        </template>
      </Card>
    </section>

    <Card class="preset-card">
      <template #header>
        <div class="section-title">
          <h3>预设位置</h3>
          <p>快速切换常用姿态</p>
        </div>
      </template>

      <div class="preset-grid">
        <button v-for="preset in presets" :key="preset.key" class="preset-button" @click="setPreset(preset.key)">
          <span class="preset-name">{{ preset.label }}</span>
          <span class="preset-desc">{{ preset.description }}</span>
        </button>
      </div>
    </Card>
  </div>
</template>

<script setup lang="ts">
import { computed, defineAsyncComponent, onMounted, onUnmounted, ref } from 'vue'
import { useHardwareStore } from '../stores/hardware'
import { useToastStore } from '../stores/toast'
import wsClient from '../utils/websocket'
import { Badge, Button, Card, Icon, PageHeader } from '../components/ui'
import { useLocalStorage } from '../composables/useLocalStorage'
import { clampAngle } from '../utils/helpers'

const AttitudeBall = defineAsyncComponent(() => import('../components/ui/AttitudeBall.vue'))

type PresetKey = 'level' | 'look_up' | 'look_down' | 'look_left' | 'look_right'
type RecoverLevel = 'driver' | 'bus'

const hardware = useHardwareStore()
const toastStore = useToastStore()

const yawValue = ref(0)
const pitchValue = ref(0)
const rollValue = ref(0)
const velocity = ref(5)
const recovering = ref(false)
useLocalStorage('gimbal_settings',
  { yaw: yawValue, pitch: pitchValue, roll: rollValue, velocity },
  { yaw: 0, pitch: 0, roll: 0, velocity: 5 },
)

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

function axisPercent(value: number) {
  return ((clampAngle(value) + 30) / 60) * 100
}

function sendCommand(type: string, payload?: Record<string, unknown>) {
  if (!wsClient.send(type, payload)) {
    hardware.addLog(`${type} 发送失败：WebSocket 未连接`, 'error')
    return false
  }
  return true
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

function recoverGimbal(level: RecoverLevel) {
  if (level === 'bus' && !window.confirm('CAN 重连会停止当前云台运动并重建总线连接，确认继续？')) {
    return
  }
  recovering.value = true
  if (!sendCommand('gimbal.recover', { level })) {
    recovering.value = false
    toastStore.error('云台恢复失败', 'WebSocket 未连接，命令未发送')
  }
}

function onRecoverResult(data: { success?: boolean; level?: RecoverLevel; enabled?: boolean }) {
  recovering.value = false
  const label = data.level === 'bus' ? 'CAN 重连' : '驱动恢复'
  if (data.success) {
    toastStore.success(`云台${label}完成`, data.enabled ? '云台已使能' : '云台仍未使能')
    return
  }
  toastStore.error(`云台${label}失败`, '请检查驱动、电源和 CAN 接线状态')
}

function onRecoverError(data: { message?: string }) {
  if (!recovering.value) {
    return
  }
  recovering.value = false
  toastStore.error('云台恢复失败', data.message || '后端返回错误')
}

onMounted(() => {
  wsClient.on('gimbal.recover.result', onRecoverResult)
  wsClient.on('error', onRecoverError)
})

onUnmounted(() => {
  wsClient.off('gimbal.recover.result', onRecoverResult)
  wsClient.off('error', onRecoverError)
})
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
  @include section-label;
  color: var(--accent);
  margin-bottom: var(--space-1);
}

h1 {
  margin: 0;
  font-size: clamp(28px, 4vw, var(--text-3xl));
  font-weight: var(--weight-bold);
  line-height: 0.96;
  letter-spacing: -0.04em;
}

.page-subtitle {
  margin: var(--space-2) 0 0;
  color: var(--text-soft);
  font-family: var(--sans);
  font-size: var(--text-base);
}

.heading-actions {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  flex-wrap: wrap;
}

.console-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(360px, 1fr));
  gap: var(--space-4);
  align-items: stretch;

  > * {
    min-width: 0;
  }
}

.readout-card {
  min-height: 100%;
}

.control-card {
  min-height: 100%;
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
  margin-bottom: var(--space-3);
  height: 240px;
  border-radius: var(--radius-lg);
  overflow: hidden;
}

.attitude-3d :deep(.attitude-ball) {
  min-height: 0;
}

.attitude-inline-mobile {
  display: none;
}

.attitude-stack {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
}

.attitude-row {
  display: grid;
  grid-template-columns: 84px 92px 1fr;
  align-items: center;
  gap: var(--space-3);
  min-height: 38px;
  padding: var(--space-2) var(--space-3);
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
  font-size: var(--text-base);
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
    border-radius: inherit;
  }
}

.attitude-row:nth-child(1) .axis-track span {
  background: var(--accent-blue);
}

.attitude-row:nth-child(2) .axis-track span {
  background: var(--success);
}

.attitude-row:nth-child(3) .axis-track span {
  background: var(--warning);
}

.control-stack {
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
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
    background: var(--accent-blue);
  }

  &.pitch {
    background: var(--success);
  }

  &.roll {
    background: var(--warning);
  }
}

.axis-name {
  flex: 1;
  color: var(--text-secondary);
  font-family: var(--font-family);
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
  transition:
    background var(--duration-fast) var(--ease-out),
    border-color var(--duration-fast) var(--ease-out);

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
    transition: background var(--duration-fast) var(--ease-out);
  }

  &::-moz-range-thumb {
    width: 18px;
    height: 18px;
    border: none;
    border-radius: 50%;
    background: var(--accent);
    cursor: pointer;
    transition: background var(--duration-fast) var(--ease-out);
  }

  &.yaw::-webkit-slider-thumb {
    background: var(--accent-blue);
  }

  &.yaw::-moz-range-thumb {
    background: var(--accent-blue);
  }

  &.pitch::-webkit-slider-thumb {
    background: var(--success);
  }

  &.pitch::-moz-range-thumb {
    background: var(--success);
  }

  &.roll::-webkit-slider-thumb {
    background: var(--warning);
  }

  &.roll::-moz-range-thumb {
    background: var(--warning);
  }
}

.velocity-group {
  padding-top: var(--space-3);
  border-top: 1px solid var(--separator);
}

.velocity-label {
  color: var(--text-secondary);
  font-family: var(--font-family);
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
    transition: background var(--duration-fast) var(--ease-out);
  }

  &::-moz-range-thumb {
    width: 18px;
    height: 18px;
    border: none;
    border-radius: 50%;
    background: var(--accent);
    cursor: pointer;
    transition: background var(--duration-fast) var(--ease-out);
  }
}

.footer-actions {
  display: flex;
  justify-content: flex-end;
  gap: var(--space-2);
}

.preset-grid {
  display: grid;
  grid-template-columns: repeat(6, minmax(0, 1fr));
  gap: var(--space-2);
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
  transition:
    background var(--duration-fast) var(--ease-out),
    border-color var(--duration-fast) var(--ease-out);

  &:hover {
    background: var(--accent-subtle);
    border-color: var(--accent);
  }
}

.preset-name {
  color: var(--text-primary);
  font-family: var(--font-family);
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
    grid-template-columns: repeat(3, 1fr);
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

  .attitude-3d {
    height: 256px;
  }

  .attitude-inline-mobile {
    display: block;
    margin-bottom: var(--space-3);
    padding: var(--space-2) var(--space-3);
    background: var(--bg-tertiary);
    border: 1px solid var(--separator);
    border-radius: var(--radius-md);
    color: var(--text-primary);
    font-size: var(--text-sm);
    font-weight: var(--weight-semibold);
    line-height: 1.4;
    white-space: nowrap;
    overflow-x: auto;
    overflow-y: hidden;
    -webkit-overflow-scrolling: touch;
    scrollbar-width: none;
  }

  .attitude-inline-mobile::-webkit-scrollbar {
    display: none;
  }

  .attitude-stack {
    display: none;
  }

  .preset-grid {
    grid-template-columns: 1fr;
  }
}
</style>
