<template>
  <span class="badge" :class="[variant, size]">
    <span v-if="dot" class="badge-dot"></span>
    <slot />
  </span>
</template>

<script setup lang="ts">
defineProps({
  variant: {
    type: String,
    default: 'default',
    validator: (v: string) => ['default', 'success', 'warning', 'danger', 'accent'].includes(v)
  },
  size: {
    type: String,
    default: 'md',
    validator: (v: string) => ['sm', 'md', 'lg'].includes(v)
  },
  dot: Boolean
})
</script>

<style scoped lang="scss">
@use '../../styles/design-system.scss' as *;
@use '../../styles/mixins-v2.scss' as *;

.badge {
  font-family: "Poppins", Arial, sans-serif;
  display: inline-flex;
  align-items: center;
  gap: var(--space-1);
  border-radius: var(--radius-sm);
  font-weight: 500;
  white-space: nowrap;

  &.sm {
    padding: 2px 8px;
    font-size: 12px;
  }

  &.md {
    padding: var(--space-1) var(--space-2);
    font-size: 13px;
  }

  &.lg {
    padding: var(--space-1) var(--space-3);
    font-size: 14px;
  }

  &.default {
    background: var(--bg-tertiary);
    color: var(--text-secondary);
  }

  &.success {
    background: var(--success-subtle);
    color: var(--success);
  }

  &.warning {
    background: var(--warning-subtle);
    color: var(--warning);
  }

  &.danger {
    background: var(--danger-subtle);
    color: var(--danger);
  }

  &.accent {
    background: var(--accent-subtle);
    color: var(--accent);
  }
}

.badge-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: currentColor;
}
</style>
