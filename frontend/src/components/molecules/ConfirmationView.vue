<script setup lang="ts">
import { computed } from 'vue'
import Button from '../atoms/Button.vue'
import Card from '../atoms/Card.vue'
import Badge from '../atoms/Badge.vue'
import TransitionWrapper from '../atoms/TransitionWrapper.vue'

const props = defineProps<{
  previewPrompt: string
  isLoading: boolean
}>()

defineEmits<{
  confirm: []
}>()

const stats = computed(() => {
  const words = props.previewPrompt.split(/\s+/).length
  const chars = props.previewPrompt.length
  return { words, chars }
})
</script>

<template>
  <TransitionWrapper name="slide-up" appear>
    <Card glass elevation="lg" padding="xl" class="confirm-card">
      <div class="content">
        <div class="header">
          <div class="header-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z" />
              <polyline points="14 2 14 8 20 8" />
              <line x1="12" y1="18" x2="12" y2="12" />
              <line x1="9" y1="15" x2="15" y2="15" />
            </svg>
          </div>
          <div class="header-text">
            <Badge variant="success" size="sm">已准备就绪</Badge>
            <h2 class="title">确认您的图片</h2>
          </div>
        </div>

        <div class="preview-section">
          <div class="section-header">
            <span class="section-label">生成的描述</span>
            <div class="stats">
              <span class="stat">{{ stats.words }} 词</span>
              <span class="stat-dot"></span>
              <span class="stat">{{ stats.chars }} 字符</span>
            </div>
          </div>

          <div class="prompt-preview">
            <div class="prompt-glow"></div>
            <p class="prompt-text">{{ previewPrompt }}</p>
          </div>
        </div>

        <div class="info-section">
          <div class="info-item">
            <div class="info-icon-wrapper">
              <svg class="info-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <circle cx="12" cy="12" r="10" />
                <polyline points="12 6 12 12 16 14" />
              </svg>
            </div>
            <div class="info-text">
              <span class="info-label">预计时间</span>
              <span class="info-value">10-30 秒</span>
            </div>
          </div>

          <div class="info-item">
            <div class="info-icon-wrapper">
              <svg class="info-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <rect x="3" y="3" width="18" height="18" rx="2" ry="2" />
                <circle cx="8.5" cy="8.5" r="1.5" />
                <polyline points="21 15 16 10 5 21" />
              </svg>
            </div>
            <div class="info-text">
              <span class="info-label">图片尺寸</span>
              <span class="info-value">1024 × 1024</span>
            </div>
          </div>
        </div>

        <div class="actions">
          <div class="generate-options" :class="{ expanded: showBatchSelector }">
            <Button
              size="lg"
              full-width
              :loading="isLoading"
              @click="$emit('batch-generate', batchCount)"
              <template #default>
                <span class="btn-content">
                  <svg class="btn-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <polygon points="5 3 19 12 5 21 5 3" />
                  </svg>
                  生成图片
                  <span v-if="batchCount > 1" class="count-badge">×{{ batchCount }}</span>
                </span>
              </template>
            </Button>

            <Button
              variant="secondary"
              size="sm"
              @click="toggleBatchSelector"
            >
              <template #default>
                <span class="btn-content">
                  <svg class="btn-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <rect x="3" y="3" width="18" height="18" rx="2" ry="2" />
                    <line x1="12" y1="8" x2="12" y2="16" />
                    <line x1="8" y1="12" x2="16" y2="12" />
                  </svg>
                  {{ showBatchSelector ? '收起' : '批量生成' }}
                </span>
              </template>
            </Button>
          </div>

          <div v-if="showBatchSelector" class="batch-selector">
            <label class="batch-label">生成数量</label>
            <div class="batch-options">
              <button
                v-for="n in 4"
                :key="n"
                class="batch-option"
                :class="{ active: batchCount === n }"
                @click="batchCount = n"
              >
                {{ n }}
              </button>
            </div>
            <p class="batch-hint">同时生成 {{ batchCount }} 张图片，可选择最佳结果</p>
          </div>

          <p v-else class="hint">点击按钮后，AI 将根据描述生成图片</p>
        </div>
      </div>
    </Card>
  </TransitionWrapper>
</template>

<style scoped>
.confirm-card {
  max-width: 640px;
  margin: 0 auto;
  animation: fadeInUp 0.6s var(--animation-easing-smooth);
}

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(24px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.content {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-6);
}

.header {
  display: flex;
  align-items: center;
  gap: var(--spacing-4);
}

.header-icon {
  width: 52px;
  height: 52px;
  border-radius: var(--borders-radius-md);
  background: linear-gradient(135deg, oklch(0.648 0.15 160), oklch(0.527 0.154 150));
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  box-shadow: 0 6px 20px oklch(0.648 0.15 160 / 0.3),
              inset 0 1px 0 oklch(1 0 0 / 0.15);
}

.header-icon svg {
  width: 26px;
  height: 26px;
  color: oklch(1 0 0);
}

.header-text {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-1);
}

.title {
  font-size: var(--typography-textStyles-h4-fontSize);
  font-weight: var(--typography-textStyles-h4-fontWeight);
  color: var(--colors-neutral-900);
  margin: 0;
}

.preview-section {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-3);
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.section-label {
  font-size: var(--typography-fontSize-sm);
  font-weight: 600;
  color: var(--colors-neutral-600);
}

.stats {
  display: flex;
  align-items: center;
  gap: var(--spacing-2);
}

.stat {
  font-size: var(--typography-fontSize-xs);
  color: var(--colors-neutral-400);
}

.stat-dot {
  width: 3px;
  height: 3px;
  background: var(--colors-neutral-300);
  border-radius: 50%;
}

.prompt-preview {
  position: relative;
  background: oklch(0.558 0.166 277 / 0.04);
  border: 1px solid oklch(0.558 0.166 277 / 0.1);
  border-radius: var(--borders-radius-lg);
  padding: var(--spacing-5);
  overflow: hidden;
}

.prompt-glow {
  position: absolute;
  top: -50%;
  left: -50%;
  width: 200%;
  height: 200%;
  background: radial-gradient(circle, oklch(0.558 0.166 277 / 0.06) 0%, transparent 70%);
  animation: glow-pulse 4s ease-in-out infinite;
}

@keyframes glow-pulse {
  0%, 100% { transform: scale(1); opacity: 0.5; }
  50% { transform: scale(1.1); opacity: 0.8; }
}

.prompt-text {
  position: relative;
  font-size: var(--typography-fontSize-base);
  color: var(--colors-neutral-800);
  line-height: 1.7;
  margin: 0;
}

.info-section {
  display: flex;
  gap: var(--spacing-4);
  padding: var(--spacing-4);
  background: oklch(1 0 0 / 0.3);
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
  border-radius: var(--borders-radius-md);
  border: 1px solid var(--colors-neutral-100);
}

.info-item {
  display: flex;
  align-items: center;
  gap: var(--spacing-3);
  flex: 1;
}

.info-icon-wrapper {
  width: 36px;
  height: 36px;
  border-radius: var(--borders-radius-sm);
  background: oklch(0.558 0.166 277 / 0.08);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.info-icon {
  width: 18px;
  height: 18px;
  color: oklch(0.558 0.166 277);
}

.info-text {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.info-label {
  font-size: var(--typography-fontSize-xs);
  color: var(--colors-neutral-400);
}

.info-value {
  font-size: var(--typography-fontSize-sm);
  font-weight: 600;
  color: var(--colors-neutral-700);
}

.actions {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-3);
  padding-top: var(--spacing-2);
}

.generate-options {
  display: flex;
  gap: var(--spacing-2);
  align-items: stretch;
}

.generate-options > :first-child {
  flex: 1;
}

.count-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 0 var(--spacing-2);
  background: oklch(0.558 0.166 277);
  color: white;
  border-radius: var(--borders-radius-sm);
  font-size: var(--typography-fontSize-xs);
  font-weight: 600;
  margin-left: var(--spacing-1);
}

.batch-selector {
  padding: var(--spacing-4);
  background: oklch(0.558 0.166 277 / 0.04);
  border: 1px solid oklch(0.558 0.166 277 / 0.1);
  border-radius: var(--borders-radius-lg);
  display: flex;
  flex-direction: column;
  gap: var(--spacing-3);
  animation: slideDown 0.3s ease;
}

@keyframes slideDown {
  from {
    opacity: 0;
    transform: translateY(-10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.batch-label {
  font-size: var(--typography-fontSize-sm);
  font-weight: 600;
  color: var(--colors-neutral-700);
}

.batch-options {
  display: flex;
  gap: var(--spacing-2);
}

.batch-option {
  flex: 1;
  padding: var(--spacing-3) var(--spacing-4);
  background: oklch(1 0 0 / 0.5);
  border: 1px solid var(--colors-neutral-200);
  border-radius: var(--borders-radius-md);
  font-size: var(--typography-fontSize-base);
  font-weight: 600;
  color: var(--colors-neutral-700);
  cursor: pointer;
  transition: all var(--animation-duration-fast) var(--animation-easing-smooth);
}

.batch-option:hover {
  background: oklch(1 0 0);
  border-color: oklch(0.558 0.166 277 / 0.3);
  box-shadow: 0 2px 8px oklch(0.558 0.166 277 / 0.1);
}

.batch-option.active {
  background: oklch(0.558 0.166 277);
  border-color: oklch(0.558 0.166 277);
  color: white;
  box-shadow: 0 4px 12px oklch(0.558 0.166 277 / 0.3);
}

.batch-hint {
  font-size: var(--typography-fontSize-xs);
  color: var(--colors-neutral-500);
  margin: 0;
  text-align: center;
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

.hint {
  font-size: var(--typography-fontSize-sm);
  color: var(--colors-neutral-400);
  text-align: center;
  margin: 0;
}

@media (max-width: 640px) {
  .header {
    flex-direction: column;
    text-align: center;
  }

  .header-text {
    align-items: center;
  }

  .section-header {
    flex-direction: column;
    align-items: flex-start;
    gap: var(--spacing-2);
  }

  .info-section {
    flex-direction: column;
    gap: var(--spacing-3);
  }
}

@media (prefers-reduced-motion: reduce) {
  .confirm-card {
    animation: none;
  }

  .prompt-glow {
    animation: none;
  }
}
</style>
