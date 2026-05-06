<script setup lang="ts">
import { ref, nextTick, watch } from 'vue'
import type { RefinementMessage } from '../../types'
import Button from '../atoms/Button.vue'
import Loading from '../atoms/Loading.vue'

const props = defineProps<{
  messages: RefinementMessage[]
  isLoading: boolean
  disabled?: boolean
}>()

const emit = defineEmits<{
  submit: [feedback: string]
}>()

const inputText = ref('')
const messagesContainer = ref<HTMLDivElement>()
const zoomImageUrl = ref<string | null>(null)

function handleSubmit() {
  const text = inputText.value.trim()
  if (!text || props.isLoading) return
  emit('submit', text)
  inputText.value = ''
}

function handleKeydown(e: KeyboardEvent) {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault()
    handleSubmit()
  }
}

function toggleZoom(url: string) {
  zoomImageUrl.value = zoomImageUrl.value === url ? null : url
}

function downloadImage(url: string) {
  const a = document.createElement('a')
  a.href = url
  a.download = `refined-image-${Date.now()}.png`
  document.body.appendChild(a)
  a.click()
  document.body.removeChild(a)
}

watch(() => props.messages.length, async () => {
  await nextTick()
  if (messagesContainer.value) {
    messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
  }
})
</script>

<template>
  <div class="refinement-chat">
    <div class="chat-header">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <path d="M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z" />
      </svg>
      <span>迭代优化</span>
    </div>

    <div ref="messagesContainer" class="messages">
      <div v-if="messages.length === 0" class="empty-hint">
        输入修改意见，AI 会根据您的反馈持续优化图片
      </div>
      <div
        v-for="(msg, i) in messages"
        :key="i"
        class="message"
        :class="msg.role"
      >
        <div class="message-content">
          <p>{{ msg.content }}</p>
          <div v-if="msg.imageUrl" class="message-image-wrapper">
            <img
              :src="msg.imageUrl"
              class="message-image"
              alt="优化结果"
              @click="toggleZoom(msg.imageUrl)"
            />
            <button
              type="button"
              class="image-download-btn"
              title="下载图片"
              @click="downloadImage(msg.imageUrl)"
            >
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4M7 10l5 5 5-5M12 15V3" />
              </svg>
            </button>
          </div>
        </div>
      </div>
      <div v-if="isLoading" class="message assistant">
        <div class="message-content loading-msg">
          <Loading size="sm" />
          <span>AI 正在优化中...</span>
        </div>
      </div>
    </div>

    <div class="input-area">
      <div v-if="disabled" class="unavailable-hint">
        图片生成服务暂不可用，无法进行迭代优化
      </div>
      <template v-else>
        <textarea
          v-model="inputText"
          class="chat-input"
          placeholder="描述您想修改的内容，例如：让它更胖一点、背景换成樱花..."
          rows="2"
          :disabled="isLoading"
          @keydown="handleKeydown"
        />
        <Button
          variant="primary"
          size="sm"
          :disabled="!inputText.trim() || isLoading"
          @click="handleSubmit"
        >
          发送
        </Button>
      </template>
    </div>
  </div>

  <Teleport to="body">
    <Transition name="fade">
      <div v-if="zoomImageUrl" class="zoom-overlay" @click="zoomImageUrl = null">
        <img :src="zoomImageUrl" alt="优化结果" class="zoom-image" />
        <button
          type="button"
          class="zoom-download-btn"
          title="下载图片"
          @click.stop="downloadImage(zoomImageUrl)"
        >
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4M7 10l5 5 5-5M12 15V3" />
          </svg>
          下载
        </button>
      </div>
    </Transition>
  </Teleport>
</template>

<style scoped>
.refinement-chat {
  border: 1px solid var(--colors-neutral-200);
  border-radius: var(--borders-radius-lg);
  overflow: hidden;
  background: oklch(1 0 0 / 0.4);
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
}

.chat-header {
  display: flex;
  align-items: center;
  gap: var(--spacing-2);
  padding: var(--spacing-3) var(--spacing-4);
  background: oklch(0.558 0.166 277 / 0.06);
  border-bottom: 1px solid var(--colors-neutral-200);
  font-size: var(--typography-fontSize-sm);
  font-weight: 600;
  color: var(--colors-neutral-700);
}

.chat-header svg {
  width: 16px;
  height: 16px;
  color: oklch(0.558 0.166 277);
}

.messages {
  max-height: 240px;
  overflow-y: auto;
  padding: var(--spacing-3);
  display: flex;
  flex-direction: column;
  gap: var(--spacing-3);
}

.empty-hint {
  text-align: center;
  color: var(--colors-neutral-400);
  font-size: var(--typography-fontSize-sm);
  padding: var(--spacing-4);
}

.message {
  display: flex;
}

.message.user {
  justify-content: flex-end;
}

.message.assistant {
  justify-content: flex-start;
}

.message-content {
  max-width: 85%;
  padding: var(--spacing-3) var(--spacing-4);
  border-radius: var(--borders-radius-lg);
  font-size: var(--typography-fontSize-sm);
  line-height: 1.5;
}

.message.user .message-content {
  background: oklch(0.558 0.166 277);
  color: oklch(1 0 0);
  border-bottom-right-radius: var(--borders-radius-sm);
}

.message.assistant .message-content {
  background: var(--colors-neutral-100);
  color: var(--colors-neutral-700);
  border-bottom-left-radius: var(--borders-radius-sm);
}

.message-content p {
  margin: 0;
}

.message-image {
  width: 120px;
  height: 120px;
  object-fit: cover;
  border-radius: var(--borders-radius-md);
  cursor: pointer;
  transition: filter var(--animation-duration-fast);
}

.message-image:hover {
  filter: brightness(1.1);
}

.message-image-wrapper {
  position: relative;
  display: inline-block;
  margin-top: var(--spacing-2);
}

.image-download-btn {
  position: absolute;
  top: var(--spacing-1);
  right: var(--spacing-1);
  width: 28px;
  height: 28px;
  border: none;
  border-radius: 50%;
  background: oklch(0 0 0 / 0.5);
  color: oklch(1 0 0);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 0;
  transition: opacity var(--animation-duration-fast);
}

.message-image-wrapper:hover .image-download-btn {
  opacity: 1;
}

.image-download-btn svg {
  width: 14px;
  height: 14px;
}

.image-download-btn:hover {
  background: oklch(0.558 0.166 277);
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

.zoom-download-btn {
  position: fixed;
  bottom: var(--spacing-8);
  left: 50%;
  transform: translateX(-50%);
  display: flex;
  align-items: center;
  gap: var(--spacing-2);
  padding: var(--spacing-3) var(--spacing-6);
  border: none;
  border-radius: var(--borders-radius-full);
  background: oklch(0.558 0.166 277);
  color: oklch(1 0 0);
  font-size: var(--typography-fontSize-base);
  font-weight: 600;
  cursor: pointer;
  transition: all var(--animation-duration-fast);
  font-family: var(--typography-fontFamily-sans);
  box-shadow: 0 8px 32px oklch(0.558 0.166 277 / 0.3);
}

.zoom-download-btn:hover {
  background: oklch(0.488 0.153 277);
  transform: translateX(-50%) translateY(-2px);
  box-shadow: 0 12px 40px oklch(0.558 0.166 277 / 0.4);
}

.zoom-download-btn svg {
  width: 18px;
  height: 18px;
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity var(--animation-duration-slow);
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

.loading-msg {
  display: flex;
  align-items: center;
  gap: var(--spacing-2);
}

.input-area {
  display: flex;
  gap: var(--spacing-2);
  padding: var(--spacing-3);
  border-top: 1px solid var(--colors-neutral-200);
  align-items: flex-end;
}

.chat-input {
  flex: 1;
  padding: var(--spacing-2) var(--spacing-3);
  border: 1px solid var(--colors-neutral-200);
  border-radius: var(--borders-radius-md);
  font-size: var(--typography-fontSize-sm);
  font-family: inherit;
  resize: none;
  background: oklch(1 0 0 / 0.6);
  color: var(--colors-neutral-800);
  transition: border-color var(--animation-duration-fast);
}

.chat-input:focus {
  outline: none;
  border-color: oklch(0.558 0.166 277);
  box-shadow: 0 0 0 3px oklch(0.558 0.166 277 / 0.1);
}

.chat-input:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.unavailable-hint {
  text-align: center;
  color: var(--colors-neutral-400);
  font-size: var(--typography-fontSize-sm);
  padding: var(--spacing-3);
  width: 100%;
}
</style>
