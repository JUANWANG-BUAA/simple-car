<template>
  <div class="sequence-manage">
    <!-- 顶部工具栏 -->
    <div class="toolbar">
      <div class="toolbar-left">
        <h1>序列管理</h1>
        <span class="subtitle">执行与编辑自动化序列</span>
      </div>
      <div class="toolbar-right">
        <button class="btn btn-secondary" @click="createNewSequence">
          <span class="icon">+</span> 新建序列
        </button>
      </div>
    </div>

    <div class="main-grid">
      <!-- 左侧：序列列表 -->
      <div class="panel sequences-panel">
        <div class="panel-header">
          <h3>可用序列</h3>
          <span class="count">{{ sequences.length }} 个</span>
        </div>
        <div class="panel-body">
          <div v-if="sequences.length === 0" class="empty-state">
            <span class="empty-icon">📋</span>
            <span>暂无序列文件</span>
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
              <div class="seq-info">
                <span class="seq-name">{{ seq.name }}</span>
                <span class="seq-meta">{{ seq.steps }}步 · {{ seq.duration }}秒</span>
              </div>
              <div class="seq-status" v-if="hardware.sequenceRunning && hardware.selectedSequenceFile === seq.file">
                <span class="status-badge running">运行中</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 中间：序列详情与执行 -->
      <div class="panel details-panel">
        <div class="panel-header">
          <h3>序列详情</h3>
          <div class="header-actions" v-if="selectedSequence">
            <button 
              class="btn btn-primary"
              :disabled="hardware.sequenceRunning"
              @click="runSequence"
            >
              <span class="icon">▶</span>
              {{ hardware.sequenceRunning ? '运行中...' : '执行' }}
            </button>
            <button 
              v-if="hardware.sequenceRunning"
              class="btn btn-danger"
              @click="stopSequence"
            >
              <span class="icon">⏹</span> 停止
            </button>
          </div>
        </div>
        <div class="panel-body">
          <div v-if="!selectedSequence" class="empty-state">
            <span class="empty-icon">📋</span>
            <span>请选择或创建一个序列</span>
          </div>
          <div v-else-if="sequenceData" class="details-content">
            <!-- 执行状态 -->
            <div class="status-card" :class="{ running: hardware.sequenceRunning }">
              <div class="status-icon">
                {{ hardware.sequenceRunning ? '▶' : '⏸' }}
              </div>
              <div class="status-text">
                {{ hardware.sequenceRunning ? '正在执行序列...' : '就绪' }}
              </div>
            </div>

            <!-- 基本信息 -->
            <div class="info-section">
              <h4>基本信息</h4>
              <div class="info-grid">
                <div class="info-item">
                  <label>序列名称</label>
                  <input v-model="sequenceData.name" type="text" placeholder="输入名称">
                </div>
                <div class="info-item">
                  <label>文件名</label>
                  <input v-model="fileName" type="text" placeholder="seq_xxx.json">
                </div>
                <div class="info-item full-width">
                  <label>描述</label>
                  <textarea v-model="sequenceData.description" rows="2" placeholder="输入描述"></textarea>
                </div>
              </div>
            </div>

            <!-- 统计信息 -->
            <div class="stats-row">
              <div class="stat-item">
                <span class="stat-value">{{ selectedSequence.steps }}</span>
                <span class="stat-label">步骤</span>
              </div>
              <div class="stat-item">
                <span class="stat-value">{{ selectedSequence.duration }}s</span>
                <span class="stat-label">时长</span>
              </div>
              <div class="stat-item">
                <span class="stat-value">{{ formatFileSize(selectedSequence.size) }}</span>
                <span class="stat-label">大小</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 右侧：时间线编辑 -->
      <div class="panel timeline-panel" v-if="sequenceData">
        <div class="panel-header">
          <h3>时间线</h3>
          <button class="btn btn-small btn-primary" @click="addPoint">
            <span class="icon">+</span> 添加
          </button>
        </div>
        <div class="panel-body">
          <div v-if="!sequenceData.timeline || sequenceData.timeline.length === 0" class="empty-state">
            <span>点击"添加"创建关键点</span>
          </div>
          <div v-else class="timeline-list">
            <div 
              v-for="(point, index) in sequenceData.timeline" 
              :key="index"
              class="timeline-point"
              :class="{ expanded: expandedPoint === index }"
            >
              <div class="point-header" @click="togglePoint(index)">
                <div class="point-info">
                  <span class="point-index">#{{ index + 1 }}</span>
                  <span class="point-time">{{ point.time }}s</span>
                </div>
                <div class="point-actions">
                  <button class="btn-icon" @click.stop="movePoint(index, -1)" :disabled="index === 0">↑</button>
                  <button class="btn-icon" @click.stop="movePoint(index, 1)" :disabled="index === sequenceData.timeline.length - 1">↓</button>
                  <button class="btn-icon delete" @click.stop="removePoint(index)">×</button>
                </div>
              </div>
              
              <div class="point-content" v-show="expandedPoint === index">
                <!-- 车辆控制 -->
                <div class="control-section" v-if="point.car">
                  <div class="section-title">🚗 车辆</div>
                  <div class="control-row">
                    <div class="control-field">
                      <label>速度</label>
                      <input v-model.number="point.car.speed" type="number" step="0.1" min="0" max="1">
                      <span class="unit">m/s</span>
                    </div>
                    <div class="control-field">
                      <label>方向</label>
                      <select v-model="point.car.direction">
                        <option value="forward">前进</option>
                        <option value="backward">后退</option>
                      </select>
                    </div>
                    <div class="control-field">
                      <label>转向</label>
                      <input v-model.number="point.car.steering" type="number" step="1" min="-30" max="30">
                      <span class="unit">°</span>
                    </div>
                  </div>
                </div>

                <!-- 云台控制 -->
                <div class="control-section" v-if="point.gimbal">
                  <div class="section-title">🎥 云台</div>
                  <div class="control-row">
                    <div class="control-field">
                      <label>偏航</label>
                      <input v-model.number="point.gimbal.yaw" type="number" step="1" min="-30" max="30">
                      <span class="unit">°</span>
                    </div>
                    <div class="control-field">
                      <label>俯仰</label>
                      <input v-model.number="point.gimbal.pitch" type="number" step="1" min="-30" max="30">
                      <span class="unit">°</span>
                    </div>
                    <div class="control-field">
                      <label>翻滚</label>
                      <input v-model.number="point.gimbal.roll" type="number" step="1" min="-30" max="30">
                      <span class="unit">°</span>
                    </div>
                  </div>
                </div>

                <!-- 升降控制 -->
                <div class="control-section" v-if="point.lift">
                  <div class="section-title">⬆️ 升降</div>
                  <div class="control-row">
                    <div class="control-field">
                      <label>高度</label>
                      <input v-model.number="point.lift.height" type="number" step="10" min="0" max="1000">
                      <span class="unit">mm</span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
        <div class="panel-footer" v-if="sequenceData.timeline.length > 0">
          <button class="btn btn-primary" @click="saveSequence">
            <span class="icon">💾</span> 保存序列
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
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

// 计算属性
const selectedSequence = computed(() => {
  return sequences.value.find(s => s.file === selectedFile.value)
})

const statusText = computed(() => {
  if (hardware.sequenceRunning) return '运行中'
  return '就绪'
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
  try {
    const res = await fetch(`${API_BASE}/sequence?file=${encodeURIComponent(seq.file)}`)
    sequenceData.value = await res.json()
    fileName.value = seq.file
    expandedPoint.value = 0
  } catch (e) {
    console.error('Failed to load sequence:', e)
  }
}

// 创建新序列
function createNewSequence() {
  selectedFile.value = ''
  fileName.value = 'seq_new.json'
  sequenceData.value = {
    name: '新序列',
    description: '',
    timeline: []
  }
  expandedPoint.value = -1
}

// 添加关键点
function addPoint() {
  const lastPoint = sequenceData.value.timeline[sequenceData.value.timeline.length - 1]
  const newTime = lastPoint ? lastPoint.time + 5 : 0
  
  sequenceData.value.timeline.push({
    time: newTime,
    car: {
      speed: 0,
      direction: 'forward',
      steering: 0
    },
    gimbal: {
      yaw: 0,
      pitch: 0,
      roll: 0
    },
    lift: {
      height: 0
    }
  })
  expandedPoint.value = sequenceData.value.timeline.length - 1
}

// 删除关键点
function removePoint(index) {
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
}

// 工具栏
.toolbar {
  @include flex(row, center, space-between);
  padding: var(--space) var(--space-lg);
  background: var(--bg-card);
  border-radius: var(--border-radius);
  box-shadow: var(--shadow-sm);
  
  .toolbar-left {
    @include flex(row, baseline);
    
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
}

// 主网格布局
.main-grid {
  display: grid;
  grid-template-columns: 280px 1fr 400px;
  gap: var(--space);
  flex: 1;
  min-height: 0;
  
  @include tablet {
    grid-template-columns: 240px 1fr;
    
    .timeline-panel {
      grid-column: 1 / -1;
    }
  }
  
  @include mobile {
    grid-template-columns: 1fr;
    
    .sequences-panel,
    .details-panel,
    .timeline-panel {
      grid-column: 1;
    }
  }
}

// 面板样式
.panel {
  @include panel;
  display: flex;
  flex-direction: column;
  
  .panel-header {
    padding: var(--space) var(--space-lg);
    
    h3 {
      font-size: 14px;
      font-weight: 600;
    }
    
    .count {
      font-size: 12px;
      color: var(--text-muted);
      background: var(--bg-hover);
      padding: 2px 8px;
      border-radius: 10px;
    }
    
    .header-actions {
      @include flex;
    }
  }
  
  .panel-body {
    flex: 1;
    overflow-y: auto;
    @include scrollbar;
  }
  
  .panel-footer {
    padding: var(--space) var(--space-lg);
    border-top: 1px solid var(--border-color);
    @include flex(row, center, flex-end);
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
  @include flex(row, center, space-between);
  
  &:hover {
    background: var(--bg-primary);
    box-shadow: var(--shadow-sm);
  }
  
  &.active {
    background: var(--primary-light);
    border: 1px solid var(--primary);
  }
  
  &.running {
    animation: pulse-border 2s infinite;
  }
  
  .seq-info {
    display: flex;
    flex-direction: column;
    gap: 2px;
  }
  
  .seq-name {
    font-weight: 600;
    color: var(--text-primary);
  }
  
  .seq-meta {
    font-size: 12px;
    color: var(--text-muted);
  }
}

@keyframes pulse-border {
  0%, 100% { border-color: var(--primary); }
  50% { border-color: var(--success); }
}

// 详情面板
.details-content {
  display: flex;
  flex-direction: column;
  gap: var(--space-lg);
}

.status-card {
  @include flex(row, center, center, var(--space));
  padding: var(--space-lg);
  border-radius: var(--border-radius);
  background: var(--bg-hover);
  
  &.running {
    background: linear-gradient(135deg, var(--success-bg) 0%, var(--bg-hover) 100%);
  }
  
  .status-icon {
    font-size: 32px;
  }
  
  .status-text {
    font-size: 16px;
    font-weight: 600;
  }
}

.info-section {
  h4 {
    font-size: 14px;
    font-weight: 600;
    margin-bottom: var(--space);
    color: var(--text-secondary);
  }
}

.info-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: var(--space);
  
  .full-width {
    grid-column: 1 / -1;
  }
}

.info-item {
  display: flex;
  flex-direction: column;
  gap: var(--space-xs);
  
  label {
    font-size: 12px;
    font-weight: 500;
    color: var(--text-secondary);
  }
  
  input, textarea {
    padding: 8px 12px;
    border: 1px solid var(--border-color);
    border-radius: var(--border-radius-sm);
    font-size: 14px;
    
    &:focus {
      outline: none;
      border-color: var(--primary);
    }
  }
}

.stats-row {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: var(--space);
}

.stat-item {
  @include flex(column, center, center, var(--space-xs));
  padding: var(--space);
  background: var(--bg-hover);
  border-radius: var(--border-radius-sm);
  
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

// 时间线面板
.timeline-list {
  display: flex;
  flex-direction: column;
  gap: var(--space-sm);
}

.timeline-point {
  border: 1px solid var(--border-color);
  border-radius: var(--border-radius-sm);
  overflow: hidden;
  
  &.expanded {
    border-color: var(--primary);
    box-shadow: var(--shadow-sm);
  }
}

.point-header {
  @include flex(row, center, space-between);
  padding: var(--space);
  background: var(--bg-hover);
  cursor: pointer;
  
  &:hover {
    background: var(--bg-primary);
  }
  
  .point-info {
    @include flex;
  }
  
  .point-index {
    font-weight: 600;
    color: var(--primary);
  }
  
  .point-time {
    font-size: 12px;
    color: var(--text-muted);
    background: var(--bg-card);
    padding: 2px 8px;
    border-radius: 10px;
  }
  
  .point-actions {
    @include flex;
    
    .btn-icon {
      width: 28px;
      height: 28px;
      border: none;
      border-radius: var(--border-radius-sm);
      background: transparent;
      cursor: pointer;
      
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

.point-content {
  padding: var(--space);
  border-top: 1px solid var(--border-color);
}

.control-section {
  margin-bottom: var(--space);
  
  &:last-child {
    margin-bottom: 0;
  }
  
  .section-title {
    font-size: 12px;
    font-weight: 600;
    color: var(--text-secondary);
    margin-bottom: var(--space-sm);
  }
}

.control-row {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: var(--space-sm);
}

.control-field {
  display: flex;
  flex-direction: column;
  gap: 4px;
  
  label {
    font-size: 11px;
    color: var(--text-muted);
  }
  
  input, select {
    padding: 6px 8px;
    border: 1px solid var(--border-color);
    border-radius: var(--border-radius-sm);
    font-size: 13px;
    
    &:focus {
      outline: none;
      border-color: var(--primary);
    }
  }
  
  .unit {
    font-size: 11px;
    color: var(--text-muted);
    margin-left: 4px;
  }
}

// 空状态
.empty-state {
  @include flex(column, center, center);
  padding: var(--space-xl);
  color: var(--text-muted);
  
  .empty-icon {
    font-size: 32px;
    margin-bottom: var(--space);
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
    padding: 6px 12px;
    font-size: 12px;
  }
}

// 移动端适配优化
@media (max-width: 768px) {
  .sequence-manage {
    padding: var(--space-sm);
  }
  
  // 工具栏优化
  .toolbar {
    flex-direction: column;
    align-items: stretch;
    gap: var(--space);
    padding: var(--space);
    
    .toolbar-left {
      flex-direction: column;
      align-items: flex-start;
      gap: 4px;
      
      h1 {
        font-size: 20px;
      }
      
      .subtitle {
        font-size: 13px;
      }
    }
    
    .toolbar-right {
      .btn {
        width: 100%;
        justify-content: center;
        padding: 12px;
        font-size: 15px;
      }
    }
  }
  
  // 面板优化
  .panel {
    .panel-header {
      padding: var(--space);
      flex-wrap: wrap;
      gap: var(--space-sm);
      
      h3 {
        font-size: 15px;
      }
      
      .header-actions {
        width: 100%;
        justify-content: flex-end;
        
        .btn {
          flex: 1;
          justify-content: center;
          padding: 10px 16px;
        }
      }
    }
    
    .panel-body {
      padding: 0 var(--space);
    }
    
    .panel-footer {
      padding: var(--space);
      
      .btn {
        width: 100%;
        justify-content: center;
        padding: 12px;
      }
    }
  }
  
  // 序列列表优化
  .sequence-item {
    padding: var(--space);
    
    .seq-name {
      font-size: 15px;
    }
    
    .seq-meta {
      font-size: 13px;
    }
  }
  
  // 详情面板优化
  .status-card {
    padding: var(--space);
    
    .status-icon {
      font-size: 28px;
    }
    
    .status-text {
      font-size: 15px;
    }
  }
  
  .info-grid {
    grid-template-columns: 1fr;
    gap: var(--space);
  }
  
  .info-item {
    label {
      font-size: 13px;
    }
    
    input, textarea {
      padding: 10px 12px;
      font-size: 15px;
    }
  }
  
  // 统计行优化
  .stats-row {
    gap: var(--space-sm);
  }
  
  .stat-item {
    padding: var(--space);
    
    .stat-value {
      font-size: 24px;
    }
    
    .stat-label {
      font-size: 13px;
    }
  }
  
  // 时间线优化
  .timeline-point {
    .point-header {
      padding: var(--space);
      
      .point-index {
        font-size: 15px;
      }
      
      .point-time {
        font-size: 13px;
      }
      
      .point-actions {
        .btn-icon {
          width: 36px;
          height: 36px;
          font-size: 16px;
        }
      }
    }
    
    .point-content {
      padding: var(--space);
    }
  }
  
  .control-section {
    .section-title {
      font-size: 14px;
      margin-bottom: var(--space);
    }
  }
  
  .control-row {
    grid-template-columns: 1fr;
    gap: var(--space);
  }
  
  .control-field {
    flex-direction: row;
    align-items: center;
    gap: var(--space-sm);
    
    label {
      font-size: 13px;
      min-width: 50px;
      flex-shrink: 0;
    }
    
    input, select {
      flex: 1;
      padding: 10px 12px;
      font-size: 15px;
    }
    
    .unit {
      font-size: 13px;
      min-width: 30px;
      text-align: right;
    }
  }
}

.status-badge {
  @include status-badge(var(--success-bg), var(--success));
  
  &.running {
    @include status-badge(var(--success-bg), var(--success));
  }
}
</style>
