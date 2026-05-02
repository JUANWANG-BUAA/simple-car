<template>
  <div class="card" :class="{ 'no-padding': noPadding }">
    <div v-if="$slots.header || title" class="card-header">
      <div class="card-header-left">
        <div v-if="title" class="card-title-section">
          <h3>{{ title }}</h3>
          <p v-if="subtitle" class="subtitle">{{ subtitle }}</p>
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

<script setup>
defineProps({
  title: String,
  subtitle: String,
  noPadding: Boolean
})
</script>

<style scoped lang="scss">
@use '../../styles/design-system.scss' as *;

.card {
  background: var(--bg-primary);
  border: 1px solid var(--separator);
  border-radius: var(--radius-md);
  box-shadow: var(--shadow-card);
  display: flex;
  flex-direction: column;
  min-width: 0;
  transition:
    box-shadow var(--duration-normal) var(--ease-out),
    transform var(--duration-normal) var(--ease-out);

  &:not(.no-padding) {
    padding: var(--space-4);
  }

  &.no-padding {
    .card-header {
      padding: var(--space-4);
    }
    .card-footer {
      padding: var(--space-3) var(--space-4);
    }
  }
}

.card-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: var(--space-3);
  padding-bottom: var(--space-4);
  margin-bottom: var(--space-4);
  border-bottom: 0.5px solid var(--separator);
}

.card-header-left {
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
}

.card-title-section {
  h3 {
    font-family: var(--font-heading);
    font-size: var(--text-lg);
    font-weight: var(--weight-bold);
    color: var(--text-primary);
    margin: 0;
    line-height: var(--leading-tight);
  }
  .subtitle {
    font-size: var(--text-sm);
    color: var(--text-tertiary);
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
  color: var(--text-secondary);
  font-family: var(--font-family);
  font-size: var(--text-base);
}

.card-footer {
  margin-top: var(--space-4);
  padding-top: var(--space-4);
  border-top: 0.5px solid var(--separator);
}
</style>
