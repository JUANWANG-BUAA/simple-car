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
  function show(type: ToastType, title: string, message?: string, duration: number = 3000) {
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
    const index = toasts.value.findIndex(t => t.id === id)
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
