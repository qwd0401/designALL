<script setup lang="ts">
import { ref } from 'vue'
import Button from '../atoms/Button.vue'
import Card from '../atoms/Card.vue'
import Badge from '../atoms/Badge.vue'
import TransitionWrapper from '../atoms/TransitionWrapper.vue'

const props = defineProps<{
  imageUrl: string
  prompt?: string
  hasPreviousImage?: boolean
}>()

const emit = defineEmits<{
  regenerate: []
  newImage: []
  generateVariants: []
  generateBatch: []
  compareImages: []
  editImage: []
  remixPrompt: []
  styleTransfer: []
}>()

const isLoaded = ref(false)
const isZoomed = ref(false)
const showShareMenu = ref(false)
const copied = ref(false)

function onImageLoad() {
  isLoaded.value = true
}

function toggleZoom() {
  isZoomed.value = !isZoomed.value
}

function toggleShareMenu() {
  showShareMenu.value = !showShareMenu.value
}

async function shareNative() {
  try {
    const response = await fetch(props.imageUrl)
    const blob = await response.blob()
    const file = new File([blob], 'generated-image.png', { type: 'image/png' })

    if (navigator.share) {
      await navigator.share({
        title: 'AI Generated Image',
        text: props.prompt || 'Check out this AI generated image!',
        files: [file]
      })
    }
  } catch (err) {
    console.error('Share failed:', err)
  }
  showShareMenu.value = false
}

function shareTwitter() {
  const text = encodeURIComponent(props.prompt || 'Check out this AI generated image!')
  const url = encodeURIComponent(window.location.href)
  window.open(`https://twitter.com/intent/tweet?text=${text}&url=${url}`, '_blank')
  showShareMenu.value = false
}

async function copyImageToClipboard() {
  try {
    const response = await fetch(props.imageUrl)
    const blob = await response.blob()
    await navigator.clipboard.write([
      new ClipboardItem({ 'image/png': blob })
    ])
    copied.value = true
    setTimeout(() => copied.value = false, 2000)
  } catch (err) {
    console.error('Copy failed:', err)
    // Fallback: copy the URL
    try {
      await navigator.clipboard.writeText(props.imageUrl)
      copied.value = true
      setTimeout(() => copied.value = false, 2000)
    } catch (e) {
      console.error('Fallback copy failed:', e)
    }
  }
  showShareMenu.value = false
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
            <button class="icon-btn" title="分享" @click="toggleShareMenu">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <circle cx="18" cy="5" r="3" />
                <circle cx="6" cy="12" r="3" />
                <circle cx="18" cy="19" r="3" />
                <line x1="8.59" y1="13.51" x2="15.42" y2="17.49" />
                <line x1="15.41" y1="6.51" x2="8.59" y2="10.49" />
              </svg>
            </button>
            <div v-if="showShareMenu" class="share-menu">
              <button class="share-option" @click="shareNative">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M4 12v8a2 2 0 002 2h12a2 2 0 002-2v-8" />
                  <polyline points="16 6 12 2 8 6" />
                  <line x1="12" y1="2" x2="12" y2="15" />
                </svg>
                <span>系统分享</span>
              </button>
              <button class="share-option" @click="shareTwitter">
                <svg viewBox="0 0 24 24" fill="currentColor">
                  <path d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z" />
                </svg>
                <span>分享到 X</span>
              </button>
              <button class="share-option" @click="copyImageToClipboard">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <rect x="9" y="9" width="13" height="13" rx="2" ry="2" />
                  <path d="M5 15H4a2 2 0 01-2-2V4a2 2 0 012-2h9a2 2 0 012 2v1" />
                </svg>
                <span>{{ copied ? '已复制!' : '复制图片' }}</span>
              </button>
            </div>
            <button class="icon-btn" title="下载图片" @click="downloadImage">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4" />
                <polyline points="7 10 12 15 17 10" />
                <line x1="12" y1="15" x2="12" y2="3" />
              </svg>
            </button>
            <button v-if="hasPreviousImage" class="icon-btn" title="对比原图" @click="emit('compareImages')">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <rect x="2" y="2" width="20" height="20" rx="2" />
                <line x1="12" y1="2" x2="12" y2="22" />
                <path d="M8 6l-2 4 2 4" />
                <path d="M16 6l2 4-2 4" />
              </svg>
            </button>
            <button class="icon-btn" title="编辑图片" @click="emit('editImage')">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M11 4H4a2 2 0 00-2 2v14a2 2 0 002 2h14a2 2 0 002-2v-7" />
                <path d="M18.5 2.5a2.121 2.121 0 013 3L12 15l-4 1 1-4 9.5-9.5z" />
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
          <Button variant="primary" size="md" class="action-btn-primary" @click="emit('regenerate')">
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
          <Button variant="secondary" size="md" @click="emit('generateVariants')">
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
          <Button variant="secondary" size="md" @click="emit('generateBatch')">
            <template #default>
              <span class="btn-content">
                <svg class="btn-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <rect x="2" y="2" width="20" height="20" rx="2" />
                  <line x1="2" y1="12" x2="22" y2="12" />
                  <line x1="12" y1="2" x2="12" y2="22" />
                </svg>
                批量生成
              </span>
            </template>
          </Button>
          <Button variant="secondary" size="md" @click="emit('remixPrompt')">
            <template #default>
              <span class="btn-content">
                <svg class="btn-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M21 2l-2 2m-7.61 7.61a5.5 5.5 0 11-7.778 7.778 5.5 5.5 0 017.777-7.777zm0 0L15.5 7.5m0 0l3 3L22 7l-3-3m-3.5 3.5L19 4" />
                </svg>
                风格混搭
              </span>
            </template>
          </Button>
          <Button variant="secondary" size="md" @click="emit('styleTransfer')">
            <template #default>
              <span class="btn-content">
                <svg class="btn-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <circle cx="13.5" cy="6.5" r="2.5" />
                  <circle cx="17.5" cy="10.5" r="2.5" />
                  <circle cx="8.5" cy="7.5" r="2.5" />
                  <circle cx="6.5" cy="12.5" r="2.5" />
                  <path d="M12 22c5.523 0 10-2.239 10-5 0-4-5.239-8-10-8S2 13 2 17c0 2.761 4.477 5 10 5z" />
                </svg>
                风格迁移
              </span>
            </template>
          </Button>
          <Button variant="secondary" size="md" @click="emit('newImage')">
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
  position: relative;
}

.share-menu {
  position: absolute;
  top: calc(100% + var(--spacing-2));
  right: 0;
  background: oklch(1 0 0 / 0.95);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid var(--colors-neutral-200);
  border-radius: var(--borders-radius-lg);
  padding: var(--spacing-2);
  min-width: 180px;
  box-shadow: 0 20px 50px oklch(0 0 0 / 0.15);
  animation: slideIn 0.2s ease;
  z-index: 100;
}

@keyframes slideIn {
  from {
    opacity: 0;
    transform: translateY(-10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.share-option {
  display: flex;
  align-items: center;
  gap: var(--spacing-3);
  width: 100%;
  padding: var(--spacing-3);
  border: none;
  background: transparent;
  border-radius: var(--borders-radius-md);
  cursor: pointer;
  transition: all var(--animation-duration-fast);
  color: var(--colors-neutral-700);
  font-size: var(--typography-fontSize-sm);
}

.share-option:hover {
  background: oklch(0.558 0.166 277 / 0.08);
}

.share-option svg {
  width: 18px;
  height: 18px;
  flex-shrink: 0;
}

.share-option svg[viewBox="0 0 24 24"][fill="currentColor"] {
  fill: currentColor;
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
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: var(--spacing-3);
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
    grid-template-columns: repeat(2, 1fr);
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
