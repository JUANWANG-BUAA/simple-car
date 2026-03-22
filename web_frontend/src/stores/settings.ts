import { defineStore } from 'pinia'
import { ref, watch } from 'vue'
import type { UserSettings, GimbalSettings, LiftSettings, ChassisSettings } from '@/types'

export const useSettingsStore = defineStore('settings', () => {
  // ==================== Gimbal Settings (degree) ====================
  const gimbal = ref<GimbalSettings>({
    yaw: 0,
    pitch: 0,
    roll: 0,
    velocity: 10
  })
  
  // ==================== Lift Settings (mm, 0-1200) ====================
  const lift = ref<LiftSettings>({
    position_mm: 500,
    speed: 600
  })
  
  // ==================== Chassis Settings ====================
  const chassis = ref<ChassisSettings>({
    speed: 0.5,
    steering: 15
  })
  
  // ==================== Load from localStorage ====================
  function loadSettings() {
    const saved = localStorage.getItem('simplecar_settings')
    if (saved) {
      try {
        const data: Partial<UserSettings> = JSON.parse(saved)
        if (data.gimbal) gimbal.value = { ...gimbal.value, ...data.gimbal }
        if (data.lift) lift.value = { ...lift.value, ...data.lift }
        if (data.chassis) chassis.value = { ...chassis.value, ...data.chassis }
      } catch (e) {
        console.error('Failed to load settings:', e)
      }
    }
  }
  
  // ==================== Save to localStorage ====================
  function saveSettings() {
    const data: UserSettings = {
      gimbal: gimbal.value,
      lift: lift.value,
      chassis: chassis.value
    }
    localStorage.setItem('simplecar_settings', JSON.stringify(data))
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
