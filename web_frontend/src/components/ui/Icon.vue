<template>
  <svg
    class="icon"
    :class="size"
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    stroke-width="1.5"
    stroke-linecap="round"
    stroke-linejoin="round"
    aria-hidden="true"
  >
    <!-- Navigation -->
    <template v-if="name === 'dashboard'">
      <rect x="3" y="3" width="7" height="7" rx="1.5" />
      <rect x="14" y="3" width="7" height="7" rx="1.5" />
      <rect x="3" y="14" width="7" height="7" rx="1.5" />
      <rect x="14" y="14" width="7" height="7" rx="1.5" />
    </template>
    <template v-else-if="name === 'gimbal'">
      <circle cx="12" cy="12" r="3" />
      <path d="M12 2v2" />
      <path d="M12 20v2" />
      <path d="M2 12h2" />
      <path d="M20 12h2" />
      <path d="m5.6 5.6 1.4 1.4" />
      <path d="m17 17 1.4 1.4" />
      <path d="m18.4 5.6-1.4 1.4" />
      <path d="m7 17-1.4 1.4" />
    </template>
    <template v-else-if="name === 'lift'">
      <path d="M12 3v18" />
      <path d="m7 8 5-5 5 5" />
      <path d="m7 16 5 5 5-5" />
      <path d="M5 12h14" />
    </template>
    <template v-else-if="name === 'chassis'">
      <rect x="4" y="12" width="16" height="5" rx="2" />
      <circle cx="7" cy="17" r="2" />
      <circle cx="17" cy="17" r="2" />
      <path d="M7 12V9a5 5 0 0 1 10 0v3" />
    </template>
    <template v-else-if="name === 'sensors'">
      <path d="M5.6 17a7 7 0 1 0 0-10" />
      <path d="M8.6 14a3 3 0 1 0 0-4" />
      <path d="M12 12v.01" />
    </template>
    <template v-else-if="name === 'sequence'">
      <path d="M4 6h8" />
      <path d="M4 12h12" />
      <path d="M4 18h8" />
      <path d="m17 8 3 4-3 4" />
    </template>
    <template v-else-if="name === 'logs'">
      <path d="M8 3h7l5 5v13a1 1 0 0 1-1 1H8a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1Z" />
      <path d="M15 3v5h5" />
      <path d="M10 12h6" />
      <path d="M10 16h6" />
    </template>
    <template v-else-if="name === 'terminal'">
      <path d="m5 7 5 5-5 5" />
      <path d="M14 17h5" />
    </template>
    <!-- Actions -->
    <template v-else-if="name === 'stop'">
      <circle cx="12" cy="12" r="9" />
      <rect x="8" y="8" width="8" height="8" rx="2" />
    </template>
    <template v-else-if="name === 'menu'">
      <path d="M4 7h16" />
      <path d="M4 12h16" />
      <path d="M4 17h16" />
    </template>
    <template v-else-if="name === 'close'">
      <path d="m7 7 10 10" />
      <path d="m17 7-10 10" />
    </template>
    <template v-else-if="name === 'play'">
      <path d="m7 5 12 7-12 7V5Z" />
    </template>
    <template v-else-if="name === 'pause'">
      <rect x="6" y="5" width="4" height="14" rx="1" />
      <rect x="14" y="5" width="4" height="14" rx="1" />
    </template>
    <template v-else-if="name === 'plus'">
      <path d="M12 5v14" />
      <path d="M5 12h14" />
    </template>
    <template v-else-if="name === 'check'">
      <path d="m5 12 5 5 9-10" />
    </template>
    <template v-else-if="name === 'battery'">
      <rect x="2" y="7" width="16" height="10" rx="2" />
      <path d="M22 9v6" />
      <rect x="5" y="10" width="10" height="4" rx="1" />
    </template>
    <template v-else-if="name === 'record'">
      <circle cx="12" cy="12" r="9" />
      <circle cx="12" cy="12" r="4" />
    </template>
    <template v-else-if="name === 'alert'">
      <path d="M12 3 2 21h20L12 3Z" />
      <path d="M12 10v4" />
      <circle cx="12" cy="17" r="0.5" fill="currentColor" />
    </template>
    <template v-else-if="name === 'home'">
      <path d="m3 10 9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V10Z" />
      <path d="M9 21V12h6v9" />
    </template>
    <template v-else-if="name === 'power'">
      <path d="M12 2v8" />
      <circle cx="12" cy="16" r="6" />
    </template>
    <template v-else-if="name === 'vehicle'">
      <rect x="2" y="10" width="20" height="10" rx="2" />
      <circle cx="7" cy="20" r="2" />
      <circle cx="17" cy="20" r="2" />
      <path d="M5 10V7a3 3 0 0 1 3-3h8a3 3 0 0 1 3 3v3" />
    </template>
    <template v-else-if="name === 'trash'">
      <path d="M4 6h16" />
      <path d="M8 6V4a1 1 0 0 1 1-1h6a1 1 0 0 1 1 1v2" />
      <path d="M19 6v14a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1V6" />
      <path d="M10 10v6" />
      <path d="M14 10v6" />
    </template>
    <template v-else-if="name === 'folder'">
      <path d="M2 7a2 2 0 0 1 2-2h5l2 2h9a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V7Z" />
    </template>
    <template v-else-if="name === 'clock'">
      <circle cx="12" cy="12" r="9" />
      <path d="M12 7v5l3 3" />
    </template>
    <template v-else-if="name === 'chevron-down'">
      <path d="m6 9 6 6 6-6" />
    </template>
    <template v-else-if="name === 'chevron-right'">
      <path d="m9 6 6 6-6 6" />
    </template>
    <template v-else-if="name === 'settings'">
      <circle cx="12" cy="12" r="3" />
      <path d="M12 1v2" />
      <path d="M12 21v2" />
      <path d="M4.2 4.2l1.4 1.4" />
      <path d="M18.4 18.4l1.4 1.4" />
      <path d="M1 12h2" />
      <path d="M21 12h2" />
      <path d="M4.2 19.8l1.4-1.4" />
      <path d="M18.4 5.6l1.4-1.4" />
    </template>
    <!-- Fallback -->
    <template v-else>
      <circle cx="12" cy="12" r="8" />
      <path d="M12 8v4" />
      <path d="M12 16h.01" />
    </template>
  </svg>
</template>

<script setup lang="ts">
defineProps({
  name: { type: String, default: 'dashboard' },
  size: {
    type: String,
    default: 'md',
    validator: (v: string) => ['sm', 'md', 'lg'].includes(v)
  }
})
</script>

<style scoped>
.icon {
  display: inline-block;
  flex: 0 0 auto;
}
.sm {
  width: 16px;
  height: 16px;
}
.md {
  width: 20px;
  height: 20px;
}
.lg {
  width: 24px;
  height: 24px;
}
</style>
