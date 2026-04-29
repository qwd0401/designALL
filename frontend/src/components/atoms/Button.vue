<script setup lang="ts">
defineProps<{
  variant?: 'primary' | 'secondary' | 'ghost' | 'danger'
  size?: 'sm' | 'md' | 'lg'
  loading?: boolean
  disabled?: boolean
  fullWidth?: boolean
  type?: 'button' | 'submit' | 'reset'
}>()

defineEmits<{
  click: []
}>()
</script>

<template>
  <button
    class="btn"
    :class="[
      `btn-${variant || 'primary'}`,
      `btn-${size || 'md'}`,
      { 'btn-full': fullWidth, 'btn-loading': loading }
    ]"
    :disabled="disabled || loading"
    :type="type || 'button'"
    @click="$emit('click')"
  >
    <span v-if="loading" class="spinner-container">
      <span class="spinner"></span>
    </span>
    <span class="btn-content" :class="{ 'content-hidden': loading }">
      <slot />
    </span>
  </button>
</template>

<style scoped>
.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: var(--spacing-2);
  font-family: var(--typography-fontFamily-sans);
  font-weight: 600;
  border-radius: var(--borders-radius-md);
  cursor: pointer;
  transition: all var(--animation-duration-DEFAULT) var(--animation-easing-smooth);
  border: none;
  position: relative;
  overflow: hidden;
  letter-spacing: 0.01em;
}

.btn::before {
  content: '';
  position: absolute;
  inset: 0;
  background: oklch(1 0 0 / 0.15);
  opacity: 0;
  transition: opacity var(--animation-duration-fast) var(--animation-easing-smooth);
}

.btn::after {
  content: '';
  position: absolute;
  inset: -2px;
  border-radius: calc(var(--borders-radius-md) + 2px);
  z-index: -1;
  opacity: 0;
  transition: opacity var(--animation-duration-DEFAULT) var(--animation-easing-smooth);
}

.btn:disabled {
  opacity: 0.45;
  cursor: not-allowed;
  transform: none !important;
  box-shadow: none !important;
}

.btn:disabled::before {
  display: none;
}

.btn-full {
  width: 100%;
}

.btn-primary {
  background: linear-gradient(135deg, oklch(0.585 0.163 277) 0%, oklch(0.488 0.153 277) 100%);
  color: oklch(1 0 0);
  box-shadow: 0 4px 16px oklch(0.558 0.166 277 / 0.3),
              inset 0 1px 0 oklch(1 0 0 / 0.15);
}

.btn-primary::after {
  background: linear-gradient(135deg, oklch(0.585 0.163 277), oklch(0.673 0.155 277));
  filter: blur(10px);
}

.btn-primary:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 8px 28px oklch(0.558 0.166 277 / 0.4),
              inset 0 1px 0 oklch(1 0 0 / 0.2);
}

.btn-primary:hover:not(:disabled)::before {
  opacity: 1;
}

.btn-primary:hover:not(:disabled)::after {
  opacity: 0.4;
}

.btn-primary:active:not(:disabled) {
  transform: translateY(0);
  box-shadow: 0 2px 8px oklch(0.558 0.166 277 / 0.3);
}

.btn-secondary {
  background: var(--colors-surface-card);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  color: var(--colors-neutral-700);
  border: 1px solid var(--colors-neutral-200);
  box-shadow: 0 2px 8px oklch(0 0 0 / 0.04);
}

.btn-secondary:hover:not(:disabled) {
  background: var(--colors-surface-card);
  transform: translateY(-2px);
  box-shadow: 0 6px 20px oklch(0 0 0 / 0.08);
  border-color: oklch(0.558 0.166 277 / 0.25);
  color: oklch(0.558 0.166 277);
}

.btn-secondary:active:not(:disabled) {
  transform: translateY(0);
  box-shadow: 0 2px 8px oklch(0 0 0 / 0.04);
}

.btn-ghost {
  background: transparent;
  color: var(--colors-neutral-600);
}

.btn-ghost:hover:not(:disabled) {
  background: oklch(0.558 0.166 277 / 0.08);
  color: oklch(0.558 0.166 277);
  transform: translateY(-1px);
}

.btn-ghost:active:not(:disabled) {
  transform: translateY(0);
  background: oklch(0.558 0.166 277 / 0.12);
}

.btn-danger {
  background: linear-gradient(135deg, oklch(0.577 0.245 27) 0%, oklch(0.496 0.217 27) 100%);
  color: oklch(1 0 0);
  box-shadow: 0 4px 16px oklch(0.577 0.245 27 / 0.3),
              inset 0 1px 0 oklch(1 0 0 / 0.15);
}

.btn-danger::after {
  background: linear-gradient(135deg, oklch(0.577 0.245 27), oklch(0.702 0.226 27));
  filter: blur(10px);
}

.btn-danger:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 8px 28px oklch(0.577 0.245 27 / 0.4);
}

.btn-danger:hover:not(:disabled)::after {
  opacity: 0.4;
}

.btn-danger:active:not(:disabled) {
  transform: translateY(0);
  box-shadow: 0 2px 8px oklch(0.577 0.245 27 / 0.3);
}

.btn-sm {
  height: 34px;
  padding: 0 14px;
  font-size: 13px;
  border-radius: var(--borders-radius-sm);
}

.btn-md {
  height: 42px;
  padding: 0 20px;
  font-size: 14px;
}

.btn-lg {
  height: 50px;
  padding: 0 28px;
  font-size: 16px;
  border-radius: var(--borders-radius-DEFAULT);
}

.btn-loading {
  cursor: wait;
}

.spinner-container {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
}

.spinner {
  width: 18px;
  height: 18px;
  border: 2.5px solid oklch(1 0 0 / 0.3);
  border-top-color: oklch(1 0 0);
  border-radius: 50%;
  animation: spin 0.7s linear infinite;
}

.btn-secondary .spinner {
  border-color: oklch(0 0 0 / 0.1);
  border-top-color: oklch(0.558 0.166 277);
}

.content-hidden {
  opacity: 0;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.btn:focus-visible {
  outline: none;
  box-shadow: 0 0 0 3px oklch(0.558 0.166 277 / 0.35);
}
</style>
