import type { MessageHandler } from '@/utils/websocket'
import { promptForToken } from '@/utils/auth'

interface AppHardwareStore {
  updateState: (data: Record<string, unknown>) => void
  setConnected: (connected: boolean) => void
  setSequenceRunning: (running: boolean) => void
  setSelectedSequenceFile: (file: string | null) => void
}

interface AppToastStore {
  warning: (title: string, message?: string) => unknown
  error: (title: string, message?: string) => unknown
}

interface AppWebSocketClient {
  on: (event: string, handler: MessageHandler) => void
  off: (event: string, handler: MessageHandler) => void
  send: (type: string, data?: Record<string, unknown>) => boolean
}

type HandlerMap = Record<string, (data?: unknown) => void>

export function useAppWebSocket(
  hardware: AppHardwareStore,
  toast: AppToastStore,
  wsClient: AppWebSocketClient,
  // 认领规则由调用方注入：返回 true 表示该错误已被其他视图处理，App 不再弹 toast
  isErrorClaimed: () => boolean
) {
  function syncSequenceState(data?: unknown) {
    const payload = (data || {}) as {
      running?: boolean
      file?: string | null
      status?: string
    }

    if (typeof payload.running === 'boolean') {
      hardware.setSequenceRunning(payload.running)
    }

    if (payload.file !== undefined) {
      hardware.setSelectedSequenceFile(payload.file ?? null)
    }

    if (payload.status === 'completed' || payload.status === 'stopped') {
      hardware.setSequenceRunning(false)
    }
  }

  function retryWebSocketAuth(message: string) {
    const token = promptForToken(message)
    if (token) {
      wsClient.send('auth', { token })
    }
  }

  function handleBackendError(data?: unknown) {
    const payload = (data || {}) as { message?: string }
    const message = payload.message || '后端未返回详细错误信息'
    if (isErrorClaimed()) {
      return
    }
    toast.error('命令执行失败', message)
  }

  function handleGenericCommandResult(data?: unknown) {
    const payload = (data || {}) as {
      type?: string
      data?: { success?: boolean; error?: string; message?: string }
    }
    const messageType = payload.type || ''
    if (!messageType.endsWith('.result')) {
      return
    }

    if (
      messageType === 'auth.result' ||
      messageType === 'sequence.run.result' ||
      messageType === 'sequence.stop.result' ||
      messageType === 'gimbal.recover.result' ||
      messageType === 'lift.recover.result' ||
      messageType.startsWith('sensor.')
    ) {
      return
    }

    if (payload.data?.success !== false) {
      return
    }

    const message = payload.data.error || payload.data.message || '命令执行失败'
    toast.error('命令执行失败', message)
  }

  const handlers: HandlerMap = {
    status: (data) => hardware.updateState(data as Record<string, unknown>),
    connected: () => hardware.setConnected(true),
    disconnected: () => hardware.setConnected(false),
    emergency_stop: () => toast.warning('急停已执行', '所有运动已停止'),
    'sequence.update': (data) => syncSequenceState(data),
    'sequence.run.result': (data) => {
      const payload = (data || {}) as { success?: boolean; error?: string }
      if (payload.success === false) {
        hardware.setSequenceRunning(false)
        toast.error('序列未启动', payload.error || '请检查当前序列状态')
      }
    },
    'sequence.stop.result': (data) => {
      const payload = (data || {}) as { success?: boolean }
      if (payload.success) {
        hardware.setSequenceRunning(false)
      }
    },
    error: (data) => handleBackendError(data),
    message: (data) => handleGenericCommandResult(data),
    'auth.required': () => retryWebSocketAuth('请输入访问 token'),
    'auth.result': (data) => {
      const payload = (data || {}) as { success?: boolean; error?: string }
      if (payload.success === false) {
        retryWebSocketAuth(payload.error || 'Token 已失效，请重新输入')
      }
    }
  }

  function registerHandlers() {
    Object.entries(handlers).forEach(([type, handler]) => {
      wsClient.on(type, handler)
    })
  }

  function unregisterHandlers() {
    Object.entries(handlers).forEach(([type, handler]) => {
      wsClient.off(type, handler)
    })
  }

  return {
    registerHandlers,
    unregisterHandlers
  }
}
