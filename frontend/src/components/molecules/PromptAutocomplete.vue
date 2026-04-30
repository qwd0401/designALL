<script setup lang="ts">
import { ref, computed, watch, onMounted, onUnmounted } from 'vue'
import Card from '../atoms/Card.vue'

interface Props {
  modelValue: string
  placeholder?: string
  suggestions?: string[]
  loading?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  placeholder: 'Describe the image you want to generate...',
  suggestions: () => [],
  loading: false
})

const emit = defineEmits<{
  (e: 'update:modelValue', value: string): void
  (e: 'submit'): void
  (e: 'select-suggestion', suggestion: string): void
}>()

const inputRef = ref<HTMLTextAreaElement | null>(null)
const showSuggestions = ref(false)
const selectedIndex = ref(-1)
const cursorPosition = ref(0)

const words = computed(() => {
  return props.modelValue.slice(0, cursorPosition.value).split(/\s+/)
})

const currentWord = computed(() => {
  const words = props.modelValue.slice(0, cursorPosition.value).split(/\s+/)
  return words[words.length - 1] || ''
})

const filteredSuggestions = computed(() => {
  if (!currentWord.value || currentWord.value.length < 2) {
    return props.suggestions.slice(0, 5)
  }

  const lowerQuery = currentWord.value.toLowerCase()
  return props.suggestions
    .filter(s => s.toLowerCase().includes(lowerQuery))
    .slice(0, 5)
})

function handleInput(event: Event) {
  const target = event.target as HTMLTextAreaElement
  emit('update:modelValue', target.value)
  cursorPosition.value = target.selectionStart || 0
  showSuggestions.value = filteredSuggestions.value.length > 0
  selectedIndex.value = -1
}

function handleKeydown(event: KeyboardEvent) {
  if (!showSuggestions.value) {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault()
      emit('submit')
    }
    return
  }

  switch (event.key) {
    case 'ArrowDown':
      event.preventDefault()
      selectedIndex.value = (selectedIndex.value + 1) % filteredSuggestions.value.length
      break
    case 'ArrowUp':
      event.preventDefault()
      selectedIndex.value = selectedIndex.value <= 0
        ? filteredSuggestions.value.length - 1
        : selectedIndex.value - 1
      break
    case 'Enter':
      event.preventDefault()
      if (selectedIndex.value >= 0) {
        selectSuggestion(filteredSuggestions.value[selectedIndex.value])
      } else {
        emit('submit')
      }
      break
    case 'Escape':
      showSuggestions.value = false
      selectedIndex.value = -1
      break
  }
}

function selectSuggestion(suggestion: string) {
  const beforeCursor = props.modelValue.slice(0, cursorPosition.value)
  const afterCursor = props.modelValue.slice(cursorPosition.value)

  const words = beforeCursor.split(/\s+/)
  words.pop() // Remove the current partial word
  words.push(suggestion)

  const newValue = words.join(' ') + ' ' + afterCursor
  emit('update:modelValue', newValue)
  emit('select-suggestion', suggestion)
  showSuggestions.value = false
  selectedIndex.value = -1

  // Focus back to input
  inputRef.value?.focus()
}

function handleBlur() {
  // Delay to allow click on suggestions
  setTimeout(() => {
    showSuggestions.value = false
  }, 200)
}

function handleFocus() {
  if (filteredSuggestions.value.length > 0) {
    showSuggestions.value = true
  }
}

onMounted(() => {
  if (inputRef.value) {
    inputRef.value.focus()
  }
})
</script>

<template>
  <div class="prompt-autocomplete">
    <div class="input-wrapper">
      <textarea
        ref="inputRef"
        :value="modelValue"
        :placeholder="placeholder"
        class="input"
        rows="3"
        @input="handleInput"
        @keydown="handleKeydown"
        @blur="handleBlur"
        @focus="handleFocus"
      />

      <div v-if="loading" class="loading-indicator">
        <svg class="spinner" viewBox="0 0 24 24" fill="none">
          <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4" opacity="0.25" />
          <path d="M12 2a10 10 0 0 1 10 10" stroke="currentColor" stroke-width="4" stroke-linecap="round" />
        </svg>
      </div>
    </div>

    <!-- Suggestions Dropdown -->
    <Transition name="slide-fade">
      <Card
        v-if="showSuggestions && filteredSuggestions.length > 0"
        class="suggestions-card"
        elevation="md"
        padding="sm"
      >
        <ul class="suggestions-list">
          <li
            v-for="(suggestion, index) in filteredSuggestions"
            :key="suggestion"
            class="suggestion-item"
            :class="{ selected: index === selectedIndex }"
            @mousedown.prevent="selectSuggestion(suggestion)"
          >
            <svg class="suggestion-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <circle cx="11" cy="11" r="8" />
              <line x1="21" y1="21" x2="16.65" y2="16.65" />
            </svg>
            <span class="suggestion-text">{{ suggestion }}</span>
          </li>
        </ul>
        <div class="suggestions-hint">
          <span>↑↓ 选择</span>
          <span>↵ 确认</span>
          <span>Esc 关闭</span>
        </div>
      </Card>
    </Transition>
  </div>
</template>

<style scoped>
.prompt-autocomplete {
  position: relative;
  width: 100%;
}

.input-wrapper {
  position: relative;
}

.input {
  width: 100%;
  min-height: 100px;
  padding: var(--spacing-4);
  padding-right: var(--spacing-12);
  background: oklch(1 0 0 / 0.8);
  border: 1px solid var(--colors-neutral-200);
  border-radius: var(--borders-radius-lg);
  font-size: var(--typography-fontSize-base);
  line-height: 1.6;
  color: var(--colors-neutral-900);
  resize: vertical;
  transition: all var(--animation-duration-fast);
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
}

.input:hover {
  border-color: oklch(0.558 0.166 277 / 0.4);
}

.input:focus {
  outline: none;
  border-color: oklch(0.558 0.166 277);
  box-shadow: 0 0 0 3px oklch(0.558 0.166 277 / 0.15);
}

.input::placeholder {
  color: var(--colors-neutral-400);
}

.loading-indicator {
  position: absolute;
  right: var(--spacing-4);
  top: var(--spacing-4);
  width: 20px;
  height: 20px;
  color: oklch(0.558 0.166 277);
}

.spinner {
  width: 100%;
  height: 100%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

.suggestions-card {
  position: absolute;
  top: calc(100% + var(--spacing-2));
  left: 0;
  right: 0;
  z-index: 100;
  max-height: 300px;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  background: oklch(1 0 0 / 0.95);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid var(--colors-neutral-200);
  border-radius: var(--borders-radius-lg);
  box-shadow: 0 20px 50px oklch(0 0 0 / 0.15);
}

.suggestions-list {
  list-style: none;
  margin: 0;
  padding: var(--spacing-2);
  overflow-y: auto;
  flex: 1;
}

.suggestion-item {
  display: flex;
  align-items: center;
  gap: var(--spacing-3);
  padding: var(--spacing-3);
  border-radius: var(--borders-radius-md);
  cursor: pointer;
  transition: all var(--animation-duration-fast);
  color: var(--colors-neutral-700);
}

.suggestion-item:hover,
.suggestion-item.selected {
  background: oklch(0.558 0.166 277 / 0.08);
}

.suggestion-item.selected {
  color: oklch(0.558 0.166 277);
}

.suggestion-icon {
  width: 16px;
  height: 16px;
  flex-shrink: 0;
  opacity: 0.5;
}

.suggestion-item:hover .suggestion-icon,
.suggestion-item.selected .suggestion-icon {
  opacity: 1;
}

.suggestion-text {
  font-size: var(--typography-fontSize-sm);
  flex: 1;
}

.suggestions-hint {
  display: flex;
  justify-content: center;
  gap: var(--spacing-4);
  padding: var(--spacing-2);
  border-top: 1px solid var(--colors-neutral-200);
  font-size: var(--typography-fontSize-xs);
  color: var(--colors-neutral-500);
}

.slide-fade-enter-active,
.slide-fade-leave-active {
  transition: all var(--animation-duration-fast) ease;
}

.slide-fade-enter-from,
.slide-fade-leave-to {
  opacity: 0;
  transform: translateY(-10px);
}

@media (max-width: 640px) {
  .input {
    min-height: 80px;
    font-size: var(--typography-fontSize-sm);
  }

  .suggestions-card {
    max-height: 250px;
  }

  .suggestion-item {
    padding: var(--spacing-2);
  }
}
</style>