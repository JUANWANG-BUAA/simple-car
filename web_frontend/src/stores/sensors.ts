import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { SensorManagerState, SensorNodeInfo, ProcessInfo, RosNodeInfo, RosTopicInfo } from '@/types'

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
      process: { pid: null, pgid: null, name: 'sensorgps', alive: false },
      topics: []
    },
    camera_publisher: {
      name: 'camera_publisher',
      package: 'opencv_camera_publisher',
      launch: 'camera_publisher.launch',
      status: 'stopped',
      process: { pid: null, pgid: null, name: 'camera_publisher', alive: false },
      topics: []
    },
    zed2: {
      name: 'zed2',
      package: 'zed_wrapper',
      launch: 'zed2.launch',
      status: 'stopped',
      process: { pid: null, pgid: null, name: 'zed2', alive: false },
      topics: []
    },
    camera_compress: {
      name: 'camera_compress',
      package: 'opencv_camera_publisher',
      launch: 'camera_compress.launch',
      status: 'stopped',
      process: { pid: null, pgid: null, name: 'camera_compress', alive: false },
      topics: []
    },
    livox: {
      name: 'livox',
      package: 'livox_ros_driver2',
      launch: 'rviz_HAP.launch',
      status: 'stopped',
      process: { pid: null, pgid: null, name: 'livox', alive: false },
      topics: []
    }
  })
  
  const recordStatus = ref<'idle' | 'recording' | 'replaying'>('idle')
  const recordProcess = ref<ProcessInfo>({
    pid: null,
    pgid: null,
    name: 'kitti_recorder',
    alive: false
  })
  const replayProcess = ref<ProcessInfo>({
    pid: null,
    pgid: null,
    name: 'rosbag_play',
    alive: false
  })
  const bagFiles = ref<string[]>([])
  const errorMessage = ref<string | null>(null)
  const loading = ref(false)
  const lastUpdate = ref(Date.now())
  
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
      recordStatus.value = status.record_status as 'idle' | 'recording' | 'replaying'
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
    
    lastUpdate.value = Date.now()
  }
  
  function setLoading(value: boolean) {
    loading.value = value
  }
  
  function setNodeStatus(nodeName: string, status: string) {
    if (nodes.value[nodeName]) {
      nodes.value[nodeName].status = status as 'stopped' | 'starting' | 'running' | 'error' | 'simulation'
    }
  }
  
  function setRecordStatus(status: 'idle' | 'recording' | 'replaying') {
    recordStatus.value = status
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
      nodes.value[key].process = { pid: null, pgid: null, name: key, alive: false }
    }
    recordStatus.value = 'idle'
    recordProcess.value = { pid: null, pgid: null, name: 'kitti_recorder', alive: false }
    replayProcess.value = { pid: null, pgid: null, name: 'rosbag_play', alive: false }
    errorMessage.value = null
    loading.value = false
    rosNodes.value = []
    rosTopics.value = []
    expandedNodes.value.clear()
    expandedTopics.value.clear()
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

  return {
    mode,
    available,
    roscore,
    nodes,
    recordStatus,
    recordProcess,
    replayProcess,
    bagFiles,
    errorMessage,
    loading,
    lastUpdate,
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
    statusText,
    groupedNodes,
    runningRosNodesCount,
    activeTopicsCount,
    updateStatus,
    setLoading,
    setNodeStatus,
    setRecordStatus,
    clearError,
    reset,
    toggleNodeExpand,
    isNodeExpanded,
    toggleTopicExpand,
    isTopicExpanded
  }
})
