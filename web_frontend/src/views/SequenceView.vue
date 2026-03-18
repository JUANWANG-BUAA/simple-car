<template>
  <div class="sequence-view">
    <h1 class="page-title">序列执行</h1>
    
    <div class="control-grid">
      <!-- 序列列表 -->
      <div class="card">
        <div class="card-header">
          <h3>可用序列</h3>
          <router-link to="/sequence-editor" class="btn-small">📝 编辑序列</router-link>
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
              :class="{ active: hardware.selectedSequenceFile === seq.file }"
              @click="selectSequence(seq)"
            >
              <span class="seq-name">{{ seq.name }}</span>
              <span v-if="hardware.sequenceRunning && hardware.selectedSequenceFile === seq.file" class="seq-status">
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
            <div class="button-group">
              <button 
                class="btn-primary"
                :disabled="hardware.sequenceRunning"
                @click="runSequence"
              >
                {{ hardware.sequenceRunning ? '运行中...' : '执行序列' }}
              </button>
              <button 
                v-if="hardware.sequenceRunning"
                class="btn-danger"
                @click="stopSequence"
              >
                停止序列
              </button>
            </div>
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
            <div class="status-indicator" :class="{ running: hardware.sequenceRunning }">
              <span class="indicator-dot"></span>
              <span class="indicator-text">
                {{ statusText }}
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'
import { useHardwareStore } from '../stores/hardware'
import wsClient from '../utils/websocket'

const hardware = useHardwareStore()

const sequences = ref([])

// 根据 store 中保存的文件名找到对应的序列对象
const selectedSequence = computed(() => {
  if (!hardware.selectedSequenceFile) return null
  return sequences.value.find(s => s.file === hardware.selectedSequenceFile) || null
})

// 计算状态文本
const statusText = computed(() => {
  if (!hardware.sequenceRunning) {
    return '系统空闲'
  }
  return '序列运行中'
})

async function fetchSequences() {
  try {
    const response = await fetch('/api/sequences')
    sequences.value = await response.json()
  } catch (e) {
    console.error('Failed to fetch sequences:', e)
  }
}

function selectSequence(seq) {
  hardware.setSelectedSequenceFile(seq.file)
}

function runSequence() {
  if (!selectedSequence.value || hardware.sequenceRunning) return
  
  wsClient.send('sequence.run', { file: selectedSequence.value.file })
  hardware.setSequenceRunning(true)
}

function stopSequence() {
  wsClient.send('sequence.stop')
}

let sequenceUpdateHandler = null
let statusInterval = null

onMounted(() => {
  fetchSequences()
  
  // 检查当前序列状态
  wsClient.send('sequence.status')
  
  sequenceUpdateHandler = (data) => {
    // 处理 sequence.status.result 的响应
    if (data.running !== undefined) {
      hardware.setSequenceRunning(data.running)
      return
    }
    
    // 处理序列完成/停止/错误消息
    if (data.status === 'completed') {
      hardware.setSequenceRunning(false)
      hardware.addLog('Sequence completed', 'info')
    } else if (data.status === 'stopped') {
      hardware.setSequenceRunning(false)
      hardware.addLog('Sequence stopped by user', 'warning')
    } else if (data.status === 'error') {
      hardware.setSequenceRunning(false)
      hardware.addLog(`Sequence error: ${data.error}`, 'error')
    }
  }
  
  wsClient.on('sequence.update', sequenceUpdateHandler)
  
  // 定期轮询序列状态（页面切换后恢复状态）
  statusInterval = setInterval(() => {
    wsClient.send('sequence.status')
  }, 1000)
})

onUnmounted(() => {
  if (sequenceUpdateHandler) {
    wsClient.off('sequence.update', sequenceUpdateHandler)
  }
  if (statusInterval) {
    clearInterval(statusInterval)
  }
})
</script>

<style scoped>
.sequence-view {
  max-width: 1200px;
  margin: 0 auto;
}

.page-title {
  font-size: 24px;
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: 24px;
  position: relative;
  padding-left: 16px;
}

.page-title::before {
  content: '';
  position: absolute;
  left: 0;
  top: 50%;
  transform: translateY(-50%);
  width: 4px;
  height: 24px;
  background: linear-gradient(180deg, #6366f1 0%, #8b5cf6 100%);
  border-radius: 2px;
}

.control-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 20px;
}

.card {
  background: var(--bg-card);
  border-radius: var(--border-radius);
  box-shadow: var(--shadow-sm);
  border: 1px solid var(--border-color);
  transition: all var(--transition-normal);
}

.card:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-md);
}

.card-header {
  padding: 16px 20px;
  border-bottom: 1px solid var(--border-color);
  background: linear-gradient(180deg, #fafbfc 0%, #f8fafc 100%);
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-header h3 {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-secondary);
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.btn-small {
  padding: 6px 12px;
  font-size: 12px;
  font-weight: 500;
  border-radius: 6px;
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
  color: #fff;
  text-decoration: none;
  transition: all 0.2s;
}

.btn-small:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(99, 102, 241, 0.4);
}

.card-body {
  padding: 20px;
}

.empty-state {
  padding: 40px;
  text-align: center;
  color: var(--text-muted);
  font-size: 13px;
}

.sequence-list {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.sequence-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 14px 16px;
  border-radius: 10px;
  cursor: pointer;
  transition: all var(--transition-fast);
  border: 1px solid transparent;
}

.sequence-item:hover {
  background: var(--bg-hover);
  border-color: var(--border-color);
}

.sequence-item.active {
  background: linear-gradient(135deg, #eef2ff 0%, #e0e7ff 100%);
  border-color: #a5b4fc;
}

.seq-name {
  font-size: 13px;
  color: var(--text-primary);
  font-weight: 500;
}

.seq-status {
  font-size: 11px;
  color: var(--primary-color);
  font-weight: 600;
  padding: 4px 10px;
  background: var(--info-bg);
  border-radius: 20px;
}

.info-row {
  display: flex;
  justify-content: space-between;
  padding: 12px 0;
  border-bottom: 1px solid var(--border-color);
}

.info-row:last-of-type {
  border-bottom: none;
  margin-bottom: 20px;
}

.info-label {
  font-size: 13px;
  color: var(--text-muted);
  font-weight: 500;
}

.info-value {
  font-size: 14px;
  color: var(--text-primary);
  font-family: 'Consolas', monospace;
  font-weight: 600;
}

.btn-primary {
  width: 100%;
  padding: 14px;
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
  color: #fff;
  font-size: 14px;
  font-weight: 600;
  border-radius: 10px;
  box-shadow: 0 4px 12px rgba(99, 102, 241, 0.3);
}

.btn-primary:hover:not(:disabled) {
  background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%);
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(99, 102, 241, 0.4);
}

.btn-primary:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.button-group {
  display: flex;
  gap: 10px;
}

.button-group .btn-primary {
  flex: 1;
}

.btn-danger {
  padding: 14px 20px;
  background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
  color: #fff;
  font-size: 14px;
  font-weight: 600;
  border-radius: 10px;
  box-shadow: 0 4px 12px rgba(239, 68, 68, 0.3);
  border: none;
  cursor: pointer;
  transition: all 0.2s ease;
}

.btn-danger:hover {
  background: linear-gradient(135deg, #dc2626 0%, #b91c1c 100%);
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(239, 68, 68, 0.4);
}

.status-display {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.status-indicator {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 16px;
  background: var(--bg-primary);
  border-radius: 12px;
  border: 1px solid var(--border-color);
}

.indicator-dot {
  width: 14px;
  height: 14px;
  border-radius: 50%;
  background: #94a3b8;
  transition: all var(--transition-normal);
}

.status-indicator.running .indicator-dot {
  background: var(--success-color);
  box-shadow: 0 0 15px rgba(16, 185, 129, 0.6);
  animation: pulse 1.5s ease-in-out infinite;
}

@keyframes pulse {
  0%, 100% {
    transform: scale(1);
    box-shadow: 0 0 15px rgba(16, 185, 129, 0.6);
  }
  50% {
    transform: scale(1.2);
    box-shadow: 0 0 25px rgba(16, 185, 129, 0.8);
  }
}

.indicator-text {
  font-size: 14px;
  color: var(--text-secondary);
  font-weight: 500;
}

.status-indicator.running .indicator-text {
  color: var(--success-color);
  font-weight: 600;
}
</style>
