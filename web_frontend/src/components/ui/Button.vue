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
  height: 38px;
  padding: 0 var(--space-4);
  border: 1px solid var(--line);
  border-radius: var(--radius-sm);
  font-family: var(--sans);
  font-size: var(--text-sm);
  font-weight: var(--weight-semibold);
  cursor: pointer;
  user-select: none;
  white-space: nowrap;
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.34);
  transition:
    transform var(--duration-fast) ease,
    border-color var(--duration-fast) ease,
    background var(--duration-fast) ease,
    box-shadow var(--duration-fast) ease;

  &:hover {
    transform: translateY(-1px);
    box-shadow:
      inset 0 1px 0 rgba(255, 255, 255, 0.34),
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
    height: 32px;
    padding: 0 var(--space-3);
    font-size: var(--text-xs);
    border-radius: 8px;
  }

  &.lg {
    height: 46px;
    padding: 0 var(--space-6);
    font-size: var(--text-base);
  }

  &.block {
    width: 100%;
  }

  &.primary {
    background: var(--accent);
    border-color: var(--accent);
    color: var(--text-inverse);
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.12);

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
    color: #ffffff;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.12);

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
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.06);

  &:hover {
    box-shadow:
      inset 0 1px 0 rgba(255, 255, 255, 0.06),
      0 8px 18px rgba(0, 0, 0, 0.28);
  }

  &:active {
    box-shadow: inset 0 2px 6px rgba(0, 0, 0, 0.24);
  }

  &.primary {
    color: #111827;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.08);
  }

  &.ghost {
    box-shadow: none;
  }

  &.danger {
    color: #ffffff;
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
