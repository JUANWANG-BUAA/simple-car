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
@use '../../styles/mixins-v2.scss' as *;

.card {
  @include glass-card;
  display: flex;
  flex-direction: column;

  &:not(.no-padding) {
    padding: var(--space-5);
  }

  &.no-padding {
    .card-header {
      padding: var(--space-4) var(--space-5);
    }
    .card-footer {
      padding: var(--space-4) var(--space-5);
    }
  }
}

.card-header {
  @include flex(row, flex-start, space-between, var(--space-3));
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
    font-size: 20px;
    font-weight: 700;
    color: var(--text-primary);
    margin: 0;
    letter-spacing: -0.02em;
  }

  .subtitle {
    font-size: 14px;
    color: var(--text-tertiary);
    margin: var(--space-1) 0 0;
  }
}

.card-header-actions {
  @include flex(row, center, flex-end, var(--space-2));
  flex-shrink: 0;
}

.card-body {
  flex: 1;
  color: var(--text-secondary);
}

.card-footer {
  margin-top: var(--space-4);
  padding-top: var(--space-4);
  border-top: 0.5px solid var(--separator);
}
</style>
