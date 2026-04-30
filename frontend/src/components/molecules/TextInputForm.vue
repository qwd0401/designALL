<script setup lang="ts">
import { ref, computed } from 'vue'
import Button from '../atoms/Button.vue'
import Card from '../atoms/Card.vue'
import TextArea from '../atoms/TextArea.vue'
import TransitionWrapper from '../atoms/TransitionWrapper.vue'
import TemplatesGallery from './TemplatesGallery.vue'
import { api } from '../../services/api'

const props = defineProps<{
  isLoading: boolean
}>()

const emit = defineEmits<{
  submit: [text: string]
}>()

const input = ref('')

const defaultPrompts = [
  '一只橘猫在窗台上晒太阳，印象派风格',
  '未来城市的夜景，赛博朋克风格',
  '一片樱花树林，新海诚动漫风格',
  '一只可爱的柯基犬，穿着宇航服在月球上'
]

const examplePrompts = ref<string[]>(defaultPrompts)
const suggestionsLoading = ref(false)

async function fetchSuggestions() {
  suggestionsLoading.value = true
  try {
    const result = await api.getSuggestions()
    if (result.prompts?.length) examplePrompts.value = result.prompts
  } finally {
    suggestionsLoading.value = false
  }
}

const isValid = computed(() => input.value.trim().length > 0)

async function handleSubmit() {
  if (!isValid.value || props.isLoading) return
  emit('submit', input.value.trim())
}

function useExample(prompt: string) {
  input.value = prompt
}
</script>

<template>
  <TransitionWrapper name="slide-up" appear>
    <Card glass elevation="lg" padding="xl" class="form-card">
      <form class="form" @submit.prevent="handleSubmit">
        <div class="form-header">
          <div class="icon-wrapper">
            <svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5" />
            </svg>
          </div>
          <div class="header-text">
            <h2 class="form-title">开始创作</h2>
            <p class="form-subtitle">描述你心中的画面，AI 将为你呈现</p>
          </div>
        </div>

        <TextArea
          v-model="input"
          label="图片描述"
          placeholder="例如：一只橘猫在窗台上晒太阳，印象派风格..."
          :rows="4"
          :disabled="isLoading"
          class="text-area"
        />

        <div class="examples">
          <div class="examples-header">
            <span class="examples-label">试试这些：</span>
            <button type="button" class="refresh-btn" :disabled="suggestionsLoading" @click="fetchSuggestions" title="换一批">
              <svg :class="{ spinning: suggestionsLoading }" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <polyline points="23 4 23 10 17 10"/>
                <path d="M20.49 15a9 9 0 11-2.12-9.36L23 10"/>
              </svg>
            </button>
          </div>
          <div class="example-tags">
            <button
              v-for="(prompt, index) in examplePrompts"
              :key="index"
              type="button"
              class="example-tag"
              @click="useExample(prompt)"
            >
              {{ prompt.length > 15 ? prompt.slice(0, 15) + '...' : prompt }}
            </button>
          </div>
        </div>

        <div class="form-actions">
          <Button
            type="submit"
            size="lg"
            :disabled="!isValid"
            :loading="isLoading"
            class="submit-btn"
          >
            <template #default>
              <span class="btn-content">
                <svg class="btn-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M12 5v14m-7-7h14" />
                </svg>
                开始生成
              </span>
            </template>
          </Button>
        </div>
      </form>

      <TemplatesGallery @select="useExample" />
    </Card>
  </TransitionWrapper>
</template>

<style scoped>
.form-card {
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

.form {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-6);
}

.form-header {
  display: flex;
  align-items: center;
  gap: var(--spacing-4);
}

.icon-wrapper {
  width: 52px;
  height: 52px;
  border-radius: var(--borders-radius-md);
  background: linear-gradient(135deg, oklch(0.558 0.166 277), oklch(0.488 0.153 277));
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  box-shadow: 0 6px 20px oklch(0.558 0.166 277 / 0.3),
              inset 0 1px 0 oklch(1 0 0 / 0.15);
}

.icon {
  width: 26px;
  height: 26px;
  color: oklch(1 0 0);
}

.header-text {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-1);
}

.form-title {
  font-size: var(--typography-textStyles-h4-fontSize);
  font-weight: var(--typography-textStyles-h4-fontWeight);
  color: var(--colors-neutral-900);
  margin: 0;
}

.form-subtitle {
  font-size: var(--typography-fontSize-sm);
  color: var(--colors-neutral-500);
  margin: 0;
}

.text-area :deep(textarea) {
  min-height: 120px;
  font-size: var(--typography-fontSize-base);
  line-height: 1.7;
}

.examples {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-3);
}

.examples-header {
  display: flex;
  align-items: center;
  gap: var(--spacing-2);
}

.examples-label {
  font-size: var(--typography-fontSize-sm);
  font-weight: 500;
  color: var(--colors-neutral-600);
}

.refresh-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 28px;
  height: 28px;
  border: none;
  border-radius: 50%;
  background: var(--colors-neutral-100);
  cursor: pointer;
  transition: all var(--animation-duration-fast) var(--animation-easing-smooth);
  color: var(--colors-neutral-500);
}

.refresh-btn:hover:not(:disabled) {
  background: oklch(0.558 0.166 277 / 0.1);
  color: oklch(0.558 0.166 277);
  transform: rotate(90deg);
}

.refresh-btn:disabled {
  opacity: 0.4;
  cursor: wait;
}

.refresh-btn svg {
  width: 14px;
  height: 14px;
}

.refresh-btn .spinning {
  animation: spin 0.7s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.example-tags {
  display: flex;
  flex-wrap: wrap;
  gap: var(--spacing-2);
}

.example-tag {
  padding: var(--spacing-2) var(--spacing-3);
  border: 1px solid var(--colors-neutral-200);
  border-radius: var(--borders-radius-full);
  background: oklch(1 0 0 / 0.5);
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
  font-size: var(--typography-fontSize-sm);
  color: var(--colors-neutral-600);
  cursor: pointer;
  transition: all var(--animation-duration-fast) var(--animation-easing-smooth);
  font-family: var(--typography-fontFamily-sans);
}

.example-tag:hover {
  border-color: oklch(0.558 0.166 277);
  color: oklch(0.558 0.166 277);
  background: oklch(0.558 0.166 277 / 0.08);
  transform: translateY(-1px);
  box-shadow: 0 4px 12px oklch(0.558 0.166 277 / 0.15);
}

.example-tag:active {
  transform: scale(0.97);
}

.form-actions {
  display: flex;
  justify-content: flex-end;
  padding-top: var(--spacing-2);
}

.submit-btn {
  min-width: 160px;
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
  .form-header {
    flex-direction: column;
    text-align: center;
  }

  .header-text {
    align-items: center;
  }

  .form-actions {
    justify-content: stretch;
  }

  .submit-btn {
    width: 100%;
  }

  .example-tags {
    justify-content: center;
  }
}
</style>
