<script setup lang="ts">
import { ref, computed, defineAsyncComponent, onMounted } from 'vue'
import { useAgent } from '../../composables/useAgent'
import { useRateLimit } from '../../composables/useRateLimit'
import { useKeyboardShortcuts } from '../../composables/useKeyboardShortcuts'
import { useCapabilities } from '../../composables/useCapabilities'
import TextInputForm from '../molecules/TextInputForm.vue'
import ClarificationForm from '../molecules/ClarificationForm.vue'
import GeneratingView from '../molecules/GeneratingView.vue'
import ImageDisplay from '../molecules/ImageDisplay.vue'
import ErrorView from '../molecules/ErrorView.vue'
import VariantGallery from '../molecules/VariantGallery.vue'
import BatchView from '../molecules/BatchView.vue'
import HistoryView from '../molecules/HistoryView.vue'
import KeyboardShortcutsHelp from '../molecules/KeyboardShortcutsHelp.vue'
import TransitionWrapper from '../atoms/TransitionWrapper.vue'

const ImageCompare = defineAsyncComponent(() => import('../molecules/ImageCompare.vue'))
const ImageEditor = defineAsyncComponent(() => import('../molecules/ImageEditor.vue'))
import type { HistoryItem } from '../../types'

const { state, variants, showVariants, isGeneratingVariants, batchImageUrls, isBatchGenerating, previousImageUrl, remixOptions, showRemix, styleOptions, showStyleTransfer, refinementMessages, isRefining, analysisSuggestions, isAnalyzing, showAnalysis, isInpainting, showInpaintEditor, isUpscaling, showUpscalePanel, upscaleResult, isReferenceGenerating, showReferencePanel, referenceResult, isRemovingBackground, showBackgroundPanel, backgroundRemovedUrl, backgroundReplacedUrl, unifiedHistory, isLoadingHistory, operationError, lastFailedOperation, clarificationEnabled, submitInput, submitClarification, retryClarification, generateVariants, selectVariant, closeVariants, generateBatch, selectBatchImage, closeBatchView, generateRemix, selectRemixOption, closeRemix, openStyleTransfer, applyStyleTransfer, closeStyleTransfer, refine, analyzeImage, applyAnalysisSuggestion, closeAnalysis, inpaint, openInpaintEditor, closeInpaintEditor, upscale, openUpscalePanel, closeUpscalePanel, applyUpscaleResult, referenceGenerate, openReferencePanel, closeReferencePanel, applyReferenceResult, removeBackground, replaceBackground, openBackgroundPanel, closeBackgroundPanel, applyBackgroundResult, reset, selectFromHistory, loadHistory, restoreFromHistory, retryLastOperation, resetToStable, clearOperationError } = useAgent()
const { isRateLimited, retryAfter } = useRateLimit()
const { isImageGenerationAvailable, isImageEditingAvailable, isImageAnalysisAvailable, loadCapabilities } = useCapabilities()

onMounted(() => {
  loadCapabilities()
})

const showHistory = ref(false)
const showUnifiedHistory = ref(false)
const showShortcutsHelp = ref(false)
const showCompare = ref(false)
const showEditor = ref(false)

function isInputFocused(): boolean {
  const el = document.activeElement
  return el instanceof HTMLInputElement || el instanceof HTMLTextAreaElement || el?.getAttribute('contenteditable') === 'true'
}

function downloadCurrentImage() {
  if (!state.imageUrl) return
  const a = document.createElement('a')
  a.href = state.imageUrl
  a.download = `ai-image-${Date.now()}.png`
  document.body.appendChild(a)
  a.click()
  document.body.removeChild(a)
}

useKeyboardShortcuts([
  {
    key: 'n',
    handler: () => { if (state.flowState === 'DONE' && !isInputFocused()) reset() },
    description: 'New image'
  },
  {
    key: 'r',
    handler: () => { if (state.flowState === 'DONE' && !isInputFocused()) reset() },
    description: 'Regenerate'
  },
  {
    key: 'd',
    handler: () => { if (state.flowState === 'DONE' && !isInputFocused()) downloadCurrentImage() },
    description: 'Download'
  },
  {
    key: 'h',
    handler: () => { if (!isInputFocused()) toggleHistory() },
    description: 'Toggle history'
  }
])

function handleHistorySelect(item: HistoryItem) {
  selectFromHistory(item)
  showHistory.value = false
}

function toggleHistory() {
  showHistory.value = !showHistory.value
}

function handleEditorSave(dataUrl: string) {
  state.imageUrl = dataUrl
  showEditor.value = false
}

const stepLabels: Record<string, string> = {
  INIT: '输入描述',
  CLARIFYING: '确认细节',
  GENERATING: '生成中',
  DONE: '完成'
}

const stepIcons: Record<string, string> = {
  INIT: '1',
  CLARIFYING: '2',
  GENERATING: '3',
  DONE: '4'
}

const visibleSteps = computed(() => {
  return Object.entries(stepLabels).filter(([step]) => {
    if (step === 'CLARIFYING') return clarificationEnabled.value
    return true
  })
})

const currentStepIndex = computed(() => {
  return visibleSteps.value.findIndex(([step]) => step === state.flowState)
})

function getStepIndex(step: string): number {
  return visibleSteps.value.findIndex(([s]) => s === step)
}
</script>

<template>
  <div class="page">
    <!-- Rate Limit Banner -->
    <Transition name="slide-down">
      <div v-if="isRateLimited" class="rate-limit-banner">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <circle cx="12" cy="12" r="10" />
          <line x1="12" y1="8" x2="12" y2="12" />
          <line x1="12" y1="16" x2="12.01" y2="16" />
        </svg>
        <span>请求过于频繁，请 <strong>{{ retryAfter }}</strong> 秒后重试</span>
      </div>
    </Transition>

    <div class="bg-decoration">
      <div class="gradient-orb orb-1"></div>
      <div class="gradient-orb orb-2"></div>
      <div class="gradient-orb orb-3"></div>
      <div class="grid-pattern"></div>
    </div>

    <div class="container">
      <header class="header animate-fadeInUp">
        <div class="logo-badge">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5" />
          </svg>
        </div>
        <h1 class="title">AI 图片生成器</h1>
        <p class="subtitle">描述你想要生成的图片，AI 会帮你实现创意</p>

        <button class="history-toggle" :class="{ active: showHistory }" @click="toggleHistory">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M12 2a10 10 0 100 20 10 10 0 000-20z" />
            <path d="M12 6v6l4 2" />
          </svg>
          <span>历史记录</span>
        </button>

        <div v-if="state.flowState !== 'ERROR'" class="steps">
          <div
            v-for="([step, label]) in visibleSteps"
            :key="step"
            class="step"
            :class="{
              'step-active': state.flowState === step,
              'step-completed': currentStepIndex > getStepIndex(step)
            }"
          >
            <div class="step-indicator">
              <svg v-if="currentStepIndex > getStepIndex(step)" class="check-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3">
                <polyline points="20 6 9 17 4 12" />
              </svg>
              <span v-else class="step-number">{{ stepIcons[step] }}</span>
            </div>
            <span class="step-label">{{ label }}</span>
          </div>
          <div class="step-connector">
            <div
              class="step-progress"
              :style="{
                width: `${Math.max(0, (currentStepIndex / (visibleSteps.length - 1)) * 100)}%`
              }"
            ></div>
          </div>
        </div>
      </header>

      <main class="main">
        <TransitionWrapper name="fade" mode="out-in">
          <TextInputForm
            v-if="state.flowState === 'INIT'"
            :is-loading="state.isLoading"
            @submit="(text, neg, enableClarification, imageSize, quality, batchCount) => submitInput(text, neg, { enableClarification, imageSize, quality, batchCount })"
          />

          <ClarificationForm
            v-else-if="state.flowState === 'CLARIFYING'"
            :questions="state.questions"
            :is-loading="state.isLoading"
            @submit="submitClarification"
            @retry="retryClarification"
          />

          <GeneratingView v-else-if="state.flowState === 'GENERATING'" />

          <VariantGallery
            v-else-if="showVariants"
            :variants="variants"
            :is-loading="isGeneratingVariants"
            @select="selectVariant"
            @close="closeVariants"
          />

          <ImageDisplay
            v-else-if="state.flowState === 'DONE' && !batchImageUrls.length"
            :image-url="state.imageUrl!"
            :prompt="state.previewPrompt || undefined"
            :has-previous-image="!!previousImageUrl"
            :refinement-messages="refinementMessages"
            :is-refining="isRefining"
            :analysis-suggestions="analysisSuggestions"
            :is-analyzing="isAnalyzing"
            :show-analysis="showAnalysis"
            :is-inpainting="isInpainting"
            :show-inpaint-editor="showInpaintEditor"
            :is-upscaling="isUpscaling"
            :show-upscale-panel="showUpscalePanel"
            :upscale-result="upscaleResult"
            :is-reference-generating="isReferenceGenerating"
            :show-reference-panel="showReferencePanel"
            :reference-result="referenceResult"
            :is-removing-background="isRemovingBackground"
            :show-background-panel="showBackgroundPanel"
            :background-removed-url="backgroundRemovedUrl"
            :background-replaced-url="backgroundReplacedUrl"
            :unified-history="unifiedHistory"
            :is-loading-history="isLoadingHistory"
            :show-history-panel="showUnifiedHistory"
            :editing-available="isImageEditingAvailable"
            :analysis-available="isImageAnalysisAvailable"
            :generation-available="isImageGenerationAvailable"
            :operation-error="operationError"
            :has-failed-operation="!!lastFailedOperation"
            @retry-operation="retryLastOperation"
            @reset-to-stable="resetToStable"
            @clear-error="clearOperationError"
            @regenerate="reset"
            @new-image="reset"
            @generate-variants="generateVariants"
            @generate-batch="generateBatch(4)"
            @compare-images="showCompare = true"
            @edit-image="showEditor = true"
            @remix-prompt="generateRemix"
            @style-transfer="openStyleTransfer"
            @refine="refine"
            @analyze="analyzeImage"
            @apply-suggestion="applyAnalysisSuggestion"
            @close-analysis="closeAnalysis"
            @open-inpaint-editor="openInpaintEditor"
            @inpaint="inpaint"
            @close-inpaint-editor="closeInpaintEditor"
            @open-upscale-panel="openUpscalePanel"
            @upscale="upscale"
            @close-upscale-panel="closeUpscalePanel"
            @apply-upscale-result="applyUpscaleResult"
            @open-reference-panel="openReferencePanel"
            @reference-generate="referenceGenerate"
            @close-reference-panel="closeReferencePanel"
            @apply-reference-result="applyReferenceResult"
            @open-background-panel="openBackgroundPanel"
            @remove-background="removeBackground"
            @replace-background="replaceBackground"
            @close-background-panel="closeBackgroundPanel"
            @apply-background-result="applyBackgroundResult"
            @open-history="showUnifiedHistory = true; loadHistory()"
            @close-history="showUnifiedHistory = false"
            @restore-history="restoreFromHistory"
          />

          <!-- Remix Style Options -->
          <div v-else-if="showRemix && remixOptions.length > 0" class="remix-panel">
            <div class="remix-header">
              <h3 class="remix-title">选择风格</h3>
              <button class="remix-close" @click="closeRemix">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <line x1="18" y1="6" x2="6" y2="18" />
                  <line x1="6" y1="6" x2="18" y2="18" />
                </svg>
              </button>
            </div>
            <p class="remix-subtitle">AI 为您的提示词生成了以下风格变体</p>
            <div class="remix-options">
              <button
                v-for="(option, index) in remixOptions"
                :key="index"
                class="remix-option"
                @click="selectRemixOption(option)"
              >
                <span class="remix-style">{{ option.style }}</span>
                <span class="remix-prompt">{{ option.prompt }}</span>
              </button>
            </div>
          </div>

          <!-- Style Transfer Panel -->
          <div v-else-if="showStyleTransfer && styleOptions.length > 0" class="remix-panel">
            <div class="remix-header">
              <h3 class="remix-title">选择目标风格</h3>
              <button class="remix-close" @click="closeStyleTransfer">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <line x1="18" y1="6" x2="6" y2="18" />
                  <line x1="6" y1="6" x2="18" y2="18" />
                </svg>
              </button>
            </div>
            <p class="remix-subtitle">将当前图片描述迁移到选定的艺术风格</p>
            <div class="style-grid">
              <button
                v-for="style in styleOptions"
                :key="style.id"
                class="style-option"
                @click="applyStyleTransfer(style)"
              >
                <span class="style-name">{{ style.name }}</span>
                <span class="style-desc">{{ style.description }}</span>
              </button>
            </div>
          </div>

          <BatchView
            v-else-if="batchImageUrls.length > 0"
            :image-urls="batchImageUrls"
            :is-loading="isBatchGenerating"
            @select="selectBatchImage"
            @close="closeBatchView"
          />

          <ErrorView
            v-else-if="state.flowState === 'ERROR'"
            :error="state.error || 'Unknown error'"
            @retry="reset"
          />
        </TransitionWrapper>
      </main>
    </div>

    <!-- History Panel -->
    <HistoryView
      v-if="showHistory"
      @select="handleHistorySelect"
      @close="showHistory = false"
    />

    <!-- Keyboard Shortcuts Help -->
    <KeyboardShortcutsHelp v-model="showShortcutsHelp" />

    <!-- Image Compare Modal -->
    <ImageCompare
      v-if="showCompare && previousImageUrl && state.imageUrl"
      :before-image="previousImageUrl"
      :after-image="state.imageUrl"
      before-label="原始"
      after-label="当前"
      @close="showCompare = false"
    />

    <!-- Image Editor Modal -->
    <ImageEditor
      v-if="state.imageUrl"
      :image-url="state.imageUrl"
      :open="showEditor"
      @save="handleEditorSave"
      @close="showEditor = false"
    />
  </div>
</template>

<style scoped>
.page {
  min-height: 100vh;
  position: relative;
  background: var(--colors-surface-background);
  overflow: hidden;
  transition: background-color var(--animation-duration-slow) var(--animation-easing-smooth);
}

.bg-decoration {
  position: fixed;
  inset: 0;
  pointer-events: none;
  overflow: hidden;
}

.grid-pattern {
  position: absolute;
  inset: 0;
  background-image:
    linear-gradient(oklch(0.558 0.166 277 / 0.03) 1px, transparent 1px),
    linear-gradient(90deg, oklch(0.558 0.166 277 / 0.03) 1px, transparent 1px);
  background-size: 60px 60px;
  mask-image: radial-gradient(ellipse at center, black 30%, transparent 70%);
  -webkit-mask-image: radial-gradient(ellipse at center, black 30%, transparent 70%);
}

@media (prefers-color-scheme: dark) {
  .grid-pattern {
    background-image:
      linear-gradient(oklch(0.558 0.166 277 / 0.06) 1px, transparent 1px),
      linear-gradient(90deg, oklch(0.558 0.166 277 / 0.06) 1px, transparent 1px);
  }
}

.gradient-orb {
  position: absolute;
  border-radius: 50%;
  filter: blur(100px);
  opacity: 0.4;
  animation: float 25s ease-in-out infinite;
}

.orb-1 {
  width: 500px;
  height: 500px;
  background: radial-gradient(circle, oklch(0.558 0.166 277 / 0.35), oklch(0.685 0.196 330 / 0.2));
  top: -150px;
  right: -100px;
  animation-delay: 0s;
}

.orb-2 {
  width: 400px;
  height: 400px;
  background: radial-gradient(circle, oklch(0.623 0.214 259 / 0.3), oklch(0.558 0.166 277 / 0.2));
  bottom: 5%;
  left: -100px;
  animation-delay: -8s;
}

.orb-3 {
  width: 250px;
  height: 250px;
  background: radial-gradient(circle, oklch(0.685 0.196 330 / 0.25), oklch(0.648 0.15 160 / 0.15));
  top: 35%;
  right: 8%;
  animation-delay: -16s;
}

@keyframes float {
  0%, 100% {
    transform: translate(0, 0) scale(1);
  }
  25% {
    transform: translate(30px, -25px) scale(1.05);
  }
  50% {
    transform: translate(-15px, 15px) scale(0.95);
  }
  75% {
    transform: translate(-25px, -15px) scale(1.02);
  }
}

.container {
  position: relative;
  z-index: 1;
  max-width: var(--sizing-container-md);
  margin: 0 auto;
  padding: var(--spacing-9) var(--spacing-4) var(--spacing-8);
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.header {
  text-align: center;
  margin-bottom: var(--spacing-9);
}

.logo-badge {
  width: 56px;
  height: 56px;
  border-radius: var(--borders-radius-lg);
  background: linear-gradient(135deg, oklch(0.558 0.166 277), oklch(0.685 0.196 330));
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto var(--spacing-5);
  box-shadow: 0 8px 24px oklch(0.558 0.166 277 / 0.3);
}

.logo-badge svg {
  width: 28px;
  height: 28px;
  color: oklch(1 0 0);
}

.title {
  font-size: var(--typography-textStyles-h1-fontSize);
  font-weight: var(--typography-textStyles-h1-fontWeight);
  line-height: var(--typography-textStyles-h1-lineHeight);
  letter-spacing: var(--typography-textStyles-h1-letterSpacing);
  color: var(--colors-surface-foreground);
  margin: 0 0 var(--spacing-3) 0;
  background: linear-gradient(135deg, var(--colors-surface-foreground) 0%, oklch(0.558 0.166 277) 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.subtitle {
  font-size: var(--typography-fontSize-lg);
  color: var(--colors-neutral-500);
  margin: 0;
  max-width: 480px;
  margin-left: auto;
  margin-right: auto;
  line-height: 1.6;
}

.history-toggle {
  display: flex;
  align-items: center;
  gap: var(--spacing-2);
  margin-top: var(--spacing-6);
  padding: var(--spacing-2) var(--spacing-4);
  border: 1px solid var(--colors-neutral-200);
  border-radius: var(--borders-radius-full);
  background: oklch(1 0 0 / 0.5);
  backdrop-filter: blur(8px);
  cursor: pointer;
  transition: all var(--animation-duration-fast) var(--animation-easing-smooth);
  color: var(--colors-neutral-600);
  font-size: var(--typography-fontSize-sm);
  font-weight: 500;
}

.history-toggle:hover {
  border-color: oklch(0.558 0.166 277);
  color: oklch(0.558 0.166 277);
  background: oklch(0.558 0.166 277 / 0.08);
}

.history-toggle.active {
  border-color: oklch(0.558 0.166 277);
  background: oklch(0.558 0.166 277 / 0.1);
  color: oklch(0.558 0.166 277);
}

.history-toggle svg {
  width: 16px;
  height: 16px;
}

.steps {
  display: flex;
  justify-content: center;
  gap: var(--spacing-1);
  margin-top: var(--spacing-9);
  position: relative;
}

.step {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--spacing-2);
  flex: 1;
  max-width: 110px;
  position: relative;
  z-index: 1;
}

.step-indicator {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: var(--colors-neutral-100);
  border: 2px solid var(--colors-neutral-200);
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all var(--animation-duration-DEFAULT) var(--animation-easing-smooth);
}

.step-number {
  font-size: var(--typography-fontSize-sm);
  font-weight: 700;
  color: var(--colors-neutral-400);
  transition: color var(--animation-duration-fast);
}

.check-icon {
  width: 16px;
  height: 16px;
  color: oklch(1 0 0);
}

.step-active .step-indicator {
  background: oklch(0.558 0.166 277);
  border-color: oklch(0.558 0.166 277);
  box-shadow: 0 4px 16px oklch(0.558 0.166 277 / 0.35);
  transform: scale(1.1);
}

.step-active .step-number {
  color: oklch(1 0 0);
}

.step-completed .step-indicator {
  background: var(--colors-semantic-success-base);
  border-color: var(--colors-semantic-success-base);
  box-shadow: 0 4px 12px oklch(0.648 0.15 160 / 0.3);
}

.step-label {
  font-size: var(--typography-fontSize-xs);
  color: var(--colors-neutral-400);
  font-weight: 500;
  transition: all var(--animation-duration-fast) var(--animation-easing-smooth);
}

.step-active .step-label {
  color: oklch(0.558 0.166 277);
  font-weight: 600;
}

.step-completed .step-label {
  color: var(--colors-semantic-success-dark);
}

.step-connector {
  position: absolute;
  top: 17px;
  left: calc(50% + 30px);
  right: calc(50% + 30px);
  height: 2px;
  background: var(--colors-neutral-200);
  border-radius: 1px;
  overflow: hidden;
}

.step-progress {
  height: 100%;
  background: linear-gradient(90deg, var(--colors-semantic-success-base), oklch(0.558 0.166 277));
  border-radius: 1px;
  transition: width var(--animation-duration-slower) var(--animation-easing-smooth);
}

.main {
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.remix-panel {
  max-width: 640px;
  margin: 0 auto;
  background: oklch(1 0 0 / 0.6);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  border: 1px solid var(--colors-neutral-200);
  border-radius: var(--borders-radius-xl);
  padding: var(--spacing-6);
  animation: fadeInUp 0.4s var(--animation-easing-smooth);
}

.remix-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: var(--spacing-2);
}

.remix-title {
  font-size: var(--typography-textStyles-h4-fontSize);
  font-weight: var(--typography-textStyles-h4-fontWeight);
  color: var(--colors-neutral-900);
  margin: 0;
}

.remix-close {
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

.remix-close:hover {
  background: oklch(0.558 0.166 277 / 0.08);
  color: oklch(0.558 0.166 277);
}

.remix-close svg {
  width: 18px;
  height: 18px;
}

.remix-subtitle {
  font-size: var(--typography-fontSize-sm);
  color: var(--colors-neutral-500);
  margin: 0 0 var(--spacing-5);
}

.remix-options {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-3);
}

.remix-option {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-2);
  padding: var(--spacing-4);
  background: oklch(1 0 0 / 0.6);
  border: 1px solid var(--colors-neutral-200);
  border-radius: var(--borders-radius-lg);
  cursor: pointer;
  text-align: left;
  transition: all var(--animation-duration-fast) var(--animation-easing-smooth);
}

.remix-option:hover {
  border-color: oklch(0.558 0.166 277);
  background: oklch(0.558 0.166 277 / 0.04);
  transform: translateY(-2px);
  box-shadow: 0 4px 16px oklch(0.558 0.166 277 / 0.12);
}

.remix-style {
  font-size: var(--typography-fontSize-sm);
  font-weight: 600;
  color: oklch(0.558 0.166 277);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.remix-prompt {
  font-size: var(--typography-fontSize-sm);
  color: var(--colors-neutral-600);
  line-height: 1.5;
}

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(16px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.style-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: var(--spacing-3);
}

.style-option {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-1);
  padding: var(--spacing-4);
  background: oklch(1 0 0 / 0.6);
  border: 1px solid var(--colors-neutral-200);
  border-radius: var(--borders-radius-lg);
  cursor: pointer;
  text-align: left;
  transition: all var(--animation-duration-fast) var(--animation-easing-smooth);
}

.style-option:hover {
  border-color: oklch(0.558 0.166 277);
  background: oklch(0.558 0.166 277 / 0.04);
  transform: translateY(-2px);
  box-shadow: 0 4px 16px oklch(0.558 0.166 277 / 0.12);
}

.style-name {
  font-size: var(--typography-fontSize-sm);
  font-weight: 600;
  color: var(--colors-neutral-800);
}

.style-desc {
  font-size: var(--typography-fontSize-xs);
  color: var(--colors-neutral-500);
}

@media (max-width: 640px) {
  .style-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 640px) {
  .container {
    padding: var(--spacing-6) var(--spacing-4);
  }

  .title {
    font-size: var(--typography-textStyles-h2-fontSize);
  }

  .subtitle {
    font-size: var(--typography-fontSize-base);
  }

  .step-indicator {
    width: 30px;
    height: 30px;
  }

  .step-label {
    font-size: 10px;
  }

  .step-connector {
    top: 14px;
    left: calc(50% + 24px);
    right: calc(50% + 24px);
  }

  .logo-badge {
    width: 48px;
    height: 48px;
  }
}

@media (prefers-reduced-motion: reduce) {
  .gradient-orb {
    animation: none;
  }

  .title {
    background: none;
    -webkit-background-clip: unset;
    -webkit-text-fill-color: unset;
    background-clip: unset;
    color: var(--colors-surface-foreground);
  }
}

/* Rate Limit Banner */
.rate-limit-banner {
  position: fixed;
  top: var(--spacing-4);
  left: 50%;
  transform: translateX(-50%);
  z-index: 100;
  display: flex;
  align-items: center;
  gap: var(--spacing-3);
  padding: var(--spacing-3) var(--spacing-5);
  background: oklch(0.637 0.237 25.33 / 0.95);
  backdrop-filter: blur(8px);
  color: oklch(1 0 0);
  border-radius: var(--borders-radius-full);
  font-size: var(--typography-fontSize-sm);
  font-weight: 500;
  box-shadow: 0 8px 32px oklch(0.637 0.237 25.33 / 0.3);
}

.rate-limit-banner svg {
  width: 18px;
  height: 18px;
  flex-shrink: 0;
}

.rate-limit-banner strong {
  font-weight: 700;
  font-size: var(--typography-fontSize-base);
}

.slide-down-enter-active,
.slide-down-leave-active {
  transition: all 0.3s var(--animation-easing-smooth);
}

.slide-down-enter-from,
.slide-down-leave-to {
  opacity: 0;
  transform: translateX(-50%) translateY(-100%);
}
</style>