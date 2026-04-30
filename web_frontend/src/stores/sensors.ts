import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { SensorManagerState, SensorNodeInfo, ProcessInfo, RosNodeInfo, RosTopicInfo } from '@/types'
import { apiFetch } from '@/utils/api'

// 格式化录制时长为 mm:ss
function formatDuration(seconds: number): string {
  const mins = Math.floor(seconds / 60)
  const secs = Math.floor(seconds % 60)
  return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`
}

function createStoppedProcess(name: string): ProcessInfo {
  return {
    pid: null,
    pgid: null,
    name,
    alive: false,
    start_time: null
  }
}

export const useSensorStore = defineStore('sensors', () => {
  // ==================== State ====================
  const mode = ref<'real' | 'simulation'>('simulation')
  const available = ref(true)
  
  const roscore = ref<ProcessInfo>({
    pid: null,
    pgid: null,
    name: 'roscore',
    alive: false,
    start_time: null
  })
  
  const nodes = ref<Record<string, SensorNodeInfo>>({
    sensorgps: {
      name: 'sensorgps',
      package: 'sensorgps',
      launch: 'sensorgps.launch',
      status: 'stopped',
      process: createStoppedProcess('sensorgps'),
      topics: []
    },
    camera_publisher: {
      name: 'camera_publisher',
      package: 'opencv_camera_publisher',
      launch: 'camera_publisher.launch',
      status: 'stopped',
      process: createStoppedProcess('camera_publisher'),
      topics: []
    },
    zed2: {
      name: 'zed2',
      package: 'zed_wrapper',
      launch: 'zed2.launch',
      status: 'stopped',
      process: createStoppedProcess('zed2'),
      topics: []
    },
    camera_compress: {
      name: 'camera_compress',
      package: 'opencv_camera_publisher',
      launch: 'camera_compress.launch',
      status: 'stopped',
      process: createStoppedProcess('camera_compress'),
      topics: []
    },
    livox: {
      name: 'livox',
      package: 'livox_ros_driver2',
      launch: 'rviz_HAP.launch',
      status: 'stopped',
      process: createStoppedProcess('livox'),
      topics: []
    }
  })
  
  const recordStatus = ref<'idle' | 'recording' | 'replaying'>('idle')
  const recordProcess = ref<ProcessInfo>(createStoppedProcess('kitti_recorder'))
  const replayProcess = ref<ProcessInfo>(createStoppedProcess('rosbag_play'))
  const bagFiles = ref<string[]>([])
  const recordingFolders = ref<Array<{name: string, created: number, created_str: string}>>([])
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
      bag_files: Array<{name: string, size: number, size_str: string, is_active: boolean}> | null
    }>
  } | null>(null)
  const errorMessage = ref<string | null>(null)
  const loading = ref(false)
  const pendingCommand = ref<string | null>(null)
  const lastUpdate = ref(Date.now())
  
  // 录制计时
  const recordingStartTime = ref<number | null>(null)
  const recordingDuration = ref(0)  // 秒
  const recordingTimer = ref<ReturnType<typeof setInterval> | null>(null)
  const lastRecordingDuration = ref(0)  // 上次录制时长，用于停止后显示
  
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
  const isReal = computed(() => mode.value === 'real')
  const isRecording = computed(() => recordStatus.value === 'recording')
  const isReplaying = computed(() => recordStatus.value === 'replaying')
  const runningNodesCount = computed(() => {
    return Object.values(nodes.value).filter(n => n.status === 'running').length
  })
  const totalNodesCount = computed(() => Object.keys(nodes.value).length)
  const hasAnyRunning = computed(() => {
    return roscore.value.alive || runningNodesCount.value > 0
  })
  const isCommandPending = computed(() => pendingCommand.value !== null)
  
  // 按包名分组的节点
  const groupedNodes = computed(() => {
    const groups: Record<string, SensorNodeInfo[]> = {}
    Object.values(nodes.value).forEach(node => {
      const pkg = node.package
      if (!groups[pkg]) {
        groups[pkg] = []
      }
      groups[pkg].push(node)
    })
    return groups
  })
  
  // 运行中的ROS节点数
  const runningRosNodesCount = computed(() => rosNodes.value.filter(n => n.alive).length)
  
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
    if (status.available !== undefined) available.value = status.available
    if (status.error_message !== undefined) errorMessage.value = status.error_message
    
    if (status.roscore) {
      roscore.value = { ...roscore.value, ...status.roscore }
    }
    
    if (status.nodes) {
      for (const [name, nodeData] of Object.entries(status.nodes)) {
        if (nodes.value[name]) {
          nodes.value[name] = { ...nodes.value[name], ...nodeData as SensorNodeInfo }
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
    
    lastUpdate.value = Date.now()
  }
  
  function setLoading(value: boolean) {
    loading.value = value
  }

  function setPendingCommand(command: string | null) {
    pendingCommand.value = command
    loading.value = command !== null
  }
  
  function setNodeStatus(nodeName: string, status: string) {
    if (nodes.value[nodeName]) {
      nodes.value[nodeName].status = status as 'stopped' | 'starting' | 'running' | 'error' | 'simulation'
    }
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
  
  // 启动录制计时
  function startRecordingTimer() {
    // 清除之前的时长记录
    lastRecordingDuration.value = 0
    recordingStartTime.value = Date.now()
    recordingDuration.value = 0
    
    // 每秒更新一次
    recordingTimer.value = setInterval(() => {
      if (recordingStartTime.value) {
        recordingDuration.value = Math.floor((Date.now() - recordingStartTime.value) / 1000)
      }
    }, 1000)
  }
  
  // 停止录制计时
  function stopRecordingTimer() {
    if (recordingTimer.value) {
      clearInterval(recordingTimer.value)
      recordingTimer.value = null
    }
    // 保存本次录制时长
    if (recordingDuration.value > 0) {
      lastRecordingDuration.value = recordingDuration.value
    }
    recordingStartTime.value = null
    recordingDuration.value = 0
  }
  
  // 清除录制时长记录（关闭传感器、强制停止或重新录制时调用）
  function clearRecordingDuration() {
    lastRecordingDuration.value = 0
    recordingDuration.value = 0
    recordingStartTime.value = null
    if (recordingTimer.value) {
      clearInterval(recordingTimer.value)
      recordingTimer.value = null
    }
  }
  
  function clearError() {
    errorMessage.value = null
  }
  
  function reset() {
    mode.value = 'simulation'
    available.value = true
    roscore.value = {
      pid: null,
      pgid: null,
      name: 'roscore',
      alive: false,
      start_time: null
    }
    for (const key of Object.keys(nodes.value)) {
      nodes.value[key].status = 'stopped'
      nodes.value[key].process = createStoppedProcess(key)
    }
    setRecordStatus('idle')
    recordProcess.value = createStoppedProcess('kitti_recorder')
    replayProcess.value = createStoppedProcess('rosbag_play')
    errorMessage.value = null
    loading.value = false
    pendingCommand.value = null
    rosNodes.value = []
    rosTopics.value = []
    expandedNodes.value.clear()
    expandedTopics.value.clear()
    // 清除录制计时
    clearRecordingDuration()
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
  function setRecordingFolders(folders: Array<{name: string, created: number, created_str: string}>) {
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
    available,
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
    lastUpdate,
    recordingStartTime,
    recordingDuration,
    lastRecordingDuration,
    systemResources,
    rosNodes,
    rosTopics,
    expandedNodes,
    expandedTopics,
    isSimulation,
    isReal,
    isRecording,
    isReplaying,
    runningNodesCount,
    totalNodesCount,
    hasAnyRunning,
    isCommandPending,
    statusText,
    statusClass,
    recordingDurationText,
    groupedNodes,
    runningRosNodesCount,
    activeTopicsCount,
    updateStatus,
    setLoading,
    setPendingCommand,
    setNodeStatus,
    setRecordStatus,
    startRecordingTimer,
    stopRecordingTimer,
    clearRecordingDuration,
    clearError,
    reset,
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
