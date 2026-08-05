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

<style scoped lang="scss">
@use '../../styles/design-system.scss' as *;
@use '../../styles/mixins-v2.scss' as *;

.page-heading {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: var(--space-4);
}

.eyebrow {
  display: inline-block;
  font-family: var(--mono);
  font-size: var(--text-xs);
  letter-spacing: 0;
  text-transform: uppercase;
  color: var(--accent);
  margin-bottom: var(--space-1);
}

h1 {
  margin: 0;
  font-family: var(--serif);
  font-size: clamp(36px, 4.5vw, var(--text-3xl));
  font-weight: var(--weight-normal);
  line-height: 1.1;
  letter-spacing: 0;
}

.subtitle {
  margin: var(--space-2) 0 0;
  color: var(--text-soft);
  font-family: var(--serif);
  font-size: var(--text-lg);
}

.heading-actions {
  display: flex;
  align-items: center;
  gap: var(--space-2);
}

@include mobile {
  .page-heading {
    align-items: flex-start;
    flex-direction: column;
    gap: var(--space-3);

    > div:first-child {
      width: 100%;
      text-align: left;
    }
  }

  .eyebrow,
  h1,
  .subtitle {
    text-align: left;
  }

  h1 {
    font-size: var(--text-2xl);
  }

  .heading-actions {
    width: 100%;
    justify-content: flex-start;

    /* 按钮多于一行容量时换行，避免横向溢出裁切 */
    flex-wrap: wrap;
  }
}
</style>
