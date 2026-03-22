<template>
  <div class="sensor-view">
    <!-- 顶部状态栏 -->
    <div class="status-header">
      <div class="mode-badge" :class="sensorStore.mode">
        <span class="mode-icon">{{ modeIcon }}</span>
        <span class="mode-text">{{ modeText }}</span>
      </div>
      
      <div class="status-info" :class="sensorStore.statusClass">
        <span class="status-dot"></span>
        <span class="status-text">{{ sensorStore.statusText }}</span>
      </div>
      
      <div class="node-count">
        <span class="count-value">{{ sensorStore.runningNodesCount }}/{{ sensorStore.totalNodesCount }}</span>
        <span class="count-label">节点运行中</span>
      </div>
      
      <div class="ros-stats" v-if="sensorStore.hasAnyRunning">
        <span class="ros-stat">
          <span class="stat-icon">🌐</span>
          <span class="stat-value">{{ sensorStore.runningRosNodesCount }}</span>
          <span class="stat-label">ROS节点</span>
        </span>
        <span class="ros-stat">
          <span class="stat-icon">📡</span>
          <span class="stat-value">{{ sensorStore.activeTopicsCount }}</span>
          <span class="stat-label">Topics</span>
        </span>
      </div>
    </div>

    <!-- 操作按钮区 -->
    <div class="action-bar">
      <button 
        class="btn btn-primary"
        @click="startSensors"
        :disabled="sensorStore.hasAnyRunning || sensorStore.loading"
      >
        <span class="btn-icon">▶️</span>
        打开传感器
      </button>
      
      <button 
        class="btn btn-danger"
        @click="stopSensors"
        :disabled="!sensorStore.hasAnyRunning || sensorStore.loading"
      >
        <span class="btn-icon">⏹️</span>
        关闭传感器
      </button>
      
      <div class="divider"></div>
      
      <button 
        class="btn btn-record"
        @click="startRecord"
        :disabled="!sensorStore.hasAnyRunning || sensorStore.isRecording || sensorStore.loading"
        :class="{ 'recording': sensorStore.isRecording }"
      >
        <span class="btn-icon">⏺️</span>
        {{ sensorStore.isRecording ? '录制中' : '开始录制' }}
      </button>
      
      <button 
        class="btn btn-secondary"
        @click="stopRecord"
        :disabled="!sensorStore.isRecording || sensorStore.loading"
      >
        <span class="btn-icon">⏹️</span>
        停止录制
      </button>
      
      <div class="divider"></div>
      
      <button 
        class="btn btn-replay"
        @click="startReplay"
        :disabled="sensorStore.hasAnyRunning || sensorStore.loading || sensorStore.bagFiles.length === 0"
        :class="{ 'replaying': sensorStore.isReplaying }"
      >
        <span class="btn-icon">▶️</span>
        {{ sensorStore.isReplaying ? '回放中' : '回放' }}
      </button>
      
      <button 
        class="btn btn-secondary"
        @click="stopReplay"
        :disabled="!sensorStore.isReplaying || sensorStore.loading"
      >
        <span class="btn-icon">⏹️</span>
        停止回放
      </button>
      
      <div class="spacer"></div>
      
      <button 
        class="btn btn-warning"
        @click="killAll"
        :disabled="sensorStore.loading"
      >
        <span class="btn-icon">💀</span>
        强制停止
      </button>
    </div>

    <!-- 主内容区 -->
    <div class="main-grid">
      <!-- 左侧：ROS图（节点和Topic树形结构） -->
      <div class="panel ros-graph-panel">
        <div class="panel-header">
          <h3>ROS计算图</h3>
          <div class="panel-tabs">
            <button 
              class="tab-btn" 
              :class="{ active: activeTab === 'nodes' }"
              @click="activeTab = 'nodes'"
            >
              节点 ({{ sensorStore.rosNodes.length }})
            </button>
            <button 
              class="tab-btn" 
              :class="{ active: activeTab === 'topics' }"
              @click="activeTab = 'topics'"
            >
              Topics ({{ sensorStore.rosTopics.length }})
            </button>
            <button 
              class="tab-btn" 
              :class="{ active: activeTab === 'processes' }"
              @click="activeTab = 'processes'"
            >
              进程
            </button>
          </div>
        </div>
        
        <div class="panel-content">
          <!-- ROS节点树 -->
          <div v-if="activeTab === 'nodes'" class="ros-tree">
            <div v-if="sensorStore.rosNodes.length === 0" class="empty-state">
              <span class="empty-icon">🌐</span>
              <span class="empty-text">暂无ROS节点</span>
              <span class="empty-hint">启动传感器后将自动发现节点</span>
            </div>
            <div v-else class="tree-list">
              <div 
                v-for="node in sensorStore.rosNodes" 
                :key="node.name"
                class="tree-item"
              >
                <div 
                  class="tree-header"
                  @click="sensorStore.toggleNodeExpand(node.name)"
                  :class="{ expanded: sensorStore.isNodeExpanded(node.name) }"
                >
                  <span class="tree-toggle">
                    {{ sensorStore.isNodeExpanded(node.name) ? '▼' : '▶' }}
                  </span>
                  <span class="tree-icon">🟢</span>
                  <span class="tree-name" :title="node.name">{{ node.name }}</span>
                  <span class="tree-badge" v-if="node.publishing.length">Pub:{{ node.publishing.length }}</span>
                  <span class="tree-badge sub" v-if="node.subscribing.length">Sub:{{ node.subscribing.length }}</span>
                </div>
                
                <div v-if="sensorStore.isNodeExpanded(node.name)" class="tree-children">
                  <!-- Publications -->
                  <div v-if="node.publishing.length" class="tree-section">
                    <div class="section-header">
                      <span class="section-icon">📤</span>
                      <span>发布 ({{ node.publishing.length }})</span>
                    </div>
                    <div 
                      v-for="(topic, idx) in node.publishing" 
                      :key="'pub-'+idx"
                      class="tree-leaf"
                    >
                      <span class="leaf-icon">📡</span>
                      <span class="leaf-name" :title="topic">{{ topic }}</span>
                    </div>
                  </div>
                  
                  <!-- Subscriptions -->
                  <div v-if="node.subscribing.length" class="tree-section">
                    <div class="section-header">
                      <span class="section-icon">📥</span>
                      <span>订阅 ({{ node.subscribing.length }})</span>
                    </div>
                    <div 
                      v-for="(topic, idx) in node.subscribing" 
                      :key="'sub-'+idx"
                      class="tree-leaf"
                    >
                      <span class="leaf-icon">📡</span>
                      <span class="leaf-name" :title="topic">{{ topic }}</span>
                    </div>
                  </div>
                  
                  <!-- Services -->
                  <div v-if="node.services.length" class="tree-section">
                    <div class="section-header">
                      <span class="section-icon">🔧</span>
                      <span>服务 ({{ node.services.length }})</span>
                    </div>
                    <div 
                      v-for="(srv, idx) in node.services" 
                      :key="'srv-'+idx"
                      class="tree-leaf"
                    >
                      <span class="leaf-icon">⚙️</span>
                      <span class="leaf-name" :title="srv">{{ srv }}</span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
          
          <!-- ROS Topics -->
          <div v-else-if="activeTab === 'topics'" class="ros-tree">
            <div v-if="sensorStore.rosTopics.length === 0" class="empty-state">
              <span class="empty-icon">📡</span>
              <span class="empty-text">暂无ROS Topics</span>
              <span class="empty-hint">启动传感器后将自动发现Topics</span>
            </div>
            <div v-else class="tree-list">
              <div 
                v-for="topic in sensorStore.rosTopics" 
                :key="topic.name"
                class="tree-item"
              >
                <div 
                  class="tree-header"
                  @click="sensorStore.toggleTopicExpand(topic.name)"
                  :class="{ expanded: sensorStore.isTopicExpanded(topic.name) }"
                >
                  <span class="tree-toggle">
                    {{ sensorStore.isTopicExpanded(topic.name) ? '▼' : '▶' }}
                  </span>
                  <span class="tree-icon">📡</span>
                  <span class="tree-name" :title="topic.name">{{ topic.name }}</span>
                  <span class="tree-type" :title="topic.type">{{ formatTopicType(topic.type) }}</span>
                </div>
                
                <div v-if="sensorStore.isTopicExpanded(topic.name)" class="tree-children">
                  <!-- Publishers -->
                  <div v-if="topic.publishers.length" class="tree-section">
                    <div class="section-header">
                      <span class="section-icon">📤</span>
                      <span>发布者 ({{ topic.publishers.length }})</span>
                    </div>
                    <div 
                      v-for="(pub, idx) in topic.publishers" 
                      :key="'pub-'+idx"
                      class="tree-leaf"
                    >
                      <span class="leaf-icon">🟢</span>
                      <span class="leaf-name" :title="pub">{{ pub }}</span>
                    </div>
                  </div>
                  
                  <!-- Subscribers -->
                  <div v-if="topic.subscribers.length" class="tree-section">
                    <div class="section-header">
                      <span class="section-icon">📥</span>
                      <span>订阅者 ({{ topic.subscribers.length }})</span>
                    </div>
                    <div 
                      v-for="(sub, idx) in topic.subscribers" 
                      :key="'sub-'+idx"
                      class="tree-leaf"
                    >
                      <span class="leaf-icon">🔵</span>
                      <span class="leaf-name" :title="sub">{{ sub }}</span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
          
          <!-- 进程列表（原节点面板内容） -->
          <div v-else class="process-list">
            <!-- roscore -->
            <div class="node-item roscore" :class="{ 'running': sensorStore.roscore.alive }">
              <div class="node-icon">🌐</div>
              <div class="node-info">
                <div class="node-name">roscore</div>
                <div class="node-detail">ROS Master</div>
              </div>
              <div class="node-process">
                <div v-if="sensorStore.roscore.alive" class="process-info">
                  <span class="pid-badge" title="Process ID">PID: {{ sensorStore.roscore.pid }}</span>
                  <span class="pgid-badge" title="Process Group ID">PGID: {{ sensorStore.roscore.pgid }}</span>
                </div>
                <span v-else class="status-badge stopped">已停止</span>
              </div>
              <div class="node-status" :class="{ 'alive': sensorStore.roscore.alive }">
                {{ sensorStore.roscore.alive ? '运行中' : '停止' }}
              </div>
            </div>
            
            <!-- 传感器节点 -->
            <div 
              v-for="node in sensorNodes" 
              :key="node.name"
              class="node-item"
              :class="{ 'running': node.status === 'running' }"
            >
              <div class="node-icon">{{ nodeIcon(node.name) }}</div>
              <div class="node-info">
                <div class="node-name">{{ node.name }}</div>
                <div class="node-detail">{{ node.package }}</div>
              </div>
              <div class="node-process">
                <div v-if="node.process?.alive" class="process-info">
                  <span class="pid-badge">PID: {{ node.process.pid }}</span>
                  <span class="pgid-badge">PGID: {{ node.process.pgid }}</span>
                </div>
                <span v-else class="status-badge stopped">已停止</span>
              </div>
              <div class="node-status" :class="node.status">
                {{ statusText(node.status) }}
              </div>
            </div>
            
            <!-- 录制进程 -->
            <div class="node-item recorder" :class="{ 'running': sensorStore.recordProcess.alive }">
              <div class="node-icon">📹</div>
              <div class="node-info">
                <div class="node-name">kitti_recorder</div>
                <div class="node-detail">数据录制</div>
              </div>
              <div class="node-process">
                <div v-if="sensorStore.recordProcess.alive" class="process-info">
                  <span class="pid-badge">PID: {{ sensorStore.recordProcess.pid }}</span>
                  <span class="pgid-badge">PGID: {{ sensorStore.recordProcess.pgid }}</span>
                </div>
                <span v-else class="status-badge stopped">空闲</span>
              </div>
              <div class="node-status" :class="{ 'alive': sensorStore.recordProcess.alive }">
                {{ sensorStore.recordProcess.alive ? '录制中' : '空闲' }}
              </div>
            </div>
            
            <!-- 回放进程 -->
            <div class="node-item replayer" :class="{ 'running': sensorStore.replayProcess.alive }">
              <div class="node-icon">📼</div>
              <div class="node-info">
                <div class="node-name">rosbag_play</div>
                <div class="node-detail">数据回放</div>
              </div>
              <div class="node-process">
                <div v-if="sensorStore.replayProcess.alive" class="process-info">
                  <span class="pid-badge">PID: {{ sensorStore.replayProcess.pid }}</span>
                  <span class="pgid-badge">PGID: {{ sensorStore.replayProcess.pgid }}</span>
                </div>
                <span v-else class="status-badge stopped">空闲</span>
              </div>
              <div class="node-status" :class="{ 'alive': sensorStore.replayProcess.alive }">
                {{ sensorStore.replayProcess.alive ? '回放中' : '空闲' }}
              </div>
            </div>
          </div>
        </div>
      </div>
      
      <!-- 右侧：Bag文件和日志 -->
      <div class="right-column">
        <!-- Bag文件列表 -->
        <div class="panel bag-panel">
          <div class="panel-header">
            <h3>录制文件</h3>
            <span class="file-count">{{ sensorStore.bagFiles.length }} 个文件</span>
          </div>
          <div class="panel-content">
            <div v-if="sensorStore.bagFiles.length === 0" class="empty-state">
              <span class="empty-icon">📂</span>
              <span class="empty-text">暂无录制文件</span>
            </div>
            <div v-else class="bag-list">
              <div 
                v-for="(file, index) in sensorStore.bagFiles" 
                :key="index"
                class="bag-item"
                @click="selectBagFile(file)"
                :class="{ 'selected': selectedBagFile === file }"
              >
                <span class="bag-icon">🎬</span>
                <span class="bag-name">{{ formatBagName(file) }}</span>
              </div>
            </div>
          </div>
        </div>
        
        <!-- 错误信息 -->
        <div v-if="sensorStore.errorMessage" class="panel error-panel">
          <div class="panel-header">
            <h3>⚠️ 错误</h3>
            <button class="btn-close" @click="sensorStore.clearError">✕</button>
          </div>
          <div class="panel-content">
            <p class="error-message">{{ sensorStore.errorMessage }}</p>
          </div>
        </div>
        
        <!-- 使用说明 -->
        <div class="panel help-panel">
          <div class="panel-header">
            <h3>使用说明</h3>
          </div>
          <div class="panel-content">
            <div class="help-item">
              <span class="help-icon">1️⃣</span>
              <span class="help-text">点击"打开传感器"启动所有传感器节点</span>
            </div>
            <div class="help-item">
              <span class="help-icon">2️⃣</span>
              <span class="help-text">传感器运行后可点击"开始录制"保存数据</span>
            </div>
            <div class="help-item">
              <span class="help-icon">3️⃣</span>
              <span class="help-text">录制完成后可回放或关闭传感器</span>
            </div>
            <div class="help-item simulation-hint" v-if="sensorStore.isSimulation">
              <span class="help-icon">💡</span>
              <span class="help-text">当前为模拟模式，进程状态为虚拟显示</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, ref, onMounted, onUnmounted } from 'vue'
import { useSensorStore } from '../stores/sensors'
import wsClient from '../utils/websocket'

const sensorStore = useSensorStore()
const selectedBagFile = ref(null)
const activeTab = ref('nodes') // 'nodes', 'topics', 'processes'

// 计算属性
const modeIcon = computed(() => {
  return sensorStore.isSimulation ? '🔧' : '🔌'
})

const modeText = computed(() => {
  return sensorStore.isSimulation ? '模拟模式' : '真实模式'
})

const sensorNodes = computed(() => {
  return Object.values(sensorStore.nodes)
})

// 节点图标映射
function nodeIcon(name) {
  const icons = {
    sensorgps: '📡',
    camera_publisher: '📷',
    zed2: '🎥',
    camera_compress: '🗜️',
    livox: '📡'
  }
  return icons[name] || '🔧'
}

// 状态文本
function statusText(status) {
  const texts = {
    stopped: '已停止',
    starting: '启动中',
    running: '运行中',
    error: '错误',
    simulation: '模拟中'
  }
  return texts[status] || status
}

// 格式化bag文件名
function formatBagName(path) {
  if (!path) return ''
  const parts = path.split('/')
  return parts[parts.length - 1]
}

// 格式化Topic类型（缩短显示）
function formatTopicType(type) {
  if (!type) return 'unknown'
  const parts = type.split('/')
  return parts[parts.length - 1]
}

// 选择bag文件
function selectBagFile(file) {
  selectedBagFile.value = file
}

// WebSocket 命令
function startSensors() {
  sensorStore.setLoading(true)
  wsClient.send('sensor.start')
}

function stopSensors() {
  sensorStore.setLoading(true)
  wsClient.send('sensor.stop')
}

function startRecord() {
  sensorStore.setLoading(true)
  wsClient.send('sensor.record')
}

function stopRecord() {
  sensorStore.setLoading(true)
  wsClient.send('sensor.stop_record')
}

function startReplay() {
  sensorStore.setLoading(true)
  wsClient.send('sensor.replay', {
    bag_file: selectedBagFile.value,
    loop: false
  })
}

function stopReplay() {
  sensorStore.setLoading(true)
  wsClient.send('sensor.stop_replay')
}

function killAll() {
  if (confirm('确定要强制停止所有传感器进程吗？')) {
    sensorStore.setLoading(true)
    wsClient.send('sensor.kill_all')
  }
}

// WebSocket 处理器
const handlers = {}

onMounted(() => {
  // 请求初始状态
  wsClient.send('sensor.status')
  
  // 订阅传感器状态更新
  wsClient.send('sensor.subscribe')
  
  // 注册状态更新处理器
  handlers['sensor.status'] = (data) => {
    sensorStore.updateStatus(data)
    sensorStore.setLoading(false)
  }
  
  handlers['sensor.status.update'] = (data) => {
    sensorStore.updateStatus(data)
  }
  
  // 命令结果处理器
  const resultTypes = [
    'sensor.start.result',
    'sensor.stop.result',
    'sensor.record.result',
    'sensor.stop_record.result',
    'sensor.replay.result',
    'sensor.stop_replay.result',
    'sensor.kill_all.result'
  ]
  
  resultTypes.forEach(type => {
    handlers[type] = (data) => {
      sensorStore.setLoading(false)
      if (!data.success) {
        console.warn(`${type} failed:`, data)
      }
      // 操作完成后刷新状态
      wsClient.send('sensor.status')
    }
  })
  
  // 注册所有处理器
  Object.entries(handlers).forEach(([type, handler]) => {
    wsClient.on(type, handler)
  })
})

onUnmounted(() => {
  // 清理处理器
  Object.entries(handlers).forEach(([type, handler]) => {
    wsClient.off(type, handler)
  })
})
</script>

<style scoped>
.sensor-view {
  display: flex;
  flex-direction: column;
  gap: 16px;
  height: 100%;
}

/* 状态头部 */
.status-header {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 12px 16px;
  background: var(--bg-card);
  border-radius: var(--border-radius);
  box-shadow: var(--shadow-sm);
}

.mode-badge {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  border-radius: 20px;
  font-size: 13px;
  font-weight: 500;
}

.mode-badge.simulation {
  background: #fef3c7;
  color: #92400e;
}

.mode-badge.real {
  background: #d1fae5;
  color: #065f46;
}

.mode-icon {
  font-size: 14px;
}

.status-info {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 6px 12px;
  border-radius: 20px;
  font-size: 13px;
  font-weight: 600;
}

.status-info.status-stopped {
  background: #f3f4f6;
  color: #6b7280;
}

.status-info.status-running {
  background: #dbeafe;
  color: #1e40af;
}

.status-info.status-recording {
  background: #fee2e2;
  color: #991b1b;
}

.status-info.status-replaying {
  background: #e0e7ff;
  color: #3730a3;
}

.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: currentColor;
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

.node-count {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
}

.count-value {
  font-weight: 700;
  color: var(--primary-color);
}

.count-label {
  color: var(--text-secondary);
}

/* ROS统计 */
.ros-stats {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-left: auto;
  padding-left: 16px;
  border-left: 1px solid var(--border-color);
}

.ros-stat {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
}

.stat-icon {
  font-size: 14px;
}

.stat-value {
  font-weight: 700;
  color: var(--primary-color);
}

.stat-label {
  color: var(--text-secondary);
}

/* 操作栏 */
.action-bar {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 16px;
  background: var(--bg-card);
  border-radius: var(--border-radius);
  box-shadow: var(--shadow-sm);
  flex-wrap: wrap;
}

.btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 10px 16px;
  border: none;
  border-radius: 8px;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
  white-space: nowrap;
}

.btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.btn-primary {
  background: linear-gradient(135deg, #10b981 0%, #059669 100%);
  color: white;
}

.btn-primary:hover:not(:disabled) {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(16, 185, 129, 0.4);
}

.btn-danger {
  background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
  color: white;
}

.btn-danger:hover:not(:disabled) {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(239, 68, 68, 0.4);
}

.btn-record {
  background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
  color: white;
}

.btn-record.recording {
  background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
  animation: recording-pulse 1.5s infinite;
}

@keyframes recording-pulse {
  0%, 100% { box-shadow: 0 0 0 0 rgba(239, 68, 68, 0.4); }
  50% { box-shadow: 0 0 0 8px rgba(239, 68, 68, 0); }
}

.btn-record:hover:not(:disabled) {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(245, 158, 11, 0.4);
}

.btn-replay {
  background: linear-gradient(135deg, #6366f1 0%, #4f46e5 100%);
  color: white;
}

.btn-replay.replaying {
  background: linear-gradient(135deg, #8b5cf6 0%, #7c3aed 100%);
}

.btn-replay:hover:not(:disabled) {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(99, 102, 241, 0.4);
}

.btn-secondary {
  background: #f3f4f6;
  color: #374151;
}

.btn-secondary:hover:not(:disabled) {
  background: #e5e7eb;
}

.btn-warning {
  background: linear-gradient(135deg, #f97316 0%, #ea580c 100%);
  color: white;
}

.btn-warning:hover:not(:disabled) {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(249, 115, 22, 0.4);
}

.divider {
  width: 1px;
  height: 24px;
  background: var(--border-color);
  margin: 0 4px;
}

.spacer {
  flex: 1;
}

.btn-icon {
  font-size: 14px;
}

/* 主网格 */
.main-grid {
  display: grid;
  grid-template-columns: 1.8fr 1fr;
  gap: 16px;
  flex: 1;
  min-height: 0;
}

.right-column {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

/* 面板 */
.panel {
  background: var(--bg-card);
  border-radius: var(--border-radius);
  box-shadow: var(--shadow-sm);
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.panel-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 16px;
  border-bottom: 1px solid var(--border-color);
  background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
}

.panel-header h3 {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
}

.panel-tabs {
  display: flex;
  gap: 4px;
}

.tab-btn {
  padding: 4px 10px;
  border: none;
  border-radius: 4px;
  font-size: 11px;
  font-weight: 500;
  cursor: pointer;
  background: transparent;
  color: var(--text-secondary);
  transition: all 0.2s;
}

.tab-btn:hover {
  background: rgba(0,0,0,0.05);
}

.tab-btn.active {
  background: var(--primary-color);
  color: white;
}

.panel-subtitle {
  font-size: 12px;
  color: var(--text-muted);
}

.file-count {
  font-size: 12px;
  color: var(--text-secondary);
  background: #e2e8f0;
  padding: 2px 8px;
  border-radius: 10px;
}

.panel-content {
  padding: 12px;
  overflow-y: auto;
  flex: 1;
}

/* ROS图面板 */
.ros-graph-panel {
  min-height: 400px;
}

/* ROS树形结构 */
.ros-tree {
  height: 100%;
}

.tree-list {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.tree-item {
  border-radius: 6px;
  overflow: hidden;
}

.tree-header {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 12px;
  background: #f8fafc;
  cursor: pointer;
  transition: all 0.2s;
  border-radius: 6px;
}

.tree-header:hover {
  background: #e2e8f0;
}

.tree-header.expanded {
  background: #e0e7ff;
  border-radius: 6px 6px 0 0;
}

.tree-toggle {
  font-size: 10px;
  color: var(--text-muted);
  width: 16px;
  text-align: center;
}

.tree-icon {
  font-size: 16px;
}

.tree-name {
  flex: 1;
  font-size: 13px;
  font-weight: 500;
  color: var(--text-primary);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-family: 'Consolas', monospace;
}

.tree-badge {
  font-size: 10px;
  padding: 2px 6px;
  border-radius: 10px;
  background: #dbeafe;
  color: #1e40af;
  font-weight: 500;
}

.tree-badge.sub {
  background: #fce7f3;
  color: #be185d;
}

.tree-type {
  font-size: 10px;
  padding: 2px 6px;
  border-radius: 4px;
  background: #f3e8ff;
  color: #7c3aed;
  font-family: 'Consolas', monospace;
  max-width: 120px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.tree-children {
  padding: 8px 12px 12px 36px;
  background: #f8fafc;
  border-radius: 0 0 6px 6px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.tree-section {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.section-header {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 11px;
  font-weight: 600;
  color: var(--text-secondary);
  padding: 4px 0;
  border-bottom: 1px solid var(--border-color);
  margin-bottom: 4px;
}

.section-icon {
  font-size: 12px;
}

.tree-leaf {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 4px 8px;
  font-size: 11px;
  color: var(--text-secondary);
  border-radius: 4px;
}

.tree-leaf:hover {
  background: rgba(0,0,0,0.03);
}

.leaf-icon {
  font-size: 10px;
}

.leaf-name {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-family: 'Consolas', monospace;
}

/* 进程列表 */
.process-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.node-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px;
  border-radius: 8px;
  background: #f8fafc;
  transition: all 0.2s;
}

.node-item:last-child {
  margin-bottom: 0;
}

.node-item.running {
  background: #ecfdf5;
  border: 1px solid #a7f3d0;
}

.node-icon {
  font-size: 20px;
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: white;
  border-radius: 8px;
  box-shadow: var(--shadow-sm);
}

.node-info {
  flex: 1;
  min-width: 0;
}

.node-name {
  font-size: 13px;
  font-weight: 600;
  color: var(--text-primary);
}

.node-detail {
  font-size: 11px;
  color: var(--text-muted);
  margin-top: 2px;
}

.node-process {
  display: flex;
  align-items: center;
  gap: 6px;
}

.process-info {
  display: flex;
  flex-direction: column;
  gap: 2px;
  align-items: flex-end;
}

.pid-badge, .pgid-badge {
  font-size: 10px;
  font-family: 'Consolas', monospace;
  padding: 2px 6px;
  border-radius: 4px;
  font-weight: 500;
}

.pid-badge {
  background: #dbeafe;
  color: #1e40af;
}

.pgid-badge {
  background: #e0e7ff;
  color: #3730a3;
}

.status-badge {
  font-size: 11px;
  padding: 4px 8px;
  border-radius: 4px;
  font-weight: 500;
}

.status-badge.stopped {
  background: #f3f4f6;
  color: #6b7280;
}

.node-status {
  font-size: 12px;
  font-weight: 600;
  padding: 4px 10px;
  border-radius: 12px;
  min-width: 56px;
  text-align: center;
}

.node-status.stopped {
  background: #f3f4f6;
  color: #6b7280;
}

.node-status.running, .node-status.alive {
  background: #d1fae5;
  color: #065f46;
}

.node-status.starting {
  background: #fef3c7;
  color: #92400e;
}

.node-status.error {
  background: #fee2e2;
  color: #991b1b;
}

/* 空状态 */
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 48px 32px;
  color: var(--text-muted);
}

.empty-icon {
  font-size: 48px;
  margin-bottom: 12px;
}

.empty-text {
  font-size: 14px;
  font-weight: 500;
  margin-bottom: 4px;
}

.empty-hint {
  font-size: 12px;
  opacity: 0.7;
}

/* Bag文件列表 */
.bag-panel {
  flex: 1;
  min-height: 150px;
}

.bag-list {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.bag-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 12px;
  border-radius: 6px;
  background: #f8fafc;
  cursor: pointer;
  transition: all 0.2s;
}

.bag-item:hover {
  background: #e0e7ff;
}

.bag-item.selected {
  background: #c7d2fe;
  border: 1px solid #6366f1;
}

.bag-icon {
  font-size: 16px;
}

.bag-name {
  font-size: 12px;
  font-family: 'Consolas', monospace;
  color: var(--text-primary);
  word-break: break-all;
}

/* 错误面板 */
.error-panel {
  border: 1px solid #fecaca;
}

.error-panel .panel-header {
  background: linear-gradient(135deg, #fee2e2 0%, #fecaca 100%);
  color: #991b1b;
}

.error-message {
  color: #dc2626;
  font-size: 13px;
  margin: 0;
}

.btn-close {
  background: none;
  border: none;
  color: #991b1b;
  cursor: pointer;
  font-size: 16px;
  padding: 0;
  width: 24px;
  height: 24px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 4px;
}

.btn-close:hover {
  background: rgba(0,0,0,0.1);
}

/* 帮助面板 */
.help-panel {
  flex: 0 0 auto;
}

.help-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 0;
  border-bottom: 1px solid var(--border-color);
  font-size: 12px;
  color: var(--text-secondary);
}

.help-item:last-child {
  border-bottom: none;
}

.help-icon {
  font-size: 14px;
}

.simulation-hint {
  background: #fef3c7;
  padding: 10px 12px;
  border-radius: 6px;
  margin-top: 8px;
  color: #92400e;
}

/* 响应式 */
@media (max-width: 1024px) {
  .main-grid {
    grid-template-columns: 1fr;
  }
  
  .right-column {
    flex-direction: row;
    flex-wrap: wrap;
  }
  
  .bag-panel, .help-panel {
    flex: 1;
    min-width: 280px;
  }
}

@media (max-width: 768px) {
  .action-bar {
    justify-content: center;
  }
  
  .divider, .spacer {
    display: none;
  }
  
  .ros-stats {
    display: none;
  }
}
</style>
