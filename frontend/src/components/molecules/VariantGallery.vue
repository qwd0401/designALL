<script setup lang="ts">
import { ref } from 'vue'
import Button from '../atoms/Button.vue'
import Card from '../atoms/Card.vue'
import type { VariantImage } from '../../types'

const props = defineProps<{
  variants: VariantImage[]
  isLoading: boolean
}>()

const emit = defineEmits<{
  select: [variant: VariantImage]
  close: []
}>()

const loadedImages = ref<Set<string>>(new Set())

function onImageLoad(variantId: string) {
  loadedImages.value.add(variantId)
}

function downloadVariant(imageUrl: string, id: string) {
  fetch(imageUrl)
    .then(res => res.blob())
    .then(blob => {
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `variant-${id}.png`
      document.body.appendChild(a)
      a.click()
      document.body.removeChild(a)
      URL.revokeObjectURL(url)
    })
}
</script>

<template>
  <Card glass elevation="lg" padding="xl" class="variants-card">
    <div class="header">
      <div class="title-section">
        <h2 class="title">生成变体图片</h2>
        <p class="subtitle">选择你喜欢的变体，或下载使用</p>
      </div>
      <button class="close-btn" title="关闭" @click="emit('close')">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <line x1="18" y1="6" x2="6" y2="18" />
          <line x1="6" y1="6" x2="18" y2="18" />
        </svg>
      </button>
    </div>

    <div v-if="isLoading" class="loading-state">
      <div class="loading-grid">
        <div v-for="i in 3" :key="i" class="skeleton-card">
          <div class="skeleton-image">
            <div class="skeleton-shimmer"></div>
          </div>
          <div class="skeleton-text"></div>
        </div>
      </div>
      <p class="loading-text">正在生成变体图片...</p>
    </div>

    <div v-else class="variants-grid">
      <div
        v-for="variant in variants"
        :key="variant.id"
        class="variant-item"
        :class="{ loaded: loadedImages.has(variant.id) }"
      >
        <div class="image-wrapper">
          <div v-if="!loadedImages.has(variant.id)" class="image-skeleton">
            <div class="skeleton-shimmer"></div>
          </div>
          <img
            :src="variant.image_url"
            :alt="`变体 ${variant.id}`"
            class="variant-image"
            @load="onImageLoad(variant.id)"
          />
          <div class="image-overlay">
            <button
              class="overlay-btn"
              title="下载此变体"
              @click="downloadVariant(variant.image_url, variant.id)"
            >
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4" />
                <polyline points="7 10 12 15 17 10" />
                <line x1="12" y1="15" x2="12" y2="3" />
              </svg>
            </button>
          </div>
        </div>
        <Button
          variant="primary"
          size="sm"
          class="select-btn"
          @click="emit('select', variant)"
        >
          使用此变体
        </Button>
      </div>
    </div>
  </Card>
</template>

<style scoped>
.variants-card {
  max-width: 900px;
  margin: 0 auto;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: var(--spacing-6);
}

.title-section {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-1);
}

.title {
  font-size: var(--typography-textStyles-h4-fontSize);
  font-weight: var(--typography-textStyles-h4-fontWeight);
  color: var(--colors-neutral-900);
  margin: 0;
}

.subtitle {
  font-size: var(--typography-fontSize-sm);
  color: var(--colors-neutral-500);
  margin: 0;
}

.close-btn {
  width: 36px;
  height: 36px;
  border-radius: var(--borders-radius-md);
  border: 1px solid var(--colors-neutral-200);
  background: oklch(1 0 0 / 0.5);
  backdrop-filter: blur(8px);
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all var(--animation-duration-fast) var(--animation-easing-smooth);
  color: var(--colors-neutral-600);
}

.close-btn:hover {
  border-color: var(--colors-semantic-error-base);
  color: var(--colors-semantic-error-base);
  background: var(--colors-semantic-error-light);
}

.close-btn svg {
  width: 18px;
  height: 18px;
}

.loading-state {
  text-align: center;
  padding: var(--spacing-8) 0;
}

.loading-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: var(--spacing-4);
  margin-bottom: var(--spacing-6);
}

.skeleton-card {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-3);
}

.skeleton-image {
  aspect-ratio: 1;
  background: var(--colors-neutral-200);
  border-radius: var(--borders-radius-lg);
  overflow: hidden;
  position: relative;
}

.skeleton-text {
  height: 36px;
  background: var(--colors-neutral-200);
  border-radius: var(--borders-radius-md);
  width: 100%;
}

.skeleton-shimmer {
  position: absolute;
  inset: 0;
  background: linear-gradient(90deg, transparent, oklch(1 0 0 / 0.4), transparent);
  animation: shimmer 1.5s infinite;
}

@keyframes shimmer {
  0% { transform: translateX(-100%); }
  100% { transform: translateX(100%); }
}

.loading-text {
  font-size: var(--typography-fontSize-base);
  color: var(--colors-neutral-500);
}

.variants-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: var(--spacing-4);
}

.variant-item {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-3);
  opacity: 0;
  animation: fadeInUp 0.4s ease forwards;
}

.variant-item:nth-child(1) { animation-delay: 0.1s; }
.variant-item:nth-child(2) { animation-delay: 0.2s; }
.variant-item:nth-child(3) { animation-delay: 0.3s; }

.variant-item.loaded {
  opacity: 1;
}

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.image-wrapper {
  position: relative;
  border-radius: var(--borders-radius-lg);
  overflow: hidden;
  background: var(--colors-neutral-100);
  aspect-ratio: 1;
}

.image-skeleton {
  position: absolute;
  inset: 0;
  background: var(--colors-neutral-200);
  overflow: hidden;
}

.variant-image {
  width: 100%;
  height: 100%;
  object-fit: cover;
  opacity: 0;
  transition: opacity var(--animation-duration-slow);
}

.variant-item.loaded .variant-image {
  opacity: 1;
}

.image-overlay {
  position: absolute;
  inset: 0;
  background: oklch(0 0 0 / 0.4);
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 0;
  transition: opacity var(--animation-duration-fast);
}

.image-wrapper:hover .image-overlay {
  opacity: 1;
}

.overlay-btn {
  width: 40px;
  height: 40px;
  border-radius: var(--borders-radius-full);
  border: none;
  background: oklch(1 0 0 / 0.9);
  backdrop-filter: blur(8px);
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all var(--animation-duration-fast);
  color: var(--colors-neutral-700);
}

.overlay-btn:hover {
  transform: scale(1.1);
  background: oklch(1 0 0);
  color: oklch(0.558 0.166 277);
}

.overlay-btn svg {
  width: 20px;
  height: 20px;
}

.select-btn {
  width: 100%;
}

@media (max-width: 640px) {
  .variants-grid,
  .loading-grid {
    grid-template-columns: 1fr;
  }

  .variant-item {
    animation-delay: 0s !important;
  }
}

@media (max-width: 900px) {
  .variants-grid,
  .loading-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>
