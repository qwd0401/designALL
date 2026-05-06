<script setup lang="ts">
import type { AnalysisSuggestion } from '../../types'
import Button from '../atoms/Button.vue'
import Card from '../atoms/Card.vue'
import TransitionWrapper from '../atoms/TransitionWrapper.vue'

defineProps<{
  suggestions: AnalysisSuggestion[]
}>()

const emit = defineEmits<{
  apply: [suggestion: AnalysisSuggestion]
  close: []
}>()

const dimensionIcons: Record<string, string> = {
  '构图': 'M2 2h20v20H2z M7 2v20 M17 2v20 M2 7h20 M2 17h20',
  '色调': 'M12 2C6.5 2 2 6.5 2 12s4.5 10 10 10 10-4.5 10-10S17.5 2 12 2z M12 2a5 5 0 015 5c0 2-1 3-2 4',
  '细节': 'M12 2L2 7l10 5 10-5-10-5z M2 17l10 5 10-5',
  '主体占比': 'M4 4h16v16H4z M9 9h6v6H9z'
}
</script>

<template>
  <TransitionWrapper name="scale" appear>
    <Card glass elevation="lg" padding="xl" class="analysis-card">
      <div class="analysis-header">
        <div class="header-left">
          <svg class="analysis-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <circle cx="11" cy="11" r="8" />
            <line x1="21" y1="21" x2="16.65" y2="16.65" />
            <line x1="11" y1="8" x2="11" y2="14" />
            <line x1="8" y1="11" x2="14" y2="11" />
          </svg>
          <h3 class="analysis-title">AI 分析与优化建议</h3>
        </div>
        <button class="close-btn" @click="emit('close')">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <line x1="18" y1="6" x2="6" y2="18" />
            <line x1="6" y1="6" x2="18" y2="18" />
          </svg>
        </button>
      </div>

      <p class="analysis-subtitle">AI 从多个维度分析了您的图片，点击建议即可一键优化</p>

      <div class="suggestions-grid">
        <button
          v-for="(suggestion, i) in suggestions"
          :key="i"
          class="suggestion-card"
          @click="emit('apply', suggestion)"
        >
          <div class="suggestion-dimension">
            <svg class="dim-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path :d="dimensionIcons[suggestion.dimension] || dimensionIcons['构图']" />
            </svg>
            <span>{{ suggestion.dimension }}</span>
          </div>
          <p class="suggestion-desc">{{ suggestion.description }}</p>
          <div class="suggestion-prompt">
            <span class="prompt-label">建议提示词：</span>
            <span class="prompt-text">{{ suggestion.suggested_prompt }}</span>
          </div>
          <div class="suggestion-action">
            <span class="apply-text">点击采纳</span>
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <polyline points="9 18 15 12 9 6" />
            </svg>
          </div>
        </button>
      </div>
    </Card>
  </TransitionWrapper>
</template>

<style scoped>
.analysis-card {
  max-width: 640px;
  margin: 0 auto;
}

.analysis-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: var(--spacing-2);
}

.header-left {
  display: flex;
  align-items: center;
  gap: var(--spacing-2);
}

.analysis-icon {
  width: 24px;
  height: 24px;
  color: oklch(0.558 0.166 277);
}

.analysis-title {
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

.analysis-subtitle {
  font-size: var(--typography-fontSize-sm);
  color: var(--colors-neutral-500);
  margin: 0 0 var(--spacing-5);
}

.suggestions-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: var(--spacing-3);
}

.suggestion-card {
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

.suggestion-card:hover {
  border-color: oklch(0.558 0.166 277);
  background: oklch(0.558 0.166 277 / 0.04);
  transform: translateY(-2px);
  box-shadow: 0 4px 16px oklch(0.558 0.166 277 / 0.12);
}

.suggestion-dimension {
  display: flex;
  align-items: center;
  gap: var(--spacing-2);
  font-size: var(--typography-fontSize-sm);
  font-weight: 600;
  color: oklch(0.558 0.166 277);
}

.dim-icon {
  width: 16px;
  height: 16px;
}

.suggestion-desc {
  font-size: var(--typography-fontSize-sm);
  color: var(--colors-neutral-600);
  line-height: 1.5;
  margin: 0;
}

.suggestion-prompt {
  font-size: var(--typography-fontSize-xs);
  color: var(--colors-neutral-500);
  padding: var(--spacing-2);
  background: var(--colors-neutral-50);
  border-radius: var(--borders-radius-md);
  line-height: 1.4;
}

.prompt-label {
  font-weight: 600;
  color: var(--colors-neutral-600);
}

.prompt-text {
  color: var(--colors-neutral-500);
}

.suggestion-action {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: var(--spacing-1);
  font-size: var(--typography-fontSize-xs);
  font-weight: 600;
  color: oklch(0.558 0.166 277);
  opacity: 0;
  transition: opacity var(--animation-duration-fast);
}

.suggestion-card:hover .suggestion-action {
  opacity: 1;
}

.suggestion-action svg {
  width: 14px;
  height: 14px;
}

@media (max-width: 640px) {
  .suggestions-grid {
    grid-template-columns: 1fr;
  }
}
</style>
