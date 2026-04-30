<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import Card from '../atoms/Card.vue'
import Button from '../atoms/Button.vue'
import TransitionWrapper from '../atoms/TransitionWrapper.vue'

interface Props {
  imageUrl: string
  open: boolean
}

const props = defineProps<Props>()

const emit = defineEmits<{
  (e: 'close'): void
  (e: 'save', editedImage: string): void
}>()

// Editor state
const canvas = ref<HTMLCanvasElement | null>(null)
const ctx = ref<CanvasRenderingContext2D | null>(null)
const originalImage = ref<HTMLImageElement | null>(null)

// Editing parameters
const rotation = ref(0)
const scale = ref(1)
const brightness = ref(100)
const contrast = ref(100)
const saturation = ref(100)
const blur = ref(0)
const sepia = ref(0)
const grayscale = ref(0)

const flipHorizontal = ref(false)
const flipVertical = ref(false)

// History for undo/redo
const history = ref<string[]>([])
const historyIndex = ref(-1)
const maxHistory = 20

const canUndo = computed(() => historyIndex.value > 0)
const canRedo = computed(() => historyIndex.value < history.value.length - 1)

// Filter presets
interface PresetFilters {
  brightness?: number
  contrast?: number
  saturation?: number
  grayscale?: number
  sepia?: number
  blur?: number
}
const presets: { name: string; filters: PresetFilters }[] = [
  { name: 'Normal', filters: {} },
  { name: 'Bright', filters: { brightness: 120, contrast: 110 } },
  { name: 'Dark', filters: { brightness: 80, contrast: 120 } },
  { name: 'Vivid', filters: { saturation: 150, contrast: 110 } },
  { name: 'B&W', filters: { grayscale: 100, contrast: 120 } },
  { name: 'Sepia', filters: { sepia: 100, contrast: 110 } },
  { name: 'Vintage', filters: { sepia: 50, contrast: 90, saturation: 80 } },
  { name: 'Cool', filters: { brightness: 105, contrast: 95, saturation: 90 } },
  { name: 'Warm', filters: { brightness: 105, contrast: 105, saturation: 110, sepia: 20 } }
]

function initCanvas() {
  if (!canvas.value || !props.imageUrl) return

  const img = new Image()
  img.crossOrigin = 'anonymous'
  img.onload = () => {
    originalImage.value = img
    canvas.value!.width = img.width
    canvas.value!.height = img.height
    ctx.value = canvas.value!.getContext('2d')

    // Save initial state
    saveToHistory()

    // Apply initial render
    render()
  }
  img.src = props.imageUrl
}

function render() {
  if (!ctx.value || !originalImage.value || !canvas.value) return

  // Clear canvas
  ctx.value.clearRect(0, 0, canvas.value.width, canvas.value.height)

  // Save context state
  ctx.value.save()

  // Move to center for transformations
  const centerX = canvas.value.width / 2
  const centerY = canvas.value.height / 2

  ctx.value.translate(centerX, centerY)

  // Apply rotation
  ctx.value.rotate((rotation.value * Math.PI) / 180)

  // Apply scale
  ctx.value.scale(
    scale.value * (flipHorizontal.value ? -1 : 1),
    scale.value * (flipVertical.value ? -1 : 1)
  )

  // Apply filters
  const filters = [
    `brightness(${brightness.value}%)`,
    `contrast(${contrast.value}%)`,
    `saturate(${saturation.value}%)`,
    `blur(${blur.value}px)`,
    `sepia(${sepia.value}%)`,
    `grayscale(${grayscale.value}%)`
  ].join(' ')

  ctx.value.filter = filters

  // Draw image centered
  ctx.value.drawImage(
    originalImage.value,
    -originalImage.value.width / 2,
    -originalImage.value.height / 2
  )

  // Restore context state
  ctx.value.restore()
}

function saveToHistory() {
  if (!canvas.value) return

  // Remove redo states
  history.value = history.value.slice(0, historyIndex.value + 1)

  // Add new state
  history.value.push(canvas.value.toDataURL())

  // Limit history size
  if (history.value.length > maxHistory) {
    history.value.shift()
  } else {
    historyIndex.value++
  }
}

function undo() {
  if (!canUndo.value) return
  historyIndex.value--
  restoreFromHistory()
}

function redo() {
  if (!canRedo.value) return
  historyIndex.value++
  restoreFromHistory()
}

function restoreFromHistory() {
  if (!ctx.value || history.value.length === 0) return

  const img = new Image()
  img.onload = () => {
    canvas.value!.width = img.width
    canvas.value!.height = img.height
    ctx.value!.drawImage(img, 0, 0)
  }
  img.src = history.value[historyIndex.value]
}

function applyPreset(preset: typeof presets[0]) {
  // Reset all filters
  brightness.value = 100
  contrast.value = 100
  saturation.value = 100
  blur.value = 0
  sepia.value = 0
  grayscale.value = 0

  // Apply preset filters
  if (preset.filters) {
    brightness.value = preset.filters.brightness ?? 100
    contrast.value = preset.filters.contrast ?? 100
    saturation.value = preset.filters.saturation ?? 100
    blur.value = preset.filters.blur ?? 0
    sepia.value = preset.filters.sepia ?? 0
    grayscale.value = preset.filters.grayscale ?? 0
  }

  render()
  saveToHistory()
}

function reset() {
  rotation.value = 0
  scale.value = 1
  brightness.value = 100
  contrast.value = 100
  saturation.value = 100
  blur.value = 0
  sepia.value = 0
  grayscale.value = 0
  flipHorizontal.value = false
  flipVertical.value = false
  render()
  saveToHistory()
}

function handleSave() {
  if (!canvas.value) return
  emit('save', canvas.value.toDataURL('image/png'))
}

function handleMouseDown(_e: MouseEvent) {
  // Reserved for future drag interactions
}

function handleTouchStart(_e: TouchEvent) {
  // Reserved for future drag interactions
}

onMounted(() => {
  initCanvas()
})

onUnmounted(() => {
  // Cleanup
})
</script>

<template>
  <Teleport to="body">
    <Transition name="fade">
      <div v-if="open" class="editor-overlay" @click="$emit('close')">
        <TransitionWrapper name="scale" appear>
          <Card glass elevation="xl" class="editor-card" @click.stop>
            <!-- Header -->
            <div class="editor-header">
              <h2 class="title">图片编辑器</h2>
              <div class="header-actions">
                <Button variant="ghost" size="sm" @click="undo" :disabled="!canUndo">
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <path d="M3 7v6h6M21 17a9 9 0 00-9-9 9 9 0 00-6 2.3L3 13" />
                  </svg>
                </Button>
                <Button variant="ghost" size="sm" @click="redo" :disabled="!canRedo">
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <path d="M21 7v6h-6M3 17a9 9 0 019-9 9 9 0 016 2.3L21 13" />
                  </svg>
                </Button>
                <Button variant="secondary" size="sm" @click="$emit('close')">
                  取消
                </Button>
                <Button variant="primary" size="sm" @click="handleSave">
                  保存
                </Button>
              </div>
            </div>

            <!-- Main Content -->
            <div class="editor-content">
              <!-- Canvas -->
              <div class="canvas-container">
                <canvas
                  ref="canvas"
                  class="canvas"
                  @mousedown="handleMouseDown"
                  @touchstart="handleTouchStart"
                />
              </div>

              <!-- Tools Panel -->
              <div class="tools-panel">
                <!-- Transform -->
                <div class="tool-section">
                  <h3 class="section-title">变换</h3>
                  <div class="control-row">
                    <label>旋转</label>
                    <input
                      v-model.number="rotation"
                      type="range"
                      min="-180"
                      max="180"
                      @input="render"
                      @change="saveToHistory"
                    />
                    <span>{{ rotation }}°</span>
                  </div>
                  <div class="control-row">
                    <label>缩放</label>
                    <input
                      v-model.number="scale"
                      type="range"
                      min="0.5"
                      max="2"
                      step="0.1"
                      @input="render"
                      @change="saveToHistory"
                    />
                    <span>{{ Math.round(scale * 100) }}%</span>
                  </div>
                  <div class="flip-buttons">
                    <button
                      class="flip-btn"
                      :class="{ active: flipHorizontal }"
                      @click="flipHorizontal = !flipHorizontal; render(); saveToHistory()"
                    >
                      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <path d="M12 20h9M12 4h9M4 12h16M4 12l5-5M4 12l5 5" />
                      </svg>
                      水平翻转
                    </button>
                    <button
                      class="flip-btn"
                      :class="{ active: flipVertical }"
                      @click="flipVertical = !flipVertical; render(); saveToHistory()"
                    >
                      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <path d="M12 4v16M4 12h16M12 4l5 5M12 4l-5 5" />
                      </svg>
                      垂直翻转
                    </button>
                  </div>
                </div>

                <!-- Filters -->
                <div class="tool-section">
                  <h3 class="section-title">滤镜</h3>
                  <div class="control-row">
                    <label>亮度</label>
                    <input
                      v-model.number="brightness"
                      type="range"
                      min="0"
                      max="200"
                      @input="render"
                      @change="saveToHistory"
                    />
                    <span>{{ brightness }}%</span>
                  </div>
                  <div class="control-row">
                    <label>对比度</label>
                    <input
                      v-model.number="contrast"
                      type="range"
                      min="0"
                      max="200"
                      @input="render"
                      @change="saveToHistory"
                    />
                    <span>{{ contrast }}%</span>
                  </div>
                  <div class="control-row">
                    <label>饱和度</label>
                    <input
                      v-model.number="saturation"
                      type="range"
                      min="0"
                      max="200"
                      @input="render"
                      @change="saveToHistory"
                    />
                    <span>{{ saturation }}%</span>
                  </div>
                  <div class="control-row">
                    <label>模糊</label>
                    <input
                      v-model.number="blur"
                      type="range"
                      min="0"
                      max="10"
                      step="0.5"
                      @input="render"
                      @change="saveToHistory"
                    />
                    <span>{{ blur }}px</span>
                  </div>
                </div>

                <!-- Presets -->
                <div class="tool-section">
                  <h3 class="section-title">预设</h3>
                  <div class="presets-grid">
                    <button
                      v-for="preset in presets"
                      :key="preset.name"
                      class="preset-btn"
                      @click="applyPreset(preset)"
                    >
                      {{ preset.name }}
                    </button>
                  </div>
                </div>

                <!-- Actions -->
                <div class="tool-section">
                  <button class="reset-btn" @click="reset">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                      <path d="M3 12a9 9 0 109-9 9.75 9.75 0 00-6.74 2.74L3 12" />
                    </svg>
                    重置所有
                  </button>
                </div>
              </div>
            </div>
          </Card>
        </TransitionWrapper>
      </div>
    </Transition>
  </Teleport>
</template>

<style scoped>
.editor-overlay {
  position: fixed;
  inset: 0;
  background: oklch(0 0 0 / 0.8);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  padding: var(--spacing-4);
}

.editor-card {
  width: 100%;
  max-width: 1400px;
  height: 90vh;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.editor-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: var(--spacing-4);
  border-bottom: 1px solid var(--colors-neutral-200);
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
  align-items: center;
}

.editor-content {
  display: flex;
  flex: 1;
  overflow: hidden;
}

.canvas-container {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: var(--spacing-4);
  background: oklch(0 0 0 / 0.3);
  overflow: auto;
}

.canvas {
  max-width: 100%;
  max-height: 100%;
  box-shadow: 0 20px 60px oklch(0 0 0 / 0.4);
  cursor: crosshair;
}

.tools-panel {
  width: 320px;
  padding: var(--spacing-4);
  border-left: 1px solid var(--colors-neutral-200);
  overflow-y: auto;
  background: oklch(1 0 0 / 0.5);
}

.tool-section {
  margin-bottom: var(--spacing-6);
  padding-bottom: var(--spacing-4);
  border-bottom: 1px solid var(--colors-neutral-200);
}

.tool-section:last-child {
  border-bottom: none;
  margin-bottom: 0;
}

.section-title {
  font-size: var(--typography-fontSize-sm);
  font-weight: 600;
  color: var(--colors-neutral-700);
  margin: 0 0 var(--spacing-3);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.control-row {
  display: flex;
  align-items: center;
  gap: var(--spacing-3);
  margin-bottom: var(--spacing-3);
}

.control-row label {
  font-size: var(--typography-fontSize-sm);
  color: var(--colors-neutral-600);
  min-width: 60px;
}

.control-row input[type="range"] {
  flex: 1;
  height: 6px;
  background: var(--colors-neutral-200);
  border-radius: 3px;
  outline: none;
  -webkit-appearance: none;
}

.control-row input[type="range"]::-webkit-slider-thumb {
  -webkit-appearance: none;
  width: 16px;
  height: 16px;
  background: oklch(0.558 0.166 277);
  border-radius: 50%;
  cursor: pointer;
  box-shadow: 0 2px 6px oklch(0 0 0 / 0.2);
}

.control-row span {
  font-size: var(--typography-fontSize-xs);
  color: var(--colors-neutral-500);
  min-width: 40px;
  text-align: right;
}

.flip-buttons {
  display: flex;
  gap: var(--spacing-2);
}

.flip-btn {
  display: flex;
  align-items: center;
  gap: var(--spacing-2);
  padding: var(--spacing-2) var(--spacing-3);
  background: oklch(1 0 0 / 0.5);
  border: 1px solid var(--colors-neutral-200);
  border-radius: var(--borders-radius-md);
  font-size: var(--typography-fontSize-xs);
  color: var(--colors-neutral-600);
  cursor: pointer;
  transition: all var(--animation-duration-fast);
}

.flip-btn:hover {
  background: oklch(0.558 0.166 277 / 0.08);
  border-color: oklch(0.558 0.166 277 / 0.3);
}

.flip-btn.active {
  background: oklch(0.558 0.166 277);
  border-color: oklch(0.558 0.166 277);
  color: white;
}

.flip-btn svg {
  width: 14px;
  height: 14px;
}

.presets-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: var(--spacing-2);
}

.preset-btn {
  padding: var(--spacing-2);
  background: oklch(1 0 0 / 0.5);
  border: 1px solid var(--colors-neutral-200);
  border-radius: var(--borders-radius-md);
  font-size: var(--typography-fontSize-xs);
  color: var(--colors-neutral-600);
  cursor: pointer;
  transition: all var(--animation-duration-fast);
}

.preset-btn:hover {
  background: oklch(0.558 0.166 277 / 0.08);
  border-color: oklch(0.558 0.166 277 / 0.3);
  color: oklch(0.558 0.166 277);
}

.reset-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--spacing-2);
  width: 100%;
  padding: var(--spacing-3);
  background: oklch(0.558 0.166 277 / 0.08);
  border: 1px solid oklch(0.558 0.166 277 / 0.2);
  border-radius: var(--borders-radius-md);
  font-size: var(--typography-fontSize-sm);
  color: oklch(0.558 0.166 277);
  cursor: pointer;
  transition: all var(--animation-duration-fast);
}

.reset-btn:hover {
  background: oklch(0.558 0.166 277 / 0.15);
  border-color: oklch(0.558 0.166 277 / 0.3);
}

.reset-btn svg {
  width: 16px;
  height: 16px;
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity var(--animation-duration-slow);
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

@media (max-width: 1024px) {
  .editor-card {
    max-width: 100%;
    height: 100vh;
    border-radius: 0;
  }

  .editor-content {
    flex-direction: column;
  }

  .tools-panel {
    width: 100%;
    border-left: none;
    border-top: 1px solid var(--colors-neutral-200);
    max-height: 40vh;
  }

  .canvas-container {
    min-height: 40vh;
  }
}

@media (max-width: 640px) {
  .editor-header {
    flex-direction: column;
    gap: var(--spacing-3);
  }

  .presets-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>