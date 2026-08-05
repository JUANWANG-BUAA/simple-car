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
  @include btn-base;

  &.primary {
    @include btn-primary;
  }

  &.secondary {
    @include btn-secondary;
  }

  &.ghost {
    @include btn-ghost;
  }

  &.danger {
    @include btn-danger;
  }

  &.sm {
    min-height: 36px;
    height: 36px;
    padding: 0 var(--space-3);
    font-size: var(--text-sm);
    border-radius: var(--radius-xs);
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

  &.loading .btn-text {
    opacity: 0.7;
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
