<template>
  <div class="card" :class="{ 'no-padding': noPadding }">
    <div v-if="$slots.header || title" class="card-header">
      <div class="card-header-left">
        <div v-if="title" class="card-title-section">
          <h3>{{ title }}</h3>
          <div v-if="subtitle" class="subtitle">{{ subtitle }}</div>
        </div>
        <slot name="header" />
      </div>
      <div v-if="$slots.actions" class="card-header-actions">
        <slot name="actions" />
      </div>
    </div>
    <div class="card-body">
      <slot />
    </div>
    <div v-if="$slots.footer" class="card-footer">
      <slot name="footer" />
    </div>
  </div>
</template>

<script setup lang="ts">
defineProps({
  title: String,
  subtitle: String,
  noPadding: Boolean
})
</script>

<style scoped lang="scss">
@use '../../styles/design-system.scss' as *;

.card {
  background: var(--surface-card);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  box-shadow: var(--shadow);
  display: flex;
  flex-direction: column;
  min-width: 0;
  transition:
    border-color var(--duration-slow) ease,
    box-shadow var(--duration-shadow) ease;

  &:hover {
    border-color: var(--line-strong);
    box-shadow: var(--shadow-hover);
  }

  &:not(.no-padding) {
    padding: var(--card-padding);
  }

  &.no-padding {
    .card-header {
      padding: var(--card-padding);
    }
    .card-footer {
      padding: var(--space-3) var(--card-padding);
    }
  }
}

.card-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: var(--space-3);
  padding-bottom: var(--space-3);
  margin-bottom: var(--space-3);
  border-bottom: 1px solid var(--line);
}

.card-header-left {
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
}

.card-title-section {
  h3 {
    font-family: var(--sans);
    font-size: var(--text-xl);
    font-weight: var(--weight-bold);
    color: var(--text);
    margin: 0;
    line-height: var(--leading-tight);
  }
  .subtitle {
    font-family: var(--mono);
    font-size: var(--text-sm);
    letter-spacing: 0;
    color: var(--text-faint);
    margin: var(--space-1) 0 0;
  }
}

.card-header-actions {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  flex-shrink: 0;
}

.card-body {
  flex: 1;
  color: var(--text-soft);
  font-family: var(--sans);
  font-size: var(--text-lg);
}

.card-footer {
  margin-top: var(--space-3);
  padding-top: var(--space-3);
  border-top: 1px solid var(--line);
}
</style>
