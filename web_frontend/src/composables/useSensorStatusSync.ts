import type { MessageHandler } from '@/utils/websocket'
import type { SensorManagerState } from '@/types'

interface SensorStatusStore {
  updateStatus: (status: Partial<SensorManagerState>) => void
  fetchStatus: () => Promise<boolean>
}

interface SensorWebSocketClient {
  connected: { value: boolean }
  send: (type: string, data?: Record<string, any>) => boolean
}

type HandlerMap = Record<string, MessageHandler>

export function useSensorStatusSync(sensorStore: SensorStatusStore, wsClient: SensorWebSocketClient) {
  async function refreshSensorStatus() {
    const sent = wsClient.connected.value && wsClient.send('sensor.status')
    if (!sent) {
      await sensorStore.fetchStatus()
    }
  }

  function subscribeSensorStatus() {
    if (wsClient.connected.value) {
      wsClient.send('sensor.subscribe')
    }
  }

  async function syncSensorStatusNow() {
    await sensorStore.fetchStatus()
    subscribeSensorStatus()
    if (wsClient.connected.value) {
      wsClient.send('sensor.status')
    }
  }

  function registerSensorStatusHandlers(handlers: HandlerMap) {
    handlers.connected = () => {
      subscribeSensorStatus()
      void refreshSensorStatus()
    }

    handlers['sensor.status'] = (data) => {
      sensorStore.updateStatus(data)
    }

    handlers['sensor.status.update'] = (data) => {
      sensorStore.updateStatus(data)
    }
  }

  return {
    refreshSensorStatus,
    subscribeSensorStatus,
    syncSensorStatusNow,
    registerSensorStatusHandlers
  }
}
