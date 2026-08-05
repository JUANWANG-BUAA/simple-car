import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { SensorManagerState, SensorNodeInfo, ProcessInfo, RosNodeInfo, RosTopicInfo } from '@/types'
import { apiFetch } from '@/utils/api'
import { createDefaultNodes, createStoppedProcess } from '@/stores/sensors/defaults'
import { useRecordingTimer } from '@/composables/useRecordingTimer'

// 格式化录制时长为 mm:ss
function formatDuration(seconds: number): string {
  const mins = Math.floor(seconds / 60)
  const secs = Math.floor(seconds % 60)
  return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`
}

export const useSensorStore = defineStore('sensors', () => {
  // ==================== State ====================
  const mode = ref<'real' | 'simulation'>('simulation')

  const roscore = ref<ProcessInfo>({
    pid: null,
    pgid: null,
    name: 'roscore',
    alive: false,
    start_time: null
  })

  const nodes = ref<Record<string, SensorNodeInfo>>(createDefaultNodes())

  const recordStatus = ref<'idle' | 'recording' | 'replaying'>('idle')
  const recordProcess = ref<ProcessInfo>(createStoppedProcess('kitti_recorder'))
  const replayProcess = ref<ProcessInfo>(createStoppedProcess('rosbag_play'))
  const bagFiles = ref<string[]>([])
  const recordingFolders = ref<Array<{ name: string; created: number; created_str: string }>>([])
  const selectedFolder = ref<string | null>(null)
  const folderContents = ref<{
    folder_name: string
    total_size: number
    total_size_str: string
    contents: Array<{
      name: string
      size: number
      size_str: string
      type: string
      bag_files: Array<{ name: string; size: number; size_str: string; is_active: boolean }> | null
    }>
  } | null>(null)
  const errorMessage = ref<string | null>(null)
  const loading = ref(false)
  const pendingCommand = ref<string | null>(null)

  // 录制计时
  const {
    recordingStartTime,
    recordingDuration,
    recordingTimer,
    lastRecordingDuration,
    startRecordingTimer,
    stopRecordingTimer,
    clearRecordingDuration
  } = useRecordingTimer()

  // 系统资源信息
  const systemResources = ref<{
    cpu_percent: number
    memory_percent: number
    memory_used_gb: number
    memory_total_gb: number
    disk_percent: number
    disk_used_gb: number
    disk_total_gb: number
  } | null>(null)

  // ROS图信息
  const rosNodes = ref<RosNodeInfo[]>([])
  const rosTopics = ref<RosTopicInfo[]>([])
  const expandedNodes = ref<Set<string>>(new Set())
  const expandedTopics = ref<Set<string>>(new Set())

  // ==================== Getters ====================
  const isSimulation = computed(() => mode.value === 'simulation')
  const isRecording = computed(() => recordStatus.value === 'recording')
  const isReplaying = computed(() => recordStatus.value === 'replaying')
  const runningNodesCount = computed(() => {
    return Object.values(nodes.value).filter((n) => n.status === 'running').length
  })
  const totalNodesCount = computed(() => Object.keys(nodes.value).length)
  const hasAnyRunning = computed(() => {
    return roscore.value.alive || runningNodesCount.value > 0
  })
  const isCommandPending = computed(() => pendingCommand.value !== null)

  // 运行中的ROS节点数
  const runningRosNodesCount = computed(() => rosNodes.value.filter((n) => n.alive).length)

  // 活跃的Topic数
  const activeTopicsCount = computed(() => rosTopics.value.length)
  const statusText = computed(() => {
    if (isRecording.value) return '录制中'
    if (isReplaying.value) return '回放中'
    if (hasAnyRunning.value) return '运行中'
    return '已停止'
  })

  const statusClass = computed(() => {
    if (isRecording.value) return 'status-recording'
    if (isReplaying.value) return 'status-replaying'
    if (hasAnyRunning.value) return 'status-running'
    return 'status-stopped'
  })

  // 录制时长显示文本
  const recordingDurationText = computed(() => {
    if (isRecording.value && recordingStartTime.value) {
      return formatDuration(recordingDuration.value)
    }
    // 停止录制后显示上次录制时长
    if (lastRecordingDuration.value > 0) {
      return formatDuration(lastRecordingDuration.value)
    }
    return null
  })

  // ==================== Actions ====================
  function updateStatus(status: Partial<SensorManagerState>) {
    if (!status) return

    if (status.mode) mode.value = status.mode
    if (status.error_message !== undefined) errorMessage.value = status.error_message

    if (status.roscore) {
      roscore.value = { ...roscore.value, ...status.roscore }
    }

    if (status.nodes) {
      for (const [name, nodeData] of Object.entries(status.nodes)) {
        if (nodes.value[name]) {
          nodes.value[name] = { ...nodes.value[name], ...(nodeData as SensorNodeInfo) }
        }
      }
    }

    if (status.record_status) {
      // 使用 setRecordStatus 来触发自制计时器
      setRecordStatus(status.record_status as 'idle' | 'recording' | 'replaying')
    }
    if (status.record_process) {
      recordProcess.value = { ...recordProcess.value, ...status.record_process }
    }
    if (status.replay_process) {
      replayProcess.value = { ...replayProcess.value, ...status.replay_process }
    }
    if (status.bag_files) {
      bagFiles.value = status.bag_files
    }

    // 更新ROS图信息
    if (status.ros_nodes) {
      rosNodes.value = status.ros_nodes
    }
    if (status.ros_topics) {
      rosTopics.value = status.ros_topics
    }

    // 更新系统资源信息
    if (status.system_resources) {
      systemResources.value = status.system_resources
    }
  }

  function setLoading(value: boolean) {
    loading.value = value
  }

  function setPendingCommand(command: string | null) {
    pendingCommand.value = command
    loading.value = command !== null
  }

  function setRecordStatus(status: 'idle' | 'recording' | 'replaying') {
    const prevStatus = recordStatus.value
    recordStatus.value = status

    // 开始录制 - 启动计时（如果已经在录制但计时器没启动，也重新启动）
    if (status === 'recording') {
      if (prevStatus !== 'recording' || !recordingTimer.value) {
        startRecordingTimer()
      }
    }
    // 停止录制 - 停止计时并保存时长
    else if (prevStatus === 'recording') {
      stopRecordingTimer()
    }
  }

  function clearError() {
    errorMessage.value = null
  }

  async function fetchStatus(): Promise<boolean> {
    setLoading(true)
    try {
      const response = await apiFetch('/api/sensors/status')
      if (!response.ok) {
        return false
      }
      const data = await response.json()
      updateStatus(data)
      return true
    } catch (e) {
      console.error('Failed to fetch sensor status:', e)
      return false
    } finally {
      setLoading(false)
    }
  }

  // ROS节点展开/折叠
  function toggleNodeExpand(nodeName: string) {
    if (expandedNodes.value.has(nodeName)) {
      expandedNodes.value.delete(nodeName)
    } else {
      expandedNodes.value.add(nodeName)
    }
  }

  function isNodeExpanded(nodeName: string): boolean {
    return expandedNodes.value.has(nodeName)
  }

  // ROS Topic展开/折叠
  function toggleTopicExpand(topicName: string) {
    if (expandedTopics.value.has(topicName)) {
      expandedTopics.value.delete(topicName)
    } else {
      expandedTopics.value.add(topicName)
    }
  }

  function isTopicExpanded(topicName: string): boolean {
    return expandedTopics.value.has(topicName)
  }

  // 录制文件夹相关
  function setRecordingFolders(folders: Array<{ name: string; created: number; created_str: string }>) {
    recordingFolders.value = folders
  }

  function selectFolder(folderName: string | null) {
    selectedFolder.value = folderName
    if (folderName) {
      fetchFolderContents(folderName)
    } else {
      folderContents.value = null
    }
  }

  function setFolderContents(contents: typeof folderContents.value) {
    folderContents.value = contents
  }

  async function fetchRecordingFolders() {
    try {
      const response = await apiFetch('/api/recordings/folders')
      if (response.ok) {
        const data = await response.json()
        setRecordingFolders(data.folders)
      }
    } catch (e) {
      console.error('Failed to fetch recording folders:', e)
    }
  }

  async function fetchFolderContents(folderName: string) {
    try {
      const response = await apiFetch(`/api/recordings/folder/${encodeURIComponent(folderName)}`)
      if (response.ok) {
        const data = await response.json()
        setFolderContents(data)
      }
    } catch (e) {
      console.error('Failed to fetch folder contents:', e)
    }
  }

  return {
    mode,
    roscore,
    nodes,
    recordStatus,
    recordProcess,
    replayProcess,
    bagFiles,
    recordingFolders,
    selectedFolder,
    folderContents,
    errorMessage,
    loading,
    pendingCommand,
    lastRecordingDuration,
    systemResources,
    rosNodes,
    rosTopics,
    expandedNodes,
    expandedTopics,
    isSimulation,
    isRecording,
    isReplaying,
    runningNodesCount,
    totalNodesCount,
    hasAnyRunning,
    isCommandPending,
    statusText,
    statusClass,
    recordingDurationText,
    runningRosNodesCount,
    activeTopicsCount,
    updateStatus,
    setLoading,
    setPendingCommand,
    setRecordStatus,
    clearRecordingDuration,
    clearError,
    fetchStatus,
    toggleNodeExpand,
    isNodeExpanded,
    toggleTopicExpand,
    isTopicExpanded,
    setRecordingFolders,
    selectFolder,
    setFolderContents,
    fetchRecordingFolders,
    fetchFolderContents
  }
})
