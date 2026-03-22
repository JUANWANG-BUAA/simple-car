<template>
  <button
    class="btn"
    :class="[
      variant,
      size,
      { loading: loading, block: block }
    ]"
    :disabled="disabled || loading"
    @click="$emit('click', $event)"
  >
    <span v-if="loading" class="btn-spinner">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <circle cx="12" cy="12" r="10" stroke-dasharray="60" stroke-dashoffset="20"/>
      </svg>
    </span>
    <span v-if="icon && !loading" class="btn-icon">{{ icon }}</span>
    <span class="btn-text">
      <slot />
    </span>
  </button>
</template>

<script setup>
defineProps({
  variant: {
    type: String,
    default: 'secondary',
    validator: (v) => ['primary', 'secondary', 'ghost', 'danger'].includes(v)
  },
  size: {
    type: String,
    default: 'md',
    validator: (v) => ['sm', 'md', 'lg'].includes(v)
  },
  icon: String,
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

  &.sm {
    padding: var(--space-1) var(--space-3);
    font-size: 14px;
  }

  &.lg {
    padding: var(--space-3) var(--space-5);
    font-size: 17px;
  }

  &.block {
    width: 100%;
  }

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

  &.loading {
    .btn-text {
      opacity: 0.7;
    }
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

.btn-icon {
  display: inline-flex;
  font-size: 18px;
  opacity: 0.9;
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}
</style>
