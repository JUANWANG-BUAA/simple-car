<template>
  <div class="sensor-view">
    <!-- 顶部状态简报 -->
    <SensorBriefing />

    <!-- 操作按钮区 -->
    <SensorControlBar
      :selected-bag-file="selectedBagFile"
      @start-sensors="startSensors"
      @stop-sensors="stopSensors"
      @start-record="startRecord"
      @stop-record="stopRecord"
      @start-replay="startReplay"
      @stop-replay="stopReplay"
      @kill-all="killAll"
    />

    <!-- 主内容区 -->
    <div class="main-grid">
      <!-- 左侧：ROS图（节点和Topic树形结构） -->
      <RosGraphPanel />

      <!-- 右侧：录制文件浏览器和日志 -->
      <div class="right-column">
        <!-- 录制文件浏览器 -->
        <RecordingPanel
          v-model:selected-bag-file="selectedBagFile"
          :loading-folders="loadingFolders"
          @refresh="refreshFolders"
        />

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

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import { useSensorStore } from '../stores/sensors'
import { useToastStore } from '../stores/toast'
import wsClient from '../utils/websocket'
import { Icon } from '../components/ui'
import SensorBriefing from '../components/sensor/SensorBriefing.vue'
import SensorControlBar from '../components/sensor/SensorControlBar.vue'
import RosGraphPanel from '../components/sensor/RosGraphPanel.vue'
import RecordingPanel from '../components/sensor/RecordingPanel.vue'
import { useCommandLifecycle } from '../composables/useCommandLifecycle'
import { useSensorStatusSync } from '../composables/useSensorStatusSync'

const sensorStore = useSensorStore()
const toastStore = useToastStore()
const selectedBagFile = ref<string | null>(null)

// 录制文件浏览器状态
const loadingFolders = ref(false)
const SENSOR_LONG_COMMAND_TIMEOUT_MS = 75000
let folderRefreshInterval: ReturnType<typeof setInterval> | null = null // 自动刷新定时器

const { refreshSensorStatus, syncSensorStatusNow, registerSensorStatusHandlers } = useSensorStatusSync(
  sensorStore,
  wsClient
)

const { sendCommand: sendSensorCommand, clearPendingCommand } = useCommandLifecycle({
  isPending: () => sensorStore.isCommandPending,
  getPendingCommand: () => sensorStore.pendingCommand,
  setPendingCommand: (command) => sensorStore.setPendingCommand(command),
  send: (command, data) => wsClient.send(command, data),
  onSendFailure: () => {
    toastStore.error('发送失败', 'WebSocket 未连接，命令未发送')
  },
  onTimeout: (command) => {
    toastStore.error('操作超时', `命令 ${command} 等待后端响应超时`)
  }
})

// 录制文件浏览器方法
async function refreshFolders() {
  loadingFolders.value = true
  await sensorStore.fetchRecordingFolders()
  loadingFolders.value = false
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
  if (!selectedBagFile.value) {
    // 未选中 bag 时不发命令，避免后端收到空 bag_file
    toastStore.warning('未选择回放文件', '请先在录制文件列表中选择一个 bag 文件')
    return
  }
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
const handlers: Record<string, (data: any) => void> = {}

// 操作名称映射
const operationNames: Record<string, string> = {
  'sensor.start.result': '打开传感器',
  'sensor.stop.result': '关闭传感器',
  'sensor.record.result': '开始录制',
  'sensor.stop_record.result': '停止录制',
  'sensor.replay.result': '开始回放',
  'sensor.stop_replay.result': '停止回放',
  'sensor.kill_all.result': '强制停止'
}

onMounted(() => {
  registerSensorStatusHandlers(handlers)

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
})
</script>

<style scoped lang="scss">
@use '../styles/design-system.scss' as *;
@use '../styles/mixins-v2.scss' as *;

.sensor-view {
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
  height: 100%;
}

/* 主网格 */
.main-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.7fr) minmax(320px, 0.9fr);
  gap: var(--space-3);
  flex: 1;
  min-height: 0;
  min-width: 0;
}

.right-column {
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
  min-width: 0;
}

/* 面板（错误面板 / 帮助面板） */
.panel {
  @include panel-card;
}

.panel-header {
  @include panel-header;
}

.panel-content {
  @include panel-content;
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
  font-size: var(--text-sm);
  margin: 0;
}

.btn-close {
  background: none;
  border: none;
  color: var(--danger);
  cursor: pointer;
  font-size: var(--text-base);
  padding: 0;
  width: 24px;
  height: 24px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: var(--radius-xs);

  &:hover {
    background: var(--bg-hover);
  }
}

/* 帮助面板 */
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

.help-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: var(--space-2) 0;
  border-bottom: 1px solid var(--separator);
  font-size: var(--text-xs);
  color: var(--text-secondary);

  &:last-child {
    border-bottom: none;
  }
}

.help-icon {
  font-size: var(--text-xs);
}

.simulation-hint {
  background: var(--warning-subtle);
  padding: 10px var(--space-3);
  border-radius: var(--radius-xs);
  margin-top: var(--space-2);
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

@include mobile {
  /* 主内容区优化 */
  .main-grid {
    gap: var(--space-3);
  }

  .right-column {
    flex-direction: column;
    gap: var(--space-3);
  }

  .panel-header {
    padding: 10px var(--space-3);
    flex-wrap: wrap;
    align-items: flex-start;

    h3 {
      font-size: var(--text-sm);
    }
  }

  .panel-content {
    padding: 10px;
  }

  /* 帮助面板优化：手机上隐藏帮助面板以节省空间 */
  .help-panel {
    display: none;
  }
}

/* 小屏手机额外优化 */
@media (max-width: 480px) {
  .panel-content {
    padding: var(--space-2);
  }
}
</style>
