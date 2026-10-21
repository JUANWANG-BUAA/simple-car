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
      <SequenceLibrary
        :class="{ 'mobile-hidden': !isLibraryView }"
        :sequences="sequences"
        :selected-file="selectedFile"
        @select="selectSequence"
        @run="runSequence"
        @stop="stopSequence"
      />

      <!-- 中央：编辑器 — 桌面端始终可见，移动端作为编辑视图 -->
      <TimelineEditor
        :class="{ 'mobile-hidden': !isEditorView }"
        :sequence-data="sequenceData"
        v-model:file-name="fileName"
        :selected-point-index="selectedPointIndex"
        :can-save="canSave"
        @add-point="addPoint"
        @remove-point="removePoint"
        @move-point="movePoint"
        @sort-timeline="sortTimeline"
        @select-point="selectPoint"
        @stop="stopSequence"
        @save="saveSequence"
        @back-to-library="backToLibrary"
      />

      <!-- 右侧：关键点检查器 — 桌面端始终在右侧，移动端滑入 -->
      <PointInspector
        v-if="selectedPoint"
        :class="{ 'mobile-open': selectedPoint && isEditorView }"
        :point="selectedPoint"
        :point-index="selectedPointIndex"
        @close="selectedPointIndex = -1"
        @sort-timeline="sortTimeline"
      />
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
import { useCommandSender } from '../composables/useCommandSender'
import { apiFetch } from '../utils/api'
import { Button } from '../components/ui'
import SequenceLibrary from '../components/sequence/SequenceLibrary.vue'
import TimelineEditor from '../components/sequence/TimelineEditor.vue'
import PointInspector from '../components/sequence/PointInspector.vue'
import type { SequenceData, SequenceListItem } from '../components/sequence/types'
import { normalizeSequenceData } from '../utils/sequenceNormalize'

const hardware = useHardwareStore()
const toastStore = useToastStore()
const API_BASE = '/api'

const sequences = ref<SequenceListItem[]>([])
const selectedFile = ref('')
const sequenceData = ref<SequenceData | null>(null)
const fileName = ref('')
const selectedPointIndex = ref(-1)
const isCreating = ref(false)
const mobileView = ref<'library' | 'editor'>('library')

const isLibraryView = computed(() => mobileView.value === 'library')
const isEditorView = computed(() => mobileView.value === 'editor')

const selectedPoint = computed(() => {
  if (selectedPointIndex.value < 0 || !sequenceData.value?.timeline) return null
  return sequenceData.value.timeline[selectedPointIndex.value]
})

// 显式布尔化：sequenceData 为 null 时可选链得到 undefined，子组件 prop 要求 Boolean
const canSave = computed(() =>
  Boolean(sequenceData.value?.name && fileName.value && sequenceData.value?.timeline?.length > 0)
)
const runningSequenceName = computed(() => {
  const seq = sequences.value.find((s) => s.file === hardware.selectedSequenceFile)
  return seq?.name || hardware.selectedSequenceFile
})

async function loadSequences() {
  try {
    const res = await apiFetch(`${API_BASE}/sequences`)
    sequences.value = await res.json()
  } catch (e) {
    // 后端不可用时给出明确提示，而不是只显示空列表
    toastStore.error('序列列表加载失败', '无法连接后端，请检查服务状态后重试')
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
    sequenceData.value = normalizeSequenceData(data)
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

const { sendCommand } = useCommandSender()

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
  font-family: var(--serif);
  font-size: clamp(36px, 4.5vw, var(--text-3xl));
  font-weight: var(--weight-normal);
  line-height: 1.1;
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

  .btn-create {
    min-height: 38px;
    padding: 8px 18px;
  }
}
</style>
