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
@use '../../styles/mixins-v2.scss' as *;

.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: var(--space-2);
  min-height: 42px;
  height: 42px;
  padding: 0 var(--space-4);
  border: 1px solid var(--line);
  border-radius: var(--radius-sm);
  font-family: var(--sans);
  font-size: var(--text-base);
  font-weight: var(--weight-semibold);
  cursor: pointer;
  user-select: none;
  white-space: nowrap;
  box-shadow: inset 0 1px 0 color-mix(in srgb, var(--panel) 34%, transparent);
  transition:
    transform var(--duration-fast) ease,
    border-color var(--duration-fast) ease,
    background var(--duration-fast) ease,
    box-shadow var(--duration-fast) ease;

  &:hover {
    transform: translateY(-1px);
    box-shadow:
      inset 0 1px 0 color-mix(in srgb, var(--panel) 34%, transparent),
      0 8px 18px rgba(50, 40, 29, 0.08);
  }

  &:active {
    transform: translateY(1px) scale(0.975);
    box-shadow: inset 0 2px 6px rgba(17, 24, 39, 0.12);
  }

  &:disabled {
    opacity: 0.4;
    pointer-events: none;
  }

  &.sm {
    min-height: 36px;
    height: 36px;
    padding: 0 var(--space-3);
    font-size: var(--text-sm);
    border-radius: 8px;
  }

  &.lg {
    min-height: 50px;
    height: 50px;
    padding: 0 var(--space-6);
    font-size: var(--text-lg);
  }

  &.block {
    width: 100%;
  }

  &.primary {
    background: var(--accent);
    border-color: var(--accent);
    color: var(--text-inverse);
    box-shadow: inset 0 1px 0 color-mix(in srgb, var(--panel) 28%, transparent);

    &:hover {
      background: var(--accent-strong);
      border-color: var(--accent-strong);
    }
  }

  &.secondary {
    background: var(--surface-soft);
    color: var(--text);
    border-color: var(--line);

    &:hover {
      border-color: var(--line-strong);
      background: var(--surface-card);
    }
  }

  &.ghost {
    background: transparent;
    border-color: transparent;
    color: var(--text-faint);
    box-shadow: none;

    &:hover {
      background: var(--bg-hover);
      color: var(--text);
      border-color: var(--line);
      box-shadow: none;
    }
  }

  &.danger {
    background: var(--danger);
    border-color: var(--danger);
    color: #f8fafc;
    box-shadow: inset 0 1px 0 color-mix(in srgb, var(--panel) 28%, transparent);

    &:hover {
      background: var(--danger-strong);
      border-color: var(--danger-strong);
    }
  }

  &.loading .btn-text {
    opacity: 0.7;
  }
}

html[data-theme='dark'] .btn {
  box-shadow: inset 0 1px 0 color-mix(in srgb, var(--panel) 14%, transparent);

  &:hover {
    box-shadow:
      inset 0 1px 0 color-mix(in srgb, var(--panel) 14%, transparent),
      0 8px 18px rgba(0, 0, 0, 0.28);
  }

  &:active {
    box-shadow: inset 0 2px 6px rgba(0, 0, 0, 0.24);
  }

  &.primary {
    color: #0f172a;
    box-shadow: inset 0 1px 0 color-mix(in srgb, var(--panel) 18%, transparent);
  }

  &.ghost {
    box-shadow: none;
  }

  &.danger {
    color: #f8fafc;
  }
}

.btn-spinner {
  display: inline-flex;
  width: 18px;
  height: 18px;
  animation: spin 400ms linear 12;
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
