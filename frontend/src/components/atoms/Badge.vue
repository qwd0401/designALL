<script setup lang="ts">
defineProps<{
  variant?: 'default' | 'primary' | 'success' | 'warning' | 'error' | 'info'
  size?: 'sm' | 'md'
}>()
</script>

<template>
  <span
    class="badge"
    :class="[`variant-${variant || 'default'}`, `size-${size || 'md'}`]"
  >
    <slot />
  </span>
</template>

<style scoped>
.badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-family: var(--typography-fontFamily-sans);
  font-weight: 500;
  border-radius: var(--borders-radius-full);
  white-space: nowrap;
  transition: all var(--animation-duration-fast) var(--animation-easing-easeOut);
}

/* Size variants */
.size-sm {
  height: 20px;
  padding: 0 var(--spacing-2);
  font-size: var(--typography-fontSize-xs);
}

.size-md {
  height: 24px;
  padding: 0 var(--spacing-3);
  font-size: var(--typography-fontSize-sm);
}

/* Color variants */
.variant-default {
  background-color: var(--colors-neutral-100);
  color: var(--colors-neutral-700);
}

.variant-primary {
  background-color: var(--colors-primary-100);
  color: var(--colors-primary-700);
}

.variant-success {
  background-color: var(--colors-semantic-success-light);
  color: var(--colors-semantic-success-dark);
}

.variant-warning {
  background-color: var(--colors-semantic-warning-light);
  color: var(--colors-semantic-warning-dark);
}

.variant-error {
  background-color: var(--colors-semantic-error-light);
  color: var(--colors-semantic-error-dark);
}

.variant-info {
  background-color: var(--colors-semantic-info-light);
  color: var(--colors-semantic-info-dark);
}
</style>
