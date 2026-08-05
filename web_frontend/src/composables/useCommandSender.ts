import wsClient from '../utils/websocket'
import { useToastStore } from '../stores/toast'

/**
 * Shared fire-and-forget WS command sender for hardware/sequence views.
 *
 * Unifies the per-view `sendCommand` duplicates: sends the command and shows
 * a toast when the WebSocket is not connected. For command/result lifecycles
 * with pending state, use `useCommandLifecycle` instead.
 */
export function useCommandSender() {
  const toastStore = useToastStore()

  function sendCommand(
    commandType: string,
    payload: Record<string, unknown> = {},
    title = '命令发送失败',
    notifyOnFailure = true
  ): boolean {
    if (wsClient.send(commandType, payload)) {
      return true
    }
    if (notifyOnFailure) {
      toastStore.error(title, 'WebSocket 未连接，命令未发送')
    }
    return false
  }

  return { sendCommand }
}
