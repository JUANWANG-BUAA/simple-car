<template>
  <div class="sequence-studio">
    <!-- 顶部导航栏 -->
    <header class="studio-header">
      <div class="header-brand">
        <div class="brand-icon">🎬</div>
        <div class="brand-text">
          <h1>序列工作室</h1>
          <span class="brand-subtitle">{{ sequences.length }} 个序列</span>
        </div>
      </div>
      <button class="btn-create" @click="createNewSequence">
        <span class="btn-icon">+</span>
        <span class="btn-text">新建序列</span>
      </button>
    </header>

    <!-- 主工作区 -->
    <main class="studio-workspace">
      <!-- 左侧：序列库 -->
      <aside class="sequence-library" :class="{ 'hidden-mobile': activeView === 'editor' }">
        <div class="library-search">
          <input 
            v-model="searchQuery" 
            type="text" 
            placeholder="搜索序列..."
            class="search-input"
          >
        </div>
        
        <div class="library-content">
          <div v-if="filteredSequences.length === 0" class="library-empty">
            <div class="empty-illustration">📂</div>
            <p>暂无序列文件</p>
            <button class="btn-text-link" @click="createNewSequence">创建第一个序列</button>
          </div>
          
          <div v-else class="sequence-grid">
            <div
              v-for="seq in filteredSequences"
              :key="seq.file"
              class="sequence-card"
              :class="{ 
                active: selectedFile === seq.file,
                running: hardware.sequenceRunning && hardware.selectedSequenceFile === seq.file 
              }"
              @click="selectSequence(seq)"
            >
              <div class="card-visual">
                <div class="visual-icon">
                  {{ hardware.sequenceRunning && hardware.selectedSequenceFile === seq.file ? '▶' : '📋' }}
                </div>
                <div v-if="hardware.sequenceRunning && hardware.selectedSequenceFile === seq.file" class="visual-pulse"></div>
              </div>
              
              <div class="card-body">
                <h3 class="card-title">{{ seq.name }}</h3>
                <div class="card-meta">
                  <span class="meta-item">⏱ {{ seq.duration }}s</span>
                  <span class="meta-item">📍 {{ seq.steps }}步</span>
                  <span class="meta-item">💾 {{ formatFileSize(seq.size) }}</span>
                </div>
              </div>
              
              <div class="card-actions" @click.stop>
                <button 
                  v-if="!hardware.sequenceRunning || hardware.selectedSequenceFile !== seq.file"
                  class="action-btn run"
                  @click="runSequence(seq.file)"
                  title="执行序列"
                >
                  ▶
                </button>
                <button 
                  v-else
                  class="action-btn stop"
                  @click="stopSequence"
                  title="停止执行"
                >
                  ⏹
                </button>
              </div>
            </div>
          </div>
        </div>
      </aside>

      <!-- 右侧：序列编辑器 -->
      <section class="sequence-editor" :class="{ 'active-mobile': activeView === 'editor' }">
        <!-- 移动端返回 -->
        <button v-if="activeView === 'editor'" class="mobile-back" @click="backToLibrary">
          <span>←</span> 返回序列库
        </button>

        <!-- 空状态 -->
        <div v-if="!sequenceData" class="editor-empty">
          <div class="empty-art">🎨</div>
          <h2>开始创建序列</h2>
          <p>从左侧选择一个序列进行编辑，或点击右上角创建新序列</p>
        </div>

        <!-- 编辑器内容 -->
        <template v-else>
          <!-- 序列头部信息 -->
          <div class="editor-header">
            <div class="header-main">
              <input 
                v-model="sequenceData.name" 
                type="text" 
                class="title-input"
                placeholder="序列名称"
              >
              <input 
                v-model="fileName" 
                type="text" 
                class="filename-input"
                placeholder="文件名"
              >
            </div>
            <textarea 
              v-model="sequenceData.description" 
              class="desc-input"
              placeholder="添加序列描述..."
              rows="2"
            ></textarea>
          </div>

          <!-- 序列统计 -->
          <div class="editor-stats">
            <div class="stat-pill">
              <span class="pill-value">{{ sequenceData.timeline?.length || 0 }}</span>
              <span class="pill-label">关键点</span>
            </div>
            <div class="stat-pill">
              <span class="pill-value">{{ totalDuration }}s</span>
              <span class="pill-label">总时长</span>
            </div>
            <div class="stat-pill" :class="{ inactive: !hasCarControl }">
              <span class="pill-icon">🚗</span>
              <span class="pill-label">车辆</span>
            </div>
            <div class="stat-pill" :class="{ inactive: !hasGimbalControl }">
              <span class="pill-icon">🎥</span>
              <span class="pill-label">云台</span>
            </div>
            <div class="stat-pill" :class="{ inactive: !hasLiftControl }">
              <span class="pill-icon">⬆️</span>
              <span class="pill-label">升降</span>
            </div>
          </div>

          <!-- 时间线编辑区 -->
          <div class="timeline-editor">
            <div class="timeline-toolbar">
              <h3>时间线</h3>
              <button class="btn-add-point" @click="addPoint">
                <span>+</span> 添加关键点
              </button>
            </div>

            <div v-if="!sequenceData.timeline?.length" class="timeline-empty">
              <div class="empty-hint">
                <span class="hint-icon">➕</span>
                <p>点击"添加关键点"开始构建序列</p>
              </div>
            </div>

            <div v-else class="timeline-track">
              <div
                v-for="(point, index) in sequenceData.timeline"
                :key="index"
                class="timeline-node"
                :class="{ expanded: expandedPoint === index }"
              >
                <!-- 节点头部 -->
                <div class="node-header" @click="togglePoint(index)">
                  <div class="node-index">{{ index + 1 }}</div>
                  <div class="node-time">
                    <input 
                      v-model.number="point.time" 
                      type="number" 
                      step="0.1"
                      class="time-input"
                      @click.stop
                      @change="sortTimeline"
                    >
                    <span class="time-unit">s</span>
                  </div>
                  <div class="node-preview">
                    <span v-if="point.car?.speed > 0" class="preview-dot car" title="车辆"></span>
                    <span v-if="hasGimbalAction(point.gimbal)" class="preview-dot gimbal" title="云台"></span>
                    <span v-if="point.lift?.height > 0" class="preview-dot lift" title="升降"></span>
                  </div>
                  <div class="node-controls" @click.stop>
                    <button 
                      class="ctrl-btn" 
                      @click="movePoint(index, -1)"
                      :disabled="index === 0"
                      title="上移"
                    >↑</button>
                    <button 
                      class="ctrl-btn" 
                      @click="movePoint(index, 1)"
                      :disabled="index === sequenceData.timeline.length - 1"
                      title="下移"
                    >↓</button>
                    <button 
                      class="ctrl-btn delete" 
                      @click="removePoint(index)"
                      title="删除"
                    >×</button>
                  </div>
                </div>

                <!-- 节点详情 -->
                <div v-show="expandedPoint === index" class="node-details">
                  <!-- 车辆控制 -->
                  <div class="control-section">
                    <div class="section-label">
                      <span class="label-icon">🚗</span>
                      <span>车辆控制</span>
                    </div>
                    <div class="control-fields">
                      <div class="field-group">
                        <label>速度 (m/s)</label>
                        <input v-model.number="point.car.speed" type="number" step="0.1" min="0" max="2">
                      </div>
                      <div class="field-group">
                        <label>方向</label>
                        <select v-model="point.car.direction">
                          <option value="forward">前进</option>
                          <option value="backward">后退</option>
                        </select>
                      </div>
                      <div class="field-group">
                        <label>转向 (°)</label>
                        <input v-model.number="point.car.steering" type="number" step="1" min="-30" max="30">
                      </div>
                    </div>
                  </div>

                  <!-- 云台控制 -->
                  <div class="control-section">
                    <div class="section-label">
                      <span class="label-icon">🎥</span>
                      <span>云台控制</span>
                    </div>
                    <div class="control-fields">
                      <div class="field-group">
                        <label>偏航 Yaw (°)</label>
                        <input v-model.number="point.gimbal.yaw" type="number" step="1" min="-30" max="30">
                      </div>
                      <div class="field-group">
                        <label>俯仰 Pitch (°)</label>
                        <input v-model.number="point.gimbal.pitch" type="number" step="1" min="-30" max="30">
                      </div>
                      <div class="field-group">
                        <label>翻滚 Roll (°)</label>
                        <input v-model.number="point.gimbal.roll" type="number" step="1" min="-30" max="30">
                      </div>
                    </div>
                  </div>

                  <!-- 升降控制 -->
                  <div class="control-section">
                    <div class="section-label">
                      <span class="label-icon">⬆️</span>
                      <span>升降控制</span>
                    </div>
                    <div class="control-fields single">
                      <div class="field-group">
                        <label>高度 (mm)</label>
                        <input v-model.number="point.lift.height" type="number" step="10" min="0" max="1000">
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- 底部操作栏 -->
          <div class="editor-footer">
            <button class="btn-secondary" @click="cancelEdit">取消</button>
            <button 
              class="btn-primary" 
              @click="saveSequence"
              :disabled="!canSave"
            >
              <span>💾</span> 保存序列
            </button>
          </div>
        </template>
      </section>
    </main>

    <!-- 执行状态浮层 -->
    <div v-if="hardware.sequenceRunning" class="running-indicator">
      <div class="indicator-pulse"></div>
      <span>序列执行中: {{ runningSequenceName }}</span>
      <button class="btn-stop" @click="stopSequence">停止</button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useHardwareStore } from '../stores/hardware'
import wsClient from '../utils/websocket'

const hardware = useHardwareStore()
const API_BASE = '/api'

// 状态
const sequences = ref([])
const selectedFile = ref('')
const sequenceData = ref(null)
const fileName = ref('')
const expandedPoint = ref(-1)
const isCreating = ref(false)
const activeView = ref('library') // 'library' | 'editor'
const searchQuery = ref('')

// 计算属性
const filteredSequences = computed(() => {
  if (!searchQuery.value) return sequences.value
  const query = searchQuery.value.toLowerCase()
  return sequences.value.filter(seq => 
    seq.name.toLowerCase().includes(query) ||
    seq.file.toLowerCase().includes(query)
  )
})

const totalDuration = computed(() => {
  if (!sequenceData.value?.timeline?.length) return 0
  const lastPoint = sequenceData.value.timeline[sequenceData.value.timeline.length - 1]
  return lastPoint?.time || 0
})

const hasCarControl = computed(() => {
  return sequenceData.value?.timeline?.some(p => p.car && p.car.speed > 0)
})

const hasGimbalControl = computed(() => {
  return sequenceData.value?.timeline?.some(p => 
    p.gimbal && (p.gimbal.yaw !== 0 || p.gimbal.pitch !== 0 || p.gimbal.roll !== 0)
  )
})

const hasLiftControl = computed(() => {
  return sequenceData.value?.timeline?.some(p => p.lift && p.lift.height > 0)
})

const canSave = computed(() => {
  return sequenceData.value?.name && fileName.value && sequenceData.value?.timeline?.length > 0
})

const runningSequenceName = computed(() => {
  const seq = sequences.value.find(s => s.file === hardware.selectedSequenceFile)
  return seq?.name || hardware.selectedSequenceFile
})

// 方法
function hasGimbalAction(gimbal) {
  return gimbal && (gimbal.yaw !== 0 || gimbal.pitch !== 0 || gimbal.roll !== 0)
}

async function loadSequences() {
  try {
    const res = await fetch(`${API_BASE}/sequences`)
    sequences.value = await res.json()
  } catch (e) {
    console.error('Failed to load sequences:', e)
  }
}

async function selectSequence(seq) {
  selectedFile.value = seq.file
  isCreating.value = false
  activeView.value = 'editor'
  
  try {
    const res = await fetch(`${API_BASE}/sequence?file=${encodeURIComponent(seq.file)}`)
    const data = await res.json()
    sequenceData.value = {
      name: data.name || '未命名序列',
      description: data.description || '',
      timeline: Array.isArray(data.timeline) ? data.timeline.map(point => {
        // 兼容旧格式：height可能在gimbal中
        const gimbal = point.gimbal || { yaw: 0, pitch: 0, roll: 0 }
        const lift = point.lift || { height: 0 }
        
        // 如果gimbal中有height，提取到lift中
        if (gimbal.height !== undefined && lift.height === 0) {
          lift.height = gimbal.height
          delete gimbal.height
        }
        
        return {
          time: point.time || 0,
          car: point.car || { speed: 0, direction: 'forward', steering: 0 },
          gimbal: gimbal,
          lift: lift
        }
      }) : []
    }
    fileName.value = seq.file
    expandedPoint.value = -1
  } catch (e) {
    console.error('Failed to load sequence:', e)
    sequenceData.value = {
      name: '加载失败',
      description: '',
      timeline: []
    }
  }
}

function createNewSequence() {
  selectedFile.value = ''
  isCreating.value = true
  activeView.value = 'editor'
  fileName.value = `seq_${Date.now()}.json`
  sequenceData.value = {
    name: '新序列',
    description: '',
    timeline: []
  }
  expandedPoint.value = -1
}

function cancelEdit() {
  if (isCreating.value) {
    selectedFile.value = ''
    sequenceData.value = null
    isCreating.value = false
  }
  activeView.value = 'library'
}

function backToLibrary() {
  activeView.value = 'library'
}

function addPoint() {
  const lastPoint = sequenceData.value.timeline[sequenceData.value.timeline.length - 1]
  const newTime = lastPoint ? lastPoint.time + 5 : 0
  
  sequenceData.value.timeline.push({
    time: newTime,
    car: { speed: 0, direction: 'forward', steering: 0 },
    gimbal: { yaw: 0, pitch: 0, roll: 0 },
    lift: { height: 0 }
  })
  
  // 自动按时间排序
  sortTimeline()
  
  // 展开新添加的点
  const newIndex = sequenceData.value.timeline.findIndex(p => p.time === newTime)
  expandedPoint.value = newIndex
}

function sortTimeline() {
  sequenceData.value.timeline.sort((a, b) => a.time - b.time)
}

function removePoint(index) {
  if (!confirm('确定删除这个关键点吗？')) return
  sequenceData.value.timeline.splice(index, 1)
  if (expandedPoint.value >= sequenceData.value.timeline.length) {
    expandedPoint.value = sequenceData.value.timeline.length - 1
  }
}

function movePoint(index, direction) {
  const newIndex = index + direction
  if (newIndex < 0 || newIndex >= sequenceData.value.timeline.length) return
  
  const temp = sequenceData.value.timeline[index]
  sequenceData.value.timeline[index] = sequenceData.value.timeline[newIndex]
  sequenceData.value.timeline[newIndex] = temp
  expandedPoint.value = newIndex
}

function togglePoint(index) {
  expandedPoint.value = expandedPoint.value === index ? -1 : index
}

async function saveSequence() {
  try {
    // 保存前按时间排序
    sortTimeline()
    
    const res = await fetch(`${API_BASE}/sequences/save`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        file: fileName.value,
        data: sequenceData.value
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

function runSequence(file) {
  hardware.setSelectedSequenceFile(file)
  wsClient.send('sequence.run', { file })
}

function stopSequence() {
  wsClient.send('sequence.stop')
}

function formatFileSize(bytes) {
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB'
  return (bytes / (1024 * 1024)).toFixed(1) + ' MB'
}

onMounted(() => {
  loadSequences()
})
</script>

<style scoped>
/* ===== 基础变量 - 浅色主题 ===== */
.sequence-studio {
  --studio-bg: #f8fafc;
  --panel-bg: #ffffff;
  --panel-border: #e2e8f0;
  --text-primary: #1e293b;
  --text-secondary: #64748b;
  --text-muted: #94a3b8;
  --accent-primary: #6366f1;
  --accent-secondary: #8b5cf6;
  --accent-gradient: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
  --success: #10b981;
  --danger: #ef4444;
  --warning: #f59e0b;
  --radius-sm: 8px;
  --radius-md: 12px;
  --radius-lg: 16px;
  --shadow-glow: 0 4px 14px rgba(99, 102, 241, 0.25);
  --shadow-sm: 0 1px 3px rgba(0, 0, 0, 0.05);
  --shadow-md: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
  
  display: flex;
  flex-direction: column;
  min-height: 100%;
  background: var(--studio-bg);
  color: var(--text-primary);
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
}

/* ===== 顶部导航 ===== */
.studio-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 24px;
  background: var(--panel-bg);
  border-bottom: 1px solid var(--panel-border);
  box-shadow: var(--shadow-sm);
  flex-shrink: 0;
}

.header-brand {
  display: flex;
  align-items: center;
  gap: 12px;
}

.brand-icon {
  width: 44px;
  height: 44px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--accent-gradient);
  border-radius: var(--radius-md);
  font-size: 22px;
  box-shadow: var(--shadow-glow);
}

.brand-text h1 {
  font-size: 18px;
  font-weight: 600;
  margin: 0;
  line-height: 1.2;
}

.brand-subtitle {
  font-size: 13px;
  color: var(--text-secondary);
}

.btn-create {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 20px;
  background: var(--accent-gradient);
  border: none;
  border-radius: var(--radius-md);
  color: white;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
  box-shadow: var(--shadow-glow);
}

.btn-create:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 24px rgba(99, 102, 241, 0.4);
}

.btn-create .btn-icon {
  font-size: 18px;
  font-weight: 300;
}

/* ===== 主工作区 ===== */
.studio-workspace {
  display: grid;
  grid-template-columns: 360px 1fr;
  flex: 1;
  min-height: 0;
  overflow: hidden;
}

/* ===== 左侧：序列库 ===== */
.sequence-library {
  display: flex;
  flex-direction: column;
  background: var(--panel-bg);
  border-right: 1px solid var(--panel-border);
  overflow: hidden;
}

.library-search {
  padding: 16px;
  border-bottom: 1px solid var(--panel-border);
}

.search-input {
  width: 100%;
  padding: 10px 14px;
  background: var(--studio-bg);
  border: 1px solid var(--panel-border);
  border-radius: var(--radius-md);
  color: var(--text-primary);
  font-size: 14px;
  outline: none;
  transition: all 0.2s;
}

.search-input::placeholder {
  color: var(--text-muted);
}

.search-input:focus {
  border-color: var(--accent-primary);
  background: var(--panel-bg);
  box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.1);
}

.library-content {
  flex: 1;
  overflow-y: auto;
  padding: 16px;
}

.library-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 48px 24px;
  text-align: center;
  color: var(--text-secondary);
}

.empty-illustration {
  font-size: 48px;
  margin-bottom: 16px;
  opacity: 0.5;
}

.library-empty p {
  margin: 0 0 16px;
  font-size: 14px;
}

.btn-text-link {
  background: none;
  border: none;
  color: var(--accent-primary);
  font-size: 14px;
  cursor: pointer;
  text-decoration: underline;
  text-underline-offset: 3px;
}

.btn-text-link:hover {
  color: var(--accent-secondary);
}

/* 序列卡片网格 */
.sequence-grid {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.sequence-card {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 14px;
  background: var(--panel-bg);
  border: 1px solid var(--panel-border);
  border-radius: var(--radius-md);
  cursor: pointer;
  transition: all 0.2s;
  box-shadow: var(--shadow-sm);
}

.sequence-card:hover {
  border-color: var(--accent-primary);
  transform: translateX(4px);
  box-shadow: var(--shadow-md);
}

.sequence-card.active {
  background: rgba(99, 102, 241, 0.08);
  border-color: var(--accent-primary);
  box-shadow: 0 0 0 1px var(--accent-primary), var(--shadow-md);
}

.sequence-card.running {
  animation: running-pulse 2s infinite;
}

@keyframes running-pulse {
  0%, 100% { 
    border-color: var(--accent-primary);
    box-shadow: 0 0 0 1px var(--accent-primary);
  }
  50% { 
    border-color: var(--success);
    box-shadow: 0 0 0 1px var(--success);
  }
}

.card-visual {
  position: relative;
  width: 44px;
  height: 44px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--studio-bg);
  border-radius: var(--radius-sm);
  flex-shrink: 0;
}

.visual-icon {
  font-size: 20px;
  z-index: 1;
}

.visual-pulse {
  position: absolute;
  inset: 0;
  border-radius: var(--radius-sm);
  background: var(--success);
  opacity: 0.3;
  animation: pulse-scale 1.5s infinite;
}

@keyframes pulse-scale {
  0%, 100% { transform: scale(1); opacity: 0.3; }
  50% { transform: scale(1.1); opacity: 0.1; }
}

.card-body {
  flex: 1;
  min-width: 0;
}

.card-title {
  font-size: 14px;
  font-weight: 500;
  margin: 0 0 6px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.card-meta {
  display: flex;
  gap: 12px;
  font-size: 12px;
  color: var(--text-secondary);
}

.meta-item {
  white-space: nowrap;
}

.card-actions {
  display: flex;
  gap: 6px;
  opacity: 0;
  transition: opacity 0.2s;
}

.sequence-card:hover .card-actions {
  opacity: 1;
}

.action-btn {
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--studio-bg);
  border: 1px solid var(--panel-border);
  border-radius: var(--radius-sm);
  color: var(--text-primary);
  font-size: 12px;
  cursor: pointer;
  transition: all 0.2s;
}

.action-btn:hover {
  background: var(--panel-bg);
  border-color: var(--accent-primary);
}

.action-btn.run:hover {
  background: var(--success);
}

.action-btn.stop {
  background: var(--danger);
  opacity: 1;
}

.action-btn.stop:hover {
  background: #dc2626;
}

/* ===== 右侧：序列编辑器 ===== */
.sequence-editor {
  display: flex;
  flex-direction: column;
  overflow: hidden;
  background: var(--studio-bg);
}

.editor-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  flex: 1;
  padding: 48px;
  text-align: center;
  color: var(--text-secondary);
}

.empty-art {
  font-size: 80px;
  margin-bottom: 24px;
  opacity: 0.3;
}

.editor-empty h2 {
  font-size: 20px;
  font-weight: 500;
  margin: 0 0 8px;
  color: var(--text-primary);
}

.editor-empty p {
  margin: 0;
  font-size: 14px;
  max-width: 300px;
}

/* 编辑器头部 */
.editor-header {
  padding: 24px;
  border-bottom: 1px solid var(--panel-border);
}

.header-main {
  display: flex;
  gap: 12px;
  margin-bottom: 12px;
}

.title-input {
  flex: 1;
  padding: 12px 16px;
  background: var(--panel-bg);
  border: 1px solid var(--panel-border);
  border-radius: var(--radius-md);
  color: var(--text-primary);
  font-size: 18px;
  font-weight: 500;
  outline: none;
}

.title-input::placeholder {
  color: var(--text-muted);
}

.title-input:focus {
  border-color: var(--accent-primary);
  box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.1);
}

.filename-input {
  width: 200px;
  padding: 12px 16px;
  background: var(--panel-bg);
  border: 1px solid var(--panel-border);
  border-radius: var(--radius-md);
  color: var(--text-secondary);
  font-size: 14px;
  font-family: 'Consolas', monospace;
  outline: none;
}

.filename-input:focus {
  border-color: var(--accent-primary);
  box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.1);
}

.desc-input {
  width: 100%;
  padding: 12px 16px;
  background: var(--panel-bg);
  border: 1px solid var(--panel-border);
  border-radius: var(--radius-md);
  color: var(--text-secondary);
  font-size: 14px;
  resize: vertical;
  min-height: 60px;
  outline: none;
}

.desc-input::placeholder {
  color: var(--text-muted);
}

.desc-input:focus {
  border-color: var(--accent-primary);
  box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.1);
}

/* 统计标签 */
.editor-stats {
  display: flex;
  gap: 12px;
  padding: 16px 24px;
  border-bottom: 1px solid var(--panel-border);
  overflow-x: auto;
}

.stat-pill {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 16px;
  background: var(--panel-bg);
  border: 1px solid var(--panel-border);
  border-radius: 100px;
  font-size: 13px;
  white-space: nowrap;
  box-shadow: var(--shadow-sm);
}

.stat-pill.inactive {
  opacity: 0.5;
  background: var(--studio-bg);
}

.pill-value {
  font-weight: 600;
  color: var(--accent-primary);
}

.pill-icon {
  font-size: 14px;
}

.pill-label {
  color: var(--text-secondary);
}

/* 时间线编辑器 */
.timeline-editor {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-height: 0;
  overflow: hidden;
}

.timeline-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 24px;
  border-bottom: 1px solid var(--panel-border);
}

.timeline-toolbar h3 {
  font-size: 14px;
  font-weight: 500;
  margin: 0;
  color: var(--text-secondary);
}

.btn-add-point {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 16px;
  background: rgba(99, 102, 241, 0.2);
  border: 1px solid var(--accent-primary);
  border-radius: var(--radius-md);
  color: var(--accent-primary);
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-add-point:hover {
  background: var(--accent-primary);
  color: white;
}

.timeline-empty {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 48px;
}

.empty-hint {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
  color: var(--text-muted);
}

.hint-icon {
  font-size: 32px;
  opacity: 0.5;
}

.empty-hint p {
  margin: 0;
  font-size: 14px;
}

/* 时间线轨道 */
.timeline-track {
  flex: 1;
  overflow-y: auto;
  padding: 24px;
}

.timeline-node {
  background: var(--panel-bg);
  border: 1px solid var(--panel-border);
  border-radius: var(--radius-md);
  margin-bottom: 12px;
  overflow: hidden;
  transition: all 0.2s;
  box-shadow: var(--shadow-sm);
}

.timeline-node:hover {
  border-color: var(--accent-primary);
}

.timeline-node.expanded {
  border-color: var(--accent-primary);
  box-shadow: 0 0 0 1px var(--accent-primary), var(--shadow-md);
}

.node-header {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px;
  cursor: pointer;
  transition: background 0.2s;
}

.node-header:hover {
  background: rgba(99, 102, 241, 0.03);
}

.node-index {
  width: 28px;
  height: 28px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--accent-gradient);
  border-radius: 50%;
  font-size: 12px;
  font-weight: 600;
  flex-shrink: 0;
}

.node-time {
  display: flex;
  align-items: center;
  gap: 4px;
}

.time-input {
  width: 70px;
  padding: 6px 10px;
  background: var(--studio-bg);
  border: 1px solid var(--panel-border);
  border-radius: var(--radius-sm);
  color: var(--text-primary);
  font-size: 16px;
  font-weight: 600;
  text-align: right;
  outline: none;
}

.time-input:focus {
  border-color: var(--accent-primary);
  box-shadow: 0 0 0 2px rgba(99, 102, 241, 0.1);
}

.time-unit {
  color: var(--text-secondary);
  font-size: 14px;
}

.node-preview {
  flex: 1;
  display: flex;
  gap: 8px;
  justify-content: center;
}

.preview-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
}

.preview-dot.car { background: var(--success); }
.preview-dot.gimbal { background: var(--accent-primary); }
.preview-dot.lift { background: var(--warning); }

.node-controls {
  display: flex;
  gap: 4px;
}

.ctrl-btn {
  width: 28px;
  height: 28px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--studio-bg);
  border: 1px solid var(--panel-border);
  border-radius: var(--radius-sm);
  color: var(--text-secondary);
  font-size: 14px;
  cursor: pointer;
  transition: all 0.2s;
}

.ctrl-btn:hover:not(:disabled) {
  background: var(--panel-bg);
  border-color: var(--accent-primary);
  color: var(--text-primary);
}

.ctrl-btn:disabled {
  opacity: 0.3;
  cursor: not-allowed;
}

.ctrl-btn.delete:hover {
  background: var(--danger);
  color: white;
}

/* 节点详情 */
.node-details {
  padding: 0 16px 16px;
  border-top: 1px solid var(--panel-border);
}

.control-section {
  padding: 16px 0;
  border-bottom: 1px solid var(--panel-border);
}

.control-section:last-child {
  border-bottom: none;
}

.section-label {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  font-weight: 500;
  color: var(--text-secondary);
  margin-bottom: 12px;
}

.label-icon {
  font-size: 16px;
}

.control-fields {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}

.control-fields.single {
  grid-template-columns: 200px;
}

.field-group {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.field-group label {
  font-size: 12px;
  color: var(--text-muted);
}

.field-group input,
.field-group select {
  padding: 10px 12px;
  background: var(--studio-bg);
  border: 1px solid var(--panel-border);
  border-radius: var(--radius-sm);
  color: var(--text-primary);
  font-size: 14px;
  outline: none;
}

.field-group input:focus,
.field-group select:focus {
  border-color: var(--accent-primary);
  box-shadow: 0 0 0 2px rgba(99, 102, 241, 0.1);
}

/* 编辑器底部 */
.editor-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  padding: 16px 24px;
  border-top: 1px solid var(--panel-border);
  background: var(--panel-bg);
}

.btn-secondary {
  padding: 10px 20px;
  background: var(--panel-bg);
  border: 1px solid var(--panel-border);
  border-radius: var(--radius-md);
  color: var(--text-secondary);
  font-size: 14px;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-secondary:hover {
  background: var(--studio-bg);
  border-color: var(--accent-primary);
  color: var(--text-primary);
}

.btn-primary {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 24px;
  background: var(--accent-gradient);
  border: none;
  border-radius: var(--radius-md);
  color: white;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-primary:hover:not(:disabled) {
  transform: translateY(-1px);
  box-shadow: var(--shadow-glow);
}

.btn-primary:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

/* 执行状态指示器 */
.running-indicator {
  position: fixed;
  bottom: 24px;
  left: 50%;
  transform: translateX(-50%);
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 20px;
  background: rgba(255, 255, 255, 0.95);
  border: 1px solid var(--success);
  border-radius: 100px;
  box-shadow: var(--shadow-md);
  z-index: 100;
}

.indicator-pulse {
  width: 10px;
  height: 10px;
  background: var(--success);
  border-radius: 50%;
  animation: indicator-blink 1s infinite;
}

@keyframes indicator-blink {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.3; }
}

.running-indicator span {
  font-size: 14px;
  font-weight: 500;
  color: #065f46;
}

.btn-stop {
  padding: 6px 14px;
  background: var(--danger);
  border: none;
  border-radius: 100px;
  color: white;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-stop:hover {
  background: #dc2626;
}

/* 移动端返回按钮 */
.mobile-back {
  display: none;
  align-items: center;
  gap: 8px;
  padding: 16px 24px;
  background: var(--panel-bg);
  border: none;
  border-bottom: 1px solid var(--panel-border);
  color: var(--accent-primary);
  font-size: 14px;
  cursor: pointer;
}

/* Web端底部状态栏适配 */
@media (min-width: 769px) {
  .sequence-studio {
    padding-bottom: 40px; /* 为底部状态栏留出空间 */
  }
  
  .editor-footer {
    position: sticky;
    bottom: 0;
    z-index: 10;
  }
}

/* ===== 响应式设计 ===== */
@media (max-width: 1024px) {
  .studio-workspace {
    grid-template-columns: 300px 1fr;
  }
  
  .control-fields {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .control-fields.single {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 768px) {
  .studio-header {
    padding: 12px 16px;
  }
  
  .brand-text h1 {
    font-size: 16px;
  }
  
  .brand-subtitle {
    display: none;
  }
  
  .btn-create .btn-text {
    display: none;
  }
  
  .btn-create {
    padding: 10px;
  }
  
  .studio-workspace {
    grid-template-columns: 1fr;
  }
  
  .sequence-library {
    display: flex;
  }
  
  .sequence-library.hidden-mobile {
    display: none;
  }
  
  .sequence-editor {
    display: none;
  }
  
  .sequence-editor.active-mobile {
    display: flex;
    position: fixed;
    inset: 0;
    z-index: 50;
    /* 为底部状态栏留出最小空间（约36px） */
    padding-bottom: 36px;
  }
  
  .mobile-back {
    display: flex;
  }
  
  .editor-header {
    padding: 16px;
  }
  
  .header-main {
    flex-direction: column;
  }
  
  .filename-input {
    width: 100%;
  }
  
  .editor-stats {
    padding: 12px 16px;
  }
  
  .timeline-track {
    padding: 16px;
    /* 底部操作栏(52px) + 状态栏(36px) + 间距(8px) = 96px */
    padding-bottom: 96px;
  }
  
  .control-fields {
    grid-template-columns: 1fr;
  }
  
  .node-header {
    gap: 12px;
    padding: 12px;
  }
  
  .node-preview {
    display: none;
  }
  
  .editor-footer {
    padding: 8px 16px;
    /* 状态栏(36px) + 原有padding(8px) = 44px */
    padding-bottom: 44px;
    background: var(--panel-bg);
  }
  
  .editor-footer .btn-secondary,
  .editor-footer .btn-primary {
    flex: 1;
    justify-content: center;
    padding: 10px 16px;
    min-height: 44px;
  }
  
  .running-indicator {
    bottom: 44px; /* 位于状态栏上方 */
    left: 16px;
    right: 16px;
    transform: none;
    border-radius: var(--radius-md);
    padding: 10px 16px;
  }
  
  /* 序列库内容区域留出底部空间 */
  .library-content {
    padding-bottom: 36px;
  }
}

@media (max-width: 480px) {
  .brand-icon {
    width: 38px;
    height: 38px;
    font-size: 18px;
  }
  
  .sequence-card {
    padding: 12px;
  }
  
  .card-visual {
    width: 38px;
    height: 38px;
  }
  
  .card-meta {
    flex-wrap: wrap;
    gap: 8px;
  }
  
  .card-actions {
    opacity: 1;
  }
  
  .stat-pill {
    padding: 6px 12px;
    font-size: 12px;
  }
  
  .timeline-toolbar {
    padding: 12px 16px;
  }
  
  .node-controls {
    gap: 2px;
  }
  
  .ctrl-btn {
    width: 32px;
    height: 32px;
  }
}
</style>
