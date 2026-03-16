<template>
  <div class="card log">
    <div class="card-header">
      <div class="card-title">
        <div class="card-icon">📜</div>
        System Logs
      </div>
      <button class="btn-clear" @click="hardware.clearLogs">Clear</button>
    </div>
    
    <div class="log-tabs">
      <button 
        class="log-tab" 
        :class="{ active: activeTab === 'realtime' }"
        @click="activeTab = 'realtime'"
      >
        Real-time
      </button>
      <button 
        class="log-tab" 
        :class="{ active: activeTab === 'files' }"
        @click="activeTab = 'files'"
      >
        Files
      </button>
    </div>
    
    <!-- Real-time Logs -->
    <div v-if="activeTab === 'realtime'" class="log-content" ref="logContainer">
      <div 
        v-for="(log, i) in hardware.logs" 
        :key="i"
        class="log-line"
        :class="log.level"
      >
        <span class="log-time">{{ log.time }}</span>
        <span class="log-message">{{ log.message }}</span>
      </div>
    </div>
    
    <!-- File Logs -->
    <div v-else class="log-content">
      <select v-model="selectedFile" @change="loadLogFile" class="file-select">
        <option value="">Select log file...</option>
        <option v-for="file in logFiles" :key="file.path" :value="file.path">
          {{ file.session }} / {{ file.module }} / {{ file.file }}
        </option>
      </select>
      <div class="file-content">
        <div v-for="(line, i) in fileContent" :key="i" class="log-line">
          {{ line }}
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, watch, nextTick, onMounted, onUnmounted } from 'vue'
import { useHardwareStore } from '../stores/hardware'

const hardware = useHardwareStore()
const activeTab = ref('realtime')
const logContainer = ref(null)
const logFiles = ref([])
const selectedFile = ref('')
const fileContent = ref([])

// 保存定时器引用以便清理
let fetchInterval = null

// Auto-scroll to bottom
watch(() => hardware.logs.length, () => {
  if (activeTab.value === 'realtime') {
    nextTick(() => {
      if (logContainer.value) {
        logContainer.value.scrollTop = logContainer.value.scrollHeight
      }
    })
  }
})

onMounted(() => {
  fetchLogFiles()
  fetchInterval = setInterval(fetchLogFiles, 10000)
})

onUnmounted(() => {
  // 清理定时器，防止内存泄漏
  if (fetchInterval) {
    clearInterval(fetchInterval)
    fetchInterval = null
  }
})

async function fetchLogFiles() {
  try {
    const res = await fetch('/api/logs')
    logFiles.value = await res.json()
  } catch (e) {
    console.error('Failed to fetch log files:', e)
  }
}

async function loadLogFile() {
  if (!selectedFile.value) {
    fileContent.value = []
    return
  }
  
  try {
    const res = await fetch(`/api/logs/${selectedFile.value}?lines=100`)
    const data = await res.json()
    fileContent.value = data.content
  } catch (e) {
    fileContent.value = ['Error loading log file']
  }
}
</script>

<style scoped>
.card {
  background: linear-gradient(135deg, #1a2332 0%, #0f1419 100%);
  border-radius: 12px;
  padding: 20px;
  border: 1px solid #2a3441;
  grid-column: 1 / -1;
  max-height: 400px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 15px;
  padding-bottom: 15px;
  border-bottom: 1px solid #2a3441;
}

.card-title {
  font-size: 18px;
  font-weight: 600;
  display: flex;
  align-items: center;
  gap: 10px;
}

.card-icon {
  width: 36px;
  height: 36px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
  background: linear-gradient(135deg, #ff6b35, #f7931e);
}

.btn-clear {
  padding: 6px 12px;
  background: #2a3441;
  border: none;
  border-radius: 4px;
  color: #e0e6ed;
  font-size: 12px;
  cursor: pointer;
}

.btn-clear:hover {
  background: #3a4451;
}

.log-tabs {
  display: flex;
  gap: 10px;
  margin-bottom: 15px;
}

.log-tab {
  padding: 8px 16px;
  background: transparent;
  border: none;
  color: #8899a6;
  cursor: pointer;
  border-radius: 4px;
  transition: all 0.2s;
}

.log-tab:hover, .log-tab.active {
  background: #2a3441;
  color: #e0e6ed;
}

.log-content {
  background: #0a0e17;
  border-radius: 8px;
  padding: 15px;
  font-family: 'Consolas', monospace;
  font-size: 12px;
  height: 250px;
  overflow-y: auto;
  border: 1px solid #2a3441;
}

.log-line {
  margin-bottom: 4px;
  display: flex;
  gap: 10px;
}

.log-time {
  color: #8899a6;
  flex-shrink: 0;
}

.log-message {
  word-break: break-all;
}

.log-line.error { color: #ff4444; }
.log-line.warn { color: #ffaa00; }
.log-line.info { color: #00d4ff; }

.file-select {
  width: 100%;
  padding: 8px;
  background: #2a3441;
  border: none;
  border-radius: 4px;
  color: #e0e6ed;
  margin-bottom: 10px;
}

.file-content {
  height: 200px;
  overflow-y: auto;
}
</style>
