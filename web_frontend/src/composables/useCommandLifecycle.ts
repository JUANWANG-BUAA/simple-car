import { onUnmounted } from 'vue'

type TimeoutHandle = ReturnType<typeof setTimeout>

export interface CommandLifecycleConfig {
  isPending: () => boolean
  getPendingCommand: () => string | null
  setPendingCommand: (command: string | null) => void
  send: (command: string, data?: Record<string, any>) => boolean
  onSendFailure: (command: string) => void
  onTimeout: (command: string) => void
}

export function useCommandLifecycle(config: CommandLifecycleConfig) {
  const commandTimeouts = new Map<string, TimeoutHandle>()

  function clearPendingCommand(command: string) {
    const timer = commandTimeouts.get(command)
    if (timer) {
      clearTimeout(timer)
      commandTimeouts.delete(command)
    }
    if (config.getPendingCommand() === command) {
      config.setPendingCommand(null)
    }
  }

  function clearAllPendingCommands() {
    commandTimeouts.forEach((timer) => clearTimeout(timer))
    commandTimeouts.clear()
    // 卸载时同步清空 store 的 pending 标记，避免切页后按钮永久禁用
    config.setPendingCommand(null)
  }

  function sendCommand(command: string, data: Record<string, any> = {}, timeoutMs = 30000): boolean {
    if (config.isPending()) {
      return false
    }

    config.setPendingCommand(command)
    const sent = config.send(command, data)

    if (!sent) {
      config.setPendingCommand(null)
      config.onSendFailure(command)
      return false
    }

    const timer = setTimeout(() => {
      if (config.getPendingCommand() === command) {
        config.setPendingCommand(null)
        config.onTimeout(command)
      }
      commandTimeouts.delete(command)
    }, timeoutMs)

    commandTimeouts.set(command, timer)
    return true
  }

  onUnmounted(clearAllPendingCommands)

  return {
    sendCommand,
    clearPendingCommand,
    clearAllPendingCommands
  }
}
