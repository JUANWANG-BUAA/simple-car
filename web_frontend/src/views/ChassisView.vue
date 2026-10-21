<template>
  <div class="chassis-view">
    <PageHeader eyebrow="CHASSIS" title="底盘控制" subtitle="速度、转向、档位与里程控制">
      <template #actions>
        <span class="gear-badge">{{ hardware.chassis.gear }}</span>
        <Button variant="danger" size="sm" @click="stopMove">
          <Icon name="stop" size="sm" />
          停止
        </Button>
      </template>
    </PageHeader>

    <section class="state-strip">
      <div class="strip-item">
        <span class="strip-label">电池</span>
        <strong>{{ hardware.chassis.battery_soc.toFixed(0) }}%</strong>
        <span class="strip-meta">{{ hardware.chassis.battery_voltage.toFixed(1) }}V</span>
      </div>
      <div class="strip-item">
        <span class="strip-label">档位</span>
        <strong>{{ hardware.chassis.gear }}</strong>
      </div>
      <div class="strip-item">
        <span class="strip-label">速度</span>
        <strong>{{ hardware.chassis.speed.toFixed(2) }} m/s</strong>
      </div>
      <div class="strip-item">
        <span class="strip-label">转向</span>
        <strong>{{ hardware.chassis.steering.toFixed(1) }}°</strong>
      </div>
      <div class="strip-item wide">
        <span class="strip-label">里程</span>
        <strong
          >X {{ hardware.chassis.odom_x.toFixed(2) }} Y {{ hardware.chassis.odom_y.toFixed(2) }} θ
          {{ hardware.chassis.odom_theta.toFixed(1) }}°</strong
        >
      </div>
    </section>

    <div class="control-grid">
      <section class="panel">
        <div class="panel-header">
          <h2>运动控制</h2>
        </div>
        <div class="motion-area">
          <div class="dpad">
            <div class="dpad-row">
              <button
                class="dpad-btn"
                :class="{ active: activeDirection === 'forward' }"
                @pointerdown.prevent="startMove('forward', $event)"
                @pointerup.prevent="stopMove"
                @pointercancel.prevent="stopMove"
                @pointerleave.prevent="stopMove"
                @keydown.enter.prevent="startMove('forward')"
                @keydown.space.prevent="startMove('forward')"
                @keyup.enter="stopMove"
                @keyup.space="stopMove"
                @contextmenu.prevent
              >
                ▲
              </button>
            </div>
            <div class="dpad-row">
              <button
                class="dpad-btn"
                :class="{ active: activeDirection === 'left' }"
                @pointerdown.prevent="startMove('left', $event)"
                @pointerup.prevent="stopMove"
                @pointercancel.prevent="stopMove"
                @pointerleave.prevent="stopMove"
                @keydown.enter.prevent="startMove('left')"
                @keydown.space.prevent="startMove('left')"
                @keyup.enter="stopMove"
                @keyup.space="stopMove"
                @contextmenu.prevent
              >
                ◀
              </button>
              <button class="dpad-btn stop" @click="stopMove">■</button>
              <button
                class="dpad-btn"
                :class="{ active: activeDirection === 'right' }"
                @pointerdown.prevent="startMove('right', $event)"
                @pointerup.prevent="stopMove"
                @pointercancel.prevent="stopMove"
                @pointerleave.prevent="stopMove"
                @keydown.enter.prevent="startMove('right')"
                @keydown.space.prevent="startMove('right')"
                @keyup.enter="stopMove"
                @keyup.space="stopMove"
                @contextmenu.prevent
              >
                ▶
              </button>
            </div>
            <div class="dpad-row">
              <button
                class="dpad-btn"
                :class="{ active: activeDirection === 'backward' }"
                @pointerdown.prevent="startMove('backward', $event)"
                @pointerup.prevent="stopMove"
                @pointercancel.prevent="stopMove"
                @pointerleave.prevent="stopMove"
                @contextmenu.prevent
              >
                ▼
              </button>
            </div>
          </div>

          <div class="speed-presets">
            <Button variant="secondary" size="sm" @click="setSpeed(0.1)">低速 0.1</Button>
            <Button variant="secondary" size="sm" @click="setSpeed(0.5)">中速 0.5</Button>
            <Button variant="secondary" size="sm" @click="setSpeed(1.0)">高速 1.0</Button>
            <Button variant="secondary" size="sm" @click="setSpeed(2.0)">极速 2.0</Button>
          </div>
        </div>
      </section>

      <section class="panel">
        <div class="panel-header">
          <h2>参数控制</h2>
        </div>
        <div class="param-area">
          <div class="control-group">
            <label>速度 ({{ speed.toFixed(1) }} m/s)</label>
            <div class="input-row">
              <input type="range" min="0" max="2" step="0.1" v-model.number="speed" />
            </div>
          </div>

          <div class="control-group">
            <label>转向角 ({{ steering }}°)</label>
            <div class="input-row">
              <input type="range" min="-30" max="30" step="1" v-model.number="steering" />
            </div>
            <div class="steering-presets">
              <Button variant="secondary" size="sm" @click="setSteering(-30)">-30°</Button>
              <Button variant="secondary" size="sm" @click="setSteering(-15)">-15°</Button>
              <Button variant="secondary" size="sm" @click="setSteering(0)">0°</Button>
              <Button variant="secondary" size="sm" @click="setSteering(15)">+15°</Button>
              <Button variant="secondary" size="sm" @click="setSteering(30)">+30°</Button>
            </div>
          </div>
        </div>

        <div class="panel-footer">
          <Button variant="ghost" size="sm" @click="resetOdometry">重置里程计</Button>
        </div>
      </section>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import { useHardwareStore } from '../stores/hardware'
import wsClient from '../utils/websocket'
import { Button, Icon, PageHeader } from '../components/ui'
import { useLocalStorage } from '../composables/useLocalStorage'
import { useCommandSender } from '../composables/useCommandSender'

const hardware = useHardwareStore()

const speed = ref(0.5)
const steering = ref(0)
const activeDirection = ref<string | null>(null)

useLocalStorage('chassis_settings', { speed, steering }, { speed: 0.5, steering: 0 })

const { sendCommand } = useCommandSender()

// dead-man：后端手动运动租约 0.8s 过期，按住期间持续续期；松手/断连/切页即停车
const HEARTBEAT_INTERVAL_MS = 250
let heartbeatTimer: ReturnType<typeof setInterval> | undefined

function startHeartbeat() {
  if (heartbeatTimer !== undefined) return
  heartbeatTimer = setInterval(() => {
    wsClient.send('chassis.heartbeat')
  }, HEARTBEAT_INTERVAL_MS)
}

function stopHeartbeat() {
  if (heartbeatTimer === undefined) return
  clearInterval(heartbeatTimer)
  heartbeatTimer = undefined
}

function startMove(direction: string, event?: PointerEvent) {
  if (event?.currentTarget instanceof HTMLElement) {
    event.currentTarget.setPointerCapture(event.pointerId)
  }
  // 键盘长按会重复触发 keydown，后端 move 为锁存语义，同向不重复下发
  if (activeDirection.value === direction) return
  activeDirection.value = direction
  let moveSteering = 0
  if (direction === 'left') moveSteering = -steering.value
  else if (direction === 'right') moveSteering = steering.value

  if (
    !sendCommand(
      'chassis.move',
      {
        direction: direction === 'forward' ? 'forward' : direction === 'backward' ? 'backward' : 'forward',
        speed: speed.value,
        steering: moveSteering
      },
      '底盘运动命令发送失败'
    )
  ) {
    activeDirection.value = null
    return
  }
  startHeartbeat()
}

function stopMove() {
  stopHeartbeat()
  const wasMoving = activeDirection.value !== null
  activeDirection.value = null
  if (!wasMoving) {
    wsClient.send('chassis.stop')
    return
  }
  sendCommand('chassis.stop', {}, '停止底盘失败')
}

function setSpeed(val: number) {
  speed.value = val
}
function setSteering(val: number) {
  steering.value = val
}
function resetOdometry() {
  sendCommand('chassis.reset_odometry', {}, '重置里程计失败')
}

// 页面隐藏/卸载时后端仍在锁存运动，必须显式下发停止
function stopIfMoving() {
  if (activeDirection.value !== null) {
    stopMove()
  }
}

function handleVisibilityChange() {
  if (document.hidden) {
    stopIfMoving()
  }
}

onMounted(() => {
  document.addEventListener('visibilitychange', handleVisibilityChange)
})

onUnmounted(() => {
  document.removeEventListener('visibilitychange', handleVisibilityChange)
  stopIfMoving()
  stopHeartbeat()
})
</script>

<style scoped lang="scss">
@use '../styles/design-system.scss' as *;
@use '../styles/mixins-v2.scss' as *;

.chassis-view {
  @include page-container;
  gap: var(--space-4);
}

.gear-badge {
  padding: 4px 14px;
  border-radius: var(--radius-sm);
  background: var(--accent-subtle);
  color: var(--accent);
  font-family: var(--font-mono);
  font-size: var(--text-lg);
  font-weight: var(--weight-bold);
  border: 1px solid var(--separator);
}

.state-strip {
  display: grid;
  grid-template-columns: 1fr 0.7fr 0.8fr 0.8fr 2fr;
  gap: var(--space-2);
  padding: var(--space-3);
  border: 1px solid var(--separator);
  border-radius: var(--radius-md);
  background: var(--bg-primary);
}

.strip-item {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  min-width: 0;
  color: var(--text-secondary);
  font-size: var(--text-sm);

  strong {
    color: var(--text-primary);
    font-family: var(--font-mono);
    font-weight: var(--weight-bold);
  }

  &.wide {
    grid-column: auto;
  }
}

.strip-label,
.strip-meta {
  color: var(--text-tertiary);

  /* 标签禁止换行（窄屏下避免 "里 程" 逐字断行） */
  white-space: nowrap;
}

.control-grid {
  display: grid;
  grid-template-columns: minmax(280px, 0.9fr) minmax(340px, 1.1fr);
  gap: var(--space-4);
}

.panel {
  background: var(--bg-primary);
  border: 1px solid var(--separator);
  border-radius: var(--radius-md);
  box-shadow: var(--shadow-card);

  .panel-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: var(--space-3) var(--space-4);
    border-bottom: 1px solid var(--separator);

    h2 {
      margin: 0;
      color: var(--text-primary);
      font-family: var(--font-heading);
      font-size: var(--text-lg);
      font-weight: var(--weight-bold);
    }
  }

  .panel-footer {
    padding: var(--space-3) var(--space-4);
    border-top: 1px solid var(--separator);
  }
}

.motion-area {
  padding: var(--space-4);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--space-4);
}

.dpad {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--space-2);
}

.dpad-row {
  display: flex;
  gap: var(--space-2);
}

.dpad-btn {
  width: 72px;
  height: 72px;
  background: var(--bg-tertiary);
  border: 2px solid var(--separator);
  border-radius: var(--radius-md);
  font-size: var(--text-xl);
  font-family: var(--font-heading);
  color: var(--text-secondary);
  cursor: pointer;
  touch-action: none;
  user-select: none;
  -webkit-user-select: none;
  -webkit-touch-callout: none;
  -webkit-tap-highlight-color: transparent;

  &:hover {
    border-color: var(--accent);
    background: var(--accent-subtle);
  }

  &.active {
    background: var(--accent);
    color: var(--text-inverse);
    border-color: transparent;
  }

  &.stop {
    background: var(--danger-subtle);
    color: var(--danger);
    border-color: var(--danger);

    &:hover {
      background: var(--danger);
      color: var(--text-inverse);
    }
  }
}

.speed-presets {
  display: flex;
  gap: var(--space-2);
  justify-content: center;
}

.param-area {
  padding: var(--space-4);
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
  input[type='range'] {
    width: 100%;
    accent-color: var(--accent);
  }
}

.steering-presets {
  display: flex;
  gap: var(--space-2);
  margin-top: var(--space-2);
}

@include tablet {
  .state-strip {
    grid-template-columns: repeat(3, 1fr);
  }

  .control-grid {
    grid-template-columns: 1fr;
  }
}

@include mobile {
  .chassis-view {
    gap: var(--space-3);
  }

  .state-strip {
    grid-template-columns: 1fr 1fr;
    padding: var(--space-2);
    gap: var(--space-1);
  }

  /* 里程项内容最长，移动端独占一行避免挤压换行 */
  .strip-item.wide {
    grid-column: 1 / -1;
  }

  .strip-item {
    font-size: var(--text-xs);

    strong {
      font-size: var(--text-sm);
    }
  }

  .dpad-btn {
    width: 76px;
    height: 76px;
    font-size: var(--text-xl);
    border-radius: var(--radius-lg);
  }

  .dpad-row {
    gap: var(--space-3);
  }

  .speed-presets,
  .steering-presets {
    flex-wrap: wrap;
    gap: var(--space-1);
  }

  .panel {
    .panel-header {
      padding: var(--space-2) var(--space-3);

      h2 {
        font-size: var(--text-base);
      }
    }

    .panel-footer {
      padding: var(--space-2) var(--space-3);
    }
  }

  .motion-area,
  .param-area {
    padding: var(--space-3);
  }

  .control-group label {
    font-size: var(--text-sm);
  }

  input[type='range'] {
    min-height: 32px;
  }
}
</style>
