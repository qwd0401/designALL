<script setup lang="ts">
import { onMounted, onUnmounted } from 'vue'
import Card from '../atoms/Card.vue'
import Button from '../atoms/Button.vue'
import TransitionWrapper from '../atoms/TransitionWrapper.vue'

interface Props {
  modelValue: boolean
}

const props = defineProps<Props>()

const emit = defineEmits<{
  'update:modelValue': [value: boolean]
}>()

const shortcuts = [
  { key: 'N', description: '新建图片' },
  { key: 'R', description: '重新生成' },
  { key: 'D', description: '下载图片' },
  { key: 'Z', description: '放大查看' },
  { key: 'H', description: '切换历史' },
  { key: 'T', description: '模板库' },
  { key: '?', description: '显示快捷键帮助' },
  { key: 'ESC', description: '关闭弹窗' }
]

function close() {
  emit('update:modelValue', false)
}

function handleKeydown(event: KeyboardEvent) {
  if (event.key === 'Escape' && props.modelValue) {
    close()
  }
  if ((event.key === '?' || event.key === '？') && event.shiftKey) {
    emit('update:modelValue', !props.modelValue)
  }
}

onMounted(() => {
  window.addEventListener('keydown', handleKeydown)
})

onUnmounted(() => {
  window.removeEventListener('keydown', handleKeydown)
})
</script>

<template>
  <Teleport to="body">
    <Transition name="fade">
      <div v-if="modelValue" class="overlay" @click="close">
        <TransitionWrapper name="scale" appear>
          <Card glass elevation="xl" padding="xl" class="shortcuts-card" @click.stop>
            <div class="header">
              <h2 class="title">键盘快捷键</h2>
              <Button variant="ghost" size="sm" @click="close">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <line x1="18" y1="6" x2="6" y2="18" />
                  <line x1="6" y1="6" x2="18" y2="18" />
                </svg>
              </Button>
            </div>

            <div class="shortcuts-grid">
              <div
                v-for="shortcut in shortcuts"
                :key="shortcut.key"
                class="shortcut-item"
              >
                <kbd class="key">{{ shortcut.key }}</kbd>
                <span class="description">{{ shortcut.description }}</span>
              </div>
            </div>

            <div class="footer">
              <p class="hint">提示：按 <kbd>?</kbd> 键随时打开此帮助</p>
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
  background: oklch(0 0 0 / 0.5);
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  padding: var(--spacing-4);
}

.shortcuts-card {
  width: 100%;
  max-width: 560px;
  max-height: 80vh;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: var(--spacing-6);
  padding-bottom: var(--spacing-4);
  border-bottom: 1px solid var(--colors-neutral-200);
}

.title {
  font-size: var(--typography-textStyles-h4-fontSize);
  font-weight: var(--typography-textStyles-h4-fontWeight);
  color: var(--colors-neutral-900);
  margin: 0;
}

.shortcuts-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: var(--spacing-3);
  overflow-y: auto;
  padding-right: var(--spacing-2);
  margin-bottom: var(--spacing-4);
}

.shortcut-item {
  display: flex;
  align-items: center;
  gap: var(--spacing-3);
  padding: var(--spacing-3);
  background: oklch(0.558 0.166 277 / 0.04);
  border-radius: var(--borders-radius-md);
  border: 1px solid oklch(0.558 0.166 277 / 0.08);
}

.key {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 32px;
  height: 28px;
  padding: 0 var(--spacing-2);
  background: white;
  border: 1px solid var(--colors-neutral-300);
  border-radius: var(--borders-radius-sm);
  font-family: ui-monospace, monospace;
  font-size: var(--typography-fontSize-xs);
  font-weight: 600;
  color: var(--colors-neutral-700);
  box-shadow: 0 2px 0 var(--colors-neutral-200);
}

.description {
  font-size: var(--typography-fontSize-sm);
  color: var(--colors-neutral-600);
  flex: 1;
}

.footer {
  padding-top: var(--spacing-4);
  border-top: 1px solid var(--colors-neutral-200);
  text-align: center;
}

.hint {
  font-size: var(--typography-fontSize-sm);
  color: var(--colors-neutral-500);
  margin: 0;
}

.hint kbd {
  margin: 0 var(--spacing-1);
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity var(--animation-duration-fast);
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

@media (max-width: 640px) {
  .shortcuts-grid {
    grid-template-columns: 1fr;
  }

  .shortcut-item {
    padding: var(--spacing-2);
  }
}
</style>