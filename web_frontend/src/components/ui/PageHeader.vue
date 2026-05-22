<template>
  <header class="page-heading">
    <div>
      <span class="eyebrow">{{ eyebrow }}</span>
      <h1>{{ title }}</h1>
      <p v-if="subtitle" class="subtitle">{{ subtitle }}</p>
    </div>
    <div v-if="$slots.actions" class="heading-actions">
      <slot name="actions" />
    </div>
  </header>
</template>

<script setup lang="ts">
defineProps<{
  eyebrow: string
  title: string
  subtitle?: string
}>()
</script>

<style scoped>
.page-heading {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: var(--space-4);
}

.eyebrow {
  display: inline-block;
  font-family: var(--mono);
  font-size: 14px;
  letter-spacing: 0;
  text-transform: uppercase;
  color: var(--accent);
  margin-bottom: var(--space-1);
}

h1 {
  margin: 0;
  font-size: clamp(34px, 4vw, var(--text-3xl));
  font-weight: var(--weight-bold);
  line-height: 1.04;
  letter-spacing: 0;
}

.subtitle {
  margin: var(--space-2) 0 0;
  color: var(--text-soft);
  font-family: var(--sans);
  font-size: var(--text-lg);
}

.heading-actions {
  display: flex;
  align-items: center;
  gap: var(--space-2);
}

@media (max-width: 768px) {
  .page-heading {
    align-items: flex-start;
    flex-direction: column;
    gap: var(--space-3);
  }

  h1 {
    font-size: var(--text-2xl);
  }

  .heading-actions {
    width: 100%;
    justify-content: flex-start;
  }
}
</style>
