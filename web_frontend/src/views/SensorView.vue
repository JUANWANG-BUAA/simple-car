<template>
  <div class="sensor-view">
    <!-- 顶部状态简报 -->
    <section class="sensor-briefing" aria-label="传感器状态简报">
      <div class="briefing-main">
        <div>
          <div class="briefing-eyebrow">SENSOR ARRAY</div>
          <h2>传感器运行控制</h2>
        </div>
        <div class="briefing-status">
          <div class="mode-badge" :class="sensorStore.mode">
            <Icon :name="modeIcon" size="sm" />
            <span class="mode-text">{{ modeText }}</span>
          </div>

          <div class="status-info" :class="sensorStore.statusClass">
            <span class="status-dot"></span>
            <span class="status-text">{{ sensorStore.statusText }}</span>
          </div>
        </div>
      </div>

      <div class="status-header">
        <div class="node-count">
          <span class="count-value">{{ sensorStore.runningNodesCount }}/{{ sensorStore.totalNodesCount }}</span>
          <span class="count-label">节点运行中</span>
        </div>

        <!-- 录制时长显示 -->
        <div
          v-if="sensorStore.recordingDurationText"
          class="recording-duration"
          :class="{ recording: sensorStore.isRecording }"
        >
          <Icon name="clock" size="sm" />
          <span class="duration-label">{{ sensorStore.isRecording ? '录制中' : '已录制' }}</span>
          <span class="duration-value">{{ sensorStore.recordingDurationText }}</span>
        </div>

        <div class="ros-stats">
          <span class="ros-stat">
            <Icon name="sensors" size="sm" />
            <span class="stat-value">{{ sensorStore.runningRosNodesCount }}</span>
            <span class="stat-label">ROS节点</span>
          </span>
          <span class="ros-stat">
            <Icon name="sensors" size="sm" />
            <span class="stat-value">{{ sensorStore.activeTopicsCount }}</span>
            <span class="stat-label">Topics</span>
          </span>
        </div>
      </div>

      <div v-if="resourceCards.length" class="resource-strip" aria-label="系统资源">
        <div v-for="resource in resourceCards" :key="resource.key" class="resource-tile">
          <div class="resource-meta">
            <span class="resource-label">{{ resource.label }}</span>
            <span class="resource-value">{{ resource.value }}</span>
          </div>
          <div class="resource-track">
            <span :style="{ width: resource.percent + '%' }"></span>
          </div>
        </div>
      </div>
    </section>

    <!-- 操作按钮区 -->
    <div class="action-bar">
      <!-- 传感器控制组 -->
      <div class="btn-group">
        <button
          class="btn btn-primary"
          @click="startSensors"
          :disabled="sensorStore.hasAnyRunning || sensorStore.loading"
        >
          <Icon name="play" size="sm" />
          <span class="btn-label">打开传感器</span>
        </button>
        <button
          class="btn btn-danger"
          @click="stopSensors"
          :disabled="!sensorStore.hasAnyRunning || sensorStore.loading"
        >
          <Icon name="stop" size="sm" />
          <span class="btn-label">关闭传感器</span>
        </button>
      </div>

      <!-- 录制控制组 -->
      <div class="btn-group">
        <button
          class="btn btn-record"
          @click="startRecord"
          :disabled="!sensorStore.hasAnyRunning || sensorStore.isRecording || sensorStore.loading"
          :class="{ recording: sensorStore.isRecording }"
        >
          <Icon name="record" size="sm" />
          <span class="btn-label">开始录制</span>
        </button>
        <button
          class="btn btn-secondary"
          @click="stopRecord"
          :disabled="!sensorStore.isRecording || sensorStore.loading"
        >
          <Icon name="stop" size="sm" />
          <span class="btn-label">停止录制</span>
        </button>
      </div>

      <!-- 回放控制组 -->
      <div class="btn-group">
        <button
          class="btn btn-replay"
          @click="startReplay"
          :disabled="sensorStore.hasAnyRunning || sensorStore.loading || sensorStore.bagFiles.length === 0"
          :class="{ replaying: sensorStore.isReplaying }"
        >
          <Icon name="play" size="sm" />
          <span class="btn-label">开始回放</span>
        </button>
        <button
          class="btn btn-secondary"
          @click="stopReplay"
          :disabled="!sensorStore.isReplaying || sensorStore.loading"
        >
          <Icon name="stop" size="sm" />
          <span class="btn-label">停止回放</span>
        </button>
      </div>

      <div class="spacer"></div>

      <!-- 强制停止 -->
      <button class="btn btn-warning btn-kill" @click="killAll" :disabled="sensorStore.loading">
        <Icon name="alert" size="sm" />
        <span class="btn-label">强制停止</span>
      </button>
    </div>

    <!-- 主内容区 -->
    <div class="main-grid">
      <!-- 左侧：ROS图（节点和Topic树形结构） -->
      <div class="panel ros-graph-panel">
        <div class="panel-header">
          <h3>ROS计算图</h3>
          <div class="panel-tabs">
            <button class="tab-btn" :class="{ active: activeTab === 'nodes' }" @click="activeTab = 'nodes'">
              节点 ({{ sensorStore.rosNodes.length }})
            </button>
            <button class="tab-btn" :class="{ active: activeTab === 'topics' }" @click="activeTab = 'topics'">
              Topics ({{ sensorStore.rosTopics.length }})
            </button>
            <button class="tab-btn" :class="{ active: activeTab === 'processes' }" @click="activeTab = 'processes'">
              进程
            </button>
          </div>
        </div>

        <div class="panel-content">
          <!-- ROS节点树 -->
          <div v-if="activeTab === 'nodes'" class="ros-tree">
            <div v-if="sensorStore.rosNodes.length === 0" class="empty-state">
              <span class="empty-icon"><Icon name="sensors" size="lg" /></span>
              <span class="empty-text">暂无ROS节点</span>
              <span class="empty-hint">启动传感器后将自动发现节点</span>
            </div>
            <div v-else class="tree-list">
              <div v-for="node in sensorStore.rosNodes" :key="node.name" class="tree-item">
                <div
                  class="tree-header"
                  @click="sensorStore.toggleNodeExpand(node.name)"
                  :class="{ expanded: sensorStore.isNodeExpanded(node.name) }"
                >
                  <span class="tree-toggle">
                    {{ sensorStore.isNodeExpanded(node.name) ? '▼' : '▶' }}
                  </span>
                  <span class="tree-icon"><Icon name="sensors" size="sm" /></span>
                  <span class="tree-name" :title="node.name">{{ node.name }}</span>
                  <span class="tree-badge" v-if="node.publishing.length">Pub:{{ node.publishing.length }}</span>
                  <span class="tree-badge sub" v-if="node.subscribing.length">Sub:{{ node.subscribing.length }}</span>
                </div>

                <div v-if="sensorStore.isNodeExpanded(node.name)" class="tree-children">
                  <!-- Publications -->
                  <div v-if="node.publishing.length" class="tree-section">
                    <div class="section-header">
                      <span class="section-icon">Pub</span>
                      <span>发布 ({{ node.publishing.length }})</span>
                    </div>
                    <div v-for="(topic, idx) in node.publishing" :key="'pub-' + idx" class="tree-leaf">
                      <span class="leaf-icon"><Icon name="sensors" size="sm" /></span>
                      <span class="leaf-name" :title="topic">{{ topic }}</span>
                    </div>
                  </div>

                  <!-- Subscriptions -->
                  <div v-if="node.subscribing.length" class="tree-section">
                    <div class="section-header">
                      <span class="section-icon">Sub</span>
                      <span>订阅 ({{ node.subscribing.length }})</span>
                    </div>
                    <div v-for="(topic, idx) in node.subscribing" :key="'sub-' + idx" class="tree-leaf">
                      <span class="leaf-icon"><Icon name="sensors" size="sm" /></span>
                      <span class="leaf-name" :title="topic">{{ topic }}</span>
                    </div>
                  </div>

                  <!-- Services -->
                  <div v-if="node.services.length" class="tree-section">
                    <div class="section-header">
                      <span class="section-icon"><Icon name="settings" size="sm" /></span>
                      <span>服务 ({{ node.services.length }})</span>
                    </div>
                    <div v-for="(srv, idx) in node.services" :key="'srv-' + idx" class="tree-leaf">
                      <span class="leaf-icon"><Icon name="settings" size="sm" /></span>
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
              <span class="empty-icon"><Icon name="sensors" size="lg" /></span>
              <span class="empty-text">暂无ROS Topics</span>
              <span class="empty-hint">启动传感器后将自动发现Topics</span>
            </div>
            <div v-else class="tree-list">
              <div v-for="topic in sensorStore.rosTopics" :key="topic.name" class="tree-item">
                <div
                  class="tree-header"
                  @click="sensorStore.toggleTopicExpand(topic.name)"
                  :class="{ expanded: sensorStore.isTopicExpanded(topic.name) }"
                >
                  <span class="tree-toggle">
                    {{ sensorStore.isTopicExpanded(topic.name) ? '▼' : '▶' }}
                  </span>
                  <span class="tree-icon"><Icon name="sensors" size="sm" /></span>
                  <span class="tree-name" :title="topic.name">{{ topic.name }}</span>
                  <span class="tree-type" :title="topic.type">{{ formatTopicType(topic.type) }}</span>
                </div>

                <div v-if="sensorStore.isTopicExpanded(topic.name)" class="tree-children">
                  <!-- Publishers -->
                  <div v-if="topic.publishers.length" class="tree-section">
                    <div class="section-header">
                      <span class="section-icon">Pub</span>
                      <span>发布者 ({{ topic.publishers.length }})</span>
                    </div>
                    <div v-for="(pub, idx) in topic.publishers" :key="'pub-' + idx" class="tree-leaf">
                      <span class="leaf-icon dot-green"></span>
                      <span class="leaf-name" :title="pub">{{ pub }}</span>
                    </div>
                  </div>

                  <!-- Subscribers -->
                  <div v-if="topic.subscribers.length" class="tree-section">
                    <div class="section-header">
                      <span class="section-icon">Sub</span>
                      <span>订阅者 ({{ topic.subscribers.length }})</span>
                    </div>
                    <div v-for="(sub, idx) in topic.subscribers" :key="'sub-' + idx" class="tree-leaf">
                      <span class="leaf-icon dot-blue"></span>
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
            <div class="node-item roscore" :class="{ running: sensorStore.roscore.alive }">
              <div class="node-icon"><Icon name="sensors" size="md" /></div>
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
              <div class="node-status" :class="{ alive: sensorStore.roscore.alive }">
                {{ sensorStore.roscore.alive ? '运行中' : '停止' }}
              </div>
            </div>

            <!-- 传感器节点 -->
            <div
              v-for="node in sensorNodes"
              :key="node.name"
              class="node-item"
              :class="{ running: node.status === 'running' }"
            >
              <div class="node-icon"><Icon :name="nodeIcon(node.name)" size="md" /></div>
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
            <div class="node-item recorder" :class="{ running: sensorStore.recordProcess.alive }">
              <div class="node-icon"><Icon name="record" size="md" /></div>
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
              <div class="node-status" :class="{ alive: sensorStore.recordProcess.alive }">
                {{ sensorStore.recordProcess.alive ? '录制中' : '空闲' }}
              </div>
            </div>

            <!-- 回放进程 -->
            <div class="node-item replayer" :class="{ running: sensorStore.replayProcess.alive }">
              <div class="node-icon"><Icon name="play" size="md" /></div>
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
              <div class="node-status" :class="{ alive: sensorStore.replayProcess.alive }">
                {{ sensorStore.replayProcess.alive ? '回放中' : '空闲' }}
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 右侧：录制文件浏览器和日志 -->
      <div class="right-column">
        <!-- 录制文件浏览器 -->
        <div class="panel recording-browser-panel">
          <div class="panel-header">
            <h3>录制文件</h3>
            <button class="btn-refresh" @click="refreshFolders" :disabled="loadingFolders" aria-label="刷新录制文件">
              <Icon name="chevron-down" size="sm" :class="{ spin: loadingFolders }" />
            </button>
          </div>
          <div class="panel-content recording-browser">
            <!-- 文件夹选择 - 下拉框版本 -->
            <div class="folder-select folder-select-dropdown">
              <select v-model="selectedFolderName" @change="onFolderSelect" class="folder-dropdown">
                <option value="">选择录制时间...</option>
                <option v-for="folder in sensorStore.recordingFolders" :key="folder.name" :value="folder.name">
                  {{ folder.created_str }} - {{ folder.name }}
                </option>
              </select>
            </div>

            <!-- 文件夹选择 - 卡片列表版本（仅移动端显示） -->
            <div class="folder-select-cards">
              <div
                v-for="folder in sensorStore.recordingFolders"
                :key="folder.name"
                class="folder-card"
                :class="{ active: selectedFolderName === folder.name }"
                @click="selectFolderCard(folder.name)"
              >
                <span class="folder-card-date">{{ folder.created_str }}</span>
                <span class="folder-card-name">{{ folder.name }}</span>
              </div>
              <div v-if="sensorStore.recordingFolders.length === 0" class="folder-card-empty">暂无录制文件</div>
            </div>

            <!-- 文件夹内容 -->
            <div v-if="sensorStore.folderContents" class="folder-contents">
              <div class="folder-info">
                <span class="folder-total">总计: {{ sensorStore.folderContents.total_size_str }}</span>
              </div>
              <div class="contents-list">
                <div
                  v-for="item in sensorStore.folderContents.contents"
                  :key="item.name"
                  class="content-item"
                  :class="{ rosbag: item.name === 'rosbag', active: item.bag_files?.some((f) => f.is_active) }"
                >
                  <div class="content-main" @click="toggleExpand(item.name)">
                    <span class="content-icon">
                      <Icon :name="item.name === 'rosbag' ? 'record' : 'folder'" size="sm" />
                    </span>
                    <div class="content-info">
                      <span class="content-name">{{ item.name }}</span>
                      <span class="content-meta">{{ item.size_str }}</span>
                    </div>
                    <span v-if="item.bag_files?.some((f) => f.is_active)" class="recording-badge">● 录制中</span>
                    <span class="expand-icon">{{ expandedContents.has(item.name) ? '▼' : '▶' }}</span>
                  </div>

                  <!-- Bag文件列表 -->
                  <div v-if="expandedContents.has(item.name) && item.bag_files" class="bag-files">
                    <div
                      v-for="bag in item.bag_files"
                      :key="bag.name"
                      class="bag-file-item"
                      :class="{ active: bag.is_active, selected: selectedBagFile === bag.name }"
                      @click.stop="selectBagFile(bag.name)"
                    >
                      <span class="bag-status" :class="{ active: bag.is_active }"></span>
                      <div class="bag-file-info">
                        <span class="bag-file-name">{{ formatBagName(bag.name) }}</span>
                        <span class="bag-file-size">{{ bag.size_str }}</span>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <div v-else-if="!selectedFolderName" class="empty-state">
              <Icon name="folder" size="lg" />
              <span class="empty-text">请选择录制文件夹</span>
            </div>
            <div v-else class="empty-state">
              <Icon name="clock" size="lg" />
              <span class="empty-text">加载中...</span>
            </div>
          </div>
        </div>

        <!-- 错误信息 -->
        <div v-if="sensorStore.errorMessage" class="panel error-panel">
          <div class="panel-header">
            <h3><Icon name="alert" size="sm" /> 错误</h3>
            <button class="btn-close" @click="sensorStore.clearError" aria-label="关闭错误提示">
              <Icon name="close" size="sm" />
            </button>
          </div>
          <div class="panel-content">
            <p class="error-message">{{ sensorStore.errorMessage }}</p>
          </div>
        </div>

        <!-- 使用说明 -->
        <details class="panel help-panel">
          <summary class="help-summary">
            <span>操作提示</span>
            <Icon name="chevron-down" size="sm" />
          </summary>
          <div class="panel-header">
            <h3>使用说明</h3>
          </div>
          <div class="panel-content">
            <div class="help-item">
              <span class="help-icon">1.</span>
              <span class="help-text">点击"打开传感器"启动所有传感器节点</span>
            </div>
            <div class="help-item">
              <span class="help-icon">2.</span>
              <span class="help-text">传感器运行后可点击"开始录制"保存数据</span>
            </div>
            <div class="help-item">
              <span class="help-icon">3.</span>
              <span class="help-text">录制完成后可回放或关闭传感器</span>
            </div>
            <div class="help-item simulation-hint" v-if="sensorStore.isSimulation">
              <Icon name="alert" size="sm" />
              <span class="help-text">当前为模拟模式，进程状态为虚拟显示</span>
            </div>
          </div>
        </details>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, ref, onMounted, onUnmounted } from 'vue'
import { useSensorStore } from '../stores/sensors'
import { useToastStore } from '../stores/toast'
import wsClient from '../utils/websocket'
import { Icon } from '../components/ui'

const sensorStore = useSensorStore()
const toastStore = useToastStore()
const selectedBagFile = ref(null)
const activeTab = ref('nodes') // 'nodes', 'topics', 'processes'
const commandTimeouts = new Map()

// 录制文件浏览器状态
const selectedFolderName = ref('')
const loadingFolders = ref(false)
const expandedContents = ref(new Set())
const SENSOR_COMMAND_TIMEOUT_MS = 30000
const SENSOR_LONG_COMMAND_TIMEOUT_MS = 75000
let folderRefreshInterval = null // 自动刷新定时器

// 计算属性
const modeIcon = computed(() => {
  return sensorStore.isSimulation ? 'settings' : 'power'
})

const modeText = computed(() => {
  return sensorStore.isSimulation ? '模拟模式' : '真实模式'
})

const sensorNodes = computed(() => {
  return Object.values(sensorStore.nodes)
})

function clampPercent(value) {
  const number = Number(value)
  if (!Number.isFinite(number)) return 0
  return Math.max(0, Math.min(100, number))
}

function formatResourceValue(used, total) {
  const usedNumber = Number(used)
  const totalNumber = Number(total)
  if (!Number.isFinite(usedNumber) || !Number.isFinite(totalNumber) || totalNumber <= 0) {
    return '无数据'
  }
  return `${usedNumber.toFixed(1)} / ${totalNumber.toFixed(1)} GB`
}

const resourceCards = computed(() => {
  const resources = sensorStore.systemResources
  if (!resources) return []
  return [
    {
      key: 'cpu',
      label: 'CPU',
      value: `${clampPercent(resources.cpu_percent).toFixed(0)}%`,
      percent: clampPercent(resources.cpu_percent)
    },
    {
      key: 'memory',
      label: '内存',
      value: formatResourceValue(resources.memory_used_gb, resources.memory_total_gb),
      percent: clampPercent(resources.memory_percent)
    },
    {
      key: 'disk',
      label: '磁盘',
      value: formatResourceValue(resources.disk_used_gb, resources.disk_total_gb),
      percent: clampPercent(resources.disk_percent)
    }
  ]
})

// 节点图标映射
function nodeIcon(name) {
  const icons = {
    sensorgps: 'sensors',
    camera_publisher: 'sensors',
    zed2: 'sensors',
    camera_compress: 'sensors',
    livox: 'sensors'
  }
  return icons[name] || 'settings'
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

// 录制文件浏览器方法
async function refreshFolders() {
  loadingFolders.value = true
  await sensorStore.fetchRecordingFolders()
  loadingFolders.value = false
}

function onFolderSelect() {
  if (selectedFolderName.value) {
    sensorStore.selectFolder(selectedFolderName.value)
  } else {
    sensorStore.selectFolder(null)
  }
}

function selectFolderCard(folderName) {
  selectedFolderName.value = folderName
  sensorStore.selectFolder(folderName)
}

function toggleExpand(itemName) {
  if (expandedContents.value.has(itemName)) {
    expandedContents.value.delete(itemName)
  } else {
    expandedContents.value.add(itemName)
  }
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

function clearPendingCommand(command) {
  const timer = commandTimeouts.get(command)
  if (timer) {
    clearTimeout(timer)
    commandTimeouts.delete(command)
  }
  if (sensorStore.pendingCommand === command) {
    sensorStore.setPendingCommand(null)
  }
}

async function refreshSensorStatus() {
  const sent = wsClient.connected.value && wsClient.send('sensor.status')
  if (!sent) {
    await sensorStore.fetchStatus()
  }
}

function subscribeSensorStatus() {
  if (wsClient.connected.value) {
    wsClient.send('sensor.subscribe')
  }
}

async function syncSensorStatusNow() {
  await sensorStore.fetchStatus()
  subscribeSensorStatus()
  if (wsClient.connected.value) {
    wsClient.send('sensor.status')
  }
}

function sendSensorCommand(command, data = {}, timeoutMs = SENSOR_COMMAND_TIMEOUT_MS) {
  if (sensorStore.isCommandPending) {
    return
  }

  sensorStore.setPendingCommand(command)
  const sent = wsClient.send(command, data)

  if (!sent) {
    sensorStore.setPendingCommand(null)
    toastStore.error('发送失败', 'WebSocket 未连接，命令未发送')
    return
  }

  const timer = setTimeout(() => {
    if (sensorStore.pendingCommand === command) {
      sensorStore.setPendingCommand(null)
      toastStore.error('操作超时', `命令 ${command} 等待后端响应超时`)
    }
    commandTimeouts.delete(command)
  }, timeoutMs)

  commandTimeouts.set(command, timer)
}

// WebSocket 命令
function startSensors() {
  sendSensorCommand('sensor.start', {}, SENSOR_LONG_COMMAND_TIMEOUT_MS)
}

function stopSensors() {
  sendSensorCommand('sensor.stop', {}, SENSOR_LONG_COMMAND_TIMEOUT_MS)
}

function startRecord() {
  sendSensorCommand('sensor.record')
}

function stopRecord() {
  sendSensorCommand('sensor.stop_record')
}

function startReplay() {
  sendSensorCommand('sensor.replay', {
    bag_file: selectedBagFile.value,
    loop: false
  })
}

function stopReplay() {
  sendSensorCommand('sensor.stop_replay')
}

function killAll() {
  if (confirm('确定要强制停止所有传感器进程吗？')) {
    sendSensorCommand('sensor.kill_all', {}, SENSOR_LONG_COMMAND_TIMEOUT_MS)
  }
}

// WebSocket 处理器
const handlers = {}

// 操作名称映射
const operationNames = {
  'sensor.start.result': '打开传感器',
  'sensor.stop.result': '关闭传感器',
  'sensor.record.result': '开始录制',
  'sensor.stop_record.result': '停止录制',
  'sensor.replay.result': '开始回放',
  'sensor.stop_replay.result': '停止回放',
  'sensor.kill_all.result': '强制停止'
}

onMounted(() => {
  handlers.connected = () => {
    subscribeSensorStatus()
    refreshSensorStatus()
  }

  // 注册状态更新处理器
  handlers['sensor.status'] = (data) => {
    sensorStore.updateStatus(data)
  }

  handlers['sensor.status.update'] = (data) => {
    sensorStore.updateStatus(data)
  }

  // 命令结果处理器
  handlers.error = (data) => {
    if (!sensorStore.pendingCommand?.startsWith('sensor.')) {
      return
    }

    const command = sensorStore.pendingCommand
    clearPendingCommand(command)
    toastStore.error('Sensor command failed', data.message || data.error || 'Command failed')
  }

  const resultTypes = [
    'sensor.start.result',
    'sensor.stop.result',
    'sensor.record.result',
    'sensor.stop_record.result',
    'sensor.replay.result',
    'sensor.stop_replay.result',
    'sensor.kill_all.result'
  ]

  resultTypes.forEach((type) => {
    handlers[type] = (data) => {
      clearPendingCommand(type.replace('.result', ''))
      const opName = operationNames[type] || '操作'

      if (data.success) {
        toastStore.success(`${opName}成功`, data.message)

        if (data.status) {
          sensorStore.updateStatus(data.status)
        }

        if (type === 'sensor.stop.result' || type === 'sensor.kill_all.result') {
          sensorStore.clearRecordingDuration()
        }
        if (type === 'sensor.record.result') {
          sensorStore.lastRecordingDuration = 0
        }
      } else {
        toastStore.error(`${opName}失败`, data.message || data.error || '请检查后端日志')
      }

      if (!data.status) {
        refreshSensorStatus()
      }
      if (type.includes('record')) {
        refreshFolders()
      }
    }
  })

  // 注册所有处理器后再请求/订阅状态，避免初始状态帧丢失
  Object.entries(handlers).forEach(([type, handler]) => {
    wsClient.on(type, handler)
  })

  void syncSensorStatusNow()

  // 加载录制文件夹列表
  refreshFolders()

  // 启动自动刷新（每5秒刷新一次文件夹列表）
  folderRefreshInterval = setInterval(() => {
    // 静默刷新，不显示加载状态
    sensorStore.fetchRecordingFolders()
    // 如果选中了文件夹，也刷新内容
    if (sensorStore.selectedFolder) {
      sensorStore.fetchFolderContents(sensorStore.selectedFolder)
    }
  }, 5000)

})

onUnmounted(() => {
  // 清理处理器
  Object.entries(handlers).forEach(([type, handler]) => {
    wsClient.off(type, handler)
  })

  // 清理自动刷新定时器
  if (folderRefreshInterval) {
    clearInterval(folderRefreshInterval)
    folderRefreshInterval = null
  }

  commandTimeouts.forEach((timer) => clearTimeout(timer))
  commandTimeouts.clear()
})
</script>

<style scoped>
.sensor-view {
  display: flex;
  flex-direction: column;
  gap: 16px;
  height: 100%;
}

/* 状态简报 */
.sensor-briefing {
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding: 16px;
  background: var(--bg-primary);
  border: 1px solid var(--separator);
  border-radius: var(--radius-md);
  box-shadow: var(--shadow-card);
}

.briefing-main {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
  min-width: 0;
}

.briefing-eyebrow {
  margin: 0 0 4px;
  font-size: 11px;
  line-height: 1;
  letter-spacing: 0;
  color: var(--text-secondary);
  font-family: var(--font-mono);
  font-weight: 600;
}

.briefing-main h2 {
  margin: 0;
  color: var(--text-primary);
  font-size: 22px;
  line-height: 1.18;
  font-weight: 700;
}

.briefing-status {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
  justify-content: flex-end;
}

.status-header {
  display: flex;
  align-items: center;
  gap: 12px;
  min-width: 0;
  flex-wrap: wrap;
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
  background: var(--warning-subtle);
  color: var(--warning);
}

.mode-badge.real {
  background: var(--success-subtle);
  color: var(--success);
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
  background: var(--bg-tertiary);
  color: var(--text-tertiary);
}

.status-info.status-running {
  background: var(--accent-blue-subtle);
  color: var(--accent-blue);
}

.status-info.status-recording {
  background: var(--danger-subtle);
  color: var(--danger);
}

.status-info.status-replaying {
  background: var(--accent-blue-subtle);
  color: var(--accent-blue);
}

.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: currentColor;
}

.node-count {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
}

.count-value {
  font-weight: 700;
  color: var(--accent);
}

.count-label {
  color: var(--text-secondary);
}

/* 录制时长显示 */
.recording-duration {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  border-radius: 20px;
  font-size: 13px;
  background: var(--bg-tertiary);
  color: var(--text-tertiary);
  transition: all 0.3s ease;
}

.recording-duration.recording {
  background: var(--danger-subtle);
  color: var(--danger);
  box-shadow: inset 0 0 0 1px var(--danger);
}

.duration-icon {
  font-size: 14px;
}

.duration-label {
  font-weight: 500;
}

.duration-value {
  font-weight: 700;
  font-family: var(--font-mono);
  font-size: 14px;
  letter-spacing: 0.5px;
}

/* ROS统计 */
.ros-stats {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-left: 0;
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
  color: var(--accent);
}

.stat-label {
  color: var(--text-secondary);
}

.resource-strip {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 10px;
}

.resource-tile {
  display: flex;
  flex-direction: column;
  gap: 8px;
  min-width: 0;
  padding: 10px 12px;
  border: 1px solid var(--separator);
  border-radius: 8px;
  background: var(--surface-soft);
}

.resource-meta {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 10px;
  min-width: 0;
}

.resource-label {
  font-size: 11px;
  color: var(--text-secondary);
  font-weight: 600;
}

.resource-value {
  font-family: var(--font-mono);
  font-size: 12px;
  color: var(--text-primary);
  font-weight: 600;
  text-align: right;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.resource-track {
  height: 5px;
  overflow: hidden;
  border-radius: 999px;
  background: var(--track);
}

.resource-track span {
  display: block;
  height: 100%;
  border-radius: inherit;
  background: var(--accent-blue);
  transition: width var(--duration-normal) var(--ease-out);
}

/* 操作栏 */
.action-bar {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  background: var(--bg-primary);
  border: 1px solid var(--separator);
  border-radius: var(--radius-md);
  box-shadow: var(--shadow-card);
  flex-wrap: wrap;
}

/* 按钮组 */
.btn-group {
  display: flex;
  gap: 2px;
  background: transparent;
  padding: 3px;
  border-radius: 10px;
  border: 1px solid var(--separator);
}

.btn {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  padding: 10px 18px;
  border: none;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition:
    background var(--duration-fast) var(--ease-out),
    border-color var(--duration-fast) var(--ease-out),
    color var(--duration-fast) var(--ease-out);
  white-space: nowrap;
  min-height: 42px;
}

.btn:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.btn-group .btn {
  border-radius: 7px;
  padding: 10px 16px;
}

.btn-primary {
  background: var(--success);
  color: white;
}

.btn-primary:hover:not(:disabled) {
  background: var(--success);
}

.btn-danger {
  background: var(--danger);
  color: white;
}

.btn-danger:hover:not(:disabled) {
  background: var(--danger-hover);
}

.btn-record {
  background: var(--warning);
  color: white;
}

.btn-record.recording {
  background: var(--danger);
  box-shadow: inset 0 0 0 1px var(--danger-strong);
}

.btn-record:hover:not(:disabled) {
  background: var(--warning);
}

.btn-replay {
  background: var(--accent);
  color: white;
}

.btn-replay.replaying {
  background: var(--accent-blue);
}

.btn-replay:hover:not(:disabled) {
  background: var(--accent-hover);
}

.btn-secondary {
  background: var(--bg-tertiary);
  color: var(--text-secondary);
}

.btn-secondary:hover:not(:disabled) {
  background: var(--bg-tertiary);
}

.btn-warning {
  background: var(--warning);
  color: white;
}

.btn-warning:hover:not(:disabled) {
  background: var(--warning);
}

.btn-kill {
  padding: 10px 20px;
}

.spacer {
  flex: 1;
}

.btn-icon {
  font-size: 16px;
}

.btn-label {
  font-size: 14px;
}

/* 主网格 */
.main-grid {
  display: grid;
  grid-template-columns: 1.8fr 1fr;
  gap: 16px;
  flex: 1;
  min-height: 0;
  min-width: 0;
}

.right-column {
  display: flex;
  flex-direction: column;
  gap: 16px;
  min-width: 0;
}

/* 面板 */
.panel {
  background: var(--bg-primary);
  border: 1px solid var(--separator);
  border-radius: var(--radius-md);
  box-shadow: var(--shadow-card);
  display: flex;
  flex-direction: column;
  overflow: hidden;
  min-width: 0;
}

.panel-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 16px;
  border-bottom: 1px solid var(--separator);
  background: transparent;
  gap: 8px;
  min-width: 0;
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
  min-width: 0;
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
  background: var(--bg-hover);
}

.tab-btn.active {
  background: var(--accent);
  color: white;
}

.panel-subtitle {
  font-size: 12px;
  color: var(--text-quaternary);
}

.file-count {
  font-size: 12px;
  color: var(--text-secondary);
  background: var(--separator);
  padding: 2px 8px;
  border-radius: 10px;
}

.panel-content {
  padding: 12px;
  overflow-y: auto;
  overflow-x: hidden;
  flex: 1;
  min-width: 0;
}

/* ROS图面板 */
.ros-graph-panel {
  min-height: 400px;
}

/* ROS树形结构 */
.ros-tree {
  height: 100%;
  min-width: 0;
}

.tree-list {
  display: flex;
  flex-direction: column;
  gap: 4px;
  min-width: 0;
}

.tree-item {
  border-radius: 6px;
  overflow: hidden;
  min-width: 0;
}

.tree-header {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 12px;
  background: transparent;
  cursor: pointer;
  transition: all 0.2s;
  border-radius: 6px;
  min-width: 0;
}

.tree-header:hover {
  background: var(--separator);
}

.tree-header.expanded {
  background: var(--accent-blue-subtle);
  border-radius: 6px 6px 0 0;
}

.tree-toggle {
  font-size: 10px;
  color: var(--text-quaternary);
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
  font-family: var(--font-mono);
}

.tree-badge {
  font-size: 10px;
  padding: 2px 6px;
  border-radius: 10px;
  background: var(--accent-blue-subtle);
  color: var(--accent-blue);
  font-weight: 500;
  flex-shrink: 0;
}

.tree-badge.sub {
  background: var(--accent-subtle);
  color: var(--accent);
}

.tree-type {
  font-size: 10px;
  padding: 2px 6px;
  border-radius: 4px;
  background: var(--accent-blue-subtle);
  color: var(--accent-blue);
  font-family: var(--font-mono);
  max-width: 120px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  flex-shrink: 0;
}

.tree-children {
  padding: 8px 12px 12px 36px;
  background: transparent;
  border-radius: 0 0 6px 6px;
  display: flex;
  flex-direction: column;
  gap: 12px;
  min-width: 0;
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
  border-bottom: 1px solid var(--separator);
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
  min-width: 0;
}

.tree-leaf:hover {
  background: var(--bg-hover);
}

.leaf-icon {
  font-size: 10px;
}

.leaf-name {
  flex: 1;
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-family: var(--font-mono);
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
  background: transparent;
  transition: all 0.2s;
}

.node-item:last-child {
  margin-bottom: 0;
}

.node-item.running {
  background: var(--success-subtle);
  border: 1px solid var(--separator);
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
  box-shadow: var(--shadow-card);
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
  color: var(--text-quaternary);
  margin-top: 2px;
}

.node-process {
  display: flex;
  align-items: center;
  gap: 6px;
  min-width: 0;
}

.process-info {
  display: flex;
  flex-direction: column;
  gap: 2px;
  align-items: flex-end;
}

.pid-badge,
.pgid-badge {
  font-size: 10px;
  font-family: var(--font-mono);
  padding: 2px 6px;
  border-radius: 4px;
  font-weight: 500;
}

.pid-badge {
  background: var(--accent-blue-subtle);
  color: var(--accent-blue);
}

.pgid-badge {
  background: var(--accent-blue-subtle);
  color: var(--accent-blue);
}

.status-badge {
  font-size: 11px;
  padding: 4px 8px;
  border-radius: 4px;
  font-weight: 500;
}

.status-badge.stopped {
  background: var(--bg-tertiary);
  color: var(--text-tertiary);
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
  background: var(--bg-tertiary);
  color: var(--text-tertiary);
}

.node-status.running,
.node-status.alive {
  background: var(--success-subtle);
  color: var(--success);
}

.node-status.starting {
  background: var(--warning-subtle);
  color: var(--warning);
}

.node-status.error {
  background: var(--danger-subtle);
  color: var(--danger);
}

/* 空状态 */
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 48px 32px;
  color: var(--text-quaternary);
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
  background: transparent;
  cursor: pointer;
  transition: all 0.2s;
}

.bag-item:hover {
  background: var(--accent-blue-subtle);
}

.bag-item.selected {
  background: var(--accent-blue-subtle);
  border: 1px solid var(--accent);
}

.bag-icon {
  font-size: 16px;
}

.bag-name {
  font-size: 12px;
  font-family: var(--font-mono);
  color: var(--text-primary);
  word-break: break-all;
}

/* 录制文件浏览器 */
.recording-browser-panel {
  flex: 1;
  min-height: 200px;
}

.recording-browser {
  display: flex;
  flex-direction: column;
  gap: 12px;
  min-width: 0;
}

.folder-select {
  padding: 4px;
}

.folder-dropdown {
  width: 100%;
  padding: 8px 12px;
  border-radius: 8px;
  border: 1px solid var(--separator);
  background: var(--bg-primary);
  color: var(--text-primary);
  font-size: 13px;
  cursor: pointer;
}

.folder-dropdown option {
  background: var(--bg-primary);
  color: var(--text-primary);
}

:global(html[data-theme="dark"]) .folder-dropdown,
:global(html[data-theme="dark"]) .folder-dropdown option {
  background: var(--panel);
  color: var(--text);
}

.folder-dropdown:focus {
  outline: none;
  border-color: var(--accent);
}

/* 文件夹卡片列表 - 默认隐藏 */
.folder-select-cards {
  display: none;
  gap: 8px;
  overflow-x: auto;
  overflow-y: hidden;
  padding: 4px;
  -webkit-overflow-scrolling: touch;
  scrollbar-width: none;

  /* 关键：确保容器不会撑宽父元素 */
  width: 100%;
  max-width: 100%;
  box-sizing: border-box;
}

.folder-select-cards::-webkit-scrollbar {
  display: none;
}

.folder-card {
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
  gap: 4px;
  padding: 10px 14px;
  background: var(--bg-tertiary);
  border: 1px solid var(--separator);
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.2s;

  /* 关键：限制最大宽度，防止内容溢出 */
  width: 140px;
  max-width: 140px;
  min-width: 140px;
  -webkit-tap-highlight-color: transparent;

  /* 关键：确保内容不会撑开卡片 */
  overflow: hidden;
  box-sizing: border-box;
}

.folder-card:hover {
  border-color: var(--accent);
  background: var(--bg-hover);
}

.folder-card.active {
  border-color: var(--accent);
  background: var(--accent-subtle);
}

.folder-card-date {
  font-size: 11px;
  color: var(--text-secondary);
  font-weight: 500;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.folder-card-name {
  display: block;
  font-size: 12px;
  color: var(--text-primary);
  font-weight: 600;
  font-family: var(--font-mono);
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  max-width: 100%;
}

.folder-card-empty {
  flex-shrink: 0;
  padding: 12px 16px;
  background: var(--bg-tertiary);
  border: 1px dashed var(--separator);
  border-radius: 10px;
  font-size: 13px;
  color: var(--text-secondary);
  text-align: center;
}

.btn-refresh {
  background: none;
  border: none;
  cursor: pointer;
  font-size: 16px;
  padding: 4px;
  border-radius: 4px;
  transition: all 0.2s;
}

.btn-refresh:hover:not(:disabled) {
  background: var(--bg-hover);
}

.btn-refresh:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.spin {
  display: inline-block;
  transform: rotate(180deg);
  transition: transform var(--duration-slow) var(--ease-out);
}

.folder-contents {
  display: flex;
  flex-direction: column;
  gap: 8px;
  min-width: 0;
}

.folder-info {
  display: flex;
  justify-content: flex-end;
  padding: 4px 8px;
  font-size: 12px;
  color: var(--text-secondary);
  border-bottom: 1px solid var(--border-subtle);
}

.contents-list {
  display: flex;
  flex-direction: column;
  gap: 6px;
  min-width: 0;
}

.content-item {
  border-radius: 8px;
  background: var(--bg-tertiary);
  overflow: hidden;
  min-width: 0;
}

.content-item.rosbag {
  background: var(--warning-subtle);
  border: 1px solid var(--separator);
}

.content-item.rosbag.active {
  background: var(--danger-subtle);
  border: 1px solid var(--danger);
}

.content-main {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 12px;
  cursor: pointer;
  transition: all 0.2s;
  -webkit-tap-highlight-color: transparent;
  user-select: none;
  min-width: 0;
}

.content-main:hover {
  background: var(--bg-hover);
}

.content-main:active {
  background: var(--bg-hover);
}

.content-icon {
  font-size: 18px;
  flex-shrink: 0;
}

.content-info {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 0;
}

.content-name {
  font-size: 14px;
  font-weight: 500;
  color: var(--text-primary);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.content-meta {
  font-size: 11px;
  color: var(--text-secondary);
  font-family: var(--font-mono);
}

.content-size {
  font-size: 12px;
  color: var(--text-secondary);
  font-family: var(--font-mono);
}

.recording-badge {
  font-size: 11px;
  color: var(--danger);
  font-weight: 600;
  flex-shrink: 0;
  white-space: nowrap;
}

.expand-icon {
  font-size: 10px;
  color: var(--text-tertiary);
  width: 16px;
  text-align: center;
}

.bag-files {
  border-top: 1px solid var(--line);
  background: rgba(255, 255, 255, 0.5);
  min-width: 0;
}

.bag-file-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 12px 10px 40px;
  cursor: pointer;
  transition: all 0.2s;
  border-bottom: 1px solid var(--line);
  -webkit-tap-highlight-color: transparent;
  user-select: none;
  min-width: 0;
}

.bag-file-item:last-child {
  border-bottom: none;
}

.bag-file-item:hover {
  background: var(--bg-hover);
}

.bag-file-item:active {
  background: var(--bg-hover);
}

.bag-file-item.selected {
  background: var(--accent-blue-subtle);
}

.bag-file-item.active {
  background: rgba(220, 38, 38, 0.1);
}

.bag-status {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: var(--text-tertiary);
  flex-shrink: 0;
  &.active {
    background: var(--danger);
  }
}

.dot-green {
  display: inline-block;
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--success);
}

.dot-blue {
  display: inline-block;
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--accent-blue);
}

.bag-file-info {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 0;
}

.bag-file-name {
  display: block;
  font-size: 13px;
  font-family: var(--font-mono);
  color: var(--text-primary);
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.bag-file-size {
  font-size: 11px;
  color: var(--text-secondary);
  font-family: var(--font-mono);
}

/* 错误面板 */
.error-panel {
  border: 1px solid var(--separator);
}

.error-panel .panel-header {
  background: var(--danger-subtle);
  color: var(--danger);
}

.error-message {
  color: var(--danger);
  font-size: 13px;
  margin: 0;
}

.btn-close {
  background: none;
  border: none;
  color: var(--danger);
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
  background: var(--bg-hover);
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
  border-bottom: 1px solid var(--separator);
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
  background: var(--warning-subtle);
  padding: 10px 12px;
  border-radius: 6px;
  margin-top: 8px;
  color: var(--warning);
}

/* 响应式 - 平板 */
@media (max-width: 1024px) {
  .main-grid {
    grid-template-columns: 1fr;
  }

  .right-column {
    flex-flow: row wrap;
  }

  .recording-browser-panel,
  .help-panel {
    flex: 1;
    min-width: 280px;
  }
}

/* 响应式 - 手机 */
@media (max-width: 768px) {
  .sensor-view {
    gap: 12px;
  }

  .sensor-briefing {
    padding: 12px;
  }

  .briefing-main {
    flex-direction: column;
    gap: 10px;
  }

  .briefing-status {
    justify-content: flex-start;
  }

  .resource-strip {
    grid-template-columns: 1fr;
  }

  /* 状态栏优化 */
  .status-header {
    flex-wrap: wrap;
    gap: 8px;
  }

  .mode-badge {
    font-size: 12px;
    padding: 4px 10px;
  }

  .status-info {
    font-size: 12px;
    padding: 4px 10px;
  }

  .node-count {
    font-size: 12px;
  }

  .recording-duration {
    font-size: 12px;
    padding: 4px 10px;
  }

  .ros-stats {
    display: none;
  }

  /* 操作栏优化 - 重新设计为网格布局 */
  .action-bar {
    display: grid;
    grid-template-columns: 1fr;
    gap: 10px;
    padding: 12px;
    justify-content: stretch;
  }

  .btn-group {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 2px;
    padding: 3px;
    border-radius: 12px;
  }

  .btn-group .btn {
    flex: 1;
    padding: 12px 4px;
    font-size: 12px;
    min-height: 56px;
    border-radius: 9px;
    flex-direction: row;
    gap: 4px;
    justify-content: center;
  }

  .btn-icon {
    font-size: 16px;
  }

  .btn-label {
    font-size: 12px;
    font-weight: 600;
    white-space: nowrap;
  }

  .btn-kill {
    grid-column: span 1;
    flex-direction: row;
    padding: 14px 20px;
    justify-content: center;
    gap: 8px;
  }

  .btn-kill .btn-icon {
    font-size: 20px;
  }

  .btn-kill .btn-label {
    font-size: 15px;
  }

  .spacer {
    display: none;
  }

  /* 主内容区优化 */
  .main-grid {
    gap: 12px;
  }

  .right-column {
    flex-direction: column;
    gap: 12px;
  }

  /* 录制文件浏览器手机优化 */
  .recording-browser-panel {
    min-height: auto;
  }

  .panel-header {
    padding: 10px 12px;
    flex-wrap: wrap;
    align-items: flex-start;
  }

  .panel-header h3 {
    font-size: 13px;
  }

  .panel-content {
    padding: 10px;
  }

  /* 文件夹选择下拉框优化 - 隐藏下拉框，显示卡片 */
  .folder-select-dropdown {
    display: none;
  }

  .folder-select-cards {
    display: grid;
    grid-template-columns: 1fr;
    max-width: 100%;
    overflow-x: hidden;
    overflow-y: auto;
    max-height: 320px;
    scrollbar-width: thin;
    scrollbar-color: var(--accent) transparent;
    padding-right: 4px;
  }

  .folder-select-cards::-webkit-scrollbar {
    display: block;
    width: 6px;
  }

  .folder-select-cards::-webkit-scrollbar-thumb {
    background: var(--accent);
    border-radius: 999px;
  }

  .folder-select-cards::-webkit-scrollbar-track {
    background: transparent;
  }

  .folder-card {
    width: 100%;
    min-width: 0;
    max-width: none;
    padding: 12px 14px;
    box-sizing: border-box;
    min-height: 72px;
    justify-content: center;
  }

  .folder-card-date {
    font-size: 13px;
    color: var(--text-primary);
    font-family: var(--font-mono);
    font-weight: 600;
  }

  .folder-card-name {
    font-size: 12px;
    line-height: 1.35;
    color: var(--text-secondary);
    max-width: 100%;
    white-space: normal;
    display: -webkit-box;
    -webkit-box-orient: vertical;
    -webkit-line-clamp: 1;
  }

  /* 文件夹内容列表优化 */
  .contents-list {
    gap: 10px;
  }

  .content-item {
    border-radius: 10px;
  }

  .content-main {
    padding: 14px 12px;
    min-height: 56px;
  }

  .content-icon {
    font-size: 22px;
  }

  .content-name {
    font-size: 15px;
  }

  .content-meta {
    font-size: 12px;
  }

  .expand-icon {
    font-size: 14px;
    width: 24px;
  }

  .recording-badge {
    font-size: 12px;
    padding: 3px 8px;
    border-radius: 10px;
    background: rgba(220, 38, 38, 0.1);
  }

  /* Bag文件列表优化 */
  .bag-files {
    background: rgba(255, 255, 255, 0.7);
  }

  .bag-file-item {
    padding: 14px 12px 14px 48px;
    min-height: 52px;
  }

  .bag-file-name {
    font-size: 14px;
  }

  .bag-file-size {
    font-size: 12px;
  }

  .bag-status {
    font-size: 14px;
  }

  /* 空状态优化 */
  .empty-state {
    padding: 32px 20px;
  }

  .empty-icon {
    font-size: 36px;
  }

  .empty-text {
    font-size: 13px;
  }

  /* 帮助面板优化 */
  .help-panel {
    display: none; /* 手机上隐藏帮助面板以节省空间 */
  }

  /* ROS图面板优化 */
  .ros-graph-panel {
    min-height: 300px;
  }

  .tab-btn {
    padding: 6px 10px;
    font-size: 12px;
    flex: 0 0 auto;
  }

  .panel-tabs {
    width: 100%;
    overflow-x: auto;
    overflow-y: hidden;
    padding-bottom: 2px;
    -webkit-overflow-scrolling: touch;
    scrollbar-width: none;
  }

  .panel-tabs::-webkit-scrollbar {
    display: none;
  }

  .tree-header {
    padding: 12px;
    min-height: 44px;
    flex-wrap: wrap;
  }

  .tree-icon {
    font-size: 18px;
  }

  .tree-name {
    font-size: 14px;
    flex: 1 1 calc(100% - 44px);
    min-width: 0;
  }

  .tree-toggle {
    font-size: 12px;
    width: 20px;
  }

  .tree-badge,
  .tree-type {
    font-size: 11px;
    padding: 3px 8px;
    max-width: calc(100% - 40px);
  }

  .tree-children {
    padding: 10px 12px 12px 40px;
  }

  .tree-leaf {
    padding: 6px 10px;
    font-size: 12px;
  }

  /* 进程列表优化 */
  .node-item {
    padding: 10px;
    gap: 10px;
    flex-wrap: wrap;
    align-items: flex-start;
  }

  .node-icon {
    width: 36px;
    height: 36px;
    font-size: 18px;
  }

  .node-name {
    font-size: 13px;
  }

  .node-detail {
    font-size: 11px;
  }

  .pid-badge,
  .pgid-badge {
    font-size: 10px;
  }

  .node-status {
    font-size: 11px;
    padding: 4px 8px;
    min-width: 48px;
  }

  .node-process {
    margin-left: auto;
  }
}

/* 小屏手机额外优化 */
@media (max-width: 480px) {
  .sensor-briefing {
    padding: 10px;
  }

  .briefing-main h2 {
    font-size: 20px;
  }

  .mode-badge,
  .status-info {
    font-size: 11px;
    padding: 3px 8px;
  }

  .recording-duration {
    font-size: 11px;
    padding: 3px 8px;
  }

  .duration-value {
    font-size: 12px;
  }

  /* 操作栏 - 更紧凑的布局 */
  .action-bar {
    grid-template-columns: 1fr;
    gap: 8px;
    padding: 10px;
  }

  .btn-group {
    border-radius: 10px;
    padding: 2px;
  }

  .btn-group .btn {
    padding: 10px 2px;
    font-size: 11px;
    min-height: 48px;
    flex-direction: row;
    gap: 3px;
  }

  .btn-icon {
    font-size: 14px;
  }

  .btn-label {
    font-size: 11px;
  }

  .btn-kill {
    grid-column: span 1;
    padding: 12px 16px;
  }

  .panel-content {
    padding: 8px;
  }

  .folder-card {
    padding: 10px 12px;
  }

  .folder-card-date {
    font-size: 11px;
  }

  .folder-card-name {
    font-size: 12px;
    max-width: 100%;
  }

  .tree-badge,
  .tree-type {
    max-width: 100%;
  }

  .content-main {
    padding: 12px 10px;
    min-height: 52px;
    gap: 8px;
  }

  .content-icon {
    font-size: 20px;
  }

  .content-name {
    font-size: 14px;
  }

  .bag-file-item {
    padding: 12px 10px 12px 40px;
    min-height: 48px;
  }

  .bag-file-name {
    font-size: 13px;
  }

  .tree-header {
    padding: 10px;
  }

  .tree-children {
    padding: 8px 10px 10px 32px;
  }
}

/* Industrial density pass: keep controls compact and make panels feel like a console. */
.sensor-view {
  gap: var(--space-3);
}

.sensor-briefing,
.action-bar,
.panel {
  border: 1px solid var(--separator);
  border-radius: var(--radius-md);
  box-shadow: var(--shadow-card);
}

.action-bar {
  padding: var(--space-3) var(--space-4);
}

.status-header {
  gap: var(--space-3);
}

.mode-badge,
.status-info,
.recording-duration {
  border-radius: var(--radius-md);
}

.action-bar {
  gap: var(--space-2);
}

.btn {
  min-height: 38px;
  padding: 8px 14px;
  border-radius: var(--radius-md);
}

.btn-group {
  border-radius: var(--radius-md);
}

.btn-primary:hover:not(:disabled),
.btn-danger:hover:not(:disabled),
.btn-record:hover:not(:disabled),
.btn-replay:hover:not(:disabled),
.btn-warning:hover:not(:disabled) {
  transform: none;
  box-shadow: none;
}

.btn-danger:hover:not(:disabled) {
  background: var(--danger-hover);
}

.btn-replay:hover:not(:disabled),
.btn-warning:hover:not(:disabled) {
  background: var(--accent-hover);
}

.main-grid {
  grid-template-columns: minmax(0, 1.7fr) minmax(320px, 0.9fr);
  gap: var(--space-3);
}

.right-column {
  gap: var(--space-3);
}

.panel {
  border-radius: var(--radius-md);
}

.panel-header {
  padding: var(--space-3) var(--space-4);
}

.panel-content {
  padding: var(--space-3);
}

.ros-graph-panel {
  min-height: 440px;
}

.help-panel {
  display: block;
  flex: 0 0 auto;
}

.help-summary {
  display: flex;
  align-items: center;
  justify-content: space-between;
  min-height: 40px;
  padding: 0 var(--space-4);
  color: var(--text-secondary);
  cursor: pointer;
  font-size: var(--text-sm);
  font-weight: var(--weight-semibold);
  list-style: none;
}

.help-summary::-webkit-details-marker {
  display: none;
}

.help-panel:not([open]) .panel-header,
.help-panel:not([open]) .panel-content {
  display: none;
}

@media (max-width: 1024px) {
  .main-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 768px) {
  .help-panel {
    display: none;
  }
}
</style>
