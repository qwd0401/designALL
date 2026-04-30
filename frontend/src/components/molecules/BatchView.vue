<script setup lang="ts">
import { ref } from 'vue'
import Button from '../atoms/Button.vue'
import Card from '../atoms/Card.vue'
import Badge from '../atoms/Badge.vue'
import TransitionWrapper from '../atoms/TransitionWrapper.vue'

const props = defineProps<{
  imageUrls: string[]
  prompt?: string
  isLoading?: boolean
}>()

const emit = defineEmits<{
  select: [url: string]
  close: []
  downloadAll: []
}>()

const selectedUrls = ref<Set<string>>(new Set())
const isZoomed = ref(false)
const zoomedUrl = ref<string | null>(null)

function toggleSelection(url: string) {
  if (selectedUrls.value.has(url)) {
    selectedUrls.value.delete(url)
  } else {
    selectedUrls.value.add(url)
  }
}

function selectAll() {
  props.imageUrls.forEach(url => selectedUrls.value.add(url))
}

function clearSelection() {
  selectedUrls.value.clear()
}

function openZoom(url: string) {
  zoomedUrl.value = url
  isZoomed.value = true
}

function closeZoom() {
  isZoomed.value = false
  zoomedUrl.value = null
}

function downloadImage(url: string, index: number) {
  fetch(url)
    .then(res => res.blob())
    .then(blob => {
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `ai-image-${Date.now()}-${index + 1}.png`
      document.body.appendChild(a)
      a.click()
      document.body.removeChild(a)
      URL.revokeObjectURL(url)
    })
}

function handleDownloadAll() {
  props.imageUrls.forEach((url, index) => {
    setTimeout(() => downloadImage(url, index), index * 500)
  })
}

function handleSelect(url: string) {
  emit('select', url)
}
</script>

<template>
  <TransitionWrapper name="scale" appear>
    <Card glass elevation="lg" padding="xl" class="batch-view">
      <div class="content">
        <div class="header">
          <div class="header-left">
            <Badge variant="success" size="sm">批量生成完成</Badge>
            <h2 class="title">选择最佳图片</h2>
            <p class="subtitle">共生成 {{ imageUrls.length }} 张图片，点击下方图片查看或选择</p>
          </div>
          <div class="header-actions">
            <button class="icon-btn" title="全部下载" @click="handleDownloadAll">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4" />
                <polyline points="7 10 12 15 17 10" />
                <line x1="12" y1="15" x2="12" y2="3" />
              </svg>
            </button>
            <button class="icon-btn" title="关闭" @click="$emit('close')">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <line x1="18" y1="6" x2="6" y2="18" />
                <line x1="6" y1="6" x2="18" y2="18" />
              </svg>
            </button>
          </div>
        </div>

        <div class="image-grid">
          <div
            v-for="(url, index) in imageUrls"
            :key="index"
            class="image-item"
            :class="{ selected: selectedUrls.has(url) }"
            @click="openZoom(url)"
          >
            <img
              :src="url"
              :alt="`Generated image ${index + 1}`"
              class="grid-image"
            />
            <div class="image-overlay">
              <span class="image-number">#{{ index + 1 }}</span>
              <div class="overlay-actions">
                <button class="overlay-btn" title="选择此图" @click.stop="handleSelect(url)">
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <polyline points="20 6 9 17 4 12" />
                  </svg>
                </button>
                <button class="overlay-btn" title="下载" @click.stop="downloadImage(url, index)">
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4" />
                    <polyline points="7 10 12 15 17 10" />
                    <line x1="12" y1="15" x2="12" y2="3" />
                  </svg>
                </button>
              </div>
            </div>
            <div v-if="selectedUrls.has(url)" class="selected-badge">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <polyline points="20 6 9 17 4 12" />
              </svg>
            </div>
          </div>
        </div>

        <p v-if="prompt" class="prompt-text">
          <svg class="prompt-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z" />
          </svg>
          {{ prompt }}
        </p>
      </div>

      <Teleport to="body">
        <Transition name="fade">
          <div v-if="isZoomed" class="zoom-overlay" @click="closeZoom">
            <img :src="zoomedUrl || ''" alt="Zoomed image" class="zoom-image" />
            <button class="zoom-close" @click="closeZoom">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <line x1="18" y1="6" x2="6" y2="18" />
                <line x1="6" y1="6" x2="18" y2="18" />
              </svg>
            </button>
          </div>
        </Transition>
      </Teleport>
    </Card>
  </TransitionWrapper>
</template>

<style scoped>
.batch-view {
  max-width: 900px;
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

.subtitle {
  font-size: var(--typography-fontSize-sm);
  color: var(--colors-neutral-500);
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

.image-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: var(--spacing-4);
}

.image-item {
  position: relative;
  border-radius: var(--borders-radius-lg);
  overflow: hidden;
  cursor: pointer;
  aspect-ratio: 1;
  background: var(--colors-neutral-100);
  transition: all var(--animation-duration-fast) var(--animation-easing-smooth);
  box-shadow: 0 2px 8px oklch(0 0 0 / 0.08);
}

.image-item:hover {
  transform: translateY(-4px);
  box-shadow: 0 12px 32px oklch(0 0 0 / 0.15);
}

.image-item.selected {
  box-shadow: 0 0 0 3px oklch(0.558 0.166 277), 0 12px 32px oklch(0.558 0.166 277 / 0.2);
}

.grid-image {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform var(--animation-duration-slow) var(--animation-easing-smooth);
}

.image-item:hover .grid-image {
  transform: scale(1.05);
}

.image-overlay {
  position: absolute;
  inset: 0;
  background: linear-gradient(to top, oklch(0 0 0 / 0.7) 0%, oklch(0 0 0 / 0.2) 50%, transparent 100%);
  opacity: 0;
  transition: opacity var(--animation-duration-fast) var(--animation-easing-smooth);
  display: flex;
  flex-direction: column;
  justify-content: flex-end;
  padding: var(--spacing-4);
  gap: var(--spacing-3);
}

.image-item:hover .image-overlay {
  opacity: 1;
}

.image-number {
  position: absolute;
  top: var(--spacing-3);
  left: var(--spacing-3);
  background: oklch(0 0 0 / 0.5);
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
  color: white;
  padding: var(--spacing-1) var(--spacing-3);
  border-radius: var(--borders-radius-full);
  font-size: var(--typography-fontSize-xs);
  font-weight: 600;
}

.overlay-actions {
  display: flex;
  gap: var(--spacing-2);
  justify-content: center;
}

.overlay-btn {
  width: 40px;
  height: 40px;
  border-radius: var(--borders-radius-full);
  background: oklch(1 0 0 / 0.9);
  border: none;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all var(--animation-duration-fast) var(--animation-easing-smooth);
  color: var(--colors-neutral-700);
}

.overlay-btn:hover {
  background: white;
  transform: scale(1.1);
  box-shadow: 0 4px 16px oklch(0 0 0 / 0.2);
}

.overlay-btn svg {
  width: 18px;
  height: 18px;
}

.selected-badge {
  position: absolute;
  top: var(--spacing-3);
  right: var(--spacing-3);
  width: 28px;
  height: 28px;
  border-radius: var(--borders-radius-full);
  background: oklch(0.558 0.166 277);
  display: flex;
  align-items: center;
  justify-content: center;
  animation: scaleIn 0.3s ease;
}

.selected-badge svg {
  width: 16px;
  height: 16px;
  color: white;
}

@keyframes scaleIn {
  from {
    transform: scale(0);
  }
  to {
    transform: scale(1);
  }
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

.zoom-close {
  position: absolute;
  top: var(--spacing-6);
  right: var(--spacing-6);
  width: 48px;
  height: 48px;
  border-radius: var(--borders-radius-full);
  background: oklch(1 0 0 / 0.1);
  border: 1px solid oklch(1 0 0 / 0.2);
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all var(--animation-duration-fast);
  color: white;
}

.zoom-close:hover {
  background: oklch(1 0 0 / 0.2);
  transform: scale(1.1);
}

.zoom-close svg {
  width: 24px;
  height: 24px;
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity var(--animation-duration-slow);
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

@media (max-width: 768px) {
  .image-grid {
    grid-template-columns: 1fr;
  }

  .header {
    flex-direction: column;
    gap: var(--spacing-4);
  }

  .header-actions {
    align-self: flex-end;
  }
}

@media (prefers-reduced-motion: reduce) {
  .image-item,
  .overlay-btn,
  .selected-badge {
    animation: none;
    transition: none;
  }
}
</style>