<template>
  <div class="input-wrapper" :class="{ 'has-error': error, 'has-icon': icon }">
    <label v-if="label" class="input-label">
      {{ label }}
      <span v-if="required" class="required">*</span>
    </label>
    <div class="input-container">
      <span v-if="icon" class="input-icon">{{ icon }}</span>
      <input
        :type="type"
        :value="modelValue"
        :placeholder="placeholder"
        :disabled="disabled"
        :readonly="readonly"
        @input="$emit('update:modelValue', $event.target.value)"
        @blur="$emit('blur', $event)"
        @focus="$emit('focus', $event)"
      />
      <span v-if="suffix" class="input-suffix">{{ suffix }}</span>
    </div>
    <span v-if="error" class="input-error">{{ error }}</span>
    <span v-else-if="hint" class="input-hint">{{ hint }}</span>
  </div>
</template>

<script setup>
defineProps({
  modelValue: [String, Number],
  label: String,
  type: {
    type: String,
    default: 'text'
  },
  placeholder: String,
  icon: String,
  suffix: String,
  hint: String,
  error: String,
  required: Boolean,
  disabled: Boolean,
  readonly: Boolean
})

defineEmits(['update:modelValue', 'blur', 'focus'])
</script>

<style scoped lang="scss">
@use '../../styles/design-system.scss' as *;
@use '../../styles/mixins-v2.scss' as *;

.input-wrapper {
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
}

.input-label {
  font-size: 13px;
  font-weight: 500;
  color: var(--text-secondary);

  .required {
    color: var(--danger);
    margin-left: 2px;
  }
}

.input-container {
  position: relative;
  display: flex;
  align-items: center;
}

.input-icon {
  position: absolute;
  left: var(--space-3);
  font-size: 16px;
  color: var(--text-tertiary);
  pointer-events: none;
}

.input-suffix {
  position: absolute;
  right: var(--space-3);
  font-size: 13px;
  color: var(--text-tertiary);
  pointer-events: none;
}

input {
  @include input;

  .has-icon & {
    padding-left: var(--space-8);
  }
}

.input-error {
  font-size: 12px;
  color: var(--danger);
}

.input-hint {
  font-size: 12px;
  color: var(--text-tertiary);
}
</style>
