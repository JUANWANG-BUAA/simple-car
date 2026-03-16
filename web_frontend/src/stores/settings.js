import { defineStore } from 'pinia'
import { ref, watch } from 'vue'

export const useSettingsStore = defineStore('settings', () => {
  // ==================== Gimbal Settings (degree) ====================
  const gimbal = ref({
    yaw: 0,
    pitch: 0,
    roll: 0,
    velocity: 10  // degree/s
  })
  
  // ==================== Lift Settings (mm, 0-1200) ====================
  const lift = ref({
    position_mm: 500,  // 0-1000 mm
    speed: 600         // 0-1200
  })
  
  // ==================== Chassis Settings ====================
  const chassis = ref({
    speed: 0.5,      // m/s
    steering: 15     // degree
  })
  
  // ==================== Load from localStorage ====================
  function loadSettings() {
    const saved = localStorage.getItem('simplecar_settings')
    if (saved) {
      const data = JSON.parse(saved)
      if (data.gimbal) gimbal.value = { ...gimbal.value, ...data.gimbal }
      if (data.lift) lift.value = { ...lift.value, ...data.lift }
      if (data.chassis) chassis.value = { ...chassis.value, ...data.chassis }
    }
  }
  
  // ==================== Save to localStorage ====================
  function saveSettings() {
    localStorage.setItem('simplecar_settings', JSON.stringify({
      gimbal: gimbal.value,
      lift: lift.value,
      chassis: chassis.value
    }))
  }
  
  // Auto-save on change
  watch([gimbal, lift, chassis], saveSettings, { deep: true })
  
  // Load on init
  loadSettings()
  
  return {
    gimbal,
    lift,
    chassis,
    loadSettings,
    saveSettings
  }
})
