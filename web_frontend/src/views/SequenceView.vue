<template>
  <div class="sequence-view">
    <h1 class="page-title">序列执行</h1>
    
    <div class="control-grid">
      <!-- 序列列表 -->
      <div class="card">
        <div class="card-header">
          <h3>可用序列</h3>
        </div>
        <div class="card-body">
          <div v-if="sequences.length === 0" class="empty-state">
            暂无序列文件
          </div>
          <div v-else class="sequence-list">
            <div 
              v-for="seq in sequences" 
              :key="seq.file"
              class="sequence-item"
              :class="{ active: selectedSequence?.file === seq.file }"
              @click="selectSequence(seq)"
            >
              <span class="seq-name">{{ seq.name }}</span>
              <span v-if="isRunning && selectedSequence?.file === seq.file" class="seq-status">
                运行中
              </span>
            </div>
          </div>
        </div>
      </div>

      <!-- 序列详情 -->
      <div class="card">
        <div class="card-header">
          <h3>序列详情</h3>
        </div>
        <div class="card-body">
          <div v-if="!selectedSequence" class="empty-state">
            请选择序列
          </div>
          <div v-else>
            <div class="info-row">
              <span class="info-label">文件名</span>
              <span class="info-value">{{ selectedSequence.file }}</span>
            </div>
            <div class="info-row">
              <span class="info-label">步骤数</span>
              <span class="info-value">{{ selectedSequence.steps }} 步</span>
            </div>
            <div class="info-row">
              <span class="info-label">预计时长</span>
              <span class="info-value">{{ selectedSequence.duration }} 秒</span>
            </div>
            <button 
              class="btn-primary"
              :disabled="isRunning"
              @click="runSequence"
            >
              {{ isRunning ? '运行中...' : '执行序列' }}
            </button>
          </div>
        </div>
      </div>

      <!-- 执行状态 -->
      <div class="card">
        <div class="card-header">
          <h3>执行状态</h3>
        </div>
        <div class="card-body">
          <div class="status-display">
            <div class="status-indicator" :class="{ running: isRunning }">
              <span class="indicator-dot"></span>
              <span class="indicator-text">
                {{ isRunning ? '序列运行中' : '系统空闲' }}
              </span>
            </div>
            <div v-if="progress > 0" class="progress-bar">
              <div class="progress-fill" :style="{ width: progress + '%' }"></div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useHardwareStore } from '../stores/hardware'
import wsClient from '../utils/websocket'

const hardware = useHardwareStore()

const sequences = ref([])
const selectedSequence = ref(null)
const isRunning = ref(false)
const progress = ref(0)

let sequenceUpdateHandler = null

async function fetchSequences() {
  try {
    const response = await fetch('/api/sequences')
    sequences.value = await response.json()
  } catch (e) {
    console.error('Failed to fetch sequences:', e)
  }
}

function selectSequence(seq) {
  selectedSequence.value = seq
}

function runSequence() {
  if (!selectedSequence.value || isRunning.value) return
  
  wsClient.send('sequence.run', { file: selectedSequence.value.file })
  isRunning.value = true
  progress.value = 0
}

onMounted(() => {
  fetchSequences()
  
  sequenceUpdateHandler = (data) => {
    if (data.status === 'progress') {
      progress.value = data.progress
    } else if (data.status === 'completed') {
      isRunning.value = false
      progress.value = 100
      hardware.addLog('Sequence completed', 'info')
    } else if (data.status === 'error') {
      isRunning.value = false
      hardware.addLog(`Sequence error: ${data.error}`, 'error')
    }
  }
  
  wsClient.on('sequence.update', sequenceUpdateHandler)
})

onUnmounted(() => {
  if (sequenceUpdateHandler) {
    wsClient.off('sequence.update', sequenceUpdateHandler)
  }
})
</script>

<style scoped>
.sequence-view {
  max-width: 1200px;
  margin: 0 auto;
}

.page-title {
  font-size: 20px;
  font-weight: 600;
  color: #2c3e50;
  margin-bottom: 20px;
}

.control-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 16px;
}

.card {
  background: #fff;
  border-radius: 6px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.1);
  border: 1px solid #e0e0e0;
}

.card-header {
  padding: 12px 16px;
  border-bottom: 1px solid #eee;
}

.card-header h3 {
  font-size: 14px;
  font-weight: 600;
  color: #555;
}

.card-body {
  padding: 16px;
}

.empty-state {
  padding: 32px;
  text-align: center;
  color: #999;
  font-size: 13px;
}

.sequence-list {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.sequence-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 12px;
  border-radius: 4px;
  cursor: pointer;
  transition: background 0.2s;
}

.sequence-item:hover {
  background: #f8f9fa;
}

.sequence-item.active {
  background: #e3f2fd;
}

.seq-name {
  font-size: 13px;
  color: #333;
}

.seq-status {
  font-size: 11px;
  color: #3498db;
  font-weight: 500;
}

.info-row {
  display: flex;
  justify-content: space-between;
  padding: 8px 0;
  border-bottom: 1px solid #eee;
}

.info-row:last-of-type {
  border-bottom: none;
  margin-bottom: 16px;
}

.info-label {
  font-size: 12px;
  color: #666;
}

.info-value {
  font-size: 13px;
  color: #333;
  font-family: 'Consolas', monospace;
}

.btn-primary {
  width: 100%;
  padding: 10px;
  background: #3498db;
  color: #fff;
  font-size: 13px;
}

.btn-primary:hover:not(:disabled) {
  background: #2980b9;
}

.btn-primary:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.status-display {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.status-indicator {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px;
  background: #f8f9fa;
  border-radius: 4px;
}

.indicator-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: #95a5a6;
}

.status-indicator.running .indicator-dot {
  background: #27ae60;
  animation: pulse 1s infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

.indicator-text {
  font-size: 13px;
  color: #666;
}

.status-indicator.running .indicator-text {
  color: #27ae60;
  font-weight: 500;
}

.progress-bar {
  height: 6px;
  background: #eee;
  border-radius: 3px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: #27ae60;
  transition: width 0.3s;
}
</style>
