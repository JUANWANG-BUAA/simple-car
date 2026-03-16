import { ref } from 'vue'

class WebSocketClient {
  constructor() {
    this.ws = null
    this.connected = ref(false)
    this.reconnectTimer = null
    this.messageHandlers = new Map()
  }
  
  connect() {
    const wsUrl = `ws://${window.location.host}/ws`
    this.ws = new WebSocket(wsUrl)
    
    this.ws.onopen = () => {
      console.log('WebSocket connected')
      this.connected.value = true
      this.emit('connected')
    }
    
    this.ws.onclose = () => {
      console.log('WebSocket disconnected')
      this.connected.value = false
      this.emit('disconnected')
      
      // Auto reconnect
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
  
  handleMessage(msg) {
    // Emit by type
    if (msg.type) {
      this.emit(msg.type, msg.data)
    }
    // Emit all messages
    this.emit('message', msg)
  }
  
  send(type, data = {}) {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify({ type, data }))
      return true
    }
    return false
  }
  
  // Event system
  on(event, handler) {
    if (!this.messageHandlers.has(event)) {
      this.messageHandlers.set(event, [])
    }
    this.messageHandlers.get(event).push(handler)
  }
  
  off(event, handler) {
    const handlers = this.messageHandlers.get(event)
    if (handlers) {
      const idx = handlers.indexOf(handler)
      if (idx > -1) handlers.splice(idx, 1)
    }
  }
  
  emit(event, data) {
    const handlers = this.messageHandlers.get(event)
    if (handlers) {
      handlers.forEach(h => h(data))
    }
  }
  
  disconnect() {
    // 清除重连定时器
    if (this.reconnectTimer) {
      clearTimeout(this.reconnectTimer)
      this.reconnectTimer = null
    }
    
    // 关闭 WebSocket 连接
    if (this.ws) {
      // 移除事件监听，避免内存泄漏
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
  
  // 清理所有事件处理器（用于完全重置）
  clearHandlers() {
    this.messageHandlers.clear()
  }
}

// Singleton instance
const wsClient = new WebSocketClient()

export default wsClient
