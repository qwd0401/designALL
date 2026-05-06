<script setup lang="ts">
import { ref } from 'vue'
import type { RefinementMessage, AnalysisSuggestion, HistoryEntry } from '../../types'
import Button from '../atoms/Button.vue'
import Card from '../atoms/Card.vue'
import Badge from '../atoms/Badge.vue'
import TransitionWrapper from '../atoms/TransitionWrapper.vue'
import RefinementChat from './RefinementChat.vue'
import ImageAnalysis from './ImageAnalysis.vue'
import InpaintEditor from './InpaintEditor.vue'
import HistoryPanel from './HistoryPanel.vue'

const props = defineProps<{
  imageUrl: string
  prompt?: string
  hasPreviousImage?: boolean
  refinementMessages?: RefinementMessage[]
  isRefining?: boolean
  analysisSuggestions?: AnalysisSuggestion[]
  isAnalyzing?: boolean
  showAnalysis?: boolean
  isInpainting?: boolean
  showInpaintEditor?: boolean
  isUpscaling?: boolean
  showUpscalePanel?: boolean
  upscaleResult?: { url: string; originalSize: string; newSize: string } | null
  isReferenceGenerating?: boolean
  showReferencePanel?: boolean
  referenceResult?: { url: string; prompt: string } | null
  isRemovingBackground?: boolean
  showBackgroundPanel?: boolean
  backgroundRemovedUrl?: string | null
  backgroundReplacedUrl?: string | null
  unifiedHistory?: HistoryEntry[]
  isLoadingHistory?: boolean
  showHistoryPanel?: boolean
  editingAvailable?: boolean
  analysisAvailable?: boolean
  generationAvailable?: boolean
  operationError?: string | null
  hasFailedOperation?: boolean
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
  refine: [feedback: string]
  analyze: []
  applySuggestion: [suggestion: AnalysisSuggestion]
  closeAnalysis: []
  openInpaintEditor: []
  inpaint: [maskData: string, editPrompt: string]
  closeInpaintEditor: []
  openUpscalePanel: []
  upscale: [factor: number]
  closeUpscalePanel: []
  applyUpscaleResult: []
  openReferencePanel: []
  referenceGenerate: [referenceImage: string, description: string, strength: number]
  closeReferencePanel: []
  applyReferenceResult: []
  openBackgroundPanel: []
  removeBackground: []
  replaceBackground: [description: string]
  closeBackgroundPanel: []
  applyBackgroundResult: []
  openHistory: []
  closeHistory: []
  restoreHistory: [historyId: string]
  retryOperation: []
  resetToStable: []
  clearError: []
}>()

const isLoaded = ref(false)
const isZoomed = ref(false)
const showShareMenu = ref(false)
const copied = ref(false)

const fileInput = ref<HTMLInputElement | null>(null)
const referencePreview = ref<string | null>(null)
const referenceStrength = ref(0.5)
const referenceDescription = ref('')
const backgroundDescription = ref('')

function triggerFileInput() {
  fileInput.value?.click()
}

function handleFileSelect(e: Event) {
  const file = (e.target as HTMLInputElement).files?.[0]
  if (file) processFile(file)
}

function handleDrop(e: DragEvent) {
  const file = e.dataTransfer?.files?.[0]
  if (file) processFile(file)
}

function processFile(file: File) {
  if (!file.type.startsWith('image/')) return
  const reader = new FileReader()
  reader.onload = (e) => {
    referencePreview.value = e.target?.result as string
  }
  reader.readAsDataURL(file)
}

function handleReferenceGenerate() {
  if (referencePreview.value && referenceDescription.value.trim()) {
    emit('referenceGenerate', referencePreview.value, referenceDescription.value.trim(), referenceStrength.value)
  }
}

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
            <button class="icon-btn" title="历史版本" @click="emit('openHistory')">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <circle cx="12" cy="12" r="10" />
                <polyline points="12 6 12 12 16 14" />
              </svg>
            </button>
            <button class="icon-btn" :class="{ disabled: editingAvailable === false }" :title="editingAvailable === false ? '图片编辑服务不可用' : '局部重绘'" :disabled="editingAvailable === false" @click="emit('openInpaintEditor')">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M12 19l7-7 3 3-7 7-3-3z" />
                <path d="M18 13l-1.5-7.5L2 2l3.5 14.5L13 18l5-5z" />
                <path d="M2 2l7.586 7.586" />
                <circle cx="11" cy="11" r="2" />
              </svg>
            </button>
            <button class="icon-btn" title="超分辨率" @click="emit('openUpscalePanel')">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <polyline points="15 3 21 3 21 9" />
                <polyline points="9 21 3 21 3 15" />
                <line x1="21" y1="3" x2="14" y2="10" />
                <line x1="3" y1="21" x2="10" y2="14" />
              </svg>
            </button>
            <button class="icon-btn" title="参考图生成" @click="emit('openReferencePanel')">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <rect x="3" y="3" width="18" height="18" rx="2" ry="2" />
                <circle cx="8.5" cy="8.5" r="1.5" />
                <polyline points="21 15 16 10 5 21" />
              </svg>
            </button>
            <button class="icon-btn" title="抠图换背景" @click="emit('openBackgroundPanel')">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M12 2L2 7l10 5 10-5-10-5z" />
                <path d="M2 17l10 5 10-5" />
                <path d="M2 12l10 5 10-5" />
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

        <div v-if="operationError" class="error-banner">
          <svg class="error-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <circle cx="12" cy="12" r="10" />
            <line x1="12" y1="8" x2="12" y2="12" />
            <line x1="12" y1="16" x2="12.01" y2="16" />
          </svg>
          <span class="error-text">{{ operationError }}</span>
          <div class="error-actions">
            <button v-if="hasFailedOperation" class="error-btn retry" @click="emit('retryOperation')">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <polyline points="23 4 23 10 17 10" />
                <path d="M20.49 15a9 9 0 11-2.12-9.36L23 10" />
              </svg>
              重试
            </button>
            <button class="error-btn stable" @click="emit('resetToStable')">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <polyline points="1 4 1 10 7 10" />
                <path d="M3.51 15a9 9 0 102.13-9.36L1 10" />
              </svg>
              返回稳定版本
            </button>
            <button class="error-btn close" @click="emit('clearError')">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <line x1="18" y1="6" x2="6" y2="18" />
                <line x1="6" y1="6" x2="18" y2="18" />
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
          <Button variant="secondary" size="md" :disabled="isAnalyzing || analysisAvailable === false" :title="analysisAvailable === false ? '图片分析服务不可用' : undefined" @click="emit('analyze')">
            <template #default>
              <span class="btn-content">
                <svg class="btn-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <circle cx="11" cy="11" r="8" />
                  <line x1="21" y1="21" x2="16.65" y2="16.65" />
                  <line x1="11" y1="8" x2="11" y2="14" />
                  <line x1="8" y1="11" x2="14" y2="11" />
                </svg>
                {{ isAnalyzing ? '分析中...' : 'AI 分析' }}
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

        <ImageAnalysis
          v-if="showAnalysis && analysisSuggestions?.length"
          :suggestions="analysisSuggestions"
          @apply="(s) => emit('applySuggestion', s)"
          @close="emit('closeAnalysis')"
        />

        <InpaintEditor
          v-if="showInpaintEditor"
          :image-url="imageUrl"
          :is-loading="isInpainting || false"
          @submit="(mask, prompt) => emit('inpaint', mask, prompt)"
          @close="emit('closeInpaintEditor')"
        />

        <!-- Upscale Panel -->
        <div v-if="showUpscalePanel" class="upscale-panel">
          <div class="upscale-header">
            <h3 class="upscale-title">超分辨率</h3>
            <button class="upscale-close" @click="emit('closeUpscalePanel')">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <line x1="18" y1="6" x2="6" y2="18" /><line x1="6" y1="6" x2="18" y2="18" />
              </svg>
            </button>
          </div>

          <div v-if="upscaleResult" class="upscale-result">
            <img :src="upscaleResult.url" class="upscale-preview" alt="Upscaled" />
            <div class="upscale-info">
              <span class="upscale-size">原尺寸: {{ upscaleResult.originalSize }}</span>
              <span class="upscale-arrow">→</span>
              <span class="upscale-size new">新尺寸: {{ upscaleResult.newSize }}</span>
            </div>
            <div class="upscale-actions">
              <Button variant="primary" size="sm" @click="emit('applyUpscaleResult')">使用此结果</Button>
              <Button variant="secondary" size="sm" @click="emit('closeUpscalePanel')">取消</Button>
            </div>
          </div>

          <div v-else class="upscale-options">
            <p class="upscale-desc">选择放大倍率：</p>
            <div class="upscale-factors">
              <button
                class="factor-btn"
                :disabled="isUpscaling"
                @click="emit('upscale', 2)"
              >
                <span class="factor-value">2x</span>
                <span class="factor-label">2048x2048</span>
              </button>
              <button
                class="factor-btn"
                :disabled="isUpscaling"
                @click="emit('upscale', 4)"
              >
                <span class="factor-value">4x</span>
                <span class="factor-label">4096x4096</span>
              </button>
            </div>
            <p v-if="isUpscaling" class="upscale-loading">处理中，请稍候...</p>
          </div>
        </div>

        <!-- Reference Generate Panel -->
        <div v-if="showReferencePanel" class="reference-panel">
          <div class="reference-header">
            <h3 class="reference-title">参考图生成</h3>
            <button class="reference-close" @click="emit('closeReferencePanel')">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <line x1="18" y1="6" x2="6" y2="18" /><line x1="6" y1="6" x2="18" y2="18" />
              </svg>
            </button>
          </div>

          <div v-if="referenceResult" class="reference-result">
            <img :src="referenceResult.url" class="reference-preview" alt="Generated" />
            <p class="reference-prompt">{{ referenceResult.prompt }}</p>
            <div class="reference-actions">
              <Button variant="primary" size="sm" @click="emit('applyReferenceResult')">使用此结果</Button>
              <Button variant="secondary" size="sm" @click="emit('closeReferencePanel')">取消</Button>
            </div>
          </div>

          <div v-else class="reference-form">
            <div class="reference-upload" @click="triggerFileInput" @drop.prevent="handleDrop" @dragover.prevent>
              <input ref="fileInput" type="file" accept="image/*" hidden @change="handleFileSelect" />
              <div v-if="referencePreview" class="reference-upload-preview">
                <img :src="referencePreview" alt="Reference" />
              </div>
              <div v-else class="reference-upload-placeholder">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4" />
                  <polyline points="17 8 12 3 7 8" />
                  <line x1="12" y1="3" x2="12" y2="15" />
                </svg>
                <span>点击或拖拽上传参考图</span>
              </div>
            </div>

            <div class="reference-strength">
              <label class="reference-label">参考强度: {{ Math.round(referenceStrength * 100) }}%</label>
              <input v-model.number="referenceStrength" type="range" min="0" max="1" step="0.1" class="strength-slider" />
            </div>

            <div class="reference-desc">
              <label class="reference-label">描述</label>
              <textarea v-model="referenceDescription" class="reference-textarea" placeholder="描述你想要的生成效果..." rows="2" />
            </div>

            <Button
              variant="primary"
              size="md"
              :disabled="!referencePreview || !referenceDescription.trim() || isReferenceGenerating"
              :loading="isReferenceGenerating"
              @click="handleReferenceGenerate"
            >
              {{ isReferenceGenerating ? '生成中...' : '开始生成' }}
            </Button>
          </div>
        </div>

        <!-- Background Removal/Replacement Panel -->
        <div v-if="showBackgroundPanel" class="background-panel">
          <div class="background-header">
            <h3 class="background-title">抠图换背景</h3>
            <button class="background-close" @click="emit('closeBackgroundPanel')">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <line x1="18" y1="6" x2="6" y2="18" /><line x1="6" y1="6" x2="18" y2="18" />
              </svg>
            </button>
          </div>

          <div class="background-content">
            <!-- Original image preview -->
            <div class="background-preview-section">
              <span class="background-label">原图</span>
              <img :src="imageUrl" class="background-preview-img" alt="Original" />
            </div>

            <!-- Removed background preview -->
            <div v-if="backgroundRemovedUrl" class="background-preview-section">
              <span class="background-label">抠图结果</span>
              <div class="background-checkerboard">
                <img :src="backgroundRemovedUrl" class="background-preview-img" alt="Removed BG" />
              </div>
            </div>

            <!-- Replaced background preview -->
            <div v-if="backgroundReplacedUrl" class="background-preview-section">
              <span class="background-label">新背景</span>
              <img :src="backgroundReplacedUrl" class="background-preview-img" alt="New BG" />
            </div>
          </div>

          <div class="background-actions">
            <Button
              v-if="!backgroundRemovedUrl"
              variant="primary"
              size="sm"
              :loading="isRemovingBackground"
              :disabled="isRemovingBackground"
              @click="emit('removeBackground')"
            >
              {{ isRemovingBackground ? '处理中...' : '一键抠图' }}
            </Button>

            <div v-if="backgroundRemovedUrl && !backgroundReplacedUrl" class="background-replace-form">
              <input
                v-model="backgroundDescription"
                class="background-input"
                placeholder="描述新背景..."
                @keyup.enter="emit('replaceBackground', backgroundDescription)"
              />
              <Button
                variant="primary"
                size="sm"
                :disabled="!backgroundDescription.trim() || isRemovingBackground"
                :loading="isRemovingBackground"
                @click="emit('replaceBackground', backgroundDescription)"
              >
                替换背景
              </Button>
            </div>

            <div v-if="backgroundRemovedUrl || backgroundReplacedUrl" class="background-confirm">
              <Button variant="primary" size="sm" @click="emit('applyBackgroundResult')">使用结果</Button>
              <Button variant="secondary" size="sm" @click="emit('closeBackgroundPanel')">取消</Button>
            </div>
          </div>
        </div>

        <HistoryPanel
          v-if="showHistoryPanel"
          :history="unifiedHistory || []"
          :is-loading="isLoadingHistory || false"
          @restore="(id) => emit('restoreHistory', id)"
          @close="emit('closeHistory')"
        />

        <RefinementChat
          :messages="refinementMessages || []"
          :is-loading="isRefining || false"
          :disabled="generationAvailable === false"
          @submit="(feedback) => emit('refine', feedback)"
        />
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
  font-size: 12px;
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
  position: relative;
}

.icon-btn::after {
  content: attr(title);
  position: absolute;
  bottom: calc(100% + 6px);
  left: 50%;
  transform: translateX(-50%);
  padding: 4px 8px;
  background: var(--colors-neutral-800);
  color: oklch(1 0 0);
  font-size: 12px;
  line-height: 1.4;
  white-space: nowrap;
  border-radius: var(--borders-radius-sm);
  pointer-events: none;
  opacity: 0;
  transition: opacity 0.15s ease;
  z-index: 10;
}

.icon-btn:hover::after {
  opacity: 1;
}

.icon-btn:hover {
  border-color: oklch(0.558 0.166 277);
  color: oklch(0.558 0.166 277);
  background: oklch(0.558 0.166 277 / 0.06);
  transform: translateY(-2px);
  box-shadow: 0 4px 12px oklch(0.558 0.166 277 / 0.15);
}

.icon-btn.disabled {
  opacity: 0.4;
  cursor: not-allowed;
  pointer-events: none;
}

.error-banner {
  display: flex;
  align-items: center;
  gap: var(--spacing-3);
  padding: var(--spacing-3) var(--spacing-4);
  background: oklch(0.637 0.237 25.33 / 0.08);
  border: 1px solid oklch(0.637 0.237 25.33 / 0.2);
  border-radius: var(--borders-radius-md);
  animation: slideIn 0.3s ease;
}

.error-icon {
  width: 18px;
  height: 18px;
  flex-shrink: 0;
  color: oklch(0.637 0.237 25.33);
}

.error-text {
  flex: 1;
  font-size: var(--typography-fontSize-sm);
  color: oklch(0.637 0.237 25.33);
}

.error-actions {
  display: flex;
  gap: var(--spacing-2);
  flex-shrink: 0;
}

.error-btn {
  display: flex;
  align-items: center;
  gap: var(--spacing-1);
  padding: var(--spacing-1) var(--spacing-3);
  border: 1px solid var(--colors-neutral-200);
  border-radius: var(--borders-radius-md);
  background: oklch(1 0 0 / 0.8);
  cursor: pointer;
  font-size: var(--typography-fontSize-xs);
  color: var(--colors-neutral-600);
  transition: all var(--animation-duration-fast);
}

.error-btn svg {
  width: 14px;
  height: 14px;
}

.error-btn.retry:hover {
  border-color: oklch(0.558 0.166 277);
  color: oklch(0.558 0.166 277);
}

.error-btn.stable:hover {
  border-color: var(--colors-semantic-success-base);
  color: var(--colors-semantic-success-base);
}

.error-btn.close {
  padding: var(--spacing-1);
  border: none;
  background: transparent;
}

.error-btn.close:hover {
  color: oklch(0.637 0.237 25.33);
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

.upscale-panel {
  background: var(--colors-neutral-50);
  border: 1px solid var(--colors-neutral-200);
  border-radius: var(--borders-radius-lg);
  padding: var(--spacing-4);
  display: flex;
  flex-direction: column;
  gap: var(--spacing-4);
}

.upscale-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.upscale-title {
  font-size: var(--typography-textStyles-h5-fontSize);
  font-weight: var(--typography-textStyles-h5-fontWeight);
  color: var(--colors-neutral-900);
  margin: 0;
}

.upscale-close {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 28px;
  height: 28px;
  border: none;
  background: transparent;
  cursor: pointer;
  color: var(--colors-neutral-500);
  border-radius: 50%;
  transition: all var(--animation-duration-fast);
}

.upscale-close:hover {
  background: var(--colors-neutral-100);
  color: var(--colors-neutral-700);
}

.upscale-close svg {
  width: 16px;
  height: 16px;
}

.upscale-options {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-3);
}

.upscale-desc {
  font-size: var(--typography-fontSize-sm);
  color: var(--colors-neutral-600);
  margin: 0;
}

.upscale-factors {
  display: flex;
  gap: var(--spacing-3);
}

.factor-btn {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--spacing-1);
  padding: var(--spacing-3);
  border: 2px solid var(--colors-neutral-200);
  border-radius: var(--borders-radius-md);
  background: oklch(1 0 0);
  cursor: pointer;
  transition: all var(--animation-duration-fast);
  font-family: var(--typography-fontFamily-sans);
}

.factor-btn:hover:not(:disabled) {
  border-color: oklch(0.558 0.166 277);
  background: oklch(0.558 0.166 277 / 0.05);
}

.factor-btn:disabled {
  opacity: 0.5;
  cursor: wait;
}

.factor-value {
  font-size: var(--typography-textStyles-h4-fontSize);
  font-weight: var(--typography-textStyles-h4-fontWeight);
  color: oklch(0.558 0.166 277);
}

.factor-label {
  font-size: var(--typography-fontSize-xs);
  color: var(--colors-neutral-500);
}

.upscale-loading {
  font-size: var(--typography-fontSize-sm);
  color: oklch(0.558 0.166 277);
  text-align: center;
  margin: 0;
}

.upscale-result {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-3);
}

.upscale-preview {
  width: 100%;
  max-height: 200px;
  object-fit: contain;
  border-radius: var(--borders-radius-md);
  border: 1px solid var(--colors-neutral-200);
}

.upscale-info {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--spacing-2);
  font-size: var(--typography-fontSize-sm);
}

.upscale-size {
  color: var(--colors-neutral-600);
}

.upscale-size.new {
  color: oklch(0.558 0.166 277);
  font-weight: 600;
}

.upscale-arrow {
  color: var(--colors-neutral-400);
}

.upscale-actions {
  display: flex;
  gap: var(--spacing-2);
  justify-content: center;
}

.reference-panel {
  background: var(--colors-neutral-50);
  border: 1px solid var(--colors-neutral-200);
  border-radius: var(--borders-radius-lg);
  padding: var(--spacing-4);
  display: flex;
  flex-direction: column;
  gap: var(--spacing-4);
}

.reference-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.reference-title {
  font-size: var(--typography-textStyles-h5-fontSize);
  font-weight: var(--typography-textStyles-h5-fontWeight);
  color: var(--colors-neutral-900);
  margin: 0;
}

.reference-close {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 28px;
  height: 28px;
  border: none;
  background: transparent;
  cursor: pointer;
  color: var(--colors-neutral-500);
  border-radius: 50%;
  transition: all var(--animation-duration-fast);
}

.reference-close:hover {
  background: var(--colors-neutral-100);
  color: var(--colors-neutral-700);
}

.reference-close svg {
  width: 16px;
  height: 16px;
}

.reference-form {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-3);
}

.reference-upload {
  border: 2px dashed var(--colors-neutral-300);
  border-radius: var(--borders-radius-md);
  padding: var(--spacing-4);
  cursor: pointer;
  transition: all var(--animation-duration-fast);
  text-align: center;
}

.reference-upload:hover {
  border-color: oklch(0.558 0.166 277);
  background: oklch(0.558 0.166 277 / 0.03);
}

.reference-upload-preview img {
  max-width: 100%;
  max-height: 150px;
  object-fit: contain;
  border-radius: var(--borders-radius-sm);
}

.reference-upload-placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--spacing-2);
  color: var(--colors-neutral-500);
  font-size: var(--typography-fontSize-sm);
}

.reference-upload-placeholder svg {
  width: 24px;
  height: 24px;
}

.reference-strength {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-2);
}

.reference-label {
  font-size: var(--typography-fontSize-sm);
  font-weight: 600;
  color: var(--colors-neutral-700);
}

.strength-slider {
  width: 100%;
  accent-color: oklch(0.558 0.166 277);
}

.reference-desc {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-2);
}

.reference-textarea {
  width: 100%;
  padding: var(--spacing-3);
  border: 1px solid var(--colors-neutral-200);
  border-radius: var(--borders-radius-md);
  background: oklch(1 0 0 / 0.6);
  font-size: var(--typography-fontSize-sm);
  line-height: 1.5;
  color: var(--colors-neutral-700);
  resize: vertical;
  outline: none;
  transition: all var(--animation-duration-fast);
  font-family: var(--typography-fontFamily-sans);
  box-sizing: border-box;
}

.reference-textarea:focus {
  border-color: oklch(0.558 0.166 277);
  box-shadow: 0 0 0 2px oklch(0.558 0.166 277 / 0.15);
}

.reference-textarea::placeholder {
  color: var(--colors-neutral-400);
}

.reference-result {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-3);
}

.reference-preview {
  width: 100%;
  max-height: 200px;
  object-fit: contain;
  border-radius: var(--borders-radius-md);
  border: 1px solid var(--colors-neutral-200);
}

.reference-prompt {
  font-size: var(--typography-fontSize-sm);
  color: var(--colors-neutral-600);
  margin: 0;
  padding: var(--spacing-2);
  background: var(--colors-neutral-100);
  border-radius: var(--borders-radius-sm);
}

.reference-actions {
  display: flex;
  gap: var(--spacing-2);
  justify-content: center;
}

.background-panel {
  background: var(--colors-neutral-50);
  border: 1px solid var(--colors-neutral-200);
  border-radius: var(--borders-radius-lg);
  padding: var(--spacing-4);
  display: flex;
  flex-direction: column;
  gap: var(--spacing-4);
}

.background-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.background-title {
  font-size: var(--typography-textStyles-h5-fontSize);
  font-weight: var(--typography-textStyles-h5-fontWeight);
  color: var(--colors-neutral-900);
  margin: 0;
}

.background-close {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 28px;
  height: 28px;
  border: none;
  background: transparent;
  cursor: pointer;
  color: var(--colors-neutral-500);
  border-radius: 50%;
  transition: all var(--animation-duration-fast);
}

.background-close:hover {
  background: var(--colors-neutral-100);
  color: var(--colors-neutral-700);
}

.background-close svg {
  width: 16px;
  height: 16px;
}

.background-content {
  display: flex;
  gap: var(--spacing-3);
  flex-wrap: wrap;
}

.background-preview-section {
  flex: 1;
  min-width: 120px;
  display: flex;
  flex-direction: column;
  gap: var(--spacing-2);
}

.background-label {
  font-size: var(--typography-fontSize-xs);
  font-weight: 600;
  color: var(--colors-neutral-600);
}

.background-preview-img {
  width: 100%;
  max-height: 150px;
  object-fit: contain;
  border-radius: var(--borders-radius-sm);
  border: 1px solid var(--colors-neutral-200);
}

.background-checkerboard {
  background-image:
    linear-gradient(45deg, #ccc 25%, transparent 25%),
    linear-gradient(-45deg, #ccc 25%, transparent 25%),
    linear-gradient(45deg, transparent 75%, #ccc 75%),
    linear-gradient(-45deg, transparent 75%, #ccc 75%);
  background-size: 16px 16px;
  background-position: 0 0, 0 8px, 8px -8px, -8px 0px;
  border-radius: var(--borders-radius-sm);
}

.background-actions {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-3);
}

.background-replace-form {
  display: flex;
  gap: var(--spacing-2);
}

.background-input {
  flex: 1;
  padding: var(--spacing-2) var(--spacing-3);
  border: 1px solid var(--colors-neutral-200);
  border-radius: var(--borders-radius-md);
  font-size: var(--typography-fontSize-sm);
  color: var(--colors-neutral-700);
  outline: none;
  transition: all var(--animation-duration-fast);
  font-family: var(--typography-fontFamily-sans);
}

.background-input:focus {
  border-color: oklch(0.558 0.166 277);
  box-shadow: 0 0 0 2px oklch(0.558 0.166 277 / 0.15);
}

.background-input::placeholder {
  color: var(--colors-neutral-400);
}

.background-confirm {
  display: flex;
  gap: var(--spacing-2);
  justify-content: center;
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
