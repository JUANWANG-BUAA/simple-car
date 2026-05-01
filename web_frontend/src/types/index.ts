// 全局类型定义

// 硬件状态
export interface GimbalState {
  yaw: number
  pitch: number
  roll: number
  enabled: boolean
}

export interface LiftState {
  position_mm: number
  target_mm: number
  enabled: boolean
}

export interface ChassisState {
  speed: number
  steering: number
  gear: 'P' | 'R' | 'N' | 'D'
  battery_voltage: number
  battery_soc: number
  odom_x: number
  odom_y: number
  odom_theta: number
}

export interface SystemState {
  gimbal: GimbalState
  lift: LiftState
  chassis: ChassisState
  timestamp: number
  sequence_running?: boolean
  selected_sequence_file?: string | null
}

// ROS节点信息
export interface RosNodeInfo {
  name: string
  publishing: string[]
  subscribing: string[]
  services: string[]
  alive: boolean
}

// ROS话题信息
export interface RosTopicInfo {
  name: string
  type: string
  publishers: string[]
  subscribers: string[]
}

// 传感器状态
export interface ProcessInfo {
  pid: number | null
  pgid: number | null
  name: string
  alive: boolean
  start_time: number | null
}

export interface SensorNodeInfo {
  name: string
  package: string
  launch: string
  status: 'stopped' | 'starting' | 'running' | 'error' | 'simulation'
  process: ProcessInfo
  topics: string[]
}

export interface SensorManagerState {
  mode: 'real' | 'simulation'
  available: boolean
  roscore: ProcessInfo
  nodes: Record<string, SensorNodeInfo>
  record_status: 'idle' | 'recording' | 'replaying'
  record_process: ProcessInfo
  replay_process: ProcessInfo
  bag_files: string[]
  error_message: string | null
  ros_nodes?: RosNodeInfo[]
  ros_topics?: RosTopicInfo[]
  system_resources?: {
    cpu_percent: number
    memory_percent: number
    memory_used_gb: number
    memory_total_gb: number
    disk_percent: number
    disk_used_gb: number
    disk_total_gb: number
  }
}

// 序列
export interface SequencePoint {
  time: number
  car: {
    speed: number
    direction: 'forward' | 'backward'
    steering: number
  }
  gimbal: {
    yaw: number
    pitch: number
    roll: number
  }
  lift: {
    height: number
  }
}

export interface SequenceData {
  name: string
  description: string
  timeline: SequencePoint[]
}

export interface SequenceInfo {
  name: string
  file: string
  size: number
  steps: number
  duration: number
  description: string
}

// WebSocket 消息
export interface WSMessage {
  type: string
  data?: Record<string, any>
}

// 日志
export interface LogFile {
  session: string
  module: string
  file: string
  path: string
  size: number
}

// 设置
export interface GimbalSettings {
  yaw: number
  pitch: number
  roll: number
  velocity: number
}

export interface LiftSettings {
  position_mm: number
  speed: number
}

export interface ChassisSettings {
  speed: number
  steering: number
}

export interface UserSettings {
  gimbal: GimbalSettings
  lift: LiftSettings
  chassis: ChassisSettings
}
