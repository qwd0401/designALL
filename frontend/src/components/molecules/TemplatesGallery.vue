<script setup lang="ts">
import { ref, onMounted } from 'vue'
import Card from '../atoms/Card.vue'
import type { Template } from '../../types'
import { api } from '../../services/api'

const emit = defineEmits<{
  select: [prompt: string]
}>()

const templates = ref<Template[]>([])
const isLoading = ref(false)
const error = ref<string | null>(null)

onMounted(async () => {
  await fetchTemplates()
})

async function fetchTemplates() {
  isLoading.value = true
  error.value = null
  try {
    const response = await api.getTemplates()
    templates.value = response.templates
  } catch (e) {
    error.value = '加载模板失败'
    console.error('Failed to load templates:', e)
  } finally {
    isLoading.value = false
  }
}

function handleSelect(template: Template) {
  emit('select', template.prompt)
}
</script>

<template>
  <div class="templates-gallery">
    <div class="gallery-header">
      <div class="header-icon">🎯</div>
      <div class="header-text">
        <h3 class="title">选择模板快速开始</h3>
        <p class="subtitle">从常用场景中选择，快速生成精美图片</p>
      </div>
    </div>

    <div v-if="isLoading" class="loading-state">
      <div class="loading-spinner"></div>
      <span>加载模板中...</span>
    </div>

    <div v-else-if="error" class="error-state">
      <span class="error-icon">⚠️</span>
      <span>{{ error }}</span>
      <button class="retry-btn" @click="fetchTemplates">重试</button>
    </div>

    <div v-else class="templates-grid">
      <Card
        v-for="template in templates"
        :key="template.id"
        glass
        hover
        class="template-card"
        @click="handleSelect(template)"
      >
        <div class="template-content">
          <div class="template-icon">{{ template.icon }}</div>
          <div class="template-info">
            <h4 class="template-title">{{ template.title }}</h4>
            <p class="template-description">{{ template.description }}</p>
          </div>
        </div>
        <div class="template-arrow">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M5 12h14M12 5l7 7-7 7" />
          </svg>
        </div>
      </Card>
    </div>
  </div>
</template>

<style scoped>
.templates-gallery {
  margin-top: var(--spacing-6);
}

.gallery-header {
  display: flex;
  align-items: center;
  gap: var(--spacing-3);
  margin-bottom: var(--spacing-5);
  padding: 0 var(--spacing-1);
}

.header-icon {
  width: 40px;
  height: 40px;
  border-radius: var(--borders-radius-md);
  background: linear-gradient(135deg, oklch(0.558 0.166 277), oklch(0.685 0.196 330));
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
  flex-shrink: 0;
}

.header-text {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-1);
}

.title {
  font-size: var(--typography-fontSize-lg);
  font-weight: 600;
  color: var(--colors-surface-foreground);
  margin: 0;
}

.subtitle {
  font-size: var(--typography-fontSize-sm);
  color: var(--colors-neutral-500);
  margin: 0;
}

.loading-state,
.error-state {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--spacing-3);
  padding: var(--spacing-8);
  color: var(--colors-neutral-500);
  font-size: var(--typography-fontSize-sm);
}

.loading-spinner {
  width: 20px;
  height: 20px;
  border: 2px solid var(--colors-neutral-200);
  border-top-color: oklch(0.558 0.166 277);
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.error-icon {
  font-size: 18px;
}

.retry-btn {
  padding: var(--spacing-1) var(--spacing-3);
  border: 1px solid var(--colors-neutral-300);
  border-radius: var(--borders-radius-md);
  background: var(--colors-surface-background);
  color: var(--colors-neutral-600);
  font-size: var(--typography-fontSize-sm);
  cursor: pointer;
  transition: all var(--animation-duration-fast);
}

.retry-btn:hover {
  border-color: oklch(0.558 0.166 277);
  color: oklch(0.558 0.166 277);
  background: oklch(0.558 0.166 277 / 0.08);
}

.templates-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: var(--spacing-3);
}

.template-card {
  cursor: pointer;
  transition: all var(--animation-duration-fast) var(--animation-easing-smooth);
}

.template-card:hover {
  transform: translateY(-2px);
}

.template-content {
  display: flex;
  align-items: flex-start;
  gap: var(--spacing-3);
}

.template-icon {
  width: 44px;
  height: 44px;
  border-radius: var(--borders-radius-md);
  background: linear-gradient(135deg, oklch(0.558 0.166 277 / 0.15), oklch(0.685 0.196 330 / 0.1));
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 22px;
  flex-shrink: 0;
}

.template-info {
  flex: 1;
  min-width: 0;
}

.template-title {
  font-size: var(--typography-fontSize-sm);
  font-weight: 600;
  color: var(--colors-surface-foreground);
  margin: 0 0 var(--spacing-1) 0;
}

.template-description {
  font-size: var(--typography-fontSize-xs);
  color: var(--colors-neutral-500);
  margin: 0;
  line-height: 1.4;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.template-arrow {
  width: 20px;
  height: 20px;
  color: var(--colors-neutral-400);
  flex-shrink: 0;
  margin-left: var(--spacing-2);
  opacity: 0;
  transform: translateX(-4px);
  transition: all var(--animation-duration-fast);
}

.template-card:hover .template-arrow {
  opacity: 1;
  transform: translateX(0);
  color: oklch(0.558 0.166 277);
}

@media (max-width: 640px) {
  .templates-grid {
    grid-template-columns: 1fr;
  }

  .template-card {
    padding: var(--spacing-3);
  }

  .template-icon {
    width: 40px;
    height: 40px;
    font-size: 20px;
  }

  .template-arrow {
    display: none;
  }
}
</style>