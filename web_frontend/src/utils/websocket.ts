import { ref } from 'vue'
import { getToken } from './auth'

export type MessageHandler = (data: any) => void
export interface SendFailedEvent {
  commandType: string
  payload: Record<string, any>
  reason: string
}

const RECONNECT_BASE_MS = 1000
const RECONNECT_MAX_MS = 30000

class WebSocketClient {
  private ws: WebSocket | null = null
  public connected = ref(false)
  private reconnectTimer: ReturnType<typeof setTimeout> | null = null
  private reconnectAttempts = 0
  private messageHandlers = new Map<string, MessageHandler[]>()
  private intentionallyClosed = false
  private authRequired = false

  setAuthRequired(required: boolean) {
    this.authRequired = required
  }

  connect() {
    // Avoid stacking connections: a re-entrant connect() call before the
    // previous socket finished its handshake would create two parallel sockets.
    if (this.ws?.readyState === WebSocket.OPEN || this.ws?.readyState === WebSocket.CONNECTING) {
      return
    }

    this.intentionallyClosed = false
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    const wsUrl = `${protocol}//${window.location.host}/ws`
    this.ws = new WebSocket(wsUrl)

    this.ws.onopen = () => {
      console.log('WebSocket connected')
      this.connected.value = true
      this.reconnectAttempts = 0
      if (this.authRequired) {
        const token = getToken()
        if (token) {
          this.send('auth', { token })
        }
      }
      this.emit('connected', undefined)
    }

    this.ws.onclose = () => {
      console.log('WebSocket disconnected')
      this.connected.value = false
      this.emit('disconnected', undefined)

      if (this.intentionallyClosed) {
        return
      }
      this.scheduleReconnect()
    }

    this.ws.onerror = (err) => {
      console.error('WebSocket error:', err)
      this.emit('socket-error', err)
    }

    this.ws.onmessage = (event) => {
      try {
        const msg = JSON.parse(event.data)
        this.handleMessage(msg)
      } catch (e) {
        console.error('Parse message error:', e)
      }
    }
  }

  private scheduleReconnect() {
    // Exponential backoff: 1s, 2s, 4s, 8s, 16s, 30s (capped)
    const delay = Math.min(RECONNECT_BASE_MS * 2 ** this.reconnectAttempts, RECONNECT_MAX_MS)
    this.reconnectAttempts += 1

    if (this.reconnectTimer) {
      clearTimeout(this.reconnectTimer)
    }
    this.reconnectTimer = setTimeout(() => {
      this.connect()
    }, delay)
  }

  private handleMessage(msg: { type: string; data?: any }) {
    if (msg.type) {
      this.emit(msg.type, msg.data)
    }
    this.emit('message', msg)
  }

  send(type: string, data: Record<string, any> = {}): boolean {
    if (!this.ws || this.ws.readyState !== WebSocket.OPEN) {
      this.emit('send-failed', {
        commandType: type,
        payload: data,
        reason: 'WebSocket not connected'
      } satisfies SendFailedEvent)
      return false
    }

    try {
      this.ws.send(JSON.stringify({ type, data }))
      return true
    } catch (err) {
      const reason = err instanceof Error ? err.message : 'WebSocket send failed'
      console.error(`WebSocket send failed (${type}):`, err)
      this.emit('send-failed', {
        commandType: type,
        payload: data,
        reason
      } satisfies SendFailedEvent)
      return false
    }
  }

  on(event: string, handler: MessageHandler) {
    if (!this.messageHandlers.has(event)) {
      this.messageHandlers.set(event, [])
    }
    this.messageHandlers.get(event)!.push(handler)
  }

  off(event: string, handler: MessageHandler) {
    const handlers = this.messageHandlers.get(event)
    if (handlers) {
      const idx = handlers.indexOf(handler)
      if (idx > -1) handlers.splice(idx, 1)
    }
  }

  private emit(event: string, data: any) {
    const handlers = this.messageHandlers.get(event)
    if (handlers) {
      handlers.slice().forEach((handler) => {
        try {
          handler(data)
        } catch (err) {
          console.error(`WebSocket handler failed (${event}):`, err)
        }
      })
    }
  }

  disconnect() {
    this.intentionallyClosed = true
    if (this.reconnectTimer) {
      clearTimeout(this.reconnectTimer)
      this.reconnectTimer = null
    }
    this.reconnectAttempts = 0

    if (this.ws) {
      this.ws.onopen = null
      this.ws.onclose = null
      this.ws.onerror = null
      this.ws.onmessage = null

      if (this.ws.readyState === WebSocket.OPEN || this.ws.readyState === WebSocket.CONNECTING) {
        this.ws.close()
      }
      this.ws = null
    }

    this.connected.value = false
  }

  clearHandlers() {
    this.messageHandlers.clear()
  }
}

const wsClient = new WebSocketClient()

export default wsClient
