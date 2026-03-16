<template>
  <div class="card sequence">
    <div class="card-header">
      <div class="card-title">
        <div class="card-icon">📋</div>
        Sequence Executor
      </div>
      <span v-if="hardware.sequenceRunning" class="running-indicator">
        ● Running
      </span>
    </div>
    
    <div class="sequence-list">
      <div 
        v-for="seq in sequences" 
        :key="seq.file"
        class="sequence-item"
        :class="{ running: hardware.sequenceRunning && currentSequence === seq.file }"
        @click="runSequence(seq.file)"
      >
        {{ seq.name }}
      </div>
    </div>
    
    <div v-if="status" class="status-bar">
      {{ status }}
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useHardwareStore } from '../stores/hardware'
import wsClient from '../utils/websocket'

const hardware = useHardwareStore()
const sequences = ref([])
const currentSequence = ref('')
const status = ref('')

onMounted(() => {
  fetchSequences()
})

async function fetchSequences() {
  try {
    const res = await fetch('/api/sequences')
    sequences.value = await res.json()
  } catch (e) {
    console.error('Failed to fetch sequences:', e)
  }
}

function runSequence(file) {
  if (hardware.sequenceRunning) {
    alert('Sequence already running!')
    return
  }
  
  currentSequence.value = file
  hardware.setSequenceRunning(true)
  status.value = 'Running...'
  
  wsClient.send('sequence.run', { file })
  hardware.addLog(`Starting sequence: ${file}`, 'info')
}
</script>

<style scoped>
.card {
  background: linear-gradient(135deg, #1a2332 0%, #0f1419 100%);
  border-radius: 12px;
  padding: 20px;
  border: 1px solid #2a3441;
  grid-column: 1 / -1;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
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
  background: linear-gradient(135deg, #00ff88, #00cc6a);
}

.running-indicator {
  color: #00ff88;
  font-size: 14px;
  animation: pulse 1s infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

.sequence-list {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.sequence-item {
  background: #2a3441;
  padding: 12px 24px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
  border: 2px solid transparent;
  font-size: 14px;
}

.sequence-item:hover {
  border-color: #00d4ff;
  transform: translateY(-2px);
}

.sequence-item.running {
  background: linear-gradient(135deg, #00d4ff, #0099cc);
  color: #0a0e17;
  font-weight: 600;
}

.status-bar {
  margin-top: 15px;
  padding: 10px 15px;
  background: #0a0e17;
  border-radius: 6px;
  font-size: 14px;
  color: #00d4ff;
}
</style>
