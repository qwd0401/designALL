<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import Button from '../atoms/Button.vue'
import Card from '../atoms/Card.vue'
import Badge from '../atoms/Badge.vue'
import TransitionWrapper from '../atoms/TransitionWrapper.vue'
import type { ClarificationQuestion } from '../../types'

const props = defineProps<{
  questions: ClarificationQuestion[]
  isLoading: boolean
}>()

const emit = defineEmits<{
  submit: [answers: Record<string, string>]
  retry: [answers: Record<string, string>]
}>()

const answers = ref<Record<string, string>>({})
const currentStep = ref(0)
const manualInput = ref('')

const allAnswered = computed(() => {
  // Questions with options must be answered; free-text questions are optional
  return props.questions
    .filter(q => q.options?.length)
    .every(q => answers.value[q.dimension])
})

// Reset manual input when step changes
watch(currentStep, () => {
  const dim = props.questions[currentStep.value]?.dimension
  const currentAnswer = answers.value[dim]
  const isOptionAnswer = currentAnswer && props.questions[currentStep.value]?.options?.includes(currentAnswer)
  manualInput.value = isOptionAnswer ? '' : (currentAnswer || '')
})

function onManualInput() {
  if (manualInput.value.trim()) {
    answers.value[currentQuestion.value.dimension] = manualInput.value.trim()
  } else {
    delete answers.value[currentQuestion.value.dimension]
  }
}

function handleManualSubmit() {
  if (!manualInput.value.trim()) return
  answers.value[currentQuestion.value.dimension] = manualInput.value.trim()
  if (currentStep.value < props.questions.length - 1) {
    setTimeout(() => {
      currentStep.value++
    }, 300)
  }
}

const progress = computed(() => {
  const answered = props.questions.filter(q => answers.value[q.dimension]).length
  return Math.round((answered / props.questions.length) * 100)
})

const currentQuestion = computed(() => props.questions[currentStep.value])

function handleSelect(value: string) {
  answers.value[currentQuestion.value.dimension] = value
  manualInput.value = ''

  if (currentStep.value < props.questions.length - 1) {
    setTimeout(() => {
      currentStep.value++
    }, 300)
  }
}

function handleSubmit() {
  if (!allAnswered.value || props.isLoading) return
  const filled: Record<string, string> = {}
  for (const [k, v] of Object.entries(answers.value)) {
    if (v?.trim()) filled[k] = v.trim()
  }
  emit('submit', filled)
}

function goToStep(index: number) {
  currentStep.value = index
}
</script>

<template>
  <TransitionWrapper name="slide-up" appear>
    <Card glass elevation="lg" padding="xl" class="form-card">
      <form class="form" @submit.prevent="handleSubmit">
        <div class="form-header">
          <div class="icon-wrapper">
            <svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <circle cx="12" cy="12" r="10" />
              <path d="M9.09 9a3 3 0 015.83 1c0 2-3 3-3 3" />
              <line x1="12" y1="17" x2="12.01" y2="17" />
            </svg>
          </div>
          <div class="header-text">
            <h2 class="form-title">确认一些细节</h2>
            <p class="form-subtitle">帮助我们更好地理解你的需求</p>
          </div>
        </div>

        <div class="progress-section">
          <div class="progress-header">
            <Badge variant="primary" size="sm">问题 {{ currentStep + 1 }}/{{ questions.length }}</Badge>
            <span class="progress-text">{{ progress }}% 完成</span>
          </div>
          <div class="progress-bar">
            <div class="progress-fill" :style="{ width: `${progress}%` }" />
          </div>
        </div>

        <div class="questions-container">
          <TransitionWrapper name="slide-right" mode="out-in">
            <div :key="currentStep" class="question-step">
              <div class="question-header">
                <h3 class="question-text">{{ currentQuestion.question }}</h3>
                <Badge v-if="currentQuestion.source === 'pool'" variant="success" size="sm">推荐</Badge>
              </div>

              <div v-if="currentQuestion.options?.length" class="options">
                <button
                  v-for="option in currentQuestion.options"
                  :key="option"
                  type="button"
                  class="option-btn"
                  :class="{ selected: answers[currentQuestion.dimension] === option }"
                  @click="handleSelect(option)"
                >
                  <span class="option-indicator">
                    <svg v-if="answers[currentQuestion.dimension] === option" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3">
                      <polyline points="20 6 9 17 4 12" />
                    </svg>
                  </span>
                  <span class="option-text">{{ option }}</span>
                </button>
              </div>

              <div class="free-input-section">
                <textarea
                  v-model="manualInput"
                  class="free-input-field"
                  :placeholder="currentQuestion.options?.length ? '都不满意？手动描述你想要的效果...' : '描述你想要的效果，如：金色阳光穿过森林、柔和光晕效果...'"
                  rows="3"
                  @input="onManualInput"
                  @keyup.ctrl.enter="handleManualSubmit"
                />
                <Button
                  type="button"
                  variant="primary"
                  size="sm"
                  :disabled="!manualInput.trim()"
                  class="free-input-submit"
                  @click="handleManualSubmit"
                >
                  确认
                </Button>
              </div>
            </div>
          </TransitionWrapper>
        </div>

        <div class="step-dots">
          <button
            v-for="(_, index) in questions"
            :key="index"
            type="button"
            class="step-dot-btn"
            :class="{
              active: currentStep === index,
              completed: answers[questions[index].dimension]
            }"
            @click="goToStep(index)"
          >
            <span class="dot" />
          </button>
        </div>

        <div class="form-actions">
          <Button
            type="button"
            variant="secondary"
            size="md"
            :disabled="isLoading"
            class="retry-btn"
            @click="emit('retry', { ...answers })"
          >
            <span class="btn-content">
              <svg class="btn-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <polyline points="23 4 23 10 17 10" />
                <path d="M20.49 15a9 9 0 11-2.12-9.36L23 10" />
              </svg>
              重新尝试
            </span>
          </Button>
          <Button
            type="submit"
            size="lg"
            :disabled="!allAnswered"
            :loading="isLoading"
            class="submit-btn"
          >
            <template #default>
              <span class="btn-content">
                <svg class="btn-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <polyline points="20 6 9 17 4 12" />
                </svg>
                确认提交
              </span>
            </template>
          </Button>
        </div>
      </form>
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

.progress-section {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-3);
  padding: var(--spacing-4);
  background: oklch(0.558 0.166 277 / 0.04);
  border-radius: var(--borders-radius-md);
  border: 1px solid oklch(0.558 0.166 277 / 0.08);
}

.progress-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.progress-text {
  font-size: var(--typography-fontSize-sm);
  font-weight: 600;
  color: oklch(0.558 0.166 277);
}

.progress-bar {
  height: 6px;
  background: var(--colors-neutral-200);
  border-radius: 3px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, oklch(0.558 0.166 277), oklch(0.488 0.153 277));
  border-radius: 3px;
  transition: width var(--animation-duration-slow) var(--animation-easing-smooth);
  box-shadow: 0 0 8px oklch(0.558 0.166 277 / 0.3);
}

.questions-container {
  min-height: 200px;
}

.question-step {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-4);
}

.question-header {
  display: flex;
  align-items: center;
  gap: var(--spacing-2);
}

.question-text {
  font-size: var(--typography-textStyles-h5-fontSize);
  font-weight: var(--typography-textStyles-h5-fontWeight);
  color: var(--colors-neutral-900);
  margin: 0;
  line-height: 1.5;
}

.options {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: var(--spacing-2);
}

.option-btn {
  display: flex;
  align-items: center;
  gap: var(--spacing-2);
  padding: var(--spacing-3) var(--spacing-4);
  border: 2px solid var(--colors-neutral-200);
  border-radius: var(--borders-radius-md);
  background: oklch(1 0 0 / 0.5);
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
  cursor: pointer;
  transition: all var(--animation-duration-fast) var(--animation-easing-smooth);
  text-align: left;
  font-family: var(--typography-fontFamily-sans);
}

.option-btn:hover {
  border-color: oklch(0.558 0.166 277 / 0.4);
  background: oklch(0.558 0.166 277 / 0.04);
  transform: translateY(-1px);
}

.option-btn.selected {
  border-color: oklch(0.558 0.166 277);
  background: oklch(0.558 0.166 277 / 0.08);
  box-shadow: 0 4px 16px oklch(0.558 0.166 277 / 0.15);
}

.option-indicator {
  width: 22px;
  height: 22px;
  border-radius: 50%;
  border: 2px solid var(--colors-neutral-300);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  transition: all var(--animation-duration-fast) var(--animation-easing-smooth);
}

.selected .option-indicator {
  background: oklch(0.558 0.166 277);
  border-color: oklch(0.558 0.166 277);
  box-shadow: 0 2px 8px oklch(0.558 0.166 277 / 0.3);
}

.option-indicator svg {
  width: 12px;
  height: 12px;
  color: oklch(1 0 0);
}

.option-text {
  font-size: var(--typography-fontSize-base);
  color: var(--colors-neutral-700);
  font-weight: 500;
}

.selected .option-text {
  color: oklch(0.558 0.166 277);
}

.free-input-section {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-3);
  margin-top: var(--spacing-2);
}

.free-input-field {
  width: 100%;
  padding: var(--spacing-4);
  border: 2px solid var(--colors-neutral-200);
  border-radius: var(--borders-radius-md);
  background: oklch(1 0 0 / 0.6);
  font-size: var(--typography-fontSize-base);
  color: var(--colors-neutral-700);
  outline: none;
  transition: all var(--animation-duration-fast);
  font-family: var(--typography-fontFamily-sans);
  resize: vertical;
  min-height: 80px;
}

.free-input-field:focus {
  border-color: oklch(0.558 0.166 277);
  box-shadow: 0 0 0 3px oklch(0.558 0.166 277 / 0.12);
}

.free-input-field::placeholder {
  color: var(--colors-neutral-400);
}

.free-input-submit {
  align-self: flex-end;
}

.manual-input-section {
  display: flex;
  align-items: center;
  gap: var(--spacing-2);
  margin-top: var(--spacing-2);
}

.manual-input-label {
  font-size: var(--typography-fontSize-sm);
  color: var(--colors-neutral-500);
  white-space: nowrap;
}

.manual-input-field {
  flex: 1;
  padding: var(--spacing-2) var(--spacing-3);
  border: 1px solid var(--colors-neutral-200);
  border-radius: var(--borders-radius-full);
  background: oklch(1 0 0 / 0.6);
  font-size: var(--typography-fontSize-sm);
  color: var(--colors-neutral-700);
  outline: none;
  transition: all var(--animation-duration-fast);
  font-family: var(--typography-fontFamily-sans);
}

.manual-input-field:focus {
  border-color: oklch(0.558 0.166 277);
  box-shadow: 0 0 0 2px oklch(0.558 0.166 277 / 0.15);
}

.manual-input-field::placeholder {
  color: var(--colors-neutral-400);
}

.step-dots {
  display: flex;
  justify-content: center;
  gap: var(--spacing-2);
  padding-top: var(--spacing-4);
  border-top: 1px solid var(--colors-surface-divider);
}

.step-dot-btn {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  border: none;
  background: var(--colors-neutral-300);
  cursor: pointer;
  padding: 0;
  transition: all var(--animation-duration-fast) var(--animation-easing-smooth);
}

.step-dot-btn:hover {
  background: var(--colors-neutral-400);
  transform: scale(1.3);
}

.step-dot-btn.active {
  background: oklch(0.558 0.166 277);
  transform: scale(1.4);
  box-shadow: 0 2px 8px oklch(0.558 0.166 277 / 0.4);
}

.step-dot-btn.completed {
  background: var(--colors-semantic-success-base);
}

.form-actions {
  display: flex;
  justify-content: center;
  gap: var(--spacing-3);
  padding-top: var(--spacing-4);
}

.retry-btn {
  min-width: 120px;
}

.submit-btn {
  min-width: 200px;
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

  .question-text {
    font-size: var(--typography-fontSize-lg);
  }

  .form-actions {
    justify-content: stretch;
  }

  .submit-btn {
    width: 100%;
  }
}
</style>
