<script setup lang="ts">
import { computed } from 'vue'

const props = defineProps<{
  modelValue: string
  placeholder?: string
  label?: string
  rows?: number
  disabled?: boolean
  error?: string
  maxLength?: number
}>()

const emit = defineEmits<{
  'update:modelValue': [value: string]
}>()

const charCount = computed(() => props.modelValue.length)
</script>

<template>
  <div class="textarea-wrapper">
    <label v-if="label" class="label">{{ label }}</label>
    <div class="textarea-container" :class="{ 'has-error': error, disabled }">
      <textarea
        :value="modelValue"
        :placeholder="placeholder"
        :rows="rows || 4"
        :disabled="disabled"
        :maxlength="maxLength"
        @input="$emit('update:modelValue', ($event.target as HTMLTextAreaElement).value)"
      />
      <slot name="append" />
    </div>
    <div v-if="error || maxLength" class="textarea-footer">
      <span v-if="error" class="error-text">{{ error }}</span>
      <span v-if="maxLength" class="char-count" :class="{ 'near-limit': charCount > maxLength * 0.9 }">
        {{ charCount }}/{{ maxLength }}
      </span>
    </div>
  </div>
</template>

<style scoped>
.textarea-wrapper {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-2);
  width: 100%;
}

.label {
  font-size: var(--typography-fontSize-sm);
  font-weight: 500;
  color: var(--colors-neutral-700);
}

.textarea-container {
  position: relative;
  display: flex;
  flex-direction: column;
  border: 1px solid var(--colors-neutral-300);
  border-radius: var(--borders-radius-md);
  background: var(--colors-surface-background);
  transition: all var(--animation-duration-fast) var(--animation-easing-easeOut);
  overflow: hidden;
}

.textarea-container:hover:not(.disabled) {
  border-color: var(--colors-neutral-400);
}

.textarea-container:focus-within:not(.disabled) {
  border-color: var(--colors-primary-DEFAULT);
  box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.1);
}

.textarea-container.has-error {
  border-color: var(--colors-semantic-error-base);
}

.textarea-container.has-error:focus-within {
  box-shadow: 0 0 0 3px rgba(239, 68, 68, 0.1);
}

.textarea-container.disabled {
  background: var(--colors-neutral-100);
  cursor: not-allowed;
}

textarea {
  width: 100%;
  min-height: 80px;
  padding: var(--spacing-3);
  border: none;
  background: transparent;
  font-family: var(--typography-fontFamily-sans);
  font-size: var(--typography-fontSize-base);
  line-height: var(--typography-lineHeight-relaxed);
  color: var(--colors-neutral-900);
  resize: vertical;
  outline: none;
}

textarea::placeholder {
  color: var(--colors-neutral-400);
}

textarea:disabled {
  cursor: not-allowed;
  color: var(--colors-neutral-500);
}

.textarea-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  min-height: 20px;
}

.error-text {
  font-size: var(--typography-fontSize-sm);
  color: var(--colors-semantic-error-base);
}

.char-count {
  font-size: var(--typography-fontSize-sm);
  color: var(--colors-neutral-400);
  transition: color var(--animation-duration-fast);
}

.char-count.near-limit {
  color: var(--colors-semantic-warning-base);
}
</style>
