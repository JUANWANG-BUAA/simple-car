<template>
  <div class="lift-view">
    <PageHeader eyebrow="LIFT" title="升降控制" subtitle="高度 0–1000 mm，支持负位">
      <template #actions>
        <Badge :variant="hardware.lift.enabled ? 'success' : 'danger'" dot>
          {{ hardware.lift.enabled ? '已使能' : '已失能' }}
        </Badge>
        <Button variant="secondary" size="sm" @click="enableLift" :disabled="hardware.lift.enabled">使能</Button>
        <Button variant="secondary" size="sm" @click="disableLift" :disabled="!hardware.lift.enabled">失能</Button>
        <Button variant="secondary" size="sm" @click="recoverLift('driver')" :disabled="recovering">
          驱动恢复
        </Button>
        <Button variant="secondary" size="sm" @click="recoverLift('bus')" :disabled="recovering">
          CAN重连
        </Button>
        <Button variant="danger" size="sm" @click="requestStop">
          <Icon name="stop" size="sm" />
          停止
        </Button>
      </template>
    </PageHeader>

    <div class="control-grid">
      <section class="panel">
        <div class="panel-header">
          <div>
            <h2>高度反馈</h2>
            <span>当前位置与目标</span>
          </div>
        </div>

        <div class="height-feedback-layout">
          <div class="height-summary">
            <div class="height-readouts">
              <div class="height-main">
                <span class="readout-label">当前高度</span>
                <strong class="readout-value" :class="{ negative: hardware.lift.position_mm < 0 }">
                  {{ hardware.lift.position_mm.toFixed(1) }} mm
                </strong>
              </div>
              <div class="height-target">
                <span class="readout-label">目标高度</span>
                <span class="readout-value-sub" :class="{ negative: targetPosition < 0 }">
                  {{ Number(targetPosition).toFixed(1) }} mm
                </span>
              </div>
            </div>

            <div class="limit-badges">
              <span class="limit-badge">范围 -500 – 1000 mm</span>
              <span class="limit-badge">0mm 基准</span>
              <span class="limit-badge" v-if="hardware.lift.position_mm < 0">负位置</span>
            </div>
          </div>

          <div class="height-thermometer" aria-label="升降高度仪表">
            <div class="thermo-shell">
              <div class="thermo-negative" :style="{ height: zeroPercent + '%' }"></div>
              <div class="thermo-fill" :style="{ height: currentPercent + '%' }"></div>
              <div class="thermo-zero" :style="{ bottom: zeroPercent + '%' }"></div>
              <div class="thermo-target" :style="{ bottom: targetPercent + '%' }"></div>
            </div>
            <div class="thermo-scale">
              <div
                v-for="tick in gaugeTicks"
                :key="tick.value"
                class="thermo-tick"
                :class="{ zero: tick.value === 0, major: tick.major }"
                :style="{ bottom: tick.percent + '%' }"
              >
                <span class="tick-line"></span>
                <span class="tick-label">{{ tick.label }}</span>
              </div>
            </div>
          </div>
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
              <input
                type="number"
                v-model.number="targetPosition"
                class="num-input"
                :class="{ negative: targetPosition < 0 }"
              />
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
              <button
                class="btn-manual btn-up"
                @pointerdown.prevent="startMove('up', $event)"
                @pointerup.prevent="stopManualMove"
                @pointercancel.prevent="stopManualMove"
                @pointerleave.prevent="stopManualMove"
                @contextmenu.prevent
              >
                ▲ 上升
              </button>
              <button
                class="btn-manual btn-down"
                @pointerdown.prevent="startMove('down', $event)"
                @pointerup.prevent="stopManualMove"
                @pointercancel.prevent="stopManualMove"
                @pointerleave.prevent="stopManualMove"
                @contextmenu.prevent
              >
                ▼ 下降
              </button>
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
import { computed, onMounted, onUnmounted, ref } from 'vue'
import { Button, Badge, Icon, PageHeader } from '../components/ui'
import { useLocalStorage } from '../composables/useLocalStorage'
import { useHardwareStore } from '../stores/hardware'
import { useToastStore } from '../stores/toast'
import { clampHeight } from '../utils/helpers'
import wsClient from '../utils/websocket'

const hardware = useHardwareStore()
const toastStore = useToastStore()
type RecoverLevel = 'driver' | 'bus'

const targetPosition = ref(0)
const speed = ref(500)
const recovering = ref(false)
useLocalStorage('lift_settings', { position: targetPosition, speed }, { position: 0, speed: 500 })

const MIN_HEIGHT = -500
const MAX_HEIGHT = 1000

function heightPercent(value: number) {
  return ((clampHeight(value) - MIN_HEIGHT) / (MAX_HEIGHT - MIN_HEIGHT)) * 100
}

const currentPercent = computed(() => heightPercent(hardware.lift.position_mm))
const targetPercent = computed(() => heightPercent(targetPosition.value))
const zeroPercent = computed(() => heightPercent(0))
const gaugeTicks = computed(() =>
  [-500, -250, 0, 250, 500, 750, 1000].map((value) => ({
    value,
    label: `${value}`,
    percent: heightPercent(value),
    major: value % 500 === 0
  }))
)

const presets = [
  { name: '最低位', value: 0 },
  { name: '低位', value: 250 },
  { name: '中位', value: 500 },
  { name: '高位', value: 750 },
  { name: '最高位', value: 1000 }
]

function sendCommand(
  commandType: string,
  payload: Record<string, unknown> = {},
  title = '命令发送失败',
  notifyOnFailure = true
) {
  if (wsClient.send(commandType, payload)) {
    return true
  }
  if (notifyOnFailure) {
    toastStore.error(title, 'WebSocket 未连接，命令未发送')
  }
  return false
}

let moveInterval: ReturnType<typeof setInterval> | null = null
let manualMoveActive = false
let lastStopSent = 0

function cancelManualMove() {
  if (moveInterval) {
    clearInterval(moveInterval)
    moveInterval = null
  }
  manualMoveActive = false
}

function moveToPosition() {
  cancelManualMove()
  sendCommand(
    'lift.move_to',
    { position_mm: Number(targetPosition.value), speed: Math.round(speed.value) },
    '升降移动失败'
  )
}

function moveToPreset(position: number) {
  cancelManualMove()
  targetPosition.value = position
  sendCommand('lift.move_to', { position_mm: position, speed: Math.round(speed.value) }, '升降移动失败')
}

function goHome() {
  cancelManualMove()
  targetPosition.value = 0
  sendCommand('lift.move_to', { position_mm: 0, speed: Math.round(speed.value) }, '升降归零失败')
}

function startMove(direction: string, event?: PointerEvent) {
  event?.currentTarget instanceof HTMLElement && event.currentTarget.setPointerCapture(event.pointerId)
  // A jog session is distinct from absolute move_to. Late pointer events from
  // an earlier jog must not stop a later absolute move command.
  cancelManualMove()
  manualMoveActive = true
  const step = direction === 'up' ? 10 : -10
  moveInterval = setInterval(() => {
    const newPos = Math.max(-500, Math.min(1000, hardware.lift.position_mm + step))
    if (!sendCommand('lift.move_to', { position_mm: newPos, speed: Math.round(speed.value) }, '点动升降失败')) {
      stopManualMove(false)
    }
  }, 100)
}

function sendLiftStop(reason: string, notifyOnFailure = true) {
  const now = Date.now()
  if (now - lastStopSent < 200) {
    return
  }
  lastStopSent = now
  sendCommand('lift.stop', { reason }, '停止升降失败', notifyOnFailure)
}

function stopManualMove(notifyOnFailure: boolean | MouseEvent = true) {
  const shouldNotify = typeof notifyOnFailure === 'boolean' ? notifyOnFailure : true
  if (!manualMoveActive && !moveInterval) {
    return
  }
  cancelManualMove()
  sendLiftStop('manual-jog-end', shouldNotify)
}

function requestStop() {
  cancelManualMove()
  sendLiftStop('operator-stop-button')
}

function enableLift() {
  sendCommand('lift.enable', {}, '升降使能失败')
}

function disableLift() {
  sendCommand('lift.disable', {}, '升降失能失败')
}

function recoverLift(level: RecoverLevel) {
  cancelManualMove()
  if (level === 'bus' && !window.confirm('CAN 重连会停止当前升降运动并重建总线连接，确认继续？')) {
    return
  }
  recovering.value = true
  if (!sendCommand('lift.recover', { level }, '升降恢复失败')) {
    recovering.value = false
  }
}

function onRecoverResult(data: { success?: boolean; level?: RecoverLevel; enabled?: boolean; position_mm?: number | null }) {
  recovering.value = false
  const label = data.level === 'bus' ? 'CAN 重连' : '驱动恢复'
  const positionText = typeof data.position_mm === 'number' ? `当前位置 ${data.position_mm.toFixed(1)} mm` : undefined
  if (data.success) {
    toastStore.success(`升降${label}完成`, positionText)
    return
  }
  toastStore.error(`升降${label}失败`, '请检查驱动、电源和 CAN 接线状态')
}

function onRecoverError(data: { message?: string }) {
  if (!recovering.value) {
    return
  }
  recovering.value = false
  toastStore.error('升降恢复失败', data.message || '后端返回错误')
}

onMounted(() => {
  wsClient.on('lift.recover.result', onRecoverResult)
  wsClient.on('error', onRecoverError)
})

onUnmounted(() => {
  wsClient.off('lift.recover.result', onRecoverResult)
  wsClient.off('error', onRecoverError)
  cancelManualMove()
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

.subtitle {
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

.control-grid {
  display: grid;
  grid-template-columns: minmax(280px, 0.9fr) minmax(360px, 1.2fr);
  align-items: stretch;
  gap: var(--space-4);
}

.panel {
  background: var(--bg-primary);
  border: 1px solid var(--separator);
  border-radius: var(--radius-md);
  box-shadow: var(--shadow-card);
  display: flex;
  flex-direction: column;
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

.height-feedback-layout {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 122px;
  gap: var(--space-4);
  align-items: center;
}

.height-summary {
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: var(--space-3);
  min-width: 0;
}

.height-readouts {
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
}

.height-main {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  min-height: 72px;
  padding: var(--space-3) var(--space-4);
  background: var(--bg-tertiary);
  border-radius: var(--radius-md);
  border: 1px solid var(--separator);
}

.height-target {
  display: flex;
  justify-content: space-between;
  align-items: center;
  min-height: 46px;
  padding: 0 var(--space-3);
  background: var(--bg-primary);
  border: 1px solid var(--separator);
  border-radius: var(--radius-md);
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

  &.negative {
    color: var(--accent-blue);
  }
}

.readout-value-sub {
  color: var(--text-secondary);
  font-family: var(--font-mono);
  font-size: var(--text-lg);
  font-weight: var(--weight-semibold);

  &.negative {
    color: var(--accent-blue);
  }
}

.height-thermometer {
  display: grid;
  grid-template-columns: 38px 72px;
  gap: var(--space-2);
  height: 256px;
}

.thermo-shell {
  position: relative;
  align-self: stretch;
  width: 38px;
  border: 1px solid var(--separator-strong);
  border-radius: var(--radius-full);
  background: var(--bg-tertiary);
  overflow: hidden;
}

.thermo-negative {
  position: absolute;
  left: 0;
  right: 0;
  bottom: 0;
  background: var(--accent-blue-subtle);
  border-top: 1px solid var(--separator);
}

.thermo-fill {
  position: absolute;
  left: 5px;
  right: 5px;
  bottom: 5px;
  min-height: 6px;
  border-radius: var(--radius-full);
  background: var(--accent);
  transition: height var(--duration-normal) var(--ease-out);
}

.thermo-zero,
.thermo-target {
  position: absolute;
  left: 0;
  right: 0;
  pointer-events: none;
  transform: translateY(50%);
}

.thermo-zero {
  height: 2px;
  background: var(--text-tertiary);
}

.thermo-target {
  height: 3px;
  background: var(--warning);
  transition: bottom var(--duration-normal) var(--ease-out);
}

.thermo-scale {
  position: relative;
  align-self: stretch;
  min-width: 0;
}

.thermo-tick {
  position: absolute;
  left: 0;
  right: 0;
  display: grid;
  grid-template-columns: 16px 46px;
  align-items: center;
  gap: var(--space-2);
  transform: translateY(50%);
  color: var(--text-tertiary);
  font-family: var(--font-mono);
  font-size: 11px;
  line-height: 1;

  &.major {
    color: var(--text-secondary);
    font-weight: var(--weight-semibold);

    .tick-line {
      background: var(--text-tertiary);
    }
  }

  &.zero {
    color: var(--accent);
  }
}

.tick-line {
  width: 16px;
  height: 1px;
  background: var(--separator-strong);
}

.tick-label {
  width: 46px;
  text-align: left;
  white-space: nowrap;
}

.limit-badges {
  display: flex;
  gap: var(--space-2);
  flex-wrap: wrap;
  margin-top: var(--space-1);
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
  flex: 1;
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

  &.negative {
    color: var(--accent-blue);
  }
}

.action-row {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  margin-top: auto;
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
  touch-action: none;
  user-select: none;
  -webkit-user-select: none;
  -webkit-touch-callout: none;
  -webkit-tap-highlight-color: transparent;
}

.btn-up {
  background: var(--success);
}
.btn-down {
  background: var(--accent-blue);
}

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

  h1 {
    font-size: var(--text-2xl);
  }

  .heading-actions {
    width: 100%;
    justify-content: flex-start;
  }

  .input-row {
    flex-direction: column;
    align-items: stretch;
  }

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

      h2 {
        font-size: var(--text-base);
      }
    }
  }

  .height-main {
    padding: var(--space-3);
  }

  .readout-value {
    font-size: var(--text-lg);
  }

  .height-feedback-layout {
    grid-template-columns: minmax(0, 1fr) 100px;
    gap: var(--space-3);
  }

  .height-thermometer {
    grid-template-columns: 30px 62px;
    gap: var(--space-2);
    height: 226px;
  }

  .thermo-shell {
    width: 30px;
  }

  .thermo-tick {
    grid-template-columns: 14px 44px;
    gap: var(--space-1);
    font-size: 10px;
  }

  .tick-line {
    width: 14px;
  }

  .tick-label {
    width: 44px;
  }

  .preset-row {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: var(--space-2);
  }

  .preset-btn {
    min-height: 52px;
    justify-content: center;

    span {
      font-size: var(--text-sm);
    }
    small {
      font-size: 11px;
    }
  }
}
</style>

