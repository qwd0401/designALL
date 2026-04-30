<script setup lang="ts">
import { ref } from 'vue'
import Button from '../atoms/Button.vue'
import Card from '../atoms/Card.vue'
import Badge from '../atoms/Badge.vue'
import TransitionWrapper from '../atoms/TransitionWrapper.vue'

const props = defineProps<{
  imageUrl: string
  prompt?: string
}>()

const emit = defineEmits<{
  regenerate: []
  newImage: []
  generateVariants: []
}>()

const isLoaded = ref(false)
const isZoomed = ref(false)

function onImageLoad() {
  isLoaded.value = true
}

function toggleZoom() {
  isZoomed.value = !isZoomed.value
}

async function downloadImage() {
  try {
    const response = await fetch(props.imageUrl)
    const blob = await response.blob()
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `ai-image-${Date.now()}.png`
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    URL.revokeObjectURL(url)
  } catch {
    window.open(props.imageUrl, '_blank')
  }
}
</script>

<template>
  <TransitionWrapper name="scale" appear>
    <Card glass elevation="lg" padding="xl" class="display-card">
      <div class="content">
        <div class="header">
          <div class="header-left">
            <Badge variant="success" size="sm">生成完成</Badge>
            <h2 class="title">您的 AI 图片</h2>
          </div>
          <div class="header-actions">
            <button class="icon-btn" title="下载图片" @click="downloadImage">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4" />
                <polyline points="7 10 12 15 17 10" />
                <line x1="12" y1="15" x2="12" y2="3" />
              </svg>
            </button>
            <button class="icon-btn" title="放大查看" @click="toggleZoom">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <circle cx="11" cy="11" r="8" />
                <line x1="21" y1="21" x2="16.65" y2="16.65" />
                <line x1="11" y1="8" x2="11" y2="14" />
                <line x1="8" y1="11" x2="14" y2="11" />
              </svg>
            </button>
          </div>
        </div>

        <div class="image-wrapper" :class="{ zoomed: isZoomed }" @click="toggleZoom">
          <div v-if="!isLoaded" class="image-skeleton">
            <div class="skeleton-shimmer"></div>
          </div>
          <img
            :src="imageUrl"
            alt="AI 生成的图片"
            class="image"
            :class="{ loaded: isLoaded }"
            @load="onImageLoad"
          />
          <div v-if="isLoaded" class="image-overlay">
            <span class="overlay-text">点击{{ isZoomed ? '缩小' : '放大' }}</span>
          </div>
        </div>

        <p v-if="prompt" class="prompt-text">
          <svg class="prompt-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z" />
          </svg>
          {{ prompt }}
        </p>

        <div class="actions">
          <Button variant="primary" size="lg" @click="emit('regenerate')">
            <template #default>
              <span class="btn-content">
                <svg class="btn-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <polyline points="23 4 23 10 17 10" />
                  <path d="M20.49 15a9 9 0 11-2.12-9.36L23 10" />
                </svg>
                重新生成
              </span>
            </template>
          </Button>
          <Button variant="secondary" size="lg" @click="emit('generateVariants')">
            <template #default>
              <span class="btn-content">
                <svg class="btn-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <rect x="3" y="3" width="7" height="7" />
                  <rect x="14" y="3" width="7" height="7" />
                  <rect x="14" y="14" width="7" height="7" />
                  <rect x="3" y="14" width="7" height="7" />
                </svg>
                生成变体
              </span>
            </template>
          </Button>
          <Button variant="secondary" size="lg" @click="emit('newImage')">
            <template #default>
              <span class="btn-content">
                <svg class="btn-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M12 5v14m-7-7h14" />
                </svg>
                新建图片
              </span>
            </template>
          </Button>
        </div>
      </div>

      <Teleport to="body">
        <Transition name="fade">
          <div v-if="isZoomed" class="zoom-overlay" @click="toggleZoom">
            <img :src="imageUrl" alt="AI 生成的图片" class="zoom-image" />
          </div>
        </Transition>
      </Teleport>
    </Card>
  </TransitionWrapper>
</template>

<style scoped>
.display-card {
  max-width: 640px;
  margin: 0 auto;
}

.content {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-6);
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
}

.header-left {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-2);
}

.title {
  font-size: var(--typography-textStyles-h4-fontSize);
  font-weight: var(--typography-textStyles-h4-fontWeight);
  color: var(--colors-neutral-900);
  margin: 0;
}

.header-actions {
  display: flex;
  gap: var(--spacing-2);
}

.icon-btn {
  width: 40px;
  height: 40px;
  border-radius: var(--borders-radius-md);
  border: 1px solid var(--colors-neutral-200);
  background: oklch(1 0 0 / 0.5);
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all var(--animation-duration-fast) var(--animation-easing-smooth);
  color: var(--colors-neutral-600);
}

.icon-btn:hover {
  border-color: oklch(0.558 0.166 277);
  color: oklch(0.558 0.166 277);
  background: oklch(0.558 0.166 277 / 0.06);
  transform: translateY(-2px);
  box-shadow: 0 4px 12px oklch(0.558 0.166 277 / 0.15);
}

.icon-btn svg {
  width: 18px;
  height: 18px;
}

.image-wrapper {
  position: relative;
  border-radius: var(--borders-radius-lg);
  overflow: hidden;
  background: var(--colors-neutral-100);
  cursor: pointer;
  aspect-ratio: 1;
  transition: transform var(--animation-duration-slow) var(--animation-easing-smooth);
}

.image-wrapper:hover .image-overlay {
  opacity: 1;
}

.image-skeleton {
  position: absolute;
  inset: 0;
  background: var(--colors-neutral-200);
  overflow: hidden;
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

.image {
  width: 100%;
  height: 100%;
  object-fit: cover;
  opacity: 0;
  transition: opacity var(--animation-duration-slow) var(--animation-easing-smooth);
}

.image.loaded {
  opacity: 1;
}

.image-overlay {
  position: absolute;
  inset: 0;
  background: oklch(0 0 0 / 0.3);
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 0;
  transition: opacity var(--animation-duration-fast);
}

.overlay-text {
  color: oklch(1 0 0);
  font-size: var(--typography-fontSize-sm);
  font-weight: 600;
  padding: var(--spacing-2) var(--spacing-4);
  background: oklch(0 0 0 / 0.4);
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
  border-radius: var(--borders-radius-full);
}

.prompt-text {
  display: flex;
  align-items: flex-start;
  gap: var(--spacing-2);
  font-size: var(--typography-fontSize-sm);
  color: var(--colors-neutral-500);
  margin: 0;
  padding: var(--spacing-3) var(--spacing-4);
  background: oklch(0.558 0.166 277 / 0.04);
  border-radius: var(--borders-radius-md);
  border: 1px solid oklch(0.558 0.166 277 / 0.08);
  line-height: 1.6;
}

.prompt-icon {
  width: 16px;
  height: 16px;
  flex-shrink: 0;
  margin-top: 2px;
  color: oklch(0.558 0.166 277);
}

.actions {
  display: flex;
  gap: var(--spacing-3);
  justify-content: center;
}

.btn-content {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--spacing-2);
}

.btn-icon {
  width: 18px;
  height: 18px;
}

.zoom-overlay {
  position: fixed;
  inset: 0;
  z-index: 9999;
  background: oklch(0 0 0 / 0.85);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
}

.zoom-image {
  max-width: 90vw;
  max-height: 90vh;
  object-fit: contain;
  border-radius: var(--borders-radius-lg);
  box-shadow: 0 24px 80px oklch(0 0 0 / 0.5);
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity var(--animation-duration-slow);
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

@media (max-width: 640px) {
  .actions {
    flex-direction: column;
  }

  .actions > * {
    width: 100%;
  }

  .header {
    flex-direction: column;
    gap: var(--spacing-3);
  }

  .header-actions {
    align-self: flex-end;
  }
}
</style>
