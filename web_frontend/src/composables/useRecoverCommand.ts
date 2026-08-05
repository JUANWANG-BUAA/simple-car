import { onMounted, onUnmounted, ref } from 'vue'
import wsClient from '../utils/websocket'
import { useToastStore } from '../stores/toast'
import { useCommandSender } from './useCommandSender'

export type RecoverLevel = 'driver' | 'bus'

export interface RecoverResultData {
  success?: boolean
  level?: RecoverLevel
  enabled?: boolean
  position_mm?: number | null
}

export interface UseRecoverCommandOptions {
  command: 'gimbal' | 'lift'
  /** 设备中文名，用于 toast 与确认文案（如 '云台' / '升降'） */
  label: string
  /** 恢复成功 toast 的副文案 */
  successDetail: (data: RecoverResultData) => string | undefined
}

/**
 * Shared recover (driver/bus) lifecycle for hardware views.
 *
 * Sends `<command>.recover`, tracks a local pending flag, and listens for the
 * `<command>.recover.result` / `error` frames with a timeout fallback.
 */
export function useRecoverCommand({ command, label, successDetail }: UseRecoverCommandOptions) {
  const toastStore = useToastStore()
  const { sendCommand } = useCommandSender()
  const recovering = ref(false)

  let recoverTimeout: ReturnType<typeof setTimeout> | null = null

  function clearRecoverTimeout() {
    if (recoverTimeout) {
      clearTimeout(recoverTimeout)
      recoverTimeout = null
    }
  }

  function armRecoverTimeout() {
    clearRecoverTimeout()
    recoverTimeout = setTimeout(() => {
      // result/error 帧丢失时的兜底复位，避免按钮永久禁用
      if (recovering.value) {
        recovering.value = false
        toastStore.warning(`${label}恢复超时`, '未收到后端响应，请检查连接后重试')
      }
    }, 30000)
  }

  function recover(level: RecoverLevel) {
    if (level === 'bus' && !window.confirm(`CAN 重连会停止当前${label}运动并重建总线连接，确认继续？`)) {
      return
    }
    recovering.value = true
    if (!sendCommand(`${command}.recover`, { level }, `${label}恢复失败`)) {
      recovering.value = false
      return
    }
    armRecoverTimeout()
  }

  function onRecoverResult(data: RecoverResultData) {
    clearRecoverTimeout()
    recovering.value = false
    const actionLabel = data.level === 'bus' ? 'CAN 重连' : '驱动恢复'
    if (data.success) {
      toastStore.success(`${label}${actionLabel}完成`, successDetail(data))
      return
    }
    toastStore.error(`${label}${actionLabel}失败`, '请检查驱动、电源和 CAN 接线状态')
  }

  function onRecoverError(data: { message?: string }) {
    if (!recovering.value) {
      return
    }
    clearRecoverTimeout()
    recovering.value = false
    toastStore.error(`${label}恢复失败`, data.message || '后端返回错误')
  }

  const resultEvent = `${command}.recover.result`

  onMounted(() => {
    wsClient.on(resultEvent, onRecoverResult)
    wsClient.on('error', onRecoverError)
  })

  onUnmounted(() => {
    wsClient.off(resultEvent, onRecoverResult)
    wsClient.off('error', onRecoverError)
    clearRecoverTimeout()
  })

  return { recovering, recover }
}
