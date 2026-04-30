<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import Card from '../atoms/Card.vue'
import Button from '../atoms/Button.vue'
import TransitionWrapper from '../atoms/TransitionWrapper.vue'

const props = defineProps<{
  beforeImage: string
  afterImage: string
  beforeLabel?: string
  afterLabel?: string
}>()

const emit = defineEmits<{
  close: []
}>()

const sliderPosition = ref(50)
const isDragging = ref(false)
const containerRef = ref<HTMLElement | null>(null)

function handleMouseDown(event: MouseEvent) {
  isDragging.value = true
  updateSliderPosition(event.clientX)
}

function handleTouchStart(event: TouchEvent) {
  isDragging.value = true
  updateSliderPosition(event.touches[0].clientX)
}

function handleMouseMove(event: MouseEvent) {
  if (!isDragging.value) return
  updateSliderPosition(event.clientX)
}

function handleTouchMove(event: TouchEvent) {
  if (!isDragging.value) return
  updateSliderPosition(event.touches[0].clientX)
}

function handleEnd() {
  isDragging.value = false
}

function updateSliderPosition(clientX: number) {
  if (!containerRef.value) return
  const rect = containerRef.value.getBoundingClientRect()
  const position = ((clientX - rect.left) / rect.width) * 100
  sliderPosition.value = Math.max(0, Math.min(100, position))
}

onMounted(() => {
  window.addEventListener('mousemove', handleMouseMove)
  window.addEventListener('mouseup', handleEnd)
  window.addEventListener('touchmove', handleTouchMove)
  window.addEventListener('touchend', handleEnd)
})

onUnmounted(() => {
  window.removeEventListener('mousemove', handleMouseMove)
  window.removeEventListener('mouseup', handleEnd)
  window.removeEventListener('touchmove', handleTouchMove)
  window.removeEventListener('touchend', handleEnd)
})
</script>

<template>
  <Teleport to="body">
    <Transition name="fade">
      <div class="overlay" @click="$emit('close')">
        <TransitionWrapper name="scale" appear>
          <Card glass elevation="xl" padding="lg" class="compare-card" @click.stop>
            <div class="header">
              <h2 class="title">图片对比</h2>
              <Button variant="ghost" size="sm" @click="$emit('close')">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <line x1="18" y1="6" x2="6" y2="18" />
                  <line x1="6" y1="6" x2="18" y2="18" />
                </svg>
              </Button>
            </div>

            <div
              ref="containerRef"
              class="compare-container"
              @mousedown="handleMouseDown"
              @touchstart="handleTouchStart"
            >
              <!-- After image (full width) -->
              <div class="image-wrapper after">
                <img :src="afterImage" alt="After" />
                <span class="label">{{ afterLabel || '增强后' }}</span>
              </div>

              <!-- Before image (clipped) -->
              <div
                class="image-wrapper before"
                :style="{ clipPath: `inset(0 ${100 - sliderPosition}% 0 0)` }"
              >
                <img :src="beforeImage" alt="Before" />
                <span class="label">{{ beforeLabel || '原始' }}</span>
              </div>

              <!-- Slider handle -->
              <div
                class="slider-handle"
                :style="{ left: `${sliderPosition}%` }"
                :class="{ dragging: isDragging }"
              >
                <div class="handle-line"></div>
                <div class="handle-button">
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <polyline points="15 18 9 12 15 6" />
                  </svg>
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <polyline points="9 18 15 12 9 6" />
                  </svg>
                </div>
                <div class="handle-line"></div>
              </div>
            </div>

            <div class="hint">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <circle cx="12" cy="12" r="10" />
                <line x1="12" y1="16" x2="12" y2="12" />
                <line x1="12" y1="8" x2="12.01" y2="8" />
              </svg>
              <span>拖动滑块或点击左右两侧来对比图片</span>
            </div>
          </Card>
        </TransitionWrapper>
      </div>
    </Transition>
  </Teleport>
</template>

<style scoped>
.overlay {
  position: fixed;
  inset: 0;
  background: oklch(0 0 0 / 0.7);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  padding: var(--spacing-4);
}

.compare-card {
  width: 100%;
  max-width: 900px;
  max-height: 90vh;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: var(--spacing-4);
  padding-bottom: var(--spacing-4);
  border-bottom: 1px solid var(--colors-neutral-200);
}

.title {
  font-size: var(--typography-textStyles-h4-fontSize);
  font-weight: var(--typography-textStyles-h4-fontWeight);
  color: var(--colors-neutral-900);
  margin: 0;
}

.compare-container {
  position: relative;
  width: 100%;
  aspect-ratio: 1;
  border-radius: var(--borders-radius-lg);
  overflow: hidden;
  cursor: col-resize;
  background: var(--colors-neutral-100);
}

.image-wrapper {
  position: absolute;
  inset: 0;
}

.image-wrapper img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  user-select: none;
  pointer-events: none;
}

.image-wrapper.before {
  z-index: 2;
}

.image-wrapper.after {
  z-index: 1;
}

.label {
  position: absolute;
  top: var(--spacing-3);
  padding: var(--spacing-1) var(--spacing-3);
  background: oklch(0 0 0 / 0.6);
  backdrop-filter: blur(8px);
  color: white;
  font-size: var(--typography-fontSize-xs);
  font-weight: 600;
  border-radius: var(--borders-radius-full);
  z-index: 3;
}

.image-wrapper.before .label {
  left: var(--spacing-3);
}

.image-wrapper.after .label {
  right: var(--spacing-3);
}

.slider-handle {
  position: absolute;
  top: 0;
  bottom: 0;
  width: 4px;
  background: white;
  transform: translateX(-50%);
  z-index: 4;
  cursor: col-resize;
  box-shadow: 0 0 20px oklch(0 0 0 / 0.3);
}

.slider-handle.dragging {
  width: 6px;
}

.handle-line {
  position: absolute;
  top: 0;
  bottom: 0;
  left: 50%;
  width: 2px;
  background: oklch(0.558 0.166 277);
  transform: translateX(-50%);
}

.handle-button {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 44px;
  height: 44px;
  background: white;
  border-radius: var(--borders-radius-full);
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 2px;
  box-shadow: 0 4px 20px oklch(0 0 0 / 0.2);
  cursor: col-resize;
  transition: transform var(--animation-duration-fast);
}

.handle-button:hover {
  transform: translate(-50%, -50%) scale(1.1);
}

.handle-button svg {
  width: 14px;
  height: 14px;
  color: var(--colors-neutral-600);
}

.hint {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--spacing-2);
  margin-top: var(--spacing-4);
  padding: var(--spacing-3);
  background: oklch(0.558 0.166 277 / 0.04);
  border-radius: var(--borders-radius-md);
  color: var(--colors-neutral-600);
  font-size: var(--typography-fontSize-sm);
}

.hint svg {
  width: 16px;
  height: 16px;
  flex-shrink: 0;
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
  .compare-card {
    max-height: 95vh;
  }

  .compare-container {
    aspect-ratio: 3/4;
  }
}
</style>