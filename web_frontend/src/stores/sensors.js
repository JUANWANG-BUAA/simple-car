import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

/**
 * 传感器状态管理 Store
 * 
 * 管理传感器状态、录制状态和进程信息
 * 支持模拟模式和真实模式
 */
export const useSensorStore = defineStore('sensors', () => {
  // ==================== State ====================
  
  // 运行模式: 'real' | 'simulation'
  const mode = ref('simulation')
  
  // 是否可用
  const available = ref(true)
  
  // roscore 状态
  const roscore = ref({
    pid: null,
    pgid: null,
    name: 'roscore',
    alive: false,
    start_time: null
  })
  
  // 传感器节点状态
  const nodes = ref({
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
  
  // 录制状态: 'idle' | 'recording' | 'replaying'
  const recordStatus = ref('idle')
  
  // 录制进程
  const recordProcess = ref({
    pid: null,
    pgid: null,
    name: 'kitti_recorder',
    alive: false
  })
  
  // 回放进程
  const replayProcess = ref({
    pid: null,
    pgid: null,
    name: 'rosbag_play',
    alive: false
  })
  
  // Bag 文件列表
  const bagFiles = ref([])
  
  // 错误信息
  const errorMessage = ref(null)
  
  // 加载状态
  const loading = ref(false)
  
  // 最后更新时间
  const lastUpdate = ref(Date.now())

  // ==================== Getters ====================
  
  // 是否模拟模式
  const isSimulation = computed(() => mode.value === 'simulation')
  
  // 是否真实模式
  const isReal = computed(() => mode.value === 'real')
  
  // 是否正在录制
  const isRecording = computed(() => recordStatus.value === 'recording')
  
  // 是否正在回放
  const isReplaying = computed(() => recordStatus.value === 'replaying')
  
  // 运行中的节点数量
  const runningNodesCount = computed(() => {
    return Object.values(nodes.value).filter(n => n.status === 'running').length
  })
  
  // 总节点数量
  const totalNodesCount = computed(() => Object.keys(nodes.value).length)
  
  // 是否有任何节点在运行
  const hasAnyRunning = computed(() => {
    return roscore.value.alive || runningNodesCount.value > 0
  })
  
  // 状态文本
  const statusText = computed(() => {
    if (isRecording.value) return '录制中'
    if (isReplaying.value) return '回放中'
    if (hasAnyRunning.value) return '运行中'
    return '已停止'
  })
  
  // 状态颜色类
  const statusClass = computed(() => {
    if (isRecording.value) return 'status-recording'
    if (isReplaying.value) return 'status-replaying'
    if (hasAnyRunning.value) return 'status-running'
    return 'status-stopped'
  })

  // ==================== Actions ====================
  
  /**
   * 更新完整状态
   */
  function updateStatus(status) {
    if (!status) return
    
    mode.value = status.mode || 'simulation'
    available.value = status.available !== false
    errorMessage.value = status.error_message || null
    
    // 更新 roscore
    if (status.roscore) {
      roscore.value = { ...roscore.value, ...status.roscore }
    }
    
    // 更新节点
    if (status.nodes) {
      for (const [name, nodeData] of Object.entries(status.nodes)) {
        if (nodes.value[name]) {
          nodes.value[name] = { ...nodes.value[name], ...nodeData }
        }
      }
    }
    
    // 更新录制状态
    if (status.record_status) {
      recordStatus.value = status.record_status
    }
    
    // 更新录制进程
    if (status.record_process) {
      recordProcess.value = { ...recordProcess.value, ...status.record_process }
    }
    
    // 更新回放进程
    if (status.replay_process) {
      replayProcess.value = { ...replayProcess.value, ...status.replay_process }
    }
    
    // 更新 bag 文件
    if (status.bag_files) {
      bagFiles.value = status.bag_files
    }
    
    lastUpdate.value = Date.now()
  }
  
  /**
   * 设置加载状态
   */
  function setLoading(value) {
    loading.value = value
  }
  
  /**
   * 设置单个节点状态
   */
  function setNodeStatus(nodeName, status) {
    if (nodes.value[nodeName]) {
      nodes.value[nodeName].status = status
    }
  }
  
  /**
   * 设置录制状态
   */
  function setRecordStatus(status) {
    recordStatus.value = status
  }
  
  /**
   * 清除错误信息
   */
  function clearError() {
    errorMessage.value = null
  }
  
  /**
   * 重置状态
   */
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
  }

  return {
    // State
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
    
    // Getters
    isSimulation,
    isReal,
    isRecording,
    isReplaying,
    runningNodesCount,
    totalNodesCount,
    hasAnyRunning,
    statusText,
    statusClass,
    
    // Actions
    updateStatus,
    setLoading,
    setNodeStatus,
    setRecordStatus,
    clearError,
    reset
  }
})
