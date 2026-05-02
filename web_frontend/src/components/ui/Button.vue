<template>
  <button
    class="btn"
    :class="[variant, size, { loading, block }]"
    :disabled="disabled || loading"
    @click="$emit('click', $event)"
  >
    <span v-if="loading" class="btn-spinner">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <circle cx="12" cy="12" r="10" stroke-dasharray="60" stroke-dashoffset="20" />
      </svg>
    </span>
    <span class="btn-text"><slot /></span>
  </button>
</template>

<script setup lang="ts">
defineProps({
  variant: {
    type: String,
    default: 'secondary',
    validator: (v: string) => ['primary', 'secondary', 'ghost', 'danger'].includes(v)
  },
  size: {
    type: String,
    default: 'md',
    validator: (v: string) => ['sm', 'md', 'lg'].includes(v)
  },
  loading: Boolean,
  disabled: Boolean,
  block: Boolean
})

defineEmits(['click'])
</script>

<style scoped lang="scss">
@use '../../styles/design-system.scss' as *;

.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: var(--space-2);
  height: 40px;
  padding: 0 var(--space-5);
  border: none;
  border-radius: var(--radius-md);
  font-family: var(--font-family);
  font-size: var(--text-base);
  font-weight: var(--weight-semibold);
  cursor: pointer;
  user-select: none;
  white-space: nowrap;
  transition: background var(--duration-fast) var(--ease-out);

  &.sm {
    height: 34px;
    padding: 0 var(--space-3);
    font-size: var(--text-sm);
    border-radius: var(--radius-md);
  }
  &.lg {
    height: 48px;
    padding: 0 var(--space-6);
    font-size: var(--text-lg);
  }
  &.block {
    width: 100%;
  }

  &.primary {
    background: var(--accent);
    color: var(--text-inverse);
    &:hover {
      background: var(--accent-hover);
    }
    &:active {
      background: var(--accent-active);
    }
  }

  &.secondary {
    background: var(--bg-primary);
    color: var(--text-primary);
    border: 0.5px solid var(--separator);
    &:hover {
      background: var(--bg-secondary);
    }
  }

  &.ghost {
    background: transparent;
    color: var(--text-tertiary);
    &:hover {
      background: var(--bg-hover);
      color: var(--text-primary);
    }
  }

  &.danger {
    background: var(--danger);
    color: var(--text-inverse);
    &:hover {
      background: var(--danger-hover);
    }
  }

  &.loading .btn-text {
    opacity: 0.7;
  }

  &:disabled {
    opacity: 0.4;
    pointer-events: none;
  }
}

.btn-spinner {
  display: inline-flex;
  width: 18px;
  height: 18px;
  animation: spin 1s linear infinite;
  svg {
    width: 100%;
    height: 100%;
  }
}

@keyframes spin {
  from {
    transform: rotate(0deg);
  }
  to {
    transform: rotate(360deg);
  }
}
</style>
