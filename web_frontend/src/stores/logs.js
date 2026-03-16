import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useLogsStore = defineStore('logs', () => {
  // ==================== State ====================
  const lastSession = ref('')
  const lastModule = ref('')
  const lastFilePath = ref('')
  
  // ==================== Actions ====================
  function saveSelection(session, module, filePath) {
    lastSession.value = session
    lastModule.value = module
    lastFilePath.value = filePath
  }
  
  function clearSelection() {
    lastSession.value = ''
    lastModule.value = ''
    lastFilePath.value = ''
  }
  
  function getSelection() {
    return {
      session: lastSession.value,
      module: lastModule.value,
      filePath: lastFilePath.value
    }
  }
  
  return {
    lastSession,
    lastModule,
    lastFilePath,
    saveSelection,
    clearSelection,
    getSelection
  }
})
