<template>
  <div class="sequence-view">
    <h2 class="page-title">▶️ 序列执行</h2>
    
    <div class="control-grid">
      <!-- 序列列表 -->
      <div class="list-card">
        <h3>可用序列</h3>
        <div class="sequence-list">
          <div 
            v-for="seq in sequences" 
            :key="seq.file"
            class="sequence-item"
            :class="{ selected: selectedSequence?.file === seq.file, running: isRunning && selectedSequence?.file === seq.file }"
            @click="selectSequence(seq)"
          >
            <div class="seq-info">
              <span class="seq-name">{{ seq.name }}</span>
              <span class="seq-size">{{ formatSize(seq.size) }}</span>
            </div>
            <div class="seq-status">
              <span v-if="isRunning && selectedSequence?.file === seq.file" class="running-badge">运行中</span>
            </div>
          </div>
          <div v-if="sequences.length === 0" class="list-empty">
            暂无序列文件
          </div>
        </div>
        <button class="btn-refresh" @click="fetchSequences">🔄 刷新列表</button>
      </div>
      
      <!-- 序列详情 -->
      <div class="detail-card">
        <h3>序列详情</h3>
        <div v-if="selectedSequence" class="sequence-detail">
          <div class="detail-row">
            <span class="detail-label">文件名</span>
            <span class="detail-value">{{ selectedSequence.name }}</span>
          </div>
          <div class="detail-row">
            <span class="detail-label">文件大小</span>
            <span class="detail-value">{{ formatSize(selectedSequence.size) }}</span>
          </div>
          <div class="detail-row">
            <span class="detail-label">文件路径</span>
            <span class="detail-value file-path">{{ selectedSequence.file }}</span>
          </div>
          
          <div class="preview-section" v-if="sequencePreview.length > 0">
            <h4>时间线预览 (前5个节点)</h4>
            <div class="timeline">
              <div 
                v-for="(point, i) in sequencePreview" 
                :key="i"
                class="timeline-item"
              >
                <span class="time">{{ point.time }}s</span>
                <div class="point-data">
                  <span v-if="point.car" class="tag car">🚗 {{ point.car.speed }}m/s {{ point.car.direction }}</span>
                  <span v-if="point.gimbal" class="tag gimbal">
                    🎥 Y{{ point.gimbal.yaw }} P{{ point.gimbal.pitch }} R{{ point.gimbal.roll }}
                  </span>
                  <span v-if="point.gimbal?.height !== undefined" class="tag lift">
                    ⬆️ {{ point.gimbal.height }}m
                  </span>
                </div>
              </div>
            </div>
          </div>
          
          <div class="action-section">
            <button 
              class="btn-run"
              :disabled="isRunning"
              @click="runSequence"
            >
              {{ isRunning ? '运行中...' : '▶️ 执行序列' }}
            </button>
          </div>
        </div>
        <div v-else class="detail-empty">
          请从左侧选择一个序列文件
        </div>
      </div>
      
      <!-- 执行状态 -->
      <div class="status-card">
        <h3>执行状态</h3>
        <div class="status-display">
          <div class="status-indicator" :class="{ running: isRunning }">
            <div class="indicator-light"></div>
            <span class="indicator-text">
              {{ isRunning ? '序列运行中' : '系统空闲' }}
            </span>
          </div>
          
          <div v-if="isRunning" class="progress-section">
            <div class="progress-bar">
              <div class="progress-fill indeterminate"></div>
            </div>
            <p class="progress-text">正在执行序列...</p>
          </div>
          
          <div class="action-buttons">
            <button 
              class="btn-stop"
              :disabled="!isRunning"
              @click="stopSequence"
            >
              ⏹️ 停止序列
            </button>
            <button class="btn-emergency" @click="emergencyStop">
              🚨 紧急停止
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, computed } from 'vue'
import { useHardwareStore } from '../stores/hardware'
import wsClient from '../utils/websocket'

const hardware = useHardwareStore()

const sequences = ref([])
const selectedSequence = ref(null)
const sequencePreview = ref([])

const isRunning = computed(() => hardware.sequenceRunning)

// 保存事件处理器引用以便清理
let sequenceUpdateHandler = null

onMounted(() => {
  fetchSequences()
  
  // 保存处理器引用
  sequenceUpdateHandler = (data) => {
    if (data.status === 'completed') {
      hardware.setSequenceRunning(false)
      hardware.addLog(`Sequence completed`, 'info')
    } else if (data.status === 'error') {
      hardware.setSequenceRunning(false)
      hardware.addLog(`Sequence error: ${data.error}`, 'error')
    }
  }
  
  // 监听序列更新
  wsClient.on('sequence.update', sequenceUpdateHandler)
})

onUnmounted(() => {
  // 清理事件处理器，防止内存泄漏
  if (sequenceUpdateHandler) {
    wsClient.off('sequence.update', sequenceUpdateHandler)
    sequenceUpdateHandler = null
  }
})

async function fetchSequences() {
  try {
    const res = await fetch('/api/sequences')
    if (!res.ok) throw new Error('Failed to fetch')
    sequences.value = await res.json()
  } catch (e) {
    console.error('Failed to fetch sequences:', e)
  }
}

function selectSequence(seq) {
  selectedSequence.value = seq
  loadSequencePreview(seq.file)
}

async function loadSequencePreview(file) {
  try {
    // 使用相对于项目根目录的路径获取文件
    const res = await fetch(`/${file}`)
    if (!res.ok) throw new Error('Failed to load')
    const data = await res.json()
    sequencePreview.value = data.timeline?.slice(0, 5) || []
  } catch (e) {
    console.error('Failed to load sequence preview:', e)
    sequencePreview.value = []
  }
}

function runSequence() {
  if (isRunning.value || !selectedSequence.value) return
  
  hardware.setSequenceRunning(true)
  wsClient.send('sequence.run', { file: selectedSequence.value.file })
}

function stopSequence() {
  wsClient.send('emergency_stop')
  hardware.setSequenceRunning(false)
}

function emergencyStop() {
  wsClient.send('emergency_stop')
  hardware.setSequenceRunning(false)
}

function formatSize(bytes) {
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB'
  return (bytes / (1024 * 1024)).toFixed(1) + ' MB'
}
</script>

<style scoped>
.sequence-view {
  padding: 20px;
}

.page-title {
  margin: 0 0 20px 0;
  font-size: 24px;
  font-weight: 600;
  color: #e0e6ed;
}

.control-grid {
  display: grid;
  grid-template-columns: 350px 1fr 300px;
  gap: 20px;
}

@media (max-width: 1200px) {
  .control-grid {
    grid-template-columns: 1fr;
  }
}

.list-card, .detail-card, .status-card {
  background: linear-gradient(135deg, #1a2332 0%, #0f1419 100%);
  border-radius: 12px;
  padding: 20px;
  border: 1px solid #2a3441;
}

.list-card h3, .detail-card h3, .status-card h3 {
  margin: 0 0 15px 0;
  font-size: 16px;
  font-weight: 600;
  color: #e0e6ed;
  padding-bottom: 10px;
  border-bottom: 1px solid #2a3441;
}

/* 序列列表 */
.sequence-list {
  max-height: 300px;
  overflow-y: auto;
  margin-bottom: 15px;
}

.sequence-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px;
  background: #0a0e17;
  border-radius: 8px;
  margin-bottom: 8px;
  cursor: pointer;
  transition: all 0.2s;
  border: 1px solid transparent;
}

.sequence-item:hover {
  background: #1a2332;
}

.sequence-item.selected {
  border-color: #00d4ff;
  background: #0a1f2e;
}

.sequence-item.running {
  border-color: #00d4aa;
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.8; }
}

.seq-info {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.seq-name {
  font-weight: 500;
  color: #e0e6ed;
}

.seq-size {
  font-size: 12px;
  color: #8899a6;
}

.running-badge {
  padding: 2px 8px;
  background: #00d4aa;
  color: #0a0e17;
  border-radius: 4px;
  font-size: 11px;
  font-weight: 600;
}

.list-empty {
  text-align: center;
  padding: 40px;
  color: #8899a6;
}

.btn-refresh {
  width: 100%;
  padding: 10px;
  background: #2a3441;
  border: none;
  border-radius: 8px;
  color: #e0e6ed;
  font-size: 14px;
  cursor: pointer;
  transition: background 0.2s;
}

.btn-refresh:hover {
  background: #3a4451;
}

/* 详情 */
.sequence-detail {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.detail-row {
  display: flex;
  justify-content: space-between;
  padding: 10px 0;
  border-bottom: 1px solid #1a2332;
}

.detail-label {
  color: #8899a6;
  font-size: 14px;
}

.detail-value {
  color: #e0e6ed;
  font-weight: 500;
}

.detail-value.file-path {
  font-size: 12px;
  font-family: 'Consolas', monospace;
  color: #8899a6;
  max-width: 300px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.detail-empty {
  text-align: center;
  padding: 40px;
  color: #8899a6;
}

/* 预览 */
.preview-section h4 {
  margin: 10px 0;
  font-size: 14px;
  color: #8899a6;
}

.timeline {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.timeline-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px;
  background: #0a0e17;
  border-radius: 4px;
}

.time {
  font-size: 12px;
  color: #00d4ff;
  font-family: 'Consolas', monospace;
  min-width: 50px;
}

.point-data {
  display: flex;
  gap: 5px;
  flex-wrap: wrap;
}

.tag {
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 11px;
}

.tag.car { background: #1a3a5c; color: #00d4ff; }
.tag.gimbal { background: #1a5c3a; color: #00d4aa; }
.tag.lift { background: #5c3a1a; color: #ffaa00; }

/* 操作区 */
.action-section {
  margin-top: 10px;
}

.btn-run {
  width: 100%;
  padding: 15px;
  background: linear-gradient(135deg, #00d4aa, #00aa88);
  border: none;
  border-radius: 8px;
  color: #fff;
  font-size: 16px;
  font-weight: 500;
  cursor: pointer;
  transition: opacity 0.2s;
}

.btn-run:hover:not(:disabled) {
  opacity: 0.9;
}

.btn-run:disabled {
  background: #2a3441;
  cursor: not-allowed;
}

/* 状态 */
.status-display {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.status-indicator {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 15px;
  background: #0a0e17;
  border-radius: 8px;
}

.indicator-light {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  background: #8899a6;
  transition: all 0.3s;
}

.status-indicator.running .indicator-light {
  background: #00d4aa;
  box-shadow: 0 0 8px #00d4aa;
  animation: blink 1s infinite;
}

@keyframes blink {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

.indicator-text {
  font-weight: 500;
  color: #e0e6ed;
}

.progress-section {
  text-align: center;
}

.progress-bar {
  height: 8px;
  background: #0a0e17;
  border-radius: 4px;
  overflow: hidden;
  margin-bottom: 10px;
}

.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, #00d4aa, #00aa88);
  transition: width 0.3s;
}

.progress-fill.indeterminate {
  width: 30%;
  animation: slide 1s infinite linear;
}

@keyframes slide {
  0% { transform: translateX(-100%); }
  100% { transform: translateX(400%); }
}

.progress-text {
  color: #8899a6;
  font-size: 14px;
  margin: 0;
}

.action-buttons {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.btn-stop, .btn-emergency {
  padding: 15px;
  border: none;
  border-radius: 8px;
  font-size: 16px;
  font-weight: 500;
  cursor: pointer;
  transition: opacity 0.2s;
}

.btn-stop {
  background: linear-gradient(135deg, #ffaa00, #ff8800);
  color: #fff;
}

.btn-stop:hover:not(:disabled) {
  opacity: 0.9;
}

.btn-stop:disabled {
  background: #2a3441;
  cursor: not-allowed;
}

.btn-emergency {
  background: linear-gradient(135deg, #ff4444, #cc0000);
  color: #fff;
}

.btn-emergency:hover {
  opacity: 0.9;
}
</style>
