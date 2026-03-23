<template>
  <div class="sequence-manage">
    <!-- 顶部工具栏 -->
    <div class="toolbar">
      <div class="toolbar-left">
        <h1>📝 序列管理</h1>
        <span class="subtitle">{{ sequences.length }}个序列可用</span>
      </div>
      <div class="toolbar-right">
        <button class="btn btn-primary" @click="createNewSequence">
          <span class="icon">+</span> 新建序列
        </button>
      </div>
    </div>

    <!-- 主内容区 -->
    <div class="main-content">
      <!-- 左侧：序列列表 -->
      <div class="panel sequences-panel" :class="{ 'mobile-hidden': showEditor }">
        <div class="panel-header">
          <h3>📋 序列列表</h3>
        </div>
        <div class="panel-body">
          <div v-if="sequences.length === 0" class="empty-state">
            <span class="empty-icon">📋</span>
            <span>暂无序列文件</span>
            <button class="btn btn-primary btn-small" @click="createNewSequence">
              创建第一个序列
            </button>
          </div>
          <div v-else class="sequence-list">
            <div 
              v-for="seq in sequences" 
              :key="seq.file"
              class="sequence-item"
              :class="{ 
                active: selectedFile === seq.file,
                running: hardware.sequenceRunning && hardware.selectedSequenceFile === seq.file 
              }"
              @click="selectSequence(seq)"
            >
              <div class="seq-icon">
                {{ hardware.sequenceRunning && hardware.selectedSequenceFile === seq.file ? '▶️' : '📄' }}
              </div>
              <div class="seq-info">
                <span class="seq-name">{{ seq.name }}</span>
                <span class="seq-meta">{{ seq.steps }}步 · {{ seq.duration }}秒 · {{ formatFileSize(seq.size) }}</span>
              </div>
              <div class="seq-status" v-if="hardware.sequenceRunning && hardware.selectedSequenceFile === seq.file">
                <span class="status-badge running">运行</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 右侧：序列编辑器 -->
      <div class="panel editor-panel" :class="{ 'mobile-full': showEditor }">
        <!-- 移动端返回按钮 -->
        <div class="mobile-back" v-if="showEditor" @click="closeEditor">
          <span class="icon">←</span> 返回列表
        </div>

        <div v-if="!selectedSequence && !isCreating" class="empty-state">
          <span class="empty-icon">📝</span>
          <span>选择左侧序列进行编辑</span>
          <span class="empty-hint">或点击右上角"新建序列"</span>
        </div>

        <template v-else-if="sequenceData">
          <!-- 基本信息区域 -->
          <div class="editor-section">
            <div class="section-header">
              <h3>📝 基本信息</h3>
              <div class="section-actions">
                <button class="btn btn-primary" @click="runSequence" v-if="selectedFile && !hardware.sequenceRunning">
                  <span class="icon">▶</span> 执行
                </button>
                <button class="btn btn-danger" @click="stopSequence" v-if="hardware.sequenceRunning">
                  <span class="icon">⏹</span> 停止
                </button>
              </div>
            </div>
            
            <div class="form-grid">
              <div class="form-item">
                <label>序列名称</label>
                <input v-model="sequenceData.name" type="text" placeholder="输入序列名称">
              </div>
              <div class="form-item">
                <label>文件名</label>
                <input v-model="fileName" type="text" placeholder="seq_xxx.json">
              </div>
              <div class="form-item full-width">
                <label>描述</label>
                <textarea v-model="sequenceData.description" rows="2" placeholder="输入序列描述"></textarea>
              </div>
            </div>
          </div>

          <!-- 统计信息 -->
          <div class="stats-bar" v-if="sequenceData.timeline">
            <div class="stat">
              <span class="stat-value">{{ sequenceData.timeline.length }}</span>
              <span class="stat-label">关键点</span>
            </div>
            <div class="stat">
              <span class="stat-value">{{ totalDuration }}s</span>
              <span class="stat-label">总时长</span>
            </div>
            <div class="stat">
              <span class="stat-value">{{ hasCarControl ? '有' : '无' }}</span>
              <span class="stat-label">车辆控制</span>
            </div>
            <div class="stat">
              <span class="stat-value">{{ hasGimbalControl ? '有' : '无' }}</span>
              <span class="stat-label">云台控制</span>
            </div>
          </div>

          <!-- 时间线编辑区域 -->
          <div class="editor-section timeline-section" v-if="sequenceData.timeline">
            <div class="section-header">
              <h3>⏱️ 时间线</h3>
              <button class="btn btn-small btn-primary" @click="addPoint">
                <span class="icon">+</span> 添加关键点
              </button>
            </div>

            <div v-if="sequenceData.timeline.length === 0" class="empty-state small">
              <span>点击"添加关键点"创建第一个时间点</span>
            </div>

            <div v-else class="timeline-list">
              <div 
                v-for="(point, index) in sequenceData.timeline" 
                :key="index"
                class="timeline-card"
                :class="{ expanded: expandedPoint === index }"
              >
                <!-- 卡片头部 -->
                <div class="card-header" @click="togglePoint(index)">
                  <div class="point-badge">#{{ index + 1 }}</div>
                  <div class="point-time">
                    <span class="time-value">{{ point.time }}s</span>
                  </div>
                  <div class="point-preview">
                    <span v-if="point.car && point.car.speed > 0" class="preview-tag car">🚗</span>
                    <span v-if="point.gimbal && (point.gimbal.yaw !== 0 || point.gimbal.pitch !== 0)" class="preview-tag gimbal">🎥</span>
                    <span v-if="point.lift && point.lift.height > 0" class="preview-tag lift">⬆️</span>
                  </div>
                  <div class="card-actions" @click.stop>
                    <button class="btn-icon" @click="movePoint(index, -1)" :disabled="index === 0" title="上移">↑</button>
                    <button class="btn-icon" @click="movePoint(index, 1)" :disabled="index === sequenceData.timeline.length - 1" title="下移">↓</button>
                    <button class="btn-icon delete" @click="removePoint(index)" title="删除">×</button>
                  </div>
                </div>

                <!-- 卡片内容（展开时显示） -->
                <div class="card-content" v-show="expandedPoint === index" v-if="point.car && point.gimbal && point.lift">
                  <!-- 车辆控制 -->
                  <div class="control-block">
                    <div class="block-title">🚗 车辆控制</div>
                    <div class="control-grid">
                      <div class="control-item">
                        <label>速度 (m/s)</label>
                        <input v-model.number="point.car.speed" type="number" step="0.1" min="0" max="2">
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
                        <input v-model.number="point.car.steering" type="number" step="1" min="-30" max="30">
                      </div>
                    </div>
                  </div>

                  <!-- 云台控制 -->
                  <div class="control-block">
                    <div class="block-title">🎥 云台控制</div>
                    <div class="control-grid">
                      <div class="control-item">
                        <label>偏航 (°)</label>
                        <input v-model.number="point.gimbal.yaw" type="number" step="1" min="-30" max="30">
                      </div>
                      <div class="control-item">
                        <label>俯仰 (°)</label>
                        <input v-model.number="point.gimbal.pitch" type="number" step="1" min="-30" max="30">
                      </div>
                      <div class="control-item">
                        <label>翻滚 (°)</label>
                        <input v-model.number="point.gimbal.roll" type="number" step="1" min="-30" max="30">
                      </div>
                    </div>
                  </div>

                  <!-- 升降控制 -->
                  <div class="control-block">
                    <div class="block-title">⬆️ 升降控制</div>
                    <div class="control-grid single">
                      <div class="control-item">
                        <label>高度 (mm)</label>
                        <input v-model.number="point.lift.height" type="number" step="10" min="0" max="1000">
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- 底部保存按钮 -->
          <div class="editor-footer">
            <button class="btn btn-secondary" @click="cancelEdit">
              取消
            </button>
            <button class="btn btn-primary" @click="saveSequence" :disabled="!canSave">
              <span class="icon">💾</span> 保存序列
            </button>
          </div>
        </template>
        
        <!-- 加载中状态 -->
        <div v-else class="empty-state">
          <span class="empty-icon">⏳</span>
          <span>加载中...</span>
        </div>
      </div>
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
const expandedPoint = ref(0)
const isCreating = ref(false)
const showEditor = ref(false)

// 计算属性
const selectedSequence = computed(() => {
  return sequences.value.find(s => s.file === selectedFile.value)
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
  return sequenceData.value?.timeline?.some(p => p.gimbal && (p.gimbal.yaw !== 0 || p.gimbal.pitch !== 0))
})

const canSave = computed(() => {
  return sequenceData.value?.name && fileName.value && sequenceData.value?.timeline?.length > 0
})

// 加载序列列表
async function loadSequences() {
  try {
    const res = await fetch(`${API_BASE}/sequences`)
    sequences.value = await res.json()
  } catch (e) {
    console.error('Failed to load sequences:', e)
  }
}

// 选择序列
async function selectSequence(seq) {
  selectedFile.value = seq.file
  isCreating.value = false
  showEditor.value = true
  try {
    const res = await fetch(`${API_BASE}/sequence?file=${encodeURIComponent(seq.file)}`)
    const data = await res.json()
    // 确保数据格式正确，添加默认值
    sequenceData.value = {
      name: data.name || '未命名序列',
      description: data.description || '',
      timeline: Array.isArray(data.timeline) ? data.timeline.map(point => ({
        time: point.time || 0,
        car: point.car || { speed: 0, direction: 'forward', steering: 0 },
        gimbal: point.gimbal || { yaw: 0, pitch: 0, roll: 0 },
        lift: point.lift || { height: 0 }
      })) : []
    }
    fileName.value = seq.file
    expandedPoint.value = 0
  } catch (e) {
    console.error('Failed to load sequence:', e)
    // 加载失败时显示空序列
    sequenceData.value = {
      name: '加载失败',
      description: '',
      timeline: []
    }
  }
}

// 创建新序列
function createNewSequence() {
  selectedFile.value = ''
  isCreating.value = true
  showEditor.value = true
  fileName.value = `seq_${Date.now()}.json`
  sequenceData.value = {
    name: '新序列',
    description: '',
    timeline: []
  }
  expandedPoint.value = -1
}

// 取消编辑
function cancelEdit() {
  if (isCreating.value) {
    selectedFile.value = ''
    sequenceData.value = null
    isCreating.value = false
  }
  showEditor.value = false
}

// 关闭编辑器（移动端）
function closeEditor() {
  showEditor.value = false
}

// 添加关键点
function addPoint() {
  const lastPoint = sequenceData.value.timeline[sequenceData.value.timeline.length - 1]
  const newTime = lastPoint ? lastPoint.time + 5 : 0
  
  sequenceData.value.timeline.push({
    time: newTime,
    car: { speed: 0, direction: 'forward', steering: 0 },
    gimbal: { yaw: 0, pitch: 0, roll: 0 },
    lift: { height: 0 }
  })
  expandedPoint.value = sequenceData.value.timeline.length - 1
}

// 删除关键点
function removePoint(index) {
  if (!confirm('确定删除这个关键点吗？')) return
  sequenceData.value.timeline.splice(index, 1)
  if (expandedPoint.value >= sequenceData.value.timeline.length) {
    expandedPoint.value = sequenceData.value.timeline.length - 1
  }
}

// 移动关键点
function movePoint(index, direction) {
  const newIndex = index + direction
  if (newIndex < 0 || newIndex >= sequenceData.value.timeline.length) return
  
  const temp = sequenceData.value.timeline[index]
  sequenceData.value.timeline[index] = sequenceData.value.timeline[newIndex]
  sequenceData.value.timeline[newIndex] = temp
  expandedPoint.value = newIndex
}

// 展开/收起关键点
function togglePoint(index) {
  expandedPoint.value = expandedPoint.value === index ? -1 : index
}

// 保存序列
async function saveSequence() {
  try {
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

// 执行序列
function runSequence() {
  if (!selectedFile.value) return
  hardware.setSelectedSequenceFile(selectedFile.value)
  wsClient.send('sequence.run', { file: selectedFile.value })
}

// 停止序列
function stopSequence() {
  wsClient.send('sequence.stop')
}

// 格式化文件大小
function formatFileSize(bytes) {
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB'
  return (bytes / (1024 * 1024)).toFixed(1) + ' MB'
}

onMounted(() => {
  loadSequences()
})
</script>

<style lang="scss" scoped>
@use '../styles/variables.scss' as *;
@use '../styles/mixins.scss' as *;

.sequence-manage {
  @include page-container;
  padding: var(--space);
  gap: var(--space);
}

// 工具栏
.toolbar {
  @include flex(row, center, space-between);
  padding: var(--space) var(--space-lg);
  background: var(--bg-card);
  border-radius: var(--border-radius);
  box-shadow: var(--shadow-sm);
  flex-shrink: 0;
  
  .toolbar-left {
    @include flex(row, baseline, flex-start, var(--space-sm));
    
    h1 {
      font-size: 20px;
      font-weight: 700;
      color: var(--text-primary);
      margin: 0;
    }
    
    .subtitle {
      color: var(--text-muted);
      font-size: 14px;
    }
  }
  
  .toolbar-right {
    .btn {
      padding: 10px 20px;
      font-size: 14px;
    }
  }
}

// 主内容区
.main-content {
  display: grid;
  grid-template-columns: 320px 1fr;
  gap: var(--space);
  flex: 1;
  min-height: 0;
  overflow: hidden;
}

// 面板基础样式
.panel {
  background: var(--bg-card);
  border-radius: var(--border-radius);
  box-shadow: var(--shadow-sm);
  display: flex;
  flex-direction: column;
  overflow: hidden;
  
  .panel-header {
    padding: var(--space) var(--space-lg);
    border-bottom: 1px solid var(--border-color);
    @include flex(row, center, space-between);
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
}

// 序列列表
.sequence-list {
  display: flex;
  flex-direction: column;
  gap: var(--space-sm);
}

.sequence-item {
  padding: var(--space);
  border-radius: var(--border-radius-sm);
  background: var(--bg-hover);
  cursor: pointer;
  transition: all var(--transition-fast);
  @include flex(row, center, flex-start, var(--space));
  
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
    font-size: 24px;
    width: 40px;
    height: 40px;
    @include flex(column, center, center);
    background: var(--bg-card);
    border-radius: var(--border-radius-sm);
  }
  
  .seq-info {
    display: flex;
    flex-direction: column;
    gap: 4px;
    flex: 1;
    min-width: 0;
  }
  
  .seq-name {
    font-weight: 600;
    color: var(--text-primary);
    font-size: 14px;
    @include text-ellipsis;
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
    background: var(--success-bg);
    color: var(--success);
  }
}

@keyframes pulse-border {
  0%, 100% { border-color: var(--primary); }
  50% { border-color: var(--success); }
}

// 编辑器面板
.editor-panel {
  .editor-section {
    padding: var(--space-lg);
    border-bottom: 1px solid var(--border-color);
    
    &:last-child {
      border-bottom: none;
    }
    
    .section-header {
      @include flex(row, center, space-between);
      margin-bottom: var(--space);
      
      h3 {
        font-size: 16px;
        font-weight: 600;
        margin: 0;
      }
      
      .section-actions {
        @include flex(row, center, flex-end, var(--space-sm));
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
}

// 统计条
.stats-bar {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: var(--space);
  padding: var(--space) var(--space-lg);
  background: var(--bg-hover);
  border-bottom: 1px solid var(--border-color);
  
  .stat {
    @include flex(column, center, center, var(--space-xs));
    
    .stat-value {
      font-size: 20px;
      font-weight: 700;
      color: var(--primary);
    }
    
    .stat-label {
      font-size: 12px;
      color: var(--text-muted);
    }
  }
}

// 时间线区域
.timeline-section {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-height: 0;
  
  .timeline-list {
    display: flex;
    flex-direction: column;
    gap: var(--space);
    overflow-y: auto;
    @include scrollbar;
    padding-right: var(--space-sm);
  }
}

// 时间线卡片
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
    @include flex(row, center, space-between, var(--space));
    padding: var(--space);
    background: var(--bg-hover);
    cursor: pointer;
    
    &:hover {
      background: var(--bg-primary);
    }
    
    .point-badge {
      width: 32px;
      height: 32px;
      @include flex(column, center, center);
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
      @include flex(row, center, flex-start, 4px);
      
      .preview-tag {
        font-size: 16px;
        padding: 4px 8px;
        background: var(--bg-card);
        border-radius: var(--border-radius-sm);
      }
    }
    
    .card-actions {
      @include flex(row, center, flex-end, var(--space-xs));
      
      .btn-icon {
        width: 32px;
        height: 32px;
        border: none;
        border-radius: var(--border-radius-sm);
        background: transparent;
        cursor: pointer;
        font-size: 16px;
        @include flex(column, center, center);
        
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

// 控制块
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
      
      &:focus {
        outline: none;
        border-color: var(--primary);
      }
    }
  }
}

// 编辑器底部
.editor-footer {
  @include flex(row, center, flex-end, var(--space));
  padding: var(--space) var(--space-lg);
  border-top: 1px solid var(--border-color);
  background: var(--bg-hover);
  
  .btn {
    padding: 12px 24px;
    font-size: 14px;
  }
}

// 空状态
.empty-state {
  @include flex(column, center, center, var(--space));
  padding: var(--space-xl);
  color: var(--text-muted);
  text-align: center;
  height: 100%;
  
  &.small {
    padding: var(--space-lg);
    font-size: 14px;
  }
  
  .empty-icon {
    font-size: 48px;
    margin-bottom: var(--space);
  }
  
  .empty-hint {
    font-size: 13px;
    opacity: 0.7;
  }
}

// 按钮
.btn {
  @include button-base;
  
  &.btn-primary {
    @include button-gradient($primary, #8b5cf6);
  }
  
  &.btn-secondary {
    background: var(--bg-hover);
    color: var(--text-primary);
    
    &:hover {
      background: var(--bg-primary);
    }
  }
  
  &.btn-danger {
    @include button-gradient($danger, #dc2626);
  }
  
  &.btn-small {
    padding: 8px 16px;
    font-size: 13px;
  }
}

// 移动端返回按钮
.mobile-back {
  display: none;
  padding: var(--space) var(--space-lg);
  background: var(--bg-hover);
  border-bottom: 1px solid var(--border-color);
  cursor: pointer;
  font-size: 14px;
  color: var(--primary);
  @include flex(row, center, flex-start, var(--space-xs));
  
  &:hover {
    background: var(--bg-primary);
  }
  
  .icon {
    font-size: 18px;
  }
}

// 响应式设计
@media (max-width: 1024px) {
  .main-content {
    grid-template-columns: 280px 1fr;
  }
  
  .control-grid {
    grid-template-columns: repeat(2, 1fr) !important;
  }
}

@media (max-width: 768px) {
  .sequence-manage {
    padding: var(--space-sm);
  }
  
  .toolbar {
    padding: var(--space);
    
    .toolbar-left {
      h1 {
        font-size: 18px;
      }
      
      .subtitle {
        display: none;
      }
    }
    
    .toolbar-right .btn {
      padding: 10px 16px;
      font-size: 13px;
    }
  }
  
  .main-content {
    grid-template-columns: 1fr;
    
    .sequences-panel {
      &.mobile-hidden {
        display: none;
      }
    }
    
    .editor-panel {
      &.mobile-full {
        position: fixed;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        z-index: 100;
        border-radius: 0;
      }
    }
  }
  
  .mobile-back {
    display: flex;
  }
  
  .stats-bar {
    grid-template-columns: repeat(2, 1fr);
    padding: var(--space);
    
    .stat .stat-value {
      font-size: 24px;
    }
  }
  
  .editor-panel {
    .editor-section {
      padding: var(--space);
      
      .form-grid {
        grid-template-columns: 1fr;
      }
    }
  }
  
  .control-grid {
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
    padding: var(--space);
    
    .btn {
      flex: 1;
      justify-content: center;
    }
  }
}

@media (max-width: 480px) {
  .toolbar {
    .toolbar-left h1 {
      font-size: 16px;
    }
  }
  
  .sequence-item {
    .seq-icon {
      width: 36px;
      height: 36px;
      font-size: 20px;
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
