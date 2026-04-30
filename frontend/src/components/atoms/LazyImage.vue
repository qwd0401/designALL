<script setup lang="ts">
import { computed } from 'vue'
import { useLazyImage } from '../../composables/useLazyImage'

const props = withDefaults(defineProps<{
  src: string
  alt: string
  aspectRatio?: string
  objectFit?: 'cover' | 'contain' | 'fill' | 'none' | 'scale-down'
  lazy?: boolean
}>(), {
  aspectRatio: '1',
  objectFit: 'cover',
  lazy: true
})

const srcRef = computed(() => props.src)

const { imageRef, isLoaded, currentSrc } = useLazyImage(srcRef, {
  rootMargin: '50px'
})
</script>

<template>
  <div
    ref="imageRef"
    class="lazy-image"
    :style="{ aspectRatio }"
  >
    <!-- Placeholder while loading -->
    <div v-if="!isLoaded" class="lazy-image__placeholder">
      <div class="shimmer"></div>
    </div>

    <!-- Actual image -->
    <img
      v-if="isLoaded"
      :src="currentSrc"
      :alt="alt"
      class="lazy-image__img"
      :style="{ objectFit }"
    />
  </div>
</template>

<style scoped>
.lazy-image {
  position: relative;
  width: 100%;
  height: 100%;
  overflow: hidden;
  border-radius: var(--borders-radius-md);
  background: var(--colors-neutral-100);
}

.lazy-image__placeholder {
  position: absolute;
  inset: 0;
  background: var(--colors-neutral-200);
  overflow: hidden;
}

.shimmer {
  position: absolute;
  inset: 0;
  background: linear-gradient(
    90deg,
    transparent 25%,
    oklch(1 0 0 / 0.15) 50%,
    transparent 75%
  );
  background-size: 200% 100%;
  animation: shimmer 1.5s infinite;
}

@keyframes shimmer {
  0% { background-position: 200% 0; }
  100% { background-position: -200% 0; }
}

.lazy-image__img {
  width: 100%;
  height: 100%;
  display: block;
  opacity: 0;
  animation: fadeIn 0.3s ease forwards;
}

@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}
</style>
