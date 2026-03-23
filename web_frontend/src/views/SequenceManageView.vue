<template>
  <div class="sequence-manage">
    <!-- Top Action Bar (隐藏于手机端编辑模式) -->
    <div class="action-bar" :class="{ 'mobile-hidden': showEditor && isMobile }">
      <div class="action-bar-left">
        <h2 class="page-title">序列管理</h2>
        <span class="sequence-count">{{ sequences.length }} 个序列</span>
      </div>
      <div class="action-bar-right">
        <button class="btn btn-primary" @click="createNewSequence">
          <span class="icon">+</span> 新建
        </button>
        <button v-if="selectedFile && !isRunning" class="btn btn-success" @click="runSequence">
          <span class="icon">▶</span> 执行
        </button>
        <button v-if="isRunning" class="btn btn-danger" @click="stopSequence">
          <span class="icon">■</span> 停止
        </button>
      </div>
    </div>

    <!-- Main Content -->
    <div class="main-content">
      <!-- Sequence List Panel -->
      <div class="sequence-list-panel" :class="{ 'mobile-hidden': showEditor && isMobile }">
        <div class="panel-header">
          <h3>序列列表</h3>
          <button class="btn btn-sm btn-ghost" @click="loadSequences">
            <span class="icon">↻</span>
          </button>
        </div>
        <div class="panel-body">
          <div v-if="sequences.length === 0" class="empty-list">
            <p>暂无序列文件</p>
            <button class="btn btn-primary btn-sm" @click="createNewSequence">创建序列</button>
          </div>
          <div v-else class="sequence-list">
            <div
              v-for="seq in sequences"
              :key="seq.file"
              class="sequence-item"
              :class="{
                active: selectedFile === seq.file,
                running: isRunning && selectedFile === seq.file
              }"
              @click="selectSequence(seq)"
            >
              <div class="seq-icon">
                {{ isRunning && selectedFile === seq.file ? '▶' : '☰' }}
              </div>
              <div class="seq-info">
                <span class="seq-name">{{ seq.name }}</span>
                <span class="seq-meta">
                  {{ seq.steps }} 步 · {{ seq.duration }}s · {{ formatFileSize(seq.size) }}
                </span>
              </div>
              <div v-if="isRunning && selectedFile === seq.file" class="seq-status">
                <span class="status-badge running">运行中</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Editor Panel -->
      <div class="editor-panel" :class="{ 'mobile-full': showEditor && isMobile }">
        <!-- Mobile Back Button -->
        <div v-if="showEditor && isMobile" class="mobile-back" @click="closeEditor">
          <span class="icon">←</span> 返回列表
        </div>

        <!-- Empty State -->
        <div v-if="!showEditor" class="empty-state">
          <div class="empty-icon">☰</div>
          <p>选择左侧序列进行编辑</p>
          <p class="empty-hint">或点击右上角"新建"创建新序列</p>
        </div>

        <!-- Loading State -->
        <div v-else-if="loadingSequence" class="empty-state">
          <div class="empty-icon">⏳</div>
          <p>加载中...</p>
        </div>

        <!-- Editor Scrollable Content -->
        <div v-else-if="currentSequence" class="editor-scroll-area">
          <!-- Basic Info Section -->
          <div class="editor-section">
            <div class="section-header">
              <h3>基本信息</h3>
            </div>
            <div class="form-grid">
              <div class="form-item">
                <label>序列名称</label>
                <input v-model="currentSequence.name" type="text" placeholder="输入序列名称" />
              </div>
              <div class="form-item">
                <label>文件名</label>
                <input v-model="fileName" type="text" placeholder="seq_xxx.json" />
              </div>
              <div class="form-item full-width">
                <label>描述</label>
                <textarea v-model="currentSequence.description" rows="2" placeholder="输入序列描述"></textarea>
              </div>
            </div>
          </div>

          <!-- Stats Bar -->
          <div class="stats-bar">
            <div class="stat">
              <span class="stat-value">{{ timelineLength }}</span>
              <span class="stat-label">关键点</span>
            </div>
            <div class="stat">
              <span class="stat-value">{{ totalDuration }}s</span>
              <span class="stat-label">总时长</span>
            </div>
            <div class="stat">
              <span class="stat-value" :class="hasCarControl ? 'text-success' : 'text-muted'">
                {{ hasCarControl ? '有' : '无' }}
              </span>
              <span class="stat-label">车辆</span>
            </div>
            <div class="stat">
              <span class="stat-value" :class="hasGimbalControl ? 'text-success' : 'text-muted'">
                {{ hasGimbalControl ? '有' : '无' }}
              </span>
              <span class="stat-label">云台</span>
            </div>
            <div class="stat">
              <span class="stat-value" :class="hasLiftControl ? 'text-success' : 'text-muted'">
                {{ hasLiftControl ? '有' : '无' }}
              </span>
              <span class="stat-label">升降</span>
            </div>
          </div>

          <!-- Timeline Editor -->
          <div class="editor-section timeline-section">
            <div class="section-header">
              <h3>时间线</h3>
              <button class="btn btn-sm btn-primary" @click="addPoint">
                <span class="icon">+</span> 添加关键点
              </button>
            </div>

            <div v-if="timelineLength === 0" class="empty-timeline">
              <p>点击"添加关键点"创建第一个时间点</p>
            </div>

            <div v-else class="timeline-list">
              <div
                v-for="(point, index) in currentSequence.timeline"
                :key="index"
                class="timeline-card"
                :class="{ expanded: expandedPoint === index }"
              >
                <!-- Card Header -->
                <div class="card-header" @click="togglePoint(index)">
                  <div class="point-badge">#{{ index + 1 }}</div>
                  <div class="point-time">
                    <span class="time-value">{{ point.time }}s</span>
                  </div>
                  <div class="point-preview">
                    <span v-if="point.car?.speed > 0" class="preview-tag car">车</span>
                    <span v-if="hasGimbalData(point)" class="preview-tag gimbal">云</span>
                    <span v-if="point.lift?.height !== 0" class="preview-tag lift">升</span>
                  </div>
                  <div class="card-actions" @click.stop>
                    <button
                      class="btn-icon"
                      @click="movePoint(index, -1)"
                      :disabled="index === 0"
                      title="上移"
                    >↑</button>
                    <button
                      class="btn-icon"
                      @click="movePoint(index, 1)"
                      :disabled="index === timelineLength - 1"
                      title="下移"
                    >↓</button>
                    <button
                      class="btn-icon delete"
                      @click="removePoint(index)"
                      title="删除"
                    >×</button>
                  </div>
                </div>

                <!-- Card Content -->
                <div v-show="expandedPoint === index" class="card-content">
                  <!-- Time Input -->
                  <div class="control-block">
                    <div class="block-title">时间</div>
                    <div class="control-grid single">
                      <div class="control-item">
                        <label>时间点 (秒)</label>
                        <input
                          v-model.number="point.time"
                          type="number"
                          step="0.5"
                          min="0"
                        />
                      </div>
                    </div>
                  </div>

                  <!-- Car Control -->
                  <div class="control-block">
                    <div class="block-title">车辆控制</div>
                    <div class="control-grid">
                      <div class="control-item">
                        <label>速度 (m/s)</label>
                        <input
                          v-model.number="point.car.speed"
                          type="number"
                          step="0.1"
                          min="0"
                          max="2"
                        />
                      </div>
                      <div class="control-item">
                        <label>方向</label>
                        <select v-model="point.car.direction">
                          <option value="forward">前进</option>
                          <option value="backward">后退</option>
                        </select>
                      </div>
                      <div class="control-item">
                        <label>转向 (°)</label>
                        <input
                          v-model.number="point.car.steering"
                          type="number"
                          step="1"
                          min="-30"
                          max="30"
                        />
                      </div>
                    </div>
                  </div>

                  <!-- Gimbal Control -->
                  <div class="control-block">
                    <div class="block-title">云台控制</div>
                    <div class="control-grid">
                      <div class="control-item">
                        <label>偏航 Yaw (°)</label>
                        <input
                          v-model.number="point.gimbal.yaw"
                          type="number"
                          step="1"
                          min="-30"
                          max="30"
                        />
                      </div>
                      <div class="control-item">
                        <label>俯仰 Pitch (°)</label>
                        <input
                          v-model.number="point.gimbal.pitch"
                          type="number"
                          step="1"
                          min="-30"
                          max="30"
                        />
                      </div>
                      <div class="control-item">
                        <label>翻滚 Roll (°)</label>
                        <input
                          v-model.number="point.gimbal.roll"
                          type="number"
                          step="1"
                          min="-30"
                          max="30"
                        />
                      </div>
                    </div>
                  </div>

                  <!-- Lift Control -->
                  <div class="control-block">
                    <div class="block-title">升降控制</div>
                    <div class="control-grid single">
                      <div class="control-item">
                        <label>高度 (mm)</label>
                        <input
                          v-model.number="point.lift.height"
                          type="number"
                          step="10"
                          min="-500"
                          max="1000"
                        />
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- Spacer for mobile footer -->
          <div class="footer-spacer"></div>
        </div>

        <!-- Error State -->
        <div v-else class="empty-state">
          <div class="empty-icon">!</div>
          <p>无法加载序列</p>
        </div>

        <!-- Bottom Action Bar (Fixed at bottom when mobile) -->
        <div v-if="currentSequence" class="editor-footer">
          <button class="btn btn-secondary" @click="cancelEdit">取消</button>
          <button class="btn btn-primary" @click="saveSequence" :disabled="!canSave">
            保存序列
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useHardwareStore } from '../stores/hardware'
import wsClient from '../utils/websocket'

const hardware = useHardwareStore()
const API_BASE = '/api'

// State
const sequences = ref([])
const selectedFile = ref('')
const currentSequence = ref(null)
const fileName = ref('')
const expandedPoint = ref(0)
const isCreating = ref(false)
const showEditor = ref(false)
const loadingSequence = ref(false)
const windowWidth = ref(window.innerWidth)

// Computed
const isMobile = computed(() => windowWidth.value < 768)

const isRunning = computed(() => hardware.sequenceRunning)

const timelineLength = computed(() => currentSequence.value?.timeline?.length || 0)

const totalDuration = computed(() => {
  if (!currentSequence.value?.timeline?.length) return 0
  const lastPoint = currentSequence.value.timeline[currentSequence.value.timeline.length - 1]
  return lastPoint?.time || 0
})

const hasCarControl = computed(() => {
  return currentSequence.value?.timeline?.some(p => p.car && p.car.speed > 0)
})

const hasGimbalControl = computed(() => {
  return currentSequence.value?.timeline?.some(p =>
    p.gimbal && (p.gimbal.yaw !== 0 || p.gimbal.pitch !== 0 || p.gimbal.roll !== 0)
  )
})

const hasLiftControl = computed(() => {
  return currentSequence.value?.timeline?.some(p => p.lift && p.lift.height !== 0)
})

const canSave = computed(() => {
  return currentSequence.value?.name &&
         fileName.value &&
         timelineLength.value > 0
})

// Helper: Check if gimbal has data
function hasGimbalData(point) {
  return point.gimbal && (point.gimbal.yaw !== 0 || point.gimbal.pitch !== 0 || point.gimbal.roll !== 0)
}

// Helper: Normalize point data (handle both old and new formats)
function normalizePoint(point) {
  // Handle gimbal.height (old format) or lift.height (new format)
  const height = point.gimbal?.height ?? point.lift?.height ?? 0

  return {
    time: point.time ?? 0,
    car: point.car ?? { speed: 0, direction: 'forward', steering: 0 },
    gimbal: {
      yaw: point.gimbal?.yaw ?? 0,
      pitch: point.gimbal?.pitch ?? 0,
      roll: point.gimbal?.roll ?? 0
    },
    lift: { height }
  }
}

// Load sequence list
async function loadSequences() {
  try {
    const res = await fetch(`${API_BASE}/sequences`)
    sequences.value = await res.json()
  } catch (e) {
    console.error('Failed to load sequences:', e)
  }
}

// Select sequence
async function selectSequence(seq) {
  selectedFile.value = seq.file
  isCreating.value = false
  loadingSequence.value = true
  showEditor.value = true

  try {
    const res = await fetch(`${API_BASE}/sequence?file=${encodeURIComponent(seq.file)}`)
    const data = await res.json()

    console.log('Loaded sequence data:', data) // Debug log

    // Normalize timeline data
    const timeline = Array.isArray(data.timeline)
      ? data.timeline.map(normalizePoint)
      : []

    currentSequence.value = {
      name: data.name || '未命名序列',
      description: data.description || '',
      timeline
    }
    fileName.value = seq.file
    expandedPoint.value = timeline.length > 0 ? 0 : -1

    console.log('Normalized timeline:', currentSequence.value.timeline) // Debug log
  } catch (e) {
    console.error('Failed to load sequence:', e)
    currentSequence.value = {
      name: '加载失败',
      description: '',
      timeline: []
    }
  } finally {
    loadingSequence.value = false
  }
}

// Create new sequence
function createNewSequence() {
  selectedFile.value = ''
  isCreating.value = true
  showEditor.value = true
  loadingSequence.value = false
  fileName.value = `seq_${Date.now()}.json`
  currentSequence.value = {
    name: '新序列',
    description: '',
    timeline: []
  }
  expandedPoint.value = -1
}

// Cancel edit
function cancelEdit() {
  if (isCreating.value) {
    selectedFile.value = ''
    currentSequence.value = null
    isCreating.value = false
  }
  showEditor.value = false
}

// Close editor (mobile)
function closeEditor() {
  showEditor.value = false
}

// Add point
function addPoint() {
  if (!currentSequence.value.timeline) {
    currentSequence.value.timeline = []
  }

  const lastPoint = currentSequence.value.timeline[currentSequence.value.timeline.length - 1]
  const newTime = lastPoint ? lastPoint.time + 5 : 0

  currentSequence.value.timeline.push({
    time: newTime,
    car: { speed: 0, direction: 'forward', steering: 0 },
    gimbal: { yaw: 0, pitch: 0, roll: 0 },
    lift: { height: 0 }
  })
  expandedPoint.value = currentSequence.value.timeline.length - 1
}

// Remove point
function removePoint(index) {
  if (!confirm('确定删除这个关键点吗？')) return
  currentSequence.value.timeline.splice(index, 1)
  if (expandedPoint.value >= currentSequence.value.timeline.length) {
    expandedPoint.value = currentSequence.value.timeline.length - 1
  }
}

// Move point
function movePoint(index, direction) {
  const newIndex = index + direction
  if (newIndex < 0 || newIndex >= currentSequence.value.timeline.length) return

  const temp = currentSequence.value.timeline[index]
  currentSequence.value.timeline[index] = currentSequence.value.timeline[newIndex]
  currentSequence.value.timeline[newIndex] = temp
  expandedPoint.value = newIndex
}

// Toggle point expansion
function togglePoint(index) {
  expandedPoint.value = expandedPoint.value === index ? -1 : index
}

// Save sequence
async function saveSequence() {
  try {
    const res = await fetch(`${API_BASE}/sequences/save`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        file: fileName.value,
        data: currentSequence.value
      })
    })
    const result = await res.json()
    if (result.success) {
      alert('保存成功')
      loadSequences()
      if (isCreating.value) {
        isCreating.value = false
        selectedFile.value = fileName.value
      }
    } else {
      alert('保存失败: ' + result.message)
    }
  } catch (e) {
    alert('保存失败: ' + e.message)
  }
}

// Run sequence
function runSequence() {
  if (!selectedFile.value) return
  hardware.setSelectedSequenceFile(selectedFile.value)
  wsClient.send('sequence.run', { file: selectedFile.value })
}

// Stop sequence
function stopSequence() {
  wsClient.send('sequence.stop')
}

// Format file size
function formatFileSize(bytes) {
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB'
  return (bytes / (1024 * 1024)).toFixed(1) + ' MB'
}

// Handle window resize
function handleResize() {
  windowWidth.value = window.innerWidth
}

// Lifecycle
onMounted(() => {
  loadSequences()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
})
</script>

<style lang="scss" scoped>
@use '../styles/variables.scss' as *;
@use '../styles/mixins.scss' as *;

.sequence-manage {
  display: flex;
  flex-direction: column;
  height: calc(100vh - var(--nav-height) - var(--status-bar-height));
  padding: var(--space);
  gap: var(--space);
  background: var(--bg-primary);
  overflow: hidden;
}

// Action Bar
.action-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: var(--space) var(--space-lg);
  background: var(--bg-card);
  border-radius: var(--border-radius);
  box-shadow: var(--shadow-sm);
  flex-shrink: 0;

  .action-bar-left {
    display: flex;
    align-items: baseline;
    gap: var(--space-sm);

    .page-title {
      font-size: 20px;
      font-weight: 700;
      color: var(--text-primary);
      margin: 0;
    }

    .sequence-count {
      color: var(--text-muted);
      font-size: 14px;
    }
  }

  .action-bar-right {
    display: flex;
    gap: var(--space-sm);
  }
}

// Main Content
.main-content {
  display: grid;
  grid-template-columns: 320px 1fr;
  gap: var(--space);
  flex: 1;
  min-height: 0;
  overflow: hidden;
}

// Panel Base
.sequence-list-panel,
.editor-panel {
  background: var(--bg-card);
  border-radius: var(--border-radius);
  box-shadow: var(--shadow-sm);
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

// Sequence List Panel
.sequence-list-panel {
  .panel-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: var(--space) var(--space-lg);
    border-bottom: 1px solid var(--border-color);
    flex-shrink: 0;

    h3 {
      font-size: 15px;
      font-weight: 600;
      color: var(--text-primary);
      margin: 0;
    }
  }

  .panel-body {
    flex: 1;
    overflow-y: auto;
    @include scrollbar;
    padding: var(--space);
  }

  .empty-list {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: var(--space);
    padding: var(--space-xl);
    color: var(--text-muted);
  }
}

// Sequence List Items
.sequence-list {
  display: flex;
  flex-direction: column;
  gap: var(--space-sm);
}

.sequence-item {
  display: flex;
  align-items: center;
  gap: var(--space);
  padding: var(--space);
  border-radius: var(--border-radius-sm);
  background: var(--bg-hover);
  cursor: pointer;
  transition: all var(--transition-fast);

  &:hover {
    background: var(--bg-primary);
    transform: translateX(4px);
  }

  &.active {
    background: var(--primary-light);
    border: 2px solid var(--primary);
  }

  &.running {
    animation: pulse-border 2s infinite;
  }

  .seq-icon {
    width: 40px;
    height: 40px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: var(--bg-card);
    border-radius: var(--border-radius-sm);
    font-size: 18px;
    color: var(--text-secondary);
    flex-shrink: 0;
  }

  .seq-info {
    flex: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 4px;
  }

  .seq-name {
    font-weight: 600;
    color: var(--text-primary);
    font-size: 14px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }

  .seq-meta {
    font-size: 12px;
    color: var(--text-muted);
  }

  .status-badge {
    padding: 4px 10px;
    border-radius: 12px;
    font-size: 12px;
    font-weight: 500;

    &.running {
      background: var(--success-bg);
      color: var(--success);
    }
  }
}

@keyframes pulse-border {
  0%, 100% { border-color: var(--primary); }
  50% { border-color: var(--success); }
}

// Editor Panel
.editor-panel {
  position: relative;
}

// Editor Scroll Area (for proper scrolling in mobile full-screen mode)
.editor-scroll-area {
  flex: 1;
  overflow-y: auto;
  @include scrollbar;
  display: flex;
  flex-direction: column;
}

.editor-section {
  padding: var(--space-lg);
  border-bottom: 1px solid var(--border-color);
  flex-shrink: 0;

  .section-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: var(--space);

    h3 {
      font-size: 16px;
      font-weight: 600;
      margin: 0;
      color: var(--text-primary);
    }
  }
}

.form-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: var(--space);

  .full-width {
    grid-column: 1 / -1;
  }
}

.form-item {
  display: flex;
  flex-direction: column;
  gap: var(--space-xs);

  label {
    font-size: 13px;
    font-weight: 500;
    color: var(--text-secondary);
  }

  input, textarea {
    padding: 10px 14px;
    border: 1px solid var(--border-color);
    border-radius: var(--border-radius-sm);
    font-size: 14px;
    background: var(--bg-secondary);
    color: var(--text-primary);

    &:focus {
      outline: none;
      border-color: var(--primary);
    }
  }

  textarea {
    resize: vertical;
    min-height: 60px;
  }
}

// Stats Bar
.stats-bar {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: var(--space);
  padding: var(--space) var(--space-lg);
  background: var(--bg-hover);
  border-bottom: 1px solid var(--border-color);
  flex-shrink: 0;

  .stat {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: var(--space-xs);

    .stat-value {
      font-size: 18px;
      font-weight: 700;
      color: var(--primary);

      &.text-success {
        color: var(--success);
      }

      &.text-muted {
        color: var(--text-muted);
      }
    }

    .stat-label {
      font-size: 12px;
      color: var(--text-muted);
    }
  }
}

// Timeline Section
.timeline-section {
  flex: 1;
  min-height: 0;

  .timeline-list {
    display: flex;
    flex-direction: column;
    gap: var(--space);
  }

  .empty-timeline {
    display: flex;
    align-items: center;
    justify-content: center;
    padding: var(--space-xl);
    color: var(--text-muted);
  }
}

// Timeline Card
.timeline-card {
  border: 1px solid var(--border-color);
  border-radius: var(--border-radius);
  background: var(--bg-secondary);
  overflow: hidden;
  transition: all var(--transition-fast);

  &.expanded {
    border-color: var(--primary);
    box-shadow: var(--shadow-sm);
  }

  .card-header {
    display: flex;
    align-items: center;
    gap: var(--space);
    padding: var(--space);
    background: var(--bg-hover);
    cursor: pointer;

    &:hover {
      background: var(--bg-primary);
    }

    .point-badge {
      width: 32px;
      height: 32px;
      display: flex;
      align-items: center;
      justify-content: center;
      background: var(--primary);
      color: white;
      border-radius: 50%;
      font-weight: 700;
      font-size: 13px;
      flex-shrink: 0;
    }

    .point-time {
      flex: 1;

      .time-value {
        font-size: 18px;
        font-weight: 700;
        color: var(--text-primary);
      }
    }

    .point-preview {
      display: flex;
      gap: 4px;

      .preview-tag {
        font-size: 12px;
        padding: 4px 8px;
        background: var(--bg-card);
        border-radius: var(--border-radius-sm);
        color: var(--text-secondary);

        &.car { color: var(--info); }
        &.gimbal { color: var(--warning); }
        &.lift { color: var(--success); }
      }
    }

    .card-actions {
      display: flex;
      gap: var(--space-xs);

      .btn-icon {
        width: 32px;
        height: 32px;
        border: none;
        border-radius: var(--border-radius-sm);
        background: transparent;
        cursor: pointer;
        font-size: 16px;
        display: flex;
        align-items: center;
        justify-content: center;
        color: var(--text-secondary);

        &:hover:not(:disabled) {
          background: var(--bg-card);
        }

        &:disabled {
          opacity: 0.3;
          cursor: not-allowed;
        }

        &.delete {
          color: var(--danger);

          &:hover {
            background: var(--danger-bg);
          }
        }
      }
    }
  }

  .card-content {
    padding: var(--space);
    border-top: 1px solid var(--border-color);
  }
}

// Control Block
.control-block {
  margin-bottom: var(--space);
  padding-bottom: var(--space);
  border-bottom: 1px solid var(--border-color);

  &:last-child {
    margin-bottom: 0;
    padding-bottom: 0;
    border-bottom: none;
  }

  .block-title {
    font-size: 14px;
    font-weight: 600;
    color: var(--text-secondary);
    margin-bottom: var(--space);
  }

  .control-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: var(--space);

    &.single {
      grid-template-columns: 200px;
    }
  }

  .control-item {
    display: flex;
    flex-direction: column;
    gap: 6px;

    label {
      font-size: 12px;
      color: var(--text-muted);
    }

    input, select {
      padding: 8px 12px;
      border: 1px solid var(--border-color);
      border-radius: var(--border-radius-sm);
      font-size: 14px;
      background: var(--bg-card);
      color: var(--text-primary);

      &:focus {
        outline: none;
        border-color: var(--primary);
      }
    }
  }
}

// Footer Spacer (for mobile to prevent content being hidden by fixed footer)
.footer-spacer {
  height: 80px;
  flex-shrink: 0;

  @media (min-width: 769px) {
    display: none;
  }
}

// Editor Footer
.editor-footer {
  display: flex;
  justify-content: flex-end;
  gap: var(--space);
  padding: var(--space) var(--space-lg);
  border-top: 1px solid var(--border-color);
  background: var(--bg-hover);
  flex-shrink: 0;
}

// Empty State
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: var(--space);
  padding: var(--space-xl);
  color: var(--text-muted);
  text-align: center;
  flex: 1;

  .empty-icon {
    font-size: 48px;
    color: var(--text-muted);
  }

  .empty-hint {
    font-size: 13px;
    opacity: 0.7;
  }
}

// Buttons
.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: var(--space-sm);
  padding: 10px 18px;
  border: none;
  border-radius: var(--border-radius-sm);
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all var(--transition-fast);
  white-space: nowrap;

  &:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }

  .icon {
    font-size: 16px;
  }

  &.btn-primary {
    background: linear-gradient(135deg, var(--primary) 0%, #8b5cf6 100%);
    color: white;

    &:hover:not(:disabled) {
      transform: translateY(-1px);
      box-shadow: 0 4px 12px rgba(79, 70, 229, 0.4);
    }
  }

  &.btn-secondary {
    background: var(--bg-hover);
    color: var(--text-primary);

    &:hover:not(:disabled) {
      background: var(--bg-primary);
    }
  }

  &.btn-success {
    background: linear-gradient(135deg, var(--success) 0%, #059669 100%);
    color: white;

    &:hover:not(:disabled) {
      transform: translateY(-1px);
      box-shadow: 0 4px 12px rgba(16, 185, 129, 0.4);
    }
  }

  &.btn-danger {
    background: linear-gradient(135deg, var(--danger) 0%, #dc2626 100%);
    color: white;

    &:hover:not(:disabled) {
      transform: translateY(-1px);
      box-shadow: 0 4px 12px rgba(239, 68, 68, 0.4);
    }
  }

  &.btn-ghost {
    background: transparent;
    color: var(--text-secondary);

    &:hover:not(:disabled) {
      background: var(--bg-hover);
      color: var(--text-primary);
    }
  }

  &.btn-sm {
    padding: 8px 16px;
    font-size: 13px;
  }
}

// Mobile Back Button
.mobile-back {
  display: none;
  padding: var(--space) var(--space-lg);
  background: var(--bg-hover);
  border-bottom: 1px solid var(--border-color);
  cursor: pointer;
  font-size: 14px;
  color: var(--primary);
  flex-shrink: 0;

  &:hover {
    background: var(--bg-primary);
  }

  .icon {
    margin-right: var(--space-xs);
  }
}

// ============================================
// Responsive Design
// ============================================

@media (max-width: 1024px) {
  .main-content {
    grid-template-columns: 280px 1fr;
  }

  .control-block .control-grid {
    grid-template-columns: repeat(2, 1fr);
  }

  .stats-bar {
    grid-template-columns: repeat(3, 1fr);
  }
}

@media (max-width: 768px) {
  .sequence-manage {
    height: auto;
    min-height: calc(100vh - var(--nav-height) - var(--status-bar-height));
    padding: var(--space-sm);
    padding-bottom: calc(60px + var(--space-sm) + env(safe-area-inset-bottom, 0px));
  }

  .action-bar {
    padding: var(--space);
    flex-wrap: wrap;
    gap: var(--space-sm);

    .action-bar-left {
      .page-title {
        font-size: 18px;
      }

      .sequence-count {
        display: none;
      }
    }

    .action-bar-right {
      width: 100%;
      justify-content: flex-end;

      .btn {
        padding: 10px 16px;
        font-size: 13px;
      }
    }
  }

  .main-content {
    grid-template-columns: 1fr;
    overflow: visible;

    .sequence-list-panel {
      &.mobile-hidden {
        display: none;
      }
    }

    .editor-panel {
      &.mobile-full {
        position: fixed;
        top: var(--nav-height, 56px);
        left: 0;
        right: 0;
        bottom: 0;
        z-index: 50;
        border-radius: 0;
        height: auto;
        max-height: calc(100vh - var(--nav-height, 56px));
      }
    }
  }

  .mobile-back {
    display: flex;
    align-items: center;
  }

  .stats-bar {
    grid-template-columns: repeat(3, 1fr);
    padding: var(--space);

    .stat .stat-value {
      font-size: 16px;
    }
  }

  .editor-section {
    padding: var(--space);

    .form-grid {
      grid-template-columns: 1fr;
    }
  }

  .control-block .control-grid {
    grid-template-columns: 1fr !important;

    &.single {
      grid-template-columns: 1fr !important;
    }
  }

  .timeline-card {
    .card-header {
      flex-wrap: wrap;

      .point-preview {
        order: 3;
        width: 100%;
        margin-top: var(--space-xs);
      }
    }
  }

  .editor-footer {
    position: fixed;
    bottom: 0;
    left: 0;
    right: 0;
    padding: var(--space);
    padding-bottom: calc(var(--space) + env(safe-area-inset-bottom, 0px));
    z-index: 60;
    background: var(--bg-card);
    box-shadow: 0 -2px 10px rgba(0, 0, 0, 0.1);

    .btn {
      flex: 1;
      justify-content: center;
    }
  }

  .footer-spacer {
    display: block;
    height: 80px;
  }
}

@media (max-width: 480px) {
  .action-bar {
    .action-bar-left .page-title {
      font-size: 16px;
    }
  }

  .sequence-item {
    .seq-icon {
      width: 36px;
      height: 36px;
      font-size: 16px;
    }

    .seq-name {
      font-size: 14px;
    }
  }

  .timeline-card {
    .card-header {
      .point-time .time-value {
        font-size: 16px;
      }

      .card-actions .btn-icon {
        width: 36px;
        height: 36px;
      }
    }
  }
}
</style>
