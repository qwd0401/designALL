<script setup lang="ts">
import Loading from '../atoms/Loading.vue'
import Card from '../atoms/Card.vue'
import TransitionWrapper from '../atoms/TransitionWrapper.vue'

const funFacts = [
  'AI 正在学习数百万张艺术作品...',
  '正在构建你描述的画面...',
  '创造力正在流动...',
  '即将呈现你的想象...',
  '正在混合颜色和光影...'
]

const randomFact = funFacts[Math.floor(Math.random() * funFacts.length)]
</script>

<template>
  <TransitionWrapper name="scale" appear>
    <Card glass elevation="lg" padding="xl" class="generating-card">
      <div class="content">
        <div class="illustration">
          <div class="ring ring-1"></div>
          <div class="ring ring-2"></div>
          <div class="ring ring-3"></div>
          <div class="core">
            <div class="core-inner"></div>
          </div>
        </div>

        <div class="loading-wrapper">
          <Loading size="lg" variant="dots" />
        </div>

        <div class="text-content">
          <h2 class="title">正在生成您的图片...</h2>
          <p class="subtitle">这可能需要 10-30 秒</p>
          <p class="fun-fact">{{ randomFact }}</p>
        </div>

        <div class="progress-section">
          <div class="progress-bar">
            <div class="progress-fill">
              <div class="progress-shimmer"></div>
            </div>
          </div>
          <div class="progress-steps">
            <span class="step completed">分析描述</span>
            <span class="connector"></span>
            <span class="step active">创作图像</span>
            <span class="connector"></span>
            <span class="step">完成</span>
          </div>
        </div>
      </div>
    </Card>
  </TransitionWrapper>
</template>

<style scoped>
.generating-card {
  max-width: 560px;
  margin: 0 auto;
}

.content {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  gap: var(--spacing-6);
}

.illustration {
  width: 120px;
  height: 120px;
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
}

.ring {
  position: absolute;
  border-radius: 50%;
  border: 2px solid transparent;
}

.ring-1 {
  inset: 0;
  border-top-color: oklch(0.558 0.166 277);
  border-right-color: oklch(0.558 0.166 277 / 0.3);
  animation: rotate 3s linear infinite;
}

.ring-2 {
  inset: 12px;
  border-bottom-color: oklch(0.685 0.196 330);
  border-left-color: oklch(0.685 0.196 330 / 0.3);
  animation: rotate 2.5s linear infinite reverse;
}

.ring-3 {
  inset: 24px;
  border-top-color: oklch(0.648 0.15 160);
  border-right-color: oklch(0.648 0.15 160 / 0.3);
  animation: rotate 2s linear infinite;
}

.core {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: linear-gradient(135deg, oklch(0.558 0.166 277), oklch(0.685 0.196 330));
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 0 30px oklch(0.558 0.166 277 / 0.4);
  animation: core-pulse 2s ease-in-out infinite;
}

.core-inner {
  width: 14px;
  height: 14px;
  border-radius: 50%;
  background: oklch(1 0 0 / 0.3);
}

@keyframes rotate {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

@keyframes core-pulse {
  0%, 100% { transform: scale(1); box-shadow: 0 0 30px oklch(0.558 0.166 277 / 0.4); }
  50% { transform: scale(1.1); box-shadow: 0 0 50px oklch(0.558 0.166 277 / 0.6); }
}

.loading-wrapper {
  transform: scale(1.2);
}

.text-content {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-2);
}

.title {
  font-size: var(--typography-textStyles-h3-fontSize);
  font-weight: var(--typography-textStyles-h3-fontWeight);
  color: var(--colors-neutral-900);
  margin: 0;
}

.subtitle {
  font-size: var(--typography-fontSize-base);
  color: var(--colors-neutral-500);
  margin: 0;
}

.fun-fact {
  font-size: var(--typography-fontSize-sm);
  color: oklch(0.558 0.166 277);
  font-style: italic;
  margin: var(--spacing-2) 0 0 0;
}

.progress-section {
  width: 100%;
  display: flex;
  flex-direction: column;
  gap: var(--spacing-4);
}

.progress-bar {
  height: 6px;
  background: var(--colors-neutral-100);
  border-radius: 3px;
  overflow: hidden;
  position: relative;
}

.progress-fill {
  height: 100%;
  width: 60%;
  background: linear-gradient(90deg, oklch(0.558 0.166 277), oklch(0.488 0.153 277));
  border-radius: 3px;
  position: relative;
  overflow: hidden;
  animation: progress-pulse 2s ease-in-out infinite;
}

.progress-shimmer {
  position: absolute;
  inset: 0;
  background: linear-gradient(90deg, transparent, oklch(1 0 0 / 0.4), transparent);
  animation: shimmer 2s infinite;
}

@keyframes progress-pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.8; }
}

@keyframes shimmer {
  0% { transform: translateX(-100%); }
  100% { transform: translateX(100%); }
}

.progress-steps {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--spacing-2);
}

.step {
  font-size: var(--typography-fontSize-xs);
  color: var(--colors-neutral-400);
  font-weight: 500;
  transition: all var(--animation-duration-fast);
}

.step.active {
  color: oklch(0.558 0.166 277);
  font-weight: 600;
}

.step.completed {
  color: var(--colors-semantic-success-base);
}

.connector {
  width: 20px;
  height: 1px;
  background: var(--colors-neutral-200);
}

@media (max-width: 640px) {
  .progress-steps {
    flex-wrap: wrap;
  }

  .step {
    font-size: 10px;
  }

  .illustration {
    transform: scale(0.8);
  }
}

@media (prefers-reduced-motion: reduce) {
  .ring,
  .core,
  .progress-fill,
  .progress-shimmer {
    animation: none;
  }
}
</style>
