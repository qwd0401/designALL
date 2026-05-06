<script setup lang="ts">
import { ref, onMounted, onUnmounted, watch } from 'vue'
import Button from '../atoms/Button.vue'
import Loading from '../atoms/Loading.vue'

const props = defineProps<{
  imageUrl: string
  isLoading: boolean
}>()

const emit = defineEmits<{
  submit: [maskData: string, editPrompt: string]
  close: []
}>()

const canvasRef = ref<HTMLCanvasElement>()
const imageRef = ref<HTMLImageElement>()
const editPrompt = ref('')
const brushSize = ref(20)
const isEraser = ref(false)
const isDrawing = ref(false)
let ctx: CanvasRenderingContext2D | null = null

function initCanvas() {
  if (!canvasRef.value || !imageRef.value) return
  const canvas = canvasRef.value
  const img = imageRef.value

  canvas.width = img.naturalWidth
  canvas.height = img.naturalHeight

  ctx = canvas.getContext('2d')
  if (ctx) {
    ctx.clearRect(0, 0, canvas.width, canvas.height)
  }
}

function getCanvasCoords(e: MouseEvent | Touch): { x: number; y: number } {
  if (!canvasRef.value) return { x: 0, y: 0 }
  const canvas = canvasRef.value
  const rect = canvas.getBoundingClientRect()
  const scaleX = canvas.width / rect.width
  const scaleY = canvas.height / rect.height
  return {
    x: (e.clientX - rect.left) * scaleX,
    y: (e.clientY - rect.top) * scaleY
  }
}

function startDrawing(e: MouseEvent) {
  if (props.isLoading) return
  isDrawing.value = true
  draw(e)
}

function draw(e: MouseEvent) {
  if (!isDrawing.value || !ctx || !canvasRef.value) return
  const { x, y } = getCanvasCoords(e)

  ctx.globalCompositeOperation = isEraser.value ? 'destination-out' : 'source-over'
  ctx.fillStyle = 'rgba(255, 0, 0, 0.5)'
  ctx.beginPath()
  ctx.arc(x, y, brushSize.value / 2, 0, Math.PI * 2)
  ctx.fill()
}

function stopDrawing() {
  isDrawing.value = false
}

function handleTouchStart(e: TouchEvent) {
  if (props.isLoading) return
  e.preventDefault()
  isDrawing.value = true
  drawTouch(e.touches[0])
}

function handleTouchMove(e: TouchEvent) {
  if (!isDrawing.value) return
  e.preventDefault()
  drawTouch(e.touches[0])
}

function drawTouch(touch: Touch) {
  if (!ctx || !canvasRef.value) return
  const { x, y } = getCanvasCoords(touch)

  ctx.globalCompositeOperation = isEraser.value ? 'destination-out' : 'source-over'
  ctx.fillStyle = 'rgba(255, 0, 0, 0.5)'
  ctx.beginPath()
  ctx.arc(x, y, brushSize.value / 2, 0, Math.PI * 2)
  ctx.fill()
}

function clearMask() {
  if (!ctx || !canvasRef.value) return
  ctx.clearRect(0, 0, canvasRef.value.width, canvasRef.value.height)
}

function handleSubmit() {
  if (!canvasRef.value || !editPrompt.value.trim() || props.isLoading) return

  // Create a temporary canvas to generate mask (white = edit area, black = keep)
  const tempCanvas = document.createElement('canvas')
  tempCanvas.width = canvasRef.value.width
  tempCanvas.height = canvasRef.value.height
  const tempCtx = tempCanvas.getContext('2d')
  if (!tempCtx) return

  // Fill with black (keep area)
  tempCtx.fillStyle = 'black'
  tempCtx.fillRect(0, 0, tempCanvas.width, tempCanvas.height)

  // Draw the mask in white (edit area)
  tempCtx.globalCompositeOperation = 'source-over'
  tempCtx.drawImage(canvasRef.value, 0, 0)

  const maskData = tempCanvas.toDataURL('image/png').split(',')[1]
  emit('submit', maskData, editPrompt.value.trim())
}

function handleKeydown(e: KeyboardEvent) {
  if (e.key === 'Escape') {
    emit('close')
  }
}

onMounted(() => {
  window.addEventListener('keydown', handleKeydown)
})

onUnmounted(() => {
  window.removeEventListener('keydown', handleKeydown)
})

watch(() => imageRef.value?.complete, (loaded) => {
  if (loaded) initCanvas()
})
</script>

<template>
  <div class="inpaint-overlay" @click.self="emit('close')">
    <div class="inpaint-editor">
      <div class="editor-header">
        <h3 class="editor-title">局部重绘</h3>
        <button class="close-btn" @click="emit('close')">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <line x1="18" y1="6" x2="6" y2="18" />
            <line x1="6" y1="6" x2="18" y2="18" />
          </svg>
        </button>
      </div>

      <p class="editor-hint">在图片上涂抹标记要修改的区域，然后输入修改描述</p>

      <div class="canvas-container">
        <img
          ref="imageRef"
          :src="imageUrl"
          alt="Source"
          class="source-image"
          @load="initCanvas"
        />
        <canvas
          ref="canvasRef"
          class="mask-canvas"
          @mousedown="startDrawing"
          @mousemove="draw"
          @mouseup="stopDrawing"
          @mouseleave="stopDrawing"
          @touchstart="handleTouchStart"
          @touchmove="handleTouchMove"
          @touchend="stopDrawing"
        />
        <div v-if="isLoading" class="loading-overlay">
          <Loading size="lg" />
          <span>AI 重绘中...</span>
        </div>
      </div>

      <div class="toolbar">
        <div class="tool-group">
          <button
            class="tool-btn"
            :class="{ active: !isEraser }"
            @click="isEraser = false"
            title="画笔"
          >
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M12 19l7-7 3 3-7 7-3-3z" />
              <path d="M18 13l-1.5-7.5L2 2l3.5 14.5L13 18l5-5z" />
            </svg>
          </button>
          <button
            class="tool-btn"
            :class="{ active: isEraser }"
            @click="isEraser = true"
            title="橡皮擦"
          >
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M20 20H7L3 16l9-9 8 8-4 4" />
              <path d="M6 11l8 8" />
            </svg>
          </button>
          <button class="tool-btn" @click="clearMask" title="清除遮罩">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M3 6h18M8 6V4a2 2 0 012-2h4a2 2 0 012 2v2m3 0v14a2 2 0 01-2 2H7a2 2 0 01-2-2V6h14" />
            </svg>
          </button>
        </div>

        <div class="brush-control">
          <label>画笔大小: {{ brushSize }}px</label>
          <input
            v-model.number="brushSize"
            type="range"
            min="5"
            max="80"
            class="brush-slider"
          />
        </div>
      </div>

      <div class="input-area">
        <input
          v-model="editPrompt"
          type="text"
          class="edit-input"
          placeholder="描述您想在选中区域进行的修改，例如：换成蓝色眼睛"
          :disabled="isLoading"
          @keydown.enter="handleSubmit"
        />
        <Button
          variant="primary"
          size="md"
          :disabled="!editPrompt.trim() || isLoading"
          @click="handleSubmit"
        >
          {{ isLoading ? '重绘中...' : '开始重绘' }}
        </Button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.inpaint-overlay {
  position: fixed;
  inset: 0;
  z-index: 1000;
  background: oklch(0 0 0 / 0.85);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: var(--spacing-4);
}

.inpaint-editor {
  background: oklch(1 0 0 / 0.95);
  border-radius: var(--borders-radius-xl);
  max-width: 700px;
  width: 100%;
  max-height: 90vh;
  overflow-y: auto;
  padding: var(--spacing-6);
  display: flex;
  flex-direction: column;
  gap: var(--spacing-4);
}

.editor-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.editor-title {
  font-size: var(--typography-textStyles-h4-fontSize);
  font-weight: var(--typography-textStyles-h4-fontWeight);
  color: var(--colors-neutral-900);
  margin: 0;
}

.close-btn {
  width: 36px;
  height: 36px;
  border-radius: var(--borders-radius-full);
  border: 1px solid var(--colors-neutral-200);
  background: transparent;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all var(--animation-duration-fast);
  color: var(--colors-neutral-500);
}

.close-btn:hover {
  background: oklch(0.558 0.166 277 / 0.08);
  color: oklch(0.558 0.166 277);
}

.close-btn svg {
  width: 18px;
  height: 18px;
}

.editor-hint {
  font-size: var(--typography-fontSize-sm);
  color: var(--colors-neutral-500);
  margin: 0;
}

.canvas-container {
  position: relative;
  border-radius: var(--borders-radius-lg);
  overflow: hidden;
  border: 1px solid var(--colors-neutral-200);
  aspect-ratio: 1;
}

.source-image {
  width: 100%;
  height: 100%;
  object-fit: contain;
  display: block;
}

.mask-canvas {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  cursor: crosshair;
}

.loading-overlay {
  position: absolute;
  inset: 0;
  background: oklch(0 0 0 / 0.6);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: var(--spacing-3);
  color: oklch(1 0 0);
  font-size: var(--typography-fontSize-sm);
  font-weight: 600;
}

.toolbar {
  display: flex;
  align-items: center;
  gap: var(--spacing-4);
  flex-wrap: wrap;
}

.tool-group {
  display: flex;
  gap: var(--spacing-2);
}

.tool-btn {
  width: 40px;
  height: 40px;
  border-radius: var(--borders-radius-md);
  border: 1px solid var(--colors-neutral-200);
  background: oklch(1 0 0 / 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all var(--animation-duration-fast);
  color: var(--colors-neutral-600);
}

.tool-btn:hover {
  border-color: oklch(0.558 0.166 277);
  color: oklch(0.558 0.166 277);
}

.tool-btn.active {
  background: oklch(0.558 0.166 277);
  border-color: oklch(0.558 0.166 277);
  color: oklch(1 0 0);
}

.tool-btn svg {
  width: 18px;
  height: 18px;
}

.brush-control {
  display: flex;
  align-items: center;
  gap: var(--spacing-3);
  flex: 1;
  min-width: 150px;
}

.brush-control label {
  font-size: var(--typography-fontSize-xs);
  color: var(--colors-neutral-600);
  white-space: nowrap;
}

.brush-slider {
  flex: 1;
  height: 4px;
  -webkit-appearance: none;
  appearance: none;
  background: var(--colors-neutral-200);
  border-radius: 2px;
  outline: none;
}

.brush-slider::-webkit-slider-thumb {
  -webkit-appearance: none;
  width: 16px;
  height: 16px;
  border-radius: 50%;
  background: oklch(0.558 0.166 277);
  cursor: pointer;
}

.input-area {
  display: flex;
  gap: var(--spacing-2);
}

.edit-input {
  flex: 1;
  padding: var(--spacing-3) var(--spacing-4);
  border: 1px solid var(--colors-neutral-200);
  border-radius: var(--borders-radius-md);
  font-size: var(--typography-fontSize-sm);
  font-family: inherit;
  background: oklch(1 0 0 / 0.6);
  color: var(--colors-neutral-800);
  transition: border-color var(--animation-duration-fast);
}

.edit-input:focus {
  outline: none;
  border-color: oklch(0.558 0.166 277);
  box-shadow: 0 0 0 3px oklch(0.558 0.166 277 / 0.1);
}

.edit-input:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

@media (prefers-color-scheme: dark) {
  .inpaint-editor {
    background: oklch(0.2 0 0 / 0.95);
  }

  .editor-title {
    color: oklch(0.9 0 0);
  }

  .edit-input {
    background: oklch(0.15 0 0 / 0.6);
    color: oklch(0.9 0 0);
    border-color: oklch(0.3 0 0);
  }
}
</style>
