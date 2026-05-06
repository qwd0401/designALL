<script setup lang="ts">
import { ref, computed } from 'vue'
import Button from '../atoms/Button.vue'
import Card from '../atoms/Card.vue'
import PromptAutocomplete from './PromptAutocomplete.vue'
import TransitionWrapper from '../atoms/TransitionWrapper.vue'
import TemplatesGallery from './TemplatesGallery.vue'
import { api } from '../../services/api'
import { useSettings } from '../../services/settings'

const props = defineProps<{
  isLoading: boolean
}>()

const emit = defineEmits<{
  submit: [text: string, negativePrompt?: string, enableClarification?: boolean, imageSize?: string, quality?: string, batchCount?: number]
}>()

const input = ref('')
const negativePrompt = ref('')
const showAdvanced = ref(true)
const batchCount = ref(2)
const enableClarification = ref(false)
const imageSize = ref('1792x1024')
const quality = ref('high')
const { settings, setCustomStyle, toggleCustomStyle } = useSettings()

const defaultPrompts = [
  '一只橘猫在窗台上晒太阳，印象派风格',
  '未来城市的夜景，赛博朋克风格',
  '一片樱花树林，新海诚动漫风格',
  '一只可爱的柯基犬，穿着宇航服在月球上'
]

const examplePrompts = ref<string[]>(defaultPrompts)
const suggestionsLoading = ref(false)
const enhanceLoading = ref(false)
const enhancedSuggestions = ref<string[]>([])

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
  emit('submit', input.value.trim(), negativePrompt.value.trim() || undefined, enableClarification.value, imageSize.value, quality.value, batchCount.value)
}

function useExample(prompt: string) {
  input.value = prompt
}

async function handleEnhance() {
  if (!isValid.value || enhanceLoading.value) return
  enhanceLoading.value = true
  enhancedSuggestions.value = []
  try {
    const result = await api.enhancePrompt(input.value.trim())
    input.value = result.enhanced
    if (result.suggestions?.length) {
      enhancedSuggestions.value = result.suggestions
    }
  } catch {
    // Keep original text on error
  } finally {
    enhanceLoading.value = false
  }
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

        <div class="input-section">
          <label class="input-label">图片描述</label>
          <PromptAutocomplete
            v-model="input"
            :suggestions="examplePrompts"
            :loading="isLoading"
            placeholder="例如：一只橘猫在窗台上晒太阳，印象派风格..."
            @submit="handleSubmit"
          />
        </div>

        <div v-if="isValid" class="enhance-section">
          <button
            type="button"
            class="enhance-btn"
            :disabled="enhanceLoading"
            @click="handleEnhance"
          >
            <svg v-if="!enhanceLoading" class="enhance-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M12 2L15.09 8.26L22 9.27L17 14.14L18.18 21.02L12 17.77L5.82 21.02L7 14.14L2 9.27L8.91 8.26L12 2Z" />
            </svg>
            <svg v-else class="enhance-icon spinning" viewBox="0 0 24 24" fill="none">
              <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4" opacity="0.25" />
              <path d="M12 2a10 10 0 0 1 10 10" stroke="currentColor" stroke-width="4" stroke-linecap="round" />
            </svg>
            {{ enhanceLoading ? '优化中...' : 'AI 优化提示词' }}
          </button>
        </div>

        <!-- Clarification Toggle -->
        <div class="clarification-toggle">
          <div class="clarification-header">
            <label class="option-label">
              启用澄清
              <span class="option-hint">生成前让 AI 询问细节以优化效果</span>
            </label>
            <button
              type="button"
              class="toggle-switch"
              :class="{ active: enableClarification }"
              @click="enableClarification = !enableClarification"
            >
              <span class="toggle-thumb" />
            </button>
          </div>
        </div>

        <!-- Advanced Options -->
        <div class="advanced-toggle">
          <button
            type="button"
            class="advanced-toggle-btn"
            @click="showAdvanced = !showAdvanced"
          >
            <svg
              class="toggle-icon"
              :class="{ rotated: showAdvanced }"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              stroke-width="2"
            >
              <polyline points="6 9 12 15 18 9" />
            </svg>
            高级选项
          </button>
        </div>

        <TransitionWrapper v-if="showAdvanced" name="slide-up">
          <div class="advanced-options">
            <div class="option-group">
              <label class="option-label">图片尺寸</label>
              <div class="size-options">
                <button
                  v-for="opt in [
                    { value: '1792x1024', label: '16:9 横版' },
                    { value: '1024x1024', label: '1:1 正方形' },
                    { value: '1024x1792', label: '9:16 竖版' }
                  ]"
                  :key="opt.value"
                  type="button"
                  class="size-btn"
                  :class="{ selected: imageSize === opt.value }"
                  @click="imageSize = opt.value"
                >
                  {{ opt.label }}
                </button>
              </div>
            </div>

            <div class="option-group">
              <label class="option-label">生成质量</label>
              <div class="size-options">
                <button
                  v-for="opt in [
                    { value: 'high', label: '高' },
                    { value: 'auto', label: '自动' },
                    { value: 'medium', label: '中' },
                    { value: 'low', label: '低' }
                  ]"
                  :key="opt.value"
                  type="button"
                  class="size-btn"
                  :class="{ selected: quality === opt.value }"
                  @click="quality = opt.value"
                >
                  {{ opt.label }}
                </button>
              </div>
            </div>

            <div class="option-group">
              <label class="option-label">生成数量</label>
              <div class="size-options">
                <button
                  v-for="count in [1, 2, 4]"
                  :key="count"
                  type="button"
                  class="size-btn"
                  :class="{ selected: batchCount === count }"
                  @click="batchCount = count"
                >
                  {{ count }} 张
                </button>
              </div>
            </div>

            <div class="option-group">
              <label class="option-label">
                反向提示词
                <span class="option-hint">描述不想在图片中出现的元素</span>
              </label>
              <textarea
                v-model="negativePrompt"
                class="negative-input"
                placeholder="例如：模糊, 低质量, 水印, 文字, 变形..."
                rows="2"
              />
            </div>

            <div class="option-group">
              <div class="style-prefix-header">
                <label class="option-label">
                  自定义风格前缀
                  <span class="option-hint">自动添加到每次提示词前面</span>
                </label>
                <button
                  class="toggle-switch"
                  :class="{ active: settings.customStyleEnabled }"
                  @click="toggleCustomStyle(!settings.customStyleEnabled)"
                >
                  <span class="toggle-thumb" />
                </button>
              </div>
              <input
                :value="settings.customStylePrefix"
                type="text"
                class="style-prefix-input"
                placeholder="例如：masterpiece, best quality, highly detailed"
                @input="setCustomStyle(($event.target as HTMLInputElement).value)"
              />
            </div>
          </div>
        </TransitionWrapper>

        <div v-if="enhancedSuggestions.length" class="enhanced-suggestions">
          <span class="suggestions-label">AI 建议：</span>
          <div class="suggestion-chips">
            <button
              v-for="(suggestion, index) in enhancedSuggestions"
              :key="index"
              type="button"
              class="suggestion-chip"
              @click="input = suggestion"
            >
              {{ suggestion.length > 20 ? suggestion.slice(0, 20) + '...' : suggestion }}
            </button>
          </div>
        </div>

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

.input-section {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-2);
}

.input-label {
  font-size: var(--typography-fontSize-sm);
  font-weight: 600;
  color: var(--colors-neutral-700);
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

.enhance-section {
  display: flex;
  justify-content: flex-start;
}

.advanced-toggle {
  display: flex;
}

.advanced-toggle-btn {
  display: flex;
  align-items: center;
  gap: var(--spacing-2);
  padding: 0;
  border: none;
  background: transparent;
  color: var(--colors-neutral-500);
  font-size: var(--typography-fontSize-sm);
  cursor: pointer;
  transition: color var(--animation-duration-fast);
  font-family: var(--typography-fontFamily-sans);
}

.advanced-toggle-btn:hover {
  color: oklch(0.558 0.166 277);
}

.toggle-icon {
  width: 16px;
  height: 16px;
  transition: transform var(--animation-duration-fast);
}

.toggle-icon.rotated {
  transform: rotate(180deg);
}

.advanced-options {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-4);
  padding: var(--spacing-4);
  background: oklch(0.558 0.166 277 / 0.03);
  border: 1px solid oklch(0.558 0.166 277 / 0.08);
  border-radius: var(--borders-radius-lg);
}

.clarification-toggle {
  padding: var(--spacing-3) var(--spacing-4);
  background: oklch(0.558 0.166 277 / 0.03);
  border: 1px solid oklch(0.558 0.166 277 / 0.08);
  border-radius: var(--borders-radius-lg);
}

.clarification-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.size-options {
  display: flex;
  gap: var(--spacing-2);
  flex-wrap: wrap;
}

.size-btn {
  padding: var(--spacing-2) var(--spacing-3);
  border: 1px solid var(--colors-neutral-200);
  border-radius: var(--borders-radius-md);
  background: oklch(1 0 0 / 0.5);
  font-size: var(--typography-fontSize-sm);
  color: var(--colors-neutral-600);
  cursor: pointer;
  transition: all var(--animation-duration-fast);
  font-family: var(--typography-fontFamily-sans);
}

.size-btn:hover {
  border-color: oklch(0.558 0.166 277 / 0.4);
  color: oklch(0.558 0.166 277);
}

.size-btn.selected {
  border-color: oklch(0.558 0.166 277);
  background: oklch(0.558 0.166 277 / 0.08);
  color: oklch(0.558 0.166 277);
  font-weight: 600;
}

.option-group {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-2);
}

.option-label {
  font-size: var(--typography-fontSize-sm);
  font-weight: 600;
  color: var(--colors-neutral-700);
  display: flex;
  align-items: baseline;
  gap: var(--spacing-2);
}

.option-hint {
  font-size: var(--typography-fontSize-xs);
  font-weight: 400;
  color: var(--colors-neutral-400);
}

.negative-input {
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
}

.negative-input:focus {
  border-color: oklch(0.558 0.166 277);
  box-shadow: 0 0 0 2px oklch(0.558 0.166 277 / 0.15);
}

.negative-input::placeholder {
  color: var(--colors-neutral-400);
}

.slide-up-enter-active,
.slide-up-leave-active {
  transition: all var(--animation-duration-fast) ease;
}

.slide-up-enter-from,
.slide-up-leave-to {
  opacity: 0;
  transform: translateY(-8px);
}

.style-prefix-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.toggle-switch {
  width: 44px;
  height: 24px;
  border-radius: 12px;
  border: none;
  background: var(--colors-neutral-300);
  cursor: pointer;
  position: relative;
  transition: background var(--animation-duration-fast);
  padding: 0;
}

.toggle-switch.active {
  background: oklch(0.558 0.166 277);
}

.toggle-thumb {
  position: absolute;
  top: 2px;
  left: 2px;
  width: 20px;
  height: 20px;
  border-radius: 50%;
  background: white;
  transition: transform var(--animation-duration-fast);
  box-shadow: 0 1px 3px oklch(0 0 0 / 0.2);
}

.toggle-switch.active .toggle-thumb {
  transform: translateX(20px);
}

.style-prefix-input {
  width: 100%;
  padding: var(--spacing-3);
  border: 1px solid var(--colors-neutral-200);
  border-radius: var(--borders-radius-md);
  background: oklch(1 0 0 / 0.6);
  font-size: var(--typography-fontSize-sm);
  color: var(--colors-neutral-700);
  outline: none;
  transition: all var(--animation-duration-fast);
  font-family: var(--typography-fontFamily-sans);
  box-sizing: border-box;
}

.style-prefix-input:focus {
  border-color: oklch(0.558 0.166 277);
  box-shadow: 0 0 0 2px oklch(0.558 0.166 277 / 0.15);
}

.style-prefix-input::placeholder {
  color: var(--colors-neutral-400);
}

.enhance-btn {
  display: flex;
  align-items: center;
  gap: var(--spacing-2);
  padding: var(--spacing-2) var(--spacing-4);
  border: 1px solid oklch(0.558 0.166 277 / 0.3);
  border-radius: var(--borders-radius-full);
  background: oklch(0.558 0.166 277 / 0.06);
  color: oklch(0.558 0.166 277);
  font-size: var(--typography-fontSize-sm);
  font-weight: 500;
  cursor: pointer;
  transition: all var(--animation-duration-fast) var(--animation-easing-smooth);
  font-family: var(--typography-fontFamily-sans);
}

.enhance-btn:hover:not(:disabled) {
  background: oklch(0.558 0.166 277 / 0.12);
  border-color: oklch(0.558 0.166 277 / 0.5);
  box-shadow: 0 2px 8px oklch(0.558 0.166 277 / 0.15);
}

.enhance-btn:disabled {
  opacity: 0.6;
  cursor: wait;
}

.enhance-icon {
  width: 16px;
  height: 16px;
}

.enhance-icon.spinning {
  animation: spin 0.7s linear infinite;
}

.enhanced-suggestions {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-2);
}

.suggestions-label {
  font-size: var(--typography-fontSize-xs);
  color: var(--colors-neutral-500);
  font-weight: 500;
}

.suggestion-chips {
  display: flex;
  flex-wrap: wrap;
  gap: var(--spacing-2);
}

.suggestion-chip {
  padding: var(--spacing-1) var(--spacing-3);
  border: 1px solid oklch(0.558 0.166 277 / 0.2);
  border-radius: var(--borders-radius-full);
  background: oklch(0.558 0.166 277 / 0.04);
  color: var(--colors-neutral-600);
  font-size: var(--typography-fontSize-xs);
  cursor: pointer;
  transition: all var(--animation-duration-fast);
  font-family: var(--typography-fontFamily-sans);
}

.suggestion-chip:hover {
  border-color: oklch(0.558 0.166 277);
  color: oklch(0.558 0.166 277);
  background: oklch(0.558 0.166 277 / 0.08);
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
