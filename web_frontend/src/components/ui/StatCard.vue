<template>
  <div class="stat-card" :class="{ 'trend-up': trend === 'up', 'trend-down': trend === 'down' }">
    <div class="stat-icon-wrapper" v-if="icon">
      <span class="stat-icon">{{ icon }}</span>
    </div>
    <div class="stat-content">
      <span class="stat-label">{{ label }}</span>
      <span class="stat-value" :class="size">
        <slot name="value">{{ value }}</slot>
      </span>
      <div v-if="trend || $slots.footer" class="stat-footer">
        <span v-if="trend" class="stat-trend">
          {{ trend === 'up' ? '↑' : '↓' }} {{ trendValue }}
        </span>
        <slot name="footer" />
      </div>
    </div>
  </div>
</template>

<script setup>
defineProps({
  icon: String,
  label: String,
  value: [String, Number],
  size: {
    type: String,
    default: 'md',
    validator: (v) => ['sm', 'md', 'lg'].includes(v)
  },
  trend: {
    type: String,
    validator: (v) => ['up', 'down'].includes(v)
  },
  trendValue: String
})
</script>

<style scoped lang="scss">
@use '../../styles/design-system.scss' as *;
@use '../../styles/mixins-v2.scss' as *;

.stat-card {
  @include glass-card;
  @include flex(row, flex-start, flex-start, var(--space-3));
  padding: var(--space-4);
}

.stat-icon-wrapper {
  width: 48px;
  height: 48px;
  background: var(--bg-tertiary);
  border-radius: var(--radius-xl);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  flex-shrink: 0;
}

.stat-content {
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
  min-width: 0;
}

.stat-label {
  font-size: 13px;
  color: var(--text-tertiary);
  font-weight: 500;
}

.stat-value {
  font-weight: 700;
  color: var(--text-primary);
  letter-spacing: -0.02em;

  &.sm {
    font-size: 22px;
  }

  &.md {
    font-size: 28px;
  }

  &.lg {
    font-size: 36px;
  }
}

.stat-footer {
  @include flex(row, center, flex-start, var(--space-2));
  font-size: 13px;
}

.stat-trend {
  font-weight: 600;
  color: var(--text-tertiary);
}

.trend-up .stat-trend {
  color: var(--success);
}

.trend-down .stat-trend {
  color: var(--danger);
}
</style>
