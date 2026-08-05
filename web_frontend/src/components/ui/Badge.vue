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

.badge {
  font-family: var(--mono);
  display: inline-flex;
  align-items: center;
  gap: var(--space-1);
  border: 1px solid var(--line);
  border-radius: var(--radius-xs);
  font-weight: var(--weight-medium);
  letter-spacing: 0;
  text-transform: uppercase;
  white-space: nowrap;

  &.sm {
    padding: 2px 6px;
    font-size: var(--text-xs);
  }

  &.md {
    padding: 2px 8px;
    font-size: var(--text-sm);
  }

  &.lg {
    padding: var(--space-1) var(--space-2);
    font-size: var(--text-sm);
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
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: currentColor;
  flex-shrink: 0;
}
</style>
