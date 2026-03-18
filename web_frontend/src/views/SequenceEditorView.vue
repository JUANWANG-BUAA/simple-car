<template>
  <div class="sequence-editor">
    <h1 class="page-title">序列编辑器</h1>
    
    <div class="editor-grid">
      <!-- 左侧：序列列表和基础信息 -->
      <div class="left-panel">
        <div class="card">
          <div class="card-header">
            <h3>序列列表</h3>
            <button class="btn-small" @click="createNewSequence">+ 新建</button>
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
                :class="{ active: selectedFile === seq.file }"
                @click="loadSequence(seq)"
              >
                <span class="seq-name">{{ seq.name }}</span>
              </div>
            </div>
          </div>
        </div>

        <!-- 基础信息 -->
        <div class="card" v-if="sequenceData">
          <div class="card-header">
            <h3>基础信息</h3>
          </div>
          <div class="card-body">
            <div class="form-group">
              <label>序列名称</label>
              <input v-model="sequenceData.name" type="text" placeholder="输入序列名称">
            </div>
            <div class="form-group">
              <label>描述</label>
              <textarea v-model="sequenceData.description" rows="2" placeholder="输入描述"></textarea>
            </div>
            <div class="form-group">
              <label>文件名</label>
              <input v-model="fileName" type="text" placeholder="seq_xxx.json">
            </div>
          </div>
        </div>
      </div>

      <!-- 右侧：时间线编辑 -->
      <div class="right-panel" v-if="sequenceData">
        <div class="card">
          <div class="card-header">
            <h3>时间线 ({{ sequenceData.timeline.length }} 个关键点)</h3>
            <button class="btn-small btn-primary" @click="addPoint">+ 添加关键点</button>
          </div>
          <div class="card-body">
            <div v-if="sequenceData.timeline.length === 0" class="empty-state">
              点击"添加关键点"开始创建序列
            </div>
            <div v-else class="timeline">
              <div 
                v-for="(point, index) in sequenceData.timeline" 
                :key="index"
                class="timeline-point"
              >
                <div class="point-header">
                  <span class="point-time">t = {{ point.time }}s</span>
                  <button class="btn-icon" @click="removePoint(index)" title="删除">×</button>
                </div>
                
                <div class="point-body">
                  <!-- 车辆控制 -->
                  <div class="control-group">
                    <div class="group-title">🚗 车辆</div>
                    <div class="control-row">
                      <div class="control-item">
                        <label>速度 (m/s)</label>
                        <input 
                          v-model.number="point.car.speed" 
                          type="number" 
                          step="0.1"
                          min="0"
                          max="1"
                        >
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
                        >
                      </div>
                    </div>
                  </div>

                  <!-- 云台控制 -->
                  <div class="control-group">
                    <div class="group-title">🎥 云台</div>
                    <div class="control-row">
                      <div class="control-item">
                        <label>Yaw (°)</label>
                        <input 
                          v-model.number="point.gimbal.yaw" 
                          type="number" 
                          step="1"
                          min="-22"
                          max="22"
                        >
                      </div>
                      <div class="control-item">
                        <label>Pitch (°)</label>
                        <input 
                          v-model.number="point.gimbal.pitch" 
                          type="number" 
                          step="1"
                          min="-15"
                          max="22"
                        >
                      </div>
                      <div class="control-item">
                        <label>Roll (°)</label>
                        <input 
                          v-model.number="point.gimbal.roll" 
                          type="number" 
                          step="1"
                          min="-15"
                          max="15"
                        >
                      </div>
                    </div>
                  </div>

                  <!-- 升降控制 -->
                  <div class="control-group">
                    <div class="group-title">⬆️ 升降高度</div>
                    <div class="control-row">
                      <div class="control-item wide">
                        <label>高度 (mm)</label>
                        <input 
                          v-model.number="point.gimbal.height" 
                          type="number" 
                          step="10"
                          min="0"
                          max="1000"
                        >
                        <span class="hint">0-1000mm</span>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 操作按钮 -->
        <div class="action-bar">
          <button class="btn-secondary" @click="previewJSON">预览 JSON</button>
          <button class="btn-primary" @click="saveSequence">💾 保存序列</button>
        </div>
      </div>

      <!-- 空状态 -->
      <div class="right-panel empty" v-else>
        <div class="empty-large">
          <div class="empty-icon">📝</div>
          <p>选择左侧序列或点击"新建"开始编辑</p>
        </div>
      </div>
    </div>

    <!-- JSON 预览弹窗 -->
    <div v-if="showPreview" class="modal-overlay" @click="showPreview = false">
      <div class="modal" @click.stop>
        <div class="modal-header">
          <h3>JSON 预览</h3>
          <button class="btn-icon" @click="showPreview = false">×</button>
        </div>
        <div class="modal-body">
          <pre class="json-preview">{{ previewContent }}</pre>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'

const sequences = ref([])
const selectedFile = ref(null)
const sequenceData = ref(null)
const fileName = ref('')
const showPreview = ref(false)
const previewContent = ref('')

// 默认空序列模板
const defaultSequence = {
  name: '新序列',
  description: '',
  timeline: []
}

// 默认时间点模板
const defaultPoint = {
  time: 0,
  car: { speed: 0, direction: 'forward', steering: 0 },
  gimbal: { yaw: 0, pitch: 0, roll: 0, height: 0 }
}

async function fetchSequences() {
  try {
    const response = await fetch('/api/sequences')
    sequences.value = await response.json()
  } catch (e) {
    console.error('Failed to fetch sequences:', e)
  }
}

function createNewSequence() {
  sequenceData.value = JSON.parse(JSON.stringify(defaultSequence))
  fileName.value = `seq_${Date.now()}.json`
  selectedFile.value = null
}

function loadSequence(seq) {
  selectedFile.value = seq.file
  fetch(`/api/sequence?file=${encodeURIComponent(seq.file)}`)
    .then(r => r.json())
    .then(data => {
      sequenceData.value = data
      fileName.value = seq.file
    })
    .catch(e => {
      console.error('Failed to load sequence:', e)
      alert('加载序列失败')
    })
}

function addPoint() {
  const newPoint = JSON.parse(JSON.stringify(defaultPoint))
  
  // 自动计算时间
  if (sequenceData.value.timeline.length > 0) {
    const lastPoint = sequenceData.value.timeline[sequenceData.value.timeline.length - 1]
    newPoint.time = lastPoint.time + 5
    // 复制上一个点的值作为默认值
    newPoint.car = { ...lastPoint.car }
    newPoint.gimbal = { ...lastPoint.gimbal }
  } else {
    newPoint.time = 0
  }
  
  sequenceData.value.timeline.push(newPoint)
  // 按时间排序
  sequenceData.value.timeline.sort((a, b) => a.time - b.time)
}

function removePoint(index) {
  if (confirm('确定删除这个关键点吗？')) {
    sequenceData.value.timeline.splice(index, 1)
  }
}

function previewJSON() {
  previewContent.value = JSON.stringify(sequenceData.value, null, 2)
  showPreview.value = true
}

async function saveSequence() {
  // 验证
  if (!sequenceData.value.name.trim()) {
    alert('请输入序列名称')
    return
  }
  if (!fileName.value.trim()) {
    alert('请输入文件名')
    return
  }
  if (sequenceData.value.timeline.length === 0) {
    alert('至少需要添加一个关键点')
    return
  }
  
  // 确保文件名以 .json 结尾
  let finalFileName = fileName.value
  if (!finalFileName.endsWith('.json')) {
    finalFileName += '.json'
  }
  
  try {
    const response = await fetch('/api/sequences/save', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        file: finalFileName,
        data: sequenceData.value
      })
    })
    
    const result = await response.json()
    if (result.success) {
      alert('保存成功！')
      fetchSequences()
      selectedFile.value = finalFileName
    } else {
      alert('保存失败: ' + result.message)
    }
  } catch (e) {
    console.error('Failed to save sequence:', e)
    alert('保存失败')
  }
}

onMounted(() => {
  fetchSequences()
})
</script>

<style scoped>
.sequence-editor {
  max-width: 1400px;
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

.editor-grid {
  display: grid;
  grid-template-columns: 280px 1fr;
  gap: 20px;
}

.left-panel {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.right-panel {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.right-panel.empty {
  min-height: 500px;
}

.card {
  background: var(--bg-card);
  border-radius: var(--border-radius);
  box-shadow: var(--shadow-sm);
  border: 1px solid var(--border-color);
}

.card-header {
  padding: 14px 16px;
  border-bottom: 1px solid var(--border-color);
  background: linear-gradient(180deg, #fafbfc 0%, #f8fafc 100%);
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-header h3 {
  font-size: 13px;
  font-weight: 600;
  color: var(--text-secondary);
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.card-body {
  padding: 16px;
}

.btn-small {
  padding: 6px 12px;
  font-size: 12px;
  font-weight: 600;
  border-radius: 6px;
  border: 1px solid var(--border-color);
  background: var(--bg-primary);
  color: var(--text-secondary);
  cursor: pointer;
  transition: all 0.2s;
}

.btn-small:hover {
  background: var(--bg-hover);
  border-color: var(--primary-color);
  color: var(--primary-color);
}

.btn-small.btn-primary {
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
  color: #fff;
  border: none;
}

.empty-state {
  padding: 30px;
  text-align: center;
  color: var(--text-muted);
  font-size: 13px;
}

.empty-large {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  color: var(--text-muted);
}

.empty-icon {
  font-size: 48px;
  margin-bottom: 16px;
}

.sequence-list {
  display: flex;
  flex-direction: column;
  gap: 4px;
  max-height: 300px;
  overflow-y: auto;
}

.sequence-item {
  padding: 10px 12px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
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

.form-group {
  margin-bottom: 12px;
}

.form-group:last-child {
  margin-bottom: 0;
}

.form-group label {
  display: block;
  font-size: 12px;
  font-weight: 500;
  color: var(--text-muted);
  margin-bottom: 6px;
}

.form-group input,
.form-group textarea {
  width: 100%;
  padding: 8px 12px;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  font-size: 13px;
  background: var(--bg-primary);
  color: var(--text-primary);
  transition: all 0.2s;
}

.form-group input:focus,
.form-group textarea:focus {
  outline: none;
  border-color: var(--primary-color);
  box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.1);
}

.timeline {
  display: flex;
  flex-direction: column;
  gap: 12px;
  max-height: 600px;
  overflow-y: auto;
  padding-right: 8px;
}

.timeline-point {
  border: 1px solid var(--border-color);
  border-radius: 12px;
  overflow: hidden;
  background: var(--bg-primary);
}

.point-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  background: linear-gradient(180deg, #f8fafc 0%, #f1f5f9 100%);
  border-bottom: 1px solid var(--border-color);
}

.point-time {
  font-size: 14px;
  font-weight: 600;
  color: var(--primary-color);
  font-family: 'Consolas', monospace;
}

.btn-icon {
  width: 24px;
  height: 24px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 6px;
  border: none;
  background: transparent;
  color: var(--text-muted);
  font-size: 18px;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-icon:hover {
  background: #fee2e2;
  color: #dc2626;
}

.point-body {
  padding: 16px;
}

.control-group {
  margin-bottom: 16px;
}

.control-group:last-child {
  margin-bottom: 0;
}

.group-title {
  font-size: 12px;
  font-weight: 600;
  color: var(--text-secondary);
  margin-bottom: 10px;
  padding-bottom: 6px;
  border-bottom: 1px dashed var(--border-color);
}

.control-row {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}

.control-item {
  flex: 1;
  min-width: 80px;
}

.control-item.wide {
  flex: 2;
  min-width: 200px;
}

.control-item label {
  display: block;
  font-size: 11px;
  color: var(--text-muted);
  margin-bottom: 4px;
}

.control-item input,
.control-item select {
  width: 100%;
  padding: 8px 10px;
  border: 1px solid var(--border-color);
  border-radius: 6px;
  font-size: 13px;
  background: var(--bg-card);
  color: var(--text-primary);
}

.control-item input:focus,
.control-item select:focus {
  outline: none;
  border-color: var(--primary-color);
}

.hint {
  font-size: 11px;
  color: var(--text-muted);
  margin-left: 8px;
}

.action-bar {
  display: flex;
  gap: 12px;
  justify-content: flex-end;
  padding: 16px;
  background: var(--bg-card);
  border-radius: var(--border-radius);
  border: 1px solid var(--border-color);
}

.btn-primary,
.btn-secondary {
  padding: 12px 24px;
  font-size: 14px;
  font-weight: 600;
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.2s;
  border: none;
}

.btn-primary {
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
  color: #fff;
  box-shadow: 0 4px 12px rgba(99, 102, 241, 0.3);
}

.btn-primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(99, 102, 241, 0.4);
}

.btn-secondary {
  background: var(--bg-primary);
  color: var(--text-secondary);
  border: 1px solid var(--border-color);
}

.btn-secondary:hover {
  background: var(--bg-hover);
  border-color: var(--primary-color);
  color: var(--primary-color);
}

/* 弹窗 */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal {
  background: var(--bg-card);
  border-radius: 16px;
  width: 90%;
  max-width: 600px;
  max-height: 80vh;
  display: flex;
  flex-direction: column;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
  border-bottom: 1px solid var(--border-color);
}

.modal-header h3 {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
}

.modal-body {
  padding: 20px;
  overflow: auto;
}

.json-preview {
  background: #1e293b;
  color: #e2e8f0;
  padding: 16px;
  border-radius: 8px;
  font-size: 13px;
  line-height: 1.6;
  overflow-x: auto;
  font-family: 'Consolas', 'Monaco', monospace;
}

/* 滚动条 */
.timeline::-webkit-scrollbar,
.sequence-list::-webkit-scrollbar {
  width: 6px;
}

.timeline::-webkit-scrollbar-track,
.sequence-list::-webkit-scrollbar-track {
  background: var(--bg-primary);
  border-radius: 3px;
}

.timeline::-webkit-scrollbar-thumb,
.sequence-list::-webkit-scrollbar-thumb {
  background: var(--border-color);
  border-radius: 3px;
}

.timeline::-webkit-scrollbar-thumb:hover,
.sequence-list::-webkit-scrollbar-thumb:hover {
  background: var(--text-muted);
}
</style>
