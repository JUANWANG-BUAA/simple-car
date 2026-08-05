<template>
  <Teleport to="body">
    <div class="toast-container">
      <TransitionGroup name="toast">
        <div v-for="toast in toastStore.activeToasts" :key="toast.id" class="toast" :class="toast.type">
          <div class="toast-icon">{{ iconMap[toast.type] }}</div>
          <div class="toast-content">
            <div class="toast-title">{{ toast.title }}</div>
            <div v-if="toast.message" class="toast-message">{{ toast.message }}</div>
          </div>
          <button class="toast-close" @click="toastStore.remove(toast.id)">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <line x1="18" y1="6" x2="6" y2="18" />
              <line x1="6" y1="6" x2="18" y2="18" />
            </svg>
          </button>
        </div>
      </TransitionGroup>
    </div>
  </Teleport>
</template>

<script setup lang="ts">
import { useToastStore } from '@/stores/toast'

const toastStore = useToastStore()

const iconMap = {
  success: '✓',
  error: '✕',
  warning: '⚠',
  info: 'ℹ'
}
</script>

<style scoped lang="scss">
.toast-container {
  position: fixed;
  top: 80px;
  right: 20px;
  z-index: var(--z-toast);
  display: flex;
  flex-direction: column;
  gap: 12px;
  pointer-events: none;

  @media (max-width: 768px) {
    top: 70px;
    right: 12px;
    left: 12px;
  }
}

.toast {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding: 14px 18px;
  background: var(--bg-primary);
  border: 1px solid var(--separator);
  border-radius: var(--radius-md);
  box-shadow: var(--shadow-card-hover);
  min-width: 280px;
  max-width: 400px;
  pointer-events: auto;
  border-left: 4px solid;

  @media (max-width: 768px) {
    min-width: auto;
    max-width: none;
    width: 100%;
  }

  &.success {
    border-left-color: var(--success);
    .toast-icon {
      background: var(--success-subtle);
      color: var(--success);
    }
  }

  &.error {
    border-left-color: var(--danger);
    .toast-icon {
      background: var(--danger-subtle);
      color: var(--danger);
    }
  }

  &.warning {
    border-left-color: var(--warning);
    .toast-icon {
      background: var(--warning-subtle);
      color: var(--warning);
    }
  }

  &.info {
    border-left-color: var(--accent-blue);
    .toast-icon {
      background: var(--accent-blue-subtle);
      color: var(--accent-blue);
    }
  }
}

.toast-icon {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: var(--text-xs);
  font-weight: 700;
  flex-shrink: 0;
}

.toast-content {
  flex: 1;
  min-width: 0;
}

.toast-title {
  font-size: var(--text-sm);
  font-weight: 600;
  color: var(--text-primary);
  line-height: 1.4;
}

.toast-message {
  font-size: var(--text-sm);
  color: var(--text-tertiary);
  margin-top: 4px;
  line-height: 1.4;
}

.toast-close {
  width: 24px;
  height: 24px;
  border-radius: var(--radius-xs);
  display: flex;
  align-items: center;
  justify-content: center;
  background: transparent;
  border: none;
  color: var(--text-quaternary);
  cursor: pointer;
  transition:
    background var(--duration-fast) var(--ease-out),
    color var(--duration-fast) var(--ease-out);
  flex-shrink: 0;

  svg {
    width: 16px;
    height: 16px;
  }

  &:hover {
    background: var(--bg-tertiary);
    color: var(--text-secondary);
  }
}

.toast-enter-active,
.toast-leave-active {
  transition:
    opacity var(--duration-normal) var(--ease-out),
    transform var(--duration-normal) var(--ease-out);
}

.toast-enter-from {
  opacity: 0;
  transform: translateX(100%);
}

.toast-leave-to {
  opacity: 0;
  transform: translateX(100%);
}

.toast-leave-active {
  position: absolute;
}
</style>
