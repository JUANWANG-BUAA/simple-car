<template>
  <svg
    class="icon"
    :class="size"
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    stroke-width="1.9"
    stroke-linecap="round"
    stroke-linejoin="round"
    aria-hidden="true"
  >
    <template v-if="name === 'dashboard'">
      <rect x="3" y="3" width="7" height="7" rx="2" />
      <rect x="14" y="3" width="7" height="7" rx="2" />
      <rect x="3" y="14" width="7" height="7" rx="2" />
      <rect x="14" y="14" width="7" height="7" rx="2" />
    </template>
    <template v-else-if="name === 'gimbal'">
      <circle cx="12" cy="12" r="4" />
      <path d="M12 2v3" />
      <path d="M12 19v3" />
      <path d="M2 12h3" />
      <path d="M19 12h3" />
      <path d="m4.9 4.9 2.1 2.1" />
      <path d="m17 17 2.1 2.1" />
      <path d="m19.1 4.9-2.1 2.1" />
      <path d="m7 17-2.1 2.1" />
    </template>
    <template v-else-if="name === 'lift'">
      <path d="M12 3v18" />
      <path d="m7 8 5-5 5 5" />
      <path d="m7 16 5 5 5-5" />
      <path d="M4 12h16" />
    </template>
    <template v-else-if="name === 'chassis'">
      <path d="M5 17h14" />
      <path d="M7 17 5 10l2.2-3.6A3 3 0 0 1 9.8 5h4.4a3 3 0 0 1 2.6 1.4L19 10l-2 7" />
      <circle cx="8" cy="17" r="2" />
      <circle cx="16" cy="17" r="2" />
    </template>
    <template v-else-if="name === 'sensors'">
      <path d="M12 18.5a2.5 2.5 0 0 0 0-5 2.5 2.5 0 0 0 0 5Z" />
      <path d="M8.5 21a7 7 0 1 1 7 0" />
      <path d="M6 4.5a10 10 0 0 0 0 15" />
      <path d="M18 4.5a10 10 0 0 1 0 15" />
    </template>
    <template v-else-if="name === 'sequence'">
      <path d="M4 6h7" />
      <path d="M4 12h11" />
      <path d="M4 18h7" />
      <path d="m17 8 3 4-3 4" />
    </template>
    <template v-else-if="name === 'logs'">
      <path d="M7 3h8l4 4v14H7z" />
      <path d="M15 3v5h4" />
      <path d="M10 12h6" />
      <path d="M10 16h6" />
    </template>
    <template v-else-if="name === 'terminal'">
      <path d="m4 7 5 5-5 5" />
      <path d="M12 19h8" />
    </template>
    <template v-else-if="name === 'stop'">
      <circle cx="12" cy="12" r="9" />
      <rect x="9" y="9" width="6" height="6" rx="1" fill="currentColor" stroke="none" />
    </template>
    <template v-else-if="name === 'menu'">
      <path d="M4 7h16" />
      <path d="M4 12h16" />
      <path d="M4 17h16" />
    </template>
    <template v-else-if="name === 'close'">
      <path d="m6 6 12 12" />
      <path d="m18 6-12 12" />
    </template>
    <template v-else-if="name === 'play'">
      <path d="M8 5v14l11-7z" fill="currentColor" stroke="none" />
    </template>
    <template v-else-if="name === 'plus'">
      <path d="M12 5v14" />
      <path d="M5 12h14" />
    </template>
    <template v-else>
      <circle cx="12" cy="12" r="8" />
      <path d="M12 8v4" />
      <path d="M12 16h.01" />
    </template>
  </svg>
</template>

<script setup>
defineProps({
  name: {
    type: String,
    default: 'dashboard'
  },
  size: {
    type: String,
    default: 'md',
    validator: (v) => ['sm', 'md', 'lg'].includes(v)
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
