<script setup lang="ts">
import { ref } from 'vue'
import { useAgent, type UseAgentReturn } from '../../composables/useAgent'
import TextInputForm from '../molecules/TextInputForm.vue'
import ClarificationForm from '../molecules/ClarificationForm.vue'
import GeneratingView from '../molecules/GeneratingView.vue'
import ImageDisplay from '../molecules/ImageDisplay.vue'
import ErrorView from '../molecules/ErrorView.vue'
import VariantGallery from '../molecules/VariantGallery.vue'
import HistoryView from '../molecules/HistoryView.vue'
import TransitionWrapper from '../atoms/TransitionWrapper.vue'
import type { HistoryItem } from '../../types'

const { state, variants, showVariants, isGeneratingVariants, submitInput, submitClarification, generateVariants, selectVariant, closeVariants, reset, selectFromHistory } = useAgent()

const showHistory = ref(false)

function handleHistorySelect(item: HistoryItem) {
  selectFromHistory(item)
  showHistory.value = false
}

function toggleHistory() {
  showHistory.value = !showHistory.value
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
</script>

<template>
  <div class="page">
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
            v-for="(label, step) in stepLabels"
            :key="step"
            class="step"
            :class="{
              'step-active': state.flowState === step,
              'step-completed': Object.keys(stepLabels).indexOf(state.flowState) > Object.keys(stepLabels).indexOf(step)
            }"
          >
            <div class="step-indicator">
              <svg v-if="Object.keys(stepLabels).indexOf(state.flowState) > Object.keys(stepLabels).indexOf(step)" class="check-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3">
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
                width: `${Math.max(0, (Object.keys(stepLabels).indexOf(state.flowState) / (Object.keys(stepLabels).length - 1)) * 100)}%`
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
            @submit="submitInput"
          />

          <ClarificationForm
            v-else-if="state.flowState === 'CLARIFYING'"
            :questions="state.questions"
            :is-loading="state.isLoading"
            @submit="submitClarification"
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
            v-else-if="state.flowState === 'DONE'"
            :image-url="state.imageUrl!"
            @regenerate="reset"
            @new-image="reset"
            @generate-variants="generateVariants"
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
</style>