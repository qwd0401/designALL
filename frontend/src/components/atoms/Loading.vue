<script setup lang="ts">
defineProps<{
  size?: 'sm' | 'md' | 'lg'
  variant?: 'spinner' | 'dots' | 'pulse'
}>()
</script>

<template>
  <div class="loading" :class="`size-${size || 'md'}`">
    <!-- Spinner variant -->
    <template v-if="variant === 'spinner' || !variant">
      <div class="spinner" />
    </template>

    <!-- Dots variant -->
    <template v-if="variant === 'dots'">
      <div class="dots">
        <span />
        <span />
        <span />
      </div>
    </template>

    <!-- Pulse variant -->
    <template v-if="variant === 'pulse'">
      <div class="pulse" />
    </template>
  </div>
</template>

<style scoped>
.loading {
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

/* Size variants */
.size-sm .spinner,
.size-sm .pulse {
  width: 16px;
  height: 16px;
}

.size-md .spinner,
.size-md .pulse {
  width: 24px;
  height: 24px;
}

.size-lg .spinner,
.size-lg .pulse {
  width: 32px;
  height: 32px;
}

/* Spinner */
.spinner {
  border: 2px solid var(--colors-neutral-200);
  border-top-color: var(--colors-primary-DEFAULT);
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

/* Dots */
.dots {
  display: flex;
  gap: 4px;
  align-items: center;
}

.dots span {
  width: 8px;
  height: 8px;
  background: var(--colors-primary-DEFAULT);
  border-radius: 50%;
  animation: dot-flashing 1.4s infinite ease-in-out both;
}

.size-sm .dots span {
  width: 6px;
  height: 6px;
}

.size-lg .dots span {
  width: 10px;
  height: 10px;
}

.dots span:nth-child(1) {
  animation-delay: -0.32s;
}

.dots span:nth-child(2) {
  animation-delay: -0.16s;
}

@keyframes dot-flashing {
  0%, 80%, 100% {
    transform: scale(0);
    opacity: 0.5;
  }
  40% {
    transform: scale(1);
    opacity: 1;
  }
}

/* Pulse */
.pulse {
  background: var(--colors-primary-DEFAULT);
  border-radius: 50%;
  animation: pulse-scale 1.5s ease-in-out infinite;
}

@keyframes pulse-scale {
  0% {
    transform: scale(0);
    opacity: 1;
  }
  100% {
    transform: scale(1);
    opacity: 0;
  }
}
</style>
