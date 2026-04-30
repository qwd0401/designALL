<script setup lang="ts">
import Button from '../atoms/Button.vue'
import Card from '../atoms/Card.vue'
import Badge from '../atoms/Badge.vue'
import TransitionWrapper from '../atoms/TransitionWrapper.vue'

const props = defineProps<{
  message?: string
}>()

const emit = defineEmits<{
  retry: []
  goHome: []
}>()
</script>

<template>
  <TransitionWrapper name="scale" appear>
    <Card glass elevation="lg" padding="xl" class="error-card">
      <div class="content">
        <div class="illustration">
          <div class="error-ring">
            <svg class="error-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <circle cx="12" cy="12" r="10" />
              <line x1="15" y1="9" x2="9" y2="15" />
              <line x1="9" y1="9" x2="15" y2="15" />
            </svg>
          </div>
          <div class="pulse-ring"></div>
        </div>

        <div class="text-content">
          <Badge variant="error" size="sm">出错了</Badge>
          <h2 class="title">生成失败</h2>
          <p class="message">{{ message || '图片生成过程中遇到了问题，请稍后重试。' }}</p>
        </div>

        <div class="tips">
          <div class="tip">
            <svg class="tip-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <polyline points="20 6 9 17 4 12" />
            </svg>
            <span>检查网络连接是否正常</span>
          </div>
          <div class="tip">
            <svg class="tip-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <polyline points="20 6 9 17 4 12" />
            </svg>
            <span>尝试简化描述内容</span>
          </div>
          <div class="tip">
            <svg class="tip-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <polyline points="20 6 9 17 4 12" />
            </svg>
            <span>稍等片刻后重试</span>
          </div>
        </div>

        <div class="actions">
          <Button variant="primary" size="lg" @click="emit('retry')">
            <template #default>
              <span class="btn-content">
                <svg class="btn-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <polyline points="23 4 23 10 17 10" />
                  <path d="M20.49 15a9 9 0 11-2.12-9.36L23 10" />
                </svg>
                重新尝试
              </span>
            </template>
          </Button>
          <Button variant="secondary" size="lg" @click="emit('goHome')">
            <template #default>
              <span class="btn-content">
                <svg class="btn-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M3 9l9-7 9 7v11a2 2 0 01-2 2H5a2 2 0 01-2-2z" />
                  <polyline points="9 22 9 12 15 12 15 22" />
                </svg>
                返回首页
              </span>
            </template>
          </Button>
        </div>
      </div>
    </Card>
  </TransitionWrapper>
</template>

<style scoped>
.error-card {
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
  position: relative;
  width: 100px;
  height: 100px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.error-ring {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  background: oklch(0.577 0.245 27.325 / 0.1);
  border: 2px solid oklch(0.577 0.245 27.325 / 0.2);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1;
}

.error-icon {
  width: 36px;
  height: 36px;
  color: oklch(0.577 0.245 27.325);
}

.pulse-ring {
  position: absolute;
  inset: 0;
  border-radius: 50%;
  border: 2px solid oklch(0.577 0.245 27.325 / 0.15);
  animation: pulse-ring 2s ease-out infinite;
}

@keyframes pulse-ring {
  0% {
    transform: scale(0.8);
    opacity: 1;
  }
  100% {
    transform: scale(1.4);
    opacity: 0;
  }
}

.text-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--spacing-3);
}

.title {
  font-size: var(--typography-textStyles-h3-fontSize);
  font-weight: var(--typography-textStyles-h3-fontWeight);
  color: var(--colors-neutral-900);
  margin: 0;
}

.message {
  font-size: var(--typography-fontSize-base);
  color: var(--colors-neutral-500);
  margin: 0;
  line-height: 1.6;
  max-width: 400px;
}

.tips {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-2);
  width: 100%;
  padding: var(--spacing-4);
  background: oklch(0.577 0.245 27.325 / 0.04);
  border-radius: var(--borders-radius-md);
  border: 1px solid oklch(0.577 0.245 27.325 / 0.08);
}

.tip {
  display: flex;
  align-items: center;
  gap: var(--spacing-2);
  font-size: var(--typography-fontSize-sm);
  color: var(--colors-neutral-600);
}

.tip-icon {
  width: 14px;
  height: 14px;
  flex-shrink: 0;
  color: oklch(0.577 0.245 27.325 / 0.6);
}

.actions {
  display: flex;
  gap: var(--spacing-3);
  justify-content: center;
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

@media (max-width: 640px) {
  .actions {
    flex-direction: column;
    width: 100%;
  }

  .actions > * {
    width: 100%;
  }
}
</style>
