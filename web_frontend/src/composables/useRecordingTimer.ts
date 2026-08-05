import { ref } from 'vue'

// 录制计时：1s 间隔维护录制时长，停止后保留本次时长供展示
export function useRecordingTimer() {
  const recordingStartTime = ref<number | null>(null)
  const recordingDuration = ref(0) // 秒
  const recordingTimer = ref<ReturnType<typeof setInterval> | null>(null)
  const lastRecordingDuration = ref(0) // 上次录制时长，用于停止后显示

  // 启动录制计时
  function startRecordingTimer() {
    // 清除之前的时长记录
    lastRecordingDuration.value = 0
    recordingStartTime.value = Date.now()
    recordingDuration.value = 0

    // 每秒更新一次
    recordingTimer.value = setInterval(() => {
      if (recordingStartTime.value) {
        recordingDuration.value = Math.floor((Date.now() - recordingStartTime.value) / 1000)
      }
    }, 1000)
  }

  // 停止录制计时
  function stopRecordingTimer() {
    if (recordingTimer.value) {
      clearInterval(recordingTimer.value)
      recordingTimer.value = null
    }
    // 保存本次录制时长
    if (recordingDuration.value > 0) {
      lastRecordingDuration.value = recordingDuration.value
    }
    recordingStartTime.value = null
    recordingDuration.value = 0
  }

  // 清除录制时长记录（关闭传感器、强制停止或重新录制时调用）
  function clearRecordingDuration() {
    lastRecordingDuration.value = 0
    recordingDuration.value = 0
    recordingStartTime.value = null
    if (recordingTimer.value) {
      clearInterval(recordingTimer.value)
      recordingTimer.value = null
    }
  }

  return {
    recordingStartTime,
    recordingDuration,
    recordingTimer,
    lastRecordingDuration,
    startRecordingTimer,
    stopRecordingTimer,
    clearRecordingDuration
  }
}
