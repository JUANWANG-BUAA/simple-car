import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export type ToastType = 'success' | 'error' | 'warning' | 'info'

export interface Toast {
  id: string
  type: ToastType
  title: string
  message?: string
  duration: number
}

export const useToastStore = defineStore('toast', () => {
  // ==================== State ====================
  const toasts = ref<Toast[]>([])

  // ==================== Getters ====================
  const activeToasts = computed(() => toasts.value)

  // ==================== Actions ====================
  // 相同内容的 toast 在该窗口内去重，防止高频失败命令（如点动）刷屏
  const DEDUPE_WINDOW_MS = 2000
  const recentShown = new Map<string, number>()

  function show(type: ToastType, title: string, message?: string, duration: number = 3000) {
    const key = `${type}:${title}:${message ?? ''}`
    const now = Date.now()
    const last = recentShown.get(key)
    if (last !== undefined && now - last < DEDUPE_WINDOW_MS) {
      return ''
    }
    recentShown.set(key, now)
    // 定期清理过期键，避免长跑页面 Map 无限增长
    if (recentShown.size > 100) {
      for (const [k, ts] of recentShown) {
        if (now - ts >= DEDUPE_WINDOW_MS) recentShown.delete(k)
      }
    }

    const id = Date.now().toString(36) + Math.random().toString(36).substr(2)
    const toast: Toast = {
      id,
      type,
      title,
      message,
      duration
    }
    toasts.value.push(toast)

    // Auto remove after duration
    if (duration > 0) {
      setTimeout(() => {
        remove(id)
      }, duration)
    }

    return id
  }

  function success(title: string, message?: string, duration?: number) {
    return show('success', title, message, duration)
  }

  function error(title: string, message?: string, duration?: number) {
    return show('error', title, message, duration || 5000)
  }

  function warning(title: string, message?: string, duration?: number) {
    return show('warning', title, message, duration)
  }

  function info(title: string, message?: string, duration?: number) {
    return show('info', title, message, duration)
  }

  function remove(id: string) {
    const index = toasts.value.findIndex((t) => t.id === id)
    if (index > -1) {
      toasts.value.splice(index, 1)
    }
  }

  function clear() {
    toasts.value = []
  }

  return {
    toasts,
    activeToasts,
    show,
    success,
    error,
    warning,
    info,
    remove,
    clear
  }
})
