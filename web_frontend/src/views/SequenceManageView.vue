<template>
  <div class="sequence-studio">
    <header class="studio-header">
      <div class="header-brand">
        <span class="eyebrow">SEQUENCE</span>
        <h1>序列工作室</h1>
        <span class="header-sub">{{ sequences.length }} 个序列</span>
      </div>
      <div class="header-actions">
        <button class="btn-create" @click="createNewSequence">+ 新建</button>
        <Button variant="primary" size="sm" @click="saveSequence" :disabled="!canSave">保存</Button>
        <Button variant="ghost" size="sm" @click="cancelEdit">取消</Button>
      </div>
    </header>

    <div class="studio-body">
      <!-- 左侧：序列库 — 桌面端始终可见，移动端作为独立视图 -->
      <aside class="left-sidebar" :class="{ 'mobile-hidden': !isLibraryView }">
        <div class="sidebar-search">
          <input v-model="searchQuery" type="text" placeholder="搜索序列..." class="search-input" />
        </div>
        <div class="sidebar-list">
          <div v-if="filteredSequences.length === 0" class="sidebar-empty">
            <Icon name="folder" size="lg" />
            <span>暂无序列</span>
          </div>
          <div
            v-for="seq in filteredSequences"
            :key="seq.file"
            class="seq-item"
            :class="{
              active: selectedFile === seq.file,
              running: hardware.sequenceRunning && hardware.selectedSequenceFile === seq.file
            }"
            @click="selectSequence(seq)"
          >
            <div class="seq-item-main">
              <span class="seq-name">{{ seq.name }}</span>
              <span class="seq-meta">{{ seq.steps }}步 · {{ seq.duration }}s</span>
            </div>
            <div class="seq-item-actions" @click.stop>
              <button
                v-if="!hardware.sequenceRunning || hardware.selectedSequenceFile !== seq.file"
                class="mini-btn run"
                @click="runSequence(seq.file)"
                title="运行"
              >
                <Icon name="play" size="sm" />
              </button>
              <button v-else class="mini-btn stop" @click="stopSequence" title="停止">
                <Icon name="stop" size="sm" />
              </button>
            </div>
          </div>
        </div>
      </aside>

      <!-- 中央：编辑器 — 桌面端始终可见，移动端作为编辑视图 -->
      <section class="center-workspace" :class="{ 'mobile-hidden': !isEditorView }" v-if="sequenceData">
        <div class="workspace-toolbar">
          <button class="mobile-back-btn" @click="backToLibrary">← 序列库</button>
          <div class="toolbar-info">
            <span class="toolbar-stat">{{ sequenceData.timeline?.length || 0 }} 个关键点</span>
            <span class="toolbar-stat">{{ totalDuration }}s</span>
          </div>
          <div class="toolbar-chips">
            <span class="chip" :class="{ on: hasCarControl }"><Icon name="vehicle" size="sm" /> 车辆</span>
            <span class="chip" :class="{ on: hasGimbalControl }"><Icon name="gimbal" size="sm" /> 云台</span>
            <span class="chip" :class="{ on: hasLiftControl }"><Icon name="lift" size="sm" /> 升降</span>
          </div>
          <button class="btn-add" @click="addPoint">+ 添加关键点</button>
        </div>

        <div class="sequence-meta">
          <input v-model="sequenceData.name" type="text" class="title-input" placeholder="序列名称" />
          <input v-model="fileName" type="text" class="filename-input" placeholder="文件名" />
        </div>

        <div v-if="!sequenceData.timeline?.length" class="workspace-empty">
          <Icon name="plus" size="lg" />
          <span>点击"添加关键点"开始构建序列</span>
        </div>

        <div v-else class="timeline-track">
          <div
            v-for="(point, index) in sequenceData.timeline"
            :key="index"
            class="tl-point"
            :class="{ selected: selectedPointIndex === index }"
            @click="selectPoint(index)"
          >
            <span class="tl-index">{{ index + 1 }}</span>
            <div class="tl-time">
              <input
                v-model.number="point.time"
                type="number"
                step="0.1"
                class="tl-time-input"
                @click.stop
                @change="sortTimeline"
              />
              <span>s</span>
            </div>
            <div class="tl-dots">
              <span v-if="point.car?.speed > 0" class="dot car"></span>
              <span v-if="hasGimbalAction(point.gimbal)" class="dot gimbal"></span>
              <span v-if="point.lift?.height > 0" class="dot lift"></span>
            </div>
            <div class="tl-controls" @click.stop>
              <button class="ctrl-btn" @click="movePoint(index, -1)" :disabled="index === 0">↑</button>
              <button
                class="ctrl-btn"
                @click="movePoint(index, 1)"
                :disabled="index === sequenceData.timeline.length - 1"
              >
                ↓
              </button>
              <button class="ctrl-btn del" @click="removePoint(index)">×</button>
            </div>
          </div>
        </div>

        <div class="workspace-footer">
          <Button variant="danger" size="sm" @click="stopSequence" :disabled="!hardware.sequenceRunning">
            <Icon name="stop" size="sm" /> 停止
          </Button>
          <Button variant="primary" size="sm" @click="saveSequence" :disabled="!canSave">保存</Button>
        </div>
      </section>

      <section class="center-workspace" :class="{ 'mobile-hidden': !isEditorView }" v-else>
        <div class="workspace-empty-large">
          <Icon name="sequence" size="lg" />
          <h2>选择或创建序列</h2>
          <span>从左侧序列库选择，或点击右上角新建</span>
        </div>
      </section>

      <!-- 右侧：关键点检查器 — 桌面端始终在右侧，移动端滑入 -->
      <aside class="right-inspector" :class="{ 'mobile-open': selectedPoint && isEditorView }" v-if="selectedPoint">
        <div class="inspector-header">
          <h3>关键点 #{{ selectedPointIndex + 1 }}</h3>
          <button class="close-btn" @click="selectedPointIndex = -1">×</button>
        </div>

        <div class="inspector-body">
          <div class="field-group">
            <label>时间 (秒)</label>
            <input
              v-model.number="selectedPoint.time"
              type="number"
              step="0.1"
              min="0"
              class="field-input"
              @change="sortTimeline"
            />
          </div>

          <div class="section">
            <div class="section-head"><Icon name="vehicle" size="sm" /><span>车辆</span></div>
            <div class="field-group">
              <label>速度 (m/s)</label>
              <input
                v-model.number="selectedPoint.car.speed"
                type="number"
                step="0.1"
                min="0"
                max="2"
                class="field-input"
              />
            </div>
            <div class="field-group">
              <label>方向</label>
              <select v-model="selectedPoint.car.direction" class="field-input">
                <option value="forward">前进</option>
                <option value="backward">后退</option>
              </select>
            </div>
            <div class="field-group">
              <label>转向 (°)</label>
              <input
                v-model.number="selectedPoint.car.steering"
                type="number"
                step="1"
                min="-30"
                max="30"
                class="field-input"
              />
            </div>
          </div>

          <div class="section">
            <div class="section-head"><Icon name="gimbal" size="sm" /><span>云台</span></div>
            <div class="field-group">
              <label>Yaw (°)</label>
              <input
                v-model.number="selectedPoint.gimbal.yaw"
                type="number"
                step="1"
                min="-30"
                max="30"
                class="field-input"
              />
            </div>
            <div class="field-group">
              <label>Pitch (°)</label>
              <input
                v-model.number="selectedPoint.gimbal.pitch"
                type="number"
                step="1"
                min="-30"
                max="30"
                class="field-input"
              />
            </div>
            <div class="field-group">
              <label>Roll (°)</label>
              <input
                v-model.number="selectedPoint.gimbal.roll"
                type="number"
                step="1"
                min="-30"
                max="30"
                class="field-input"
              />
            </div>
          </div>

          <div class="section">
            <div class="section-head"><Icon name="lift" size="sm" /><span>升降</span></div>
            <div class="field-group">
              <label>高度 (mm)</label>
              <input
                v-model.number="selectedPoint.lift.height"
                type="number"
                step="10"
                min="0"
                max="1000"
                class="field-input"
              />
            </div>
          </div>
        </div>
      </aside>
    </div>

    <div v-if="hardware.sequenceRunning" class="running-bar">
      <span class="running-dot"></span>
      <span>序列执行中: {{ runningSequenceName }}</span>
      <button class="btn-stop-mini" @click="stopSequence">停止</button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useHardwareStore } from '../stores/hardware'
import { useToastStore } from '../stores/toast'
import wsClient from '../utils/websocket'
import { apiFetch } from '../utils/api'
import { Button, Icon } from '../components/ui'

const hardware = useHardwareStore()
const toastStore = useToastStore()
const API_BASE = '/api'

const sequences = ref<Array<{ file: string; name: string; duration: number; steps: number; size: number }>>([])
const selectedFile = ref('')
const sequenceData = ref<{
  name: string
  description?: string
  timeline: Array<{
    time: number
    car: { speed: number; direction: string; steering: number }
    gimbal: { yaw: number; pitch: number; roll: number }
    lift: { height: number }
  }>
} | null>(null)
const fileName = ref('')
const selectedPointIndex = ref(-1)
const isCreating = ref(false)
const searchQuery = ref('')
const mobileView = ref<'library' | 'editor'>('library')

const isLibraryView = computed(() => mobileView.value === 'library')
const isEditorView = computed(() => mobileView.value === 'editor')

const selectedPoint = computed(() => {
  if (selectedPointIndex.value < 0 || !sequenceData.value?.timeline) return null
  return sequenceData.value.timeline[selectedPointIndex.value]
})

const filteredSequences = computed(() => {
  if (!searchQuery.value) return sequences.value
  const q = searchQuery.value.toLowerCase()
  return sequences.value.filter((s) => s.name.toLowerCase().includes(q) || s.file.toLowerCase().includes(q))
})

const totalDuration = computed(() => {
  if (!sequenceData.value?.timeline?.length) return 0
  return sequenceData.value.timeline[sequenceData.value.timeline.length - 1]?.time || 0
})

const hasCarControl = computed(() => sequenceData.value?.timeline?.some((p) => p.car && p.car.speed > 0))
const hasGimbalControl = computed(() =>
  sequenceData.value?.timeline?.some(
    (p) => p.gimbal && (p.gimbal.yaw !== 0 || p.gimbal.pitch !== 0 || p.gimbal.roll !== 0)
  )
)
const hasLiftControl = computed(() => sequenceData.value?.timeline?.some((p) => p.lift && p.lift.height > 0))
const canSave = computed(() => sequenceData.value?.name && fileName.value && sequenceData.value?.timeline?.length > 0)
const runningSequenceName = computed(() => {
  const seq = sequences.value.find((s) => s.file === hardware.selectedSequenceFile)
  return seq?.name || hardware.selectedSequenceFile
})

function hasGimbalAction(gimbal: { yaw: number; pitch: number; roll: number }) {
  return gimbal && (gimbal.yaw !== 0 || gimbal.pitch !== 0 || gimbal.roll !== 0)
}

async function loadSequences() {
  try {
    const res = await apiFetch(`${API_BASE}/sequences`)
    sequences.value = await res.json()
  } catch (e) {
    /* ignore */
  }
}

async function selectSequence(seq: { file: string; name: string }) {
  selectedFile.value = seq.file
  isCreating.value = false
  selectedPointIndex.value = -1
  mobileView.value = 'editor'

  try {
    const res = await apiFetch(`${API_BASE}/sequence?file=${encodeURIComponent(seq.file)}`)
    const data = await res.json()
    sequenceData.value = {
      name: data.name || '未命名序列',
      description: data.description || '',
      timeline: Array.isArray(data.timeline)
        ? data.timeline.map((point: any) => {
            const gimbal = point.gimbal || { yaw: 0, pitch: 0, roll: 0 }
            const lift = point.lift || { height: 0 }
            if (gimbal.height !== undefined && lift.height === 0) {
              lift.height = gimbal.height
              delete gimbal.height
            }
            return {
              time: point.time || 0,
              car: point.car || { speed: 0, direction: 'forward', steering: 0 },
              gimbal,
              lift
            }
          })
        : []
    }
    fileName.value = seq.file
  } catch (e) {
    sequenceData.value = { name: '加载失败', timeline: [] }
  }
}

function createNewSequence() {
  selectedFile.value = ''
  isCreating.value = true
  fileName.value = `seq_${Date.now()}.json`
  sequenceData.value = { name: '新序列', timeline: [] }
  selectedPointIndex.value = -1
  mobileView.value = 'editor'
}

function cancelEdit() {
  if (isCreating.value) {
    selectedFile.value = ''
    sequenceData.value = null
    isCreating.value = false
  }
  selectedPointIndex.value = -1
  mobileView.value = 'library'
}

function backToLibrary() {
  mobileView.value = 'library'
  selectedPointIndex.value = -1
}

function selectPoint(index: number) {
  selectedPointIndex.value = selectedPointIndex.value === index ? -1 : index
}

function addPoint() {
  if (!sequenceData.value) return
  const last = sequenceData.value.timeline[sequenceData.value.timeline.length - 1]
  const newTime = last ? last.time + 5 : 0
  sequenceData.value.timeline.push({
    time: newTime,
    car: { speed: 0, direction: 'forward', steering: 0 },
    gimbal: { yaw: 0, pitch: 0, roll: 0 },
    lift: { height: 0 }
  })
  sortTimeline()
  selectedPointIndex.value = sequenceData.value.timeline.length - 1
}

function sortTimeline() {
  if (sequenceData.value) sequenceData.value.timeline.sort((a, b) => a.time - b.time)
}

function removePoint(index: number) {
  if (!sequenceData.value) return
  sequenceData.value.timeline.splice(index, 1)
  if (selectedPointIndex.value >= sequenceData.value.timeline.length) {
    selectedPointIndex.value = sequenceData.value.timeline.length - 1
  }
}

function movePoint(index: number, dir: number) {
  if (!sequenceData.value) return
  const ni = index + dir
  if (ni < 0 || ni >= sequenceData.value.timeline.length) return
  const t = sequenceData.value.timeline[index]
  sequenceData.value.timeline[index] = sequenceData.value.timeline[ni]
  sequenceData.value.timeline[ni] = t
  selectedPointIndex.value = ni
}

async function saveSequence() {
  if (!sequenceData.value) return
  sortTimeline()
  try {
    const res = await apiFetch(`${API_BASE}/sequences/save`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ file: fileName.value, data: sequenceData.value })
    })
    const result = await res.json()
    if (!res.ok || !result.success) {
      toastStore.error('保存失败', result.detail || result.message || '序列文件未保存')
      return
    }

    toastStore.success('保存成功', fileName.value)
    loadSequences()
    if (isCreating.value) {
      isCreating.value = false
      selectedFile.value = fileName.value
    }
  } catch (e: any) {
    toastStore.error('保存失败', e?.message || '请求未完成')
  }
}

function sendCommand(commandType: string, payload: Record<string, unknown> = {}, title = '命令发送失败') {
  if (wsClient.send(commandType, payload)) {
    return true
  }
  toastStore.error(title, 'WebSocket 未连接，命令未发送')
  return false
}

function runSequence(file: string) {
  if (sendCommand('sequence.run', { file }, '启动序列失败')) {
    hardware.setSelectedSequenceFile(file)
  }
}

function stopSequence() {
  sendCommand('sequence.stop', {}, '停止序列失败')
}

onMounted(() => {
  loadSequences()
})
</script>

<style scoped lang="scss">
@use '../styles/design-system.scss' as *;
@use '../styles/mixins-v2.scss' as *;

.sequence-studio {
  display: flex;
  flex-direction: column;
  height: calc(100vh - var(--nav-height) - var(--status-bar-height));
  background: var(--bg-secondary);
}

// ---- Header ----
.studio-header {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: var(--space-4);
  padding: var(--space-4) var(--page-padding);
  background: var(--bg-primary);
  border-bottom: 1px solid var(--separator);
  flex-shrink: 0;
}

.eyebrow {
  display: inline-block;
  @include section-label;
  color: var(--accent);
  margin-bottom: var(--space-1);
}
h1 {
  margin: 0;
  font-size: clamp(34px, 4vw, var(--text-3xl));
  font-weight: var(--weight-bold);
  line-height: 1.04;
  letter-spacing: 0;
}
.header-sub {
  display: block;
  margin-top: 2px;
  color: var(--text-tertiary);
  font-size: var(--text-sm);
}
.header-actions {
  display: flex;
  align-items: center;
  gap: var(--space-2);
}

.btn-create {
  padding: 6px 16px;
  border: 1px solid var(--accent);
  border-radius: var(--radius-md);
  background: var(--accent-subtle);
  color: var(--accent);
  font-size: var(--text-sm);
  font-weight: var(--weight-semibold);
  cursor: pointer;
  &:hover {
    background: var(--accent);
    color: var(--text-inverse);
  }
}

// ---- Body Grid ----
.studio-body {
  display: grid;
  grid-template-columns: 280px 1fr 320px;
  flex: 1;
  min-height: 0;
  overflow: hidden;
}

// ---- Left Sidebar ----
.left-sidebar {
  display: flex;
  flex-direction: column;
  border-right: 1px solid var(--separator);
  background: var(--bg-primary);
  overflow: hidden;
}

.sidebar-search {
  padding: var(--space-3);
  border-bottom: 1px solid var(--separator);
}

.search-input {
  width: 100%;
  padding: 8px 12px;
  border: 1px solid var(--separator);
  border-radius: var(--radius-md);
  background: var(--bg-secondary);
  color: var(--text-primary);
  font-size: var(--text-sm);
  outline: none;
  &:focus {
    border-color: var(--accent);
  }
}

.sidebar-list {
  flex: 1;
  overflow-y: auto;
  padding: var(--space-2);
}

.sidebar-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--space-2);
  padding: var(--space-8);
  color: var(--text-tertiary);
  font-size: var(--text-sm);
}

.seq-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: var(--space-2) var(--space-3);
  border-radius: var(--radius-md);
  cursor: pointer;
  &:hover {
    background: var(--bg-tertiary);
  }
  &.active {
    background: var(--accent-subtle);
    border-color: var(--accent);
  }
  &.running .seq-name {
    color: var(--success);
  }
}

.seq-item-main {
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 2px;
}
.seq-name {
  font-size: var(--text-sm);
  font-weight: var(--weight-semibold);
  color: var(--text-primary);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.seq-meta {
  font-size: var(--text-xs);
  color: var(--text-tertiary);
}

.seq-item-actions {
  display: flex;
  gap: 4px;
  opacity: 0;
  .seq-item:hover & {
    opacity: 1;
  }
}

.mini-btn {
  width: 28px;
  height: 28px;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 1px solid var(--separator);
  border-radius: var(--radius-sm);
  background: var(--bg-tertiary);
  cursor: pointer;
  &.run:hover {
    background: var(--success);
    color: var(--text-inverse);
    border-color: var(--success);
  }
  &.stop {
    background: var(--danger);
    color: var(--text-inverse);
    border-color: var(--danger);
  }
}

// ---- Center Workspace ----
.center-workspace {
  display: flex;
  flex-direction: column;
  overflow: hidden;
  background: var(--bg-secondary);
}

.mobile-back-btn {
  display: none;
  padding: 4px 10px;
  border: 1px solid var(--separator);
  border-radius: var(--radius-sm);
  background: transparent;
  color: var(--accent);
  font-size: var(--text-xs);
  cursor: pointer;
}

.workspace-toolbar {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  padding: var(--space-3);
  border-bottom: 1px solid var(--separator);
  background: var(--bg-primary);
  flex-shrink: 0;
}

.toolbar-info {
  display: flex;
  gap: var(--space-3);
}
.toolbar-stat {
  color: var(--text-secondary);
  font-size: var(--text-sm);
  font-weight: var(--weight-semibold);
}
.toolbar-chips {
  display: flex;
  gap: var(--space-2);
  flex: 1;
}

.chip {
  padding: 2px 10px;
  border-radius: var(--radius-sm);
  background: var(--bg-tertiary);
  color: var(--text-tertiary);
  font-size: var(--text-xs);
  border: 1px solid var(--separator);
  &.on {
    color: var(--accent);
    background: var(--accent-subtle);
    border-color: var(--accent);
  }
}

.btn-add {
  padding: 6px 14px;
  border: 1px solid var(--accent);
  border-radius: var(--radius-md);
  background: var(--accent-subtle);
  color: var(--accent);
  font-size: var(--text-sm);
  font-weight: var(--weight-semibold);
  cursor: pointer;
  white-space: nowrap;
  &:hover {
    background: var(--accent);
    color: var(--text-inverse);
  }
}

.sequence-meta {
  display: flex;
  gap: var(--space-2);
  padding: var(--space-3);
  background: var(--bg-primary);
  border-bottom: 1px solid var(--separator);
}

.title-input {
  flex: 1;
  padding: 6px 10px;
  border: 1px solid var(--separator);
  border-radius: var(--radius-sm);
  background: var(--bg-secondary);
  color: var(--text-primary);
  font-size: var(--text-sm);
  font-weight: var(--weight-semibold);
  outline: none;
  &:focus {
    border-color: var(--accent);
  }
}

.filename-input {
  width: 180px;
  padding: 6px 10px;
  border: 1px solid var(--separator);
  border-radius: var(--radius-sm);
  background: var(--bg-secondary);
  color: var(--text-tertiary);
  font-family: var(--font-mono);
  font-size: var(--text-xs);
  outline: none;
  &:focus {
    border-color: var(--accent);
  }
}

.workspace-empty {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: var(--space-2);
  color: var(--text-tertiary);
  font-size: var(--text-sm);
}

.workspace-empty-large {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: var(--space-3);
  color: var(--text-tertiary);
  h2 {
    margin: 0;
    color: var(--text-primary);
    font-family: var(--font-heading);
    font-size: var(--text-xl);
    font-weight: var(--weight-bold);
  }
  span {
    font-size: var(--text-sm);
  }
}

// ---- Timeline ----
.timeline-track {
  flex: 1;
  overflow-y: auto;
  padding: var(--space-3);
}

.tl-point {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  padding: var(--space-2) var(--space-3);
  margin-bottom: var(--space-2);
  background: var(--bg-primary);
  border: 1px solid var(--separator);
  border-radius: var(--radius-md);
  cursor: pointer;
  &:hover {
    border-color: var(--accent);
  }
  &.selected {
    border-color: var(--accent);
    box-shadow: 0 0 0 1px var(--accent);
  }
}

.tl-index {
  width: 24px;
  height: 24px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--accent);
  color: var(--text-inverse);
  border-radius: 50%;
  font-size: var(--text-xs);
  font-weight: var(--weight-bold);
  flex-shrink: 0;
}
.tl-time {
  display: flex;
  align-items: center;
  gap: 4px;
}

.tl-time-input {
  width: 64px;
  padding: 4px 8px;
  border: 1px solid var(--separator);
  border-radius: var(--radius-sm);
  background: var(--bg-secondary);
  color: var(--text-primary);
  font-family: var(--font-mono);
  font-size: var(--text-sm);
  font-weight: var(--weight-bold);
  text-align: right;
  outline: none;
  &:focus {
    border-color: var(--accent);
  }
}

.tl-dots {
  flex: 1;
  display: flex;
  gap: 6px;
  justify-content: center;
}

.dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  &.car {
    background: var(--success);
  }
  &.gimbal {
    background: var(--accent);
  }
  &.lift {
    background: var(--warning);
  }
}

.tl-controls {
  display: flex;
  gap: 2px;
}

.ctrl-btn {
  width: 26px;
  height: 26px;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 1px solid var(--separator);
  border-radius: var(--radius-sm);
  background: var(--bg-tertiary);
  color: var(--text-tertiary);
  font-size: 14px;
  cursor: pointer;
  &:hover:not(:disabled) {
    border-color: var(--accent);
    color: var(--text-primary);
  }
  &:disabled {
    opacity: 0.3;
    cursor: not-allowed;
  }
  &.del:hover {
    background: var(--danger);
    color: var(--text-inverse);
    border-color: var(--danger);
  }
}

.workspace-footer {
  display: flex;
  justify-content: flex-end;
  gap: var(--space-2);
  padding: var(--space-3);
  border-top: 1px solid var(--separator);
  background: var(--bg-primary);
}

// ---- Right Inspector ----
.right-inspector {
  display: flex;
  flex-direction: column;
  border-left: 1px solid var(--separator);
  background: var(--bg-primary);
  overflow: hidden;
}

.inspector-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: var(--space-3) var(--space-4);
  border-bottom: 1px solid var(--separator);
  h3 {
    margin: 0;
    color: var(--text-primary);
    font-size: var(--text-base);
    font-weight: var(--weight-bold);
  }
}

.close-btn {
  width: 28px;
  height: 28px;
  display: flex;
  align-items: center;
  justify-content: center;
  border: none;
  border-radius: var(--radius-sm);
  background: transparent;
  color: var(--text-tertiary);
  font-size: 18px;
  cursor: pointer;
  &:hover {
    background: var(--bg-tertiary);
    color: var(--text-primary);
  }
}

.inspector-body {
  flex: 1;
  overflow-y: auto;
  padding: var(--space-4);
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
}

.field-group {
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
  label {
    color: var(--text-tertiary);
    font-size: var(--text-xs);
    font-weight: var(--weight-semibold);
  }
}

.field-input {
  padding: 6px 10px;
  border: 1px solid var(--separator);
  border-radius: var(--radius-sm);
  background: var(--bg-secondary);
  color: var(--text-primary);
  font-size: var(--text-sm);
  outline: none;
  &:focus {
    border-color: var(--accent);
  }
}

.section {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
  padding-top: var(--space-3);
  border-top: 1px solid var(--separator);
}
.section-head {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  color: var(--text-secondary);
  font-size: var(--text-sm);
  font-weight: var(--weight-semibold);
}

// ---- Running Bar ----
.running-bar {
  position: fixed;
  bottom: calc(var(--status-bar-height) + 8px);
  left: 50%;
  transform: translateX(-50%);
  display: flex;
  align-items: center;
  gap: var(--space-3);
  padding: var(--space-2) var(--space-4);
  background: var(--bg-primary);
  border: 1px solid var(--success);
  border-radius: var(--radius-full);
  box-shadow: var(--shadow-card);
  z-index: var(--z-sticky);
}

.running-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--success);
}
.running-bar span {
  font-size: var(--text-sm);
  color: var(--success);
  font-weight: var(--weight-semibold);
}

.btn-stop-mini {
  padding: 4px 14px;
  border: none;
  border-radius: var(--radius-full);
  background: var(--danger);
  color: var(--text-inverse);
  font-size: var(--text-xs);
  font-weight: var(--weight-semibold);
  cursor: pointer;
}

// ===================== RESPONSIVE =====================

@include tablet {
  .studio-body {
    grid-template-columns: 240px 1fr 280px;
  }
}

// 窄屏：双栏（侧栏 + 编辑器），检查器从右侧滑入
@media (max-width: 1100px) {
  .studio-body {
    grid-template-columns: 240px 1fr;
  }

  .right-inspector {
    position: fixed;
    top: var(--nav-height);
    right: 0;
    width: 320px;
    height: calc(100vh - var(--nav-height));
    z-index: var(--z-overlay);
    box-shadow: -4px 0 16px rgba(0, 0, 0, 0.12);
  }
}

// 手机端：视图切换模式（library / editor），不使用 fixed overlay
@media (max-width: 768px) {
  .studio-header {
    padding: var(--space-3);
    flex-wrap: wrap;
    gap: var(--space-3);
  }

  h1 {
    font-size: var(--text-xl);
  }
  .header-sub {
    display: none;
  }
  .header-actions {
    width: 100%;
    justify-content: space-between;
  }

  // 手机端：单列布局，一次只显示一个视图
  .studio-body {
    grid-template-columns: 1fr;
    position: relative;
  }

  // 左右面板在手机端都是普通流式布局，不用 fixed
  .left-sidebar {
    border-right: none;
    &.mobile-hidden {
      display: none;
    }
  }

  .center-workspace {
    &.mobile-hidden {
      display: none;
    }
  }

  // 手机端返回按钮可见
  .mobile-back-btn {
    display: inline-flex;
    font-size: var(--text-sm);
    padding: 6px 12px;
    min-height: 36px;
  }

  // 检查器在手机端从底部滑入
  .right-inspector {
    display: none;

    &.mobile-open {
      display: flex;
      position: fixed;
      inset: auto 0 0;
      width: 100%;
      max-height: 70vh;
      z-index: var(--z-overlay);
      border-radius: var(--radius-lg) var(--radius-lg) 0 0;
      border-left: none;
      border-top: 1px solid var(--separator);
      box-shadow: 0 -4px 20px rgba(0, 0, 0, 0.15);
    }

    .inspector-header {
      padding: var(--space-4);
    }
    .inspector-body {
      padding: var(--space-4);
    }

    .field-input {
      min-height: 44px;
      font-size: var(--text-base);
      padding: 10px 12px;
    }
  }

  // 序列列表项加大触控区
  .seq-item {
    padding: var(--space-3);
    min-height: 52px;
  }
  .seq-name {
    font-size: var(--text-base);
  }
  .seq-item-actions {
    opacity: 1;
  }
  .mini-btn {
    width: 36px;
    height: 36px;
  }

  // 工具栏
  .workspace-toolbar {
    flex-wrap: wrap;
    padding: var(--space-3);
    gap: var(--space-2);
  }
  .toolbar-chips {
    display: none;
  }

  .sequence-meta {
    flex-direction: column;
    padding: var(--space-3);
  }
  .filename-input {
    width: 100%;
  }

  // 时间线关键点
  .tl-point {
    padding: var(--space-3);
    min-height: 52px;
    gap: var(--space-2);
  }
  .tl-index {
    width: 28px;
    height: 28px;
    font-size: 15px;
  }
  .tl-time-input {
    width: 72px;
    height: 36px;
    font-size: var(--text-base);
  }
  .ctrl-btn {
    width: 32px;
    height: 32px;
    font-size: 14px;
  }

  // 底部操作栏
  .workspace-footer {
    padding: var(--space-3);
    position: sticky;
    bottom: 0;
    button {
      flex: 1;
      min-height: 44px;
    }
  }

  .btn-create {
    min-height: 38px;
    padding: 8px 18px;
  }
}
</style>
