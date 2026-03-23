import { ref } from 'vue'

export type MessageHandler = (data: any) => void

class WebSocketClient {
  private ws: WebSocket | null = null
  public connected = ref(false)
  private reconnectTimer: ReturnType<typeof setTimeout> | null = null
  private messageHandlers = new Map<string, MessageHandler[]>()
  
  connect() {
    if (this.ws?.readyState === WebSocket.OPEN) {
      return
    }
    
    const wsUrl = `ws://${window.location.host}/ws`
    this.ws = new WebSocket(wsUrl)
    
    this.ws.onopen = () => {
      console.log('WebSocket connected')
      this.connected.value = true
      this.emit('connected', undefined)
    }
    
    this.ws.onclose = () => {
      console.log('WebSocket disconnected')
      this.connected.value = false
      this.emit('disconnected', undefined)
      
      this.reconnectTimer = setTimeout(() => {
        this.connect()
      }, 3000)
    }
    
    this.ws.onerror = (err) => {
      console.error('WebSocket error:', err)
      this.emit('error', err)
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
  
  private handleMessage(msg: { type: string; data?: any }) {
    if (msg.type) {
      this.emit(msg.type, msg.data)
    }
    this.emit('message', msg)
  }
  
  send(type: string, data: Record<string, any> = {}): boolean {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify({ type, data }))
      return true
    }
    // 发送失败时通知 UI
    console.warn(`[WebSocket] Not connected, command "${type}" dropped`)
    this.emit('send-failed', { type, data, reason: 'not_connected' })
    return false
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
      handlers.forEach(h => h(data))
    }
  }
  
  disconnect() {
    if (this.reconnectTimer) {
      clearTimeout(this.reconnectTimer)
      this.reconnectTimer = null
    }
    
    if (this.ws) {
      this.ws.onopen = null
      this.ws.onclose = null
      this.ws.onerror = null
      this.ws.onmessage = null
      
      if (this.ws.readyState === WebSocket.OPEN || 
          this.ws.readyState === WebSocket.CONNECTING) {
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
