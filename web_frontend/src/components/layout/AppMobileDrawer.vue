<template>
  <Teleport to="body">
    <Transition name="fade">
      <div v-if="open" class="menu-overlay" @click="emit('close')"></div>
    </Transition>
    <Transition name="slide">
      <nav v-if="open" class="mobile-drawer">
        <div class="drawer-header">
          <span class="drawer-title">SimpleCar</span>
          <button class="drawer-close" @click="emit('close')">
            <Icon name="close" />
          </button>
        </div>
        <div class="drawer-content">
          <router-link
            v-for="route in routes"
            :key="route.path"
            :to="route.path"
            class="drawer-item"
            :class="{ active: $route.path === route.path }"
            @click="emit('close')"
          >
            <Icon :name="String(route.meta.icon)" />
            <span>{{ route.meta.title }}</span>
          </router-link>
        </div>
      </nav>
    </Transition>
  </Teleport>
</template>

<script setup lang="ts">
import type { RouteRecordNormalized } from 'vue-router'
import { Icon } from '@/components/ui'

defineProps<{ open: boolean; routes: RouteRecordNormalized[] }>()
const emit = defineEmits<{ close: [] }>()
</script>

<style scoped lang="scss">
@use '../../styles/design-system.scss' as *;
@use '../../styles/mixins-v2.scss' as *;

.menu-overlay {
  position: fixed;
  inset: 0;
  z-index: var(--z-overlay);
  background: var(--scrim);
}

.mobile-drawer {
  position: fixed;
  top: 0;
  right: 0;
  bottom: 0;
  z-index: var(--z-modal);
  display: flex;
  flex-direction: column;
  width: 280px;
  max-width: 82vw;
  background: var(--bg-primary);
  border-left: 1px solid var(--separator);
  box-shadow: var(--shadow-hover);
}

.drawer-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: var(--space-4) var(--space-5);
  border-bottom: 1px solid var(--separator);
}

.drawer-title {
  font-family: var(--serif);
  font-size: var(--text-base);
  font-weight: var(--weight-normal);
}

.drawer-close {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 40px;
  height: 40px;
  border: none;
  border-radius: var(--radius-md);
  color: var(--text-tertiary);
  background: transparent;
  cursor: pointer;

  &:hover,
  &.active {
    color: var(--accent);
    background: var(--accent-subtle);
  }
}

.drawer-content {
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
  padding: var(--space-3);
}

.drawer-item {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  padding: var(--space-3) var(--space-4);
  border-radius: var(--radius-lg);
  color: var(--text-secondary);
  font-size: var(--text-sm);
  font-weight: var(--weight-semibold);

  &:hover {
    color: var(--text-primary);
    background: var(--bg-secondary);
  }
  &.active {
    color: var(--accent);
    background: var(--accent-subtle);
  }
}

/* ---- Transitions ---- */
.fade-enter-active,
.fade-leave-active {
  transition: opacity var(--duration-fast) var(--ease-out);
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

.slide-enter-active,
.slide-leave-active {
  transition: transform var(--duration-normal) var(--ease-out);
}
.slide-enter-from,
.slide-leave-to {
  transform: translateX(100%);
}
</style>
