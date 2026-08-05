import type { SequenceData, SequenceTimelinePoint } from '../components/sequence/types'

/** 后端返回的原始序列点；legacy 文件可能把 height 嵌在 gimbal 内 */
interface RawSequencePoint {
  time?: number
  car?: SequenceTimelinePoint['car']
  gimbal?: (SequenceTimelinePoint['gimbal'] & { height?: number }) | null
  lift?: SequenceTimelinePoint['lift'] | null
}

/**
 * Normalize a raw sequence payload from the backend.
 * legacy gimbal.height → lift.height 迁移与后端 orchestrator/sequence_validation.py 对齐
 */
export function normalizeSequenceData(data: {
  name?: string
  description?: string
  timeline?: unknown
}): SequenceData {
  return {
    name: data.name || '未命名序列',
    description: data.description || '',
    timeline: Array.isArray(data.timeline) ? (data.timeline as RawSequencePoint[]).map(normalizeSequencePoint) : []
  }
}

function normalizeSequencePoint(point: RawSequencePoint): SequenceTimelinePoint {
  const gimbal = point.gimbal || { yaw: 0, pitch: 0, roll: 0 }
  const lift = point.lift || { height: 0 }
  if (gimbal.height !== undefined && lift.height === 0) {
    lift.height = gimbal.height
    delete gimbal.height
  }
  return {
    time: point.time || 0,
    car: point.car || { speed: 0, direction: 'forward', steering: 0 },
    gimbal,
    lift
  }
}
