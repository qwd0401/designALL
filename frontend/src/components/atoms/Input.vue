<script setup lang="ts">
defineProps<{
  label?: string
  placeholder?: string
  modelValue: string
  disabled?: boolean
}>()

defineEmits<{
  'update:modelValue': [value: string]
}>()
</script>

<template>
  <div class="input-wrapper">
    <label v-if="label" class="label">{{ label }}</label>
    <input
      type="text"
      class="input"
      :placeholder="placeholder"
      :value="modelValue"
      :disabled="disabled"
      @input="$emit('update:modelValue', ($event.target as HTMLInputElement).value)"
    />
  </div>
</template>

<style scoped>
.input-wrapper {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-2);
}

.label {
  font-size: var(--typography-fontSize-sm);
  font-weight: 500;
  color: var(--colors-neutral-700);
}

.input {
  height: var(--sizing-components-input-md-height);
  padding: 0 var(--sizing-components-input-md-paddingX);
  border: var(--borders-width-thin) solid var(--colors-neutral-300);
  border-radius: var(--borders-radius-md);
  font-size: var(--typography-fontSize-base);
  font-family: var(--typography-fontFamily-sans);
  transition: border-color var(--animation-duration-fast) var(--animation-easing-easeOut);
  background: var(--colors-surface-background);
}

.input:focus {
  outline: none;
  border-color: var(--colors-primary-DEFAULT);
}

.input:disabled {
  background: var(--colors-neutral-100);
  cursor: not-allowed;
}

.input::placeholder {
  color: var(--colors-neutral-400);
}
</style>
