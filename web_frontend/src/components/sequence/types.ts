/** 序列工作室共享类型（SequenceManageView 与 components/sequence/* 共用） */

export interface SequenceTimelinePoint {
  time: number
  car: { speed: number; direction: string; steering: number }
  gimbal: { yaw: number; pitch: number; roll: number }
  lift: { height: number }
}

export interface SequenceData {
  name: string
  description?: string
  timeline: SequenceTimelinePoint[]
}

export interface SequenceListItem {
  file: string
  name: string
  duration: number
  steps: number
  size: number
}
