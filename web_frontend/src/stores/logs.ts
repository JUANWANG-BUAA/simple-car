import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useLogsStore = defineStore('logs', () => {
  const lastSession = ref('')
  const lastModule = ref('')
  const lastFilePath = ref('')
  
  function saveSelection(session: string, module: string, filePath: string) {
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
