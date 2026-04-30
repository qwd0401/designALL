<script setup lang="ts">
import { ref, computed } from 'vue'
import type { HistoryItem } from '../../types'
import { historyService } from '../../services/history'
import Card from '../atoms/Card.vue'
import Button from '../atoms/Button.vue'
import TransitionWrapper from '../atoms/TransitionWrapper.vue'
import LazyImage from '../atoms/LazyImage.vue'

const emit = defineEmits<{
  select: [item: HistoryItem]
  close: []
}>()

const history = ref<HistoryItem[]>([])
const showClearConfirm = ref(false)
const searchQuery = ref('')
const showFavoritesOnly = ref(false)

const filteredHistory = computed(() => {
  return historyService.searchHistory(searchQuery.value, showFavoritesOnly.value)
})

function loadHistory() {
  history.value = historyService.getHistory()
}

function toggleFavorite(id: string, event: MouseEvent) {
  event.stopPropagation()
  historyService.toggleFavorite(id)
  loadHistory()
}

function deleteItem(id: string, event: MouseEvent) {
  event.stopPropagation()
  historyService.removeItem(id)
  loadHistory()
}

function confirmClear() {
  showClearConfirm.value = true
}

function cancelClear() {
  showClearConfirm.value = false
}

function executeClear() {
  historyService.clearHistory()
  history.value = []
  showClearConfirm.value = false
}

function selectItem(item: HistoryItem) {
  emit('select', item)
}

function formatDate(timestamp: number): string {
  const date = new Date(timestamp)
  const now = new Date()
  const diff = now.getTime() - date.getTime()

  // Less than 1 minute
  if (diff < 60000) {
    return '刚刚'
  }
  // Less than 1 hour
  if (diff < 3600000) {
    return `${Math.floor(diff / 60000)} 分钟前`
  }
  // Less than 24 hours
  if (diff < 86400000) {
    return `${Math.floor(diff / 3600000)} 小时前`
  }
  // Same year
  if (date.getFullYear() === now.getFullYear()) {
    return date.toLocaleDateString('zh-CN', { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' })
  }
  // Different year
  return date.toLocaleDateString('zh-CN', { year: 'numeric', month: 'short', day: 'numeric' })
}

function truncatePrompt(prompt: string, maxLength: number = 60): string {
  if (prompt.length <= maxLength) return prompt
  return prompt.slice(0, maxLength) + '...'
}

// Load history when component mounts
loadHistory()
</script>

<template>
  <TransitionWrapper name="slide-right" appear>
    <div class="history-view">
      <Card glass elevation="lg" padding="lg" class="history-card">
        <div class="history-header">
          <div class="header-title">
            <svg class="history-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M12 2a10 10 0 100 20 10 10 0 000-20z"/>
              <path d="M12 6v6l4 2"/>
            </svg>
            <h2 class="title">生成历史</h2>
            <span v-if="history.length > 0" class="count-badge">{{ history.length }}</span>
          </div>
          <div class="header-actions">
            <button
              v-if="history.length > 0"
              class="action-btn danger"
              title="清空历史"
              @click="confirmClear"
            >
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M3 6h18M19 6v14a2 2 0 01-2 2H7a2 2 0 01-2-2V6m3 0V4a2 2 0 012-2h4a2 2 0 012 2v2"/>
              </svg>
            </button>
            <button class="action-btn" title="关闭" @click="$emit('close')">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M18 6L6 18M6 6l12 12"/>
              </svg>
            </button>
          </div>
        </div>

        <!-- Search and Filter -->
        <div v-if="history.length > 0" class="search-bar">
          <div class="search-input-wrapper">
            <svg class="search-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <circle cx="11" cy="11" r="8" />
              <line x1="21" y1="21" x2="16.65" y2="16.65" />
            </svg>
            <input
              v-model="searchQuery"
              type="text"
              class="search-input"
              placeholder="搜索历史记录..."
            />
            <button
              v-if="searchQuery"
              class="search-clear"
              @click="searchQuery = ''"
            >
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <line x1="18" y1="6" x2="6" y2="18" />
                <line x1="6" y1="6" x2="18" y2="18" />
              </svg>
            </button>
          </div>
          <button
            class="filter-btn"
            :class="{ active: showFavoritesOnly }"
            title="只看收藏"
            @click="showFavoritesOnly = !showFavoritesOnly"
          >
            <svg viewBox="0 0 24 24" :fill="showFavoritesOnly ? 'currentColor' : 'none'" stroke="currentColor" stroke-width="2">
              <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2" />
            </svg>
          </button>
        </div>

        <div v-if="history.length === 0" class="empty-state">
          <div class="empty-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
              <path d="M12 2a10 10 0 100 20 10 10 0 000-20z"/>
              <path d="M12 6v6l4 2"/>
            </svg>
          </div>
          <h3 class="empty-title">暂无历史记录</h3>
          <p class="empty-desc">开始生成图片，您的创作历史将显示在这里</p>
        </div>

        <div v-else-if="filteredHistory.length === 0" class="empty-state">
          <div class="empty-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
              <circle cx="11" cy="11" r="8" />
              <line x1="21" y1="21" x2="16.65" y2="16.65" />
            </svg>
          </div>
          <h3 class="empty-title">未找到匹配记录</h3>
          <p class="empty-desc">{{ showFavoritesOnly ? '没有收藏的记录' : '尝试其他搜索关键词' }}</p>
        </div>

        <div v-else class="history-list">
          <TransitionWrapper
            v-for="item in filteredHistory"
            :key="item.id"
            name="fade"
          >
            <div
              class="history-item"
              @click="selectItem(item)"
            >
              <div class="item-image">
                <LazyImage
                  :src="item.imageUrl"
                  :alt="item.prompt"
                  aspect-ratio="1"
                  object-fit="cover"
                />
                <div class="item-overlay">
                  <span class="overlay-text">点击使用</span>
                </div>
              </div>
              <div class="item-content">
                <p class="item-prompt">{{ truncatePrompt(item.prompt) }}</p>
                <div class="item-meta">
                  <span class="item-date">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                      <circle cx="12" cy="12" r="10"/>
                      <polyline points="12 6 12 12 16 14"/>
                    </svg>
                    {{ formatDate(item.timestamp) }}
                  </span>
                </div>
              </div>
              <button
                class="favorite-btn"
                :class="{ active: item.isFavorite }"
                :title="item.isFavorite ? '取消收藏' : '收藏'"
                @click="toggleFavorite(item.id, $event)"
              >
                <svg viewBox="0 0 24 24" :fill="item.isFavorite ? 'currentColor' : 'none'" stroke="currentColor" stroke-width="2">
                  <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2" />
                </svg>
              </button>
              <button
                class="delete-btn"
                title="删除此记录"
                @click="deleteItem(item.id, $event)"
              >
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M18 6L6 18M6 6l12 12"/>
                </svg>
              </button>
            </div>
          </TransitionWrapper>
        </div>

        <!-- Clear Confirmation Modal -->
        <Teleport to="body">
          <Transition name="fade">
            <div v-if="showClearConfirm" class="modal-overlay" @click.self="cancelClear">
              <div class="modal-content">
                <div class="modal-icon warning">
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <path d="M10.29 3.86L1.82 18a2 2 0 001.71 3h16.94a2 2 0 001.71-3L13.71 3.86a2 2 0 00-3.42 0z"/>
                    <line x1="12" y1="9" x2="12" y2="13"/>
                    <line x1="12" y1="17" x2="12.01" y2="17"/>
                  </svg>
                </div>
                <h3 class="modal-title">清空历史记录</h3>
                <p class="modal-desc">此操作将删除所有 {{ history.length }} 条历史记录，无法撤销。确定要继续吗？</p>
                <div class="modal-actions">
                  <Button variant="secondary" @click="cancelClear">取消</Button>
                  <Button variant="primary" class="danger" @click="executeClear">确认清空</Button>
                </div>
              </div>
            </div>
          </Transition>
        </Teleport>
      </Card>
    </div>
  </TransitionWrapper>
</template>

<style scoped>
.history-view {
  position: fixed;
  top: 0;
  right: 0;
  width: 100%;
  max-width: 420px;
  height: 100vh;
  z-index: 100;
  padding: var(--spacing-4);
}

.history-card {
  height: 100%;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.history-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-bottom: var(--spacing-4);
  border-bottom: 1px solid var(--colors-neutral-200);
  flex-shrink: 0;
}

.header-title {
  display: flex;
  align-items: center;
  gap: var(--spacing-2);
}

.history-icon {
  width: 22px;
  height: 22px;
  color: oklch(0.558 0.166 277);
}

.title {
  font-size: var(--typography-textStyles-h5-fontSize);
  font-weight: var(--typography-textStyles-h5-fontWeight);
  color: var(--colors-neutral-900);
  margin: 0;
}

.count-badge {
  font-size: var(--typography-fontSize-xs);
  font-weight: 600;
  color: oklch(1 0 0);
  background: oklch(0.558 0.166 277);
  padding: 2px 8px;
  border-radius: var(--borders-radius-full);
}

.header-actions {
  display: flex;
  gap: var(--spacing-2);
}

.action-btn {
  width: 36px;
  height: 36px;
  border-radius: var(--borders-radius-md);
  border: 1px solid var(--colors-neutral-200);
  background: oklch(1 0 0 / 0.5);
  backdrop-filter: blur(8px);
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all var(--animation-duration-fast) var(--animation-easing-smooth);
  color: var(--colors-neutral-600);
}

.action-btn:hover {
  border-color: oklch(0.558 0.166 277);
  color: oklch(0.558 0.166 277);
  background: oklch(0.558 0.166 277 / 0.08);
  transform: translateY(-1px);
}

.action-btn.danger:hover {
  border-color: var(--colors-semantic-error-base);
  color: var(--colors-semantic-error-base);
  background: oklch(0.63 0.15 25 / 0.08);
}

.action-btn svg {
  width: 18px;
  height: 18px;
}

.empty-state {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: var(--spacing-8);
  text-align: center;
}

.empty-icon {
  width: 64px;
  height: 64px;
  border-radius: var(--borders-radius-xl);
  background: oklch(0.558 0.166 277 / 0.08);
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: var(--spacing-4);
}

.empty-icon svg {
  width: 32px;
  height: 32px;
  color: oklch(0.558 0.166 277);
}

.empty-title {
  font-size: var(--typography-textStyles-h5-fontSize);
  font-weight: var(--typography-textStyles-h5-fontWeight);
  color: var(--colors-neutral-900);
  margin: 0 0 var(--spacing-2) 0;
}

.empty-desc {
  font-size: var(--typography-fontSize-sm);
  color: var(--colors-neutral-500);
  margin: 0;
  max-width: 240px;
}

.search-bar {
  display: flex;
  gap: var(--spacing-2);
  padding: var(--spacing-3) 0;
  flex-shrink: 0;
}

.search-input-wrapper {
  flex: 1;
  position: relative;
  display: flex;
  align-items: center;
}

.search-icon {
  position: absolute;
  left: var(--spacing-3);
  width: 16px;
  height: 16px;
  color: var(--colors-neutral-400);
  pointer-events: none;
}

.search-input {
  width: 100%;
  padding: var(--spacing-2) var(--spacing-3) var(--spacing-2) var(--spacing-8);
  border: 1px solid var(--colors-neutral-200);
  border-radius: var(--borders-radius-md);
  background: oklch(1 0 0 / 0.6);
  font-size: var(--typography-fontSize-sm);
  color: var(--colors-neutral-700);
  outline: none;
  transition: all var(--animation-duration-fast);
}

.search-input:focus {
  border-color: oklch(0.558 0.166 277);
  box-shadow: 0 0 0 2px oklch(0.558 0.166 277 / 0.15);
}

.search-input::placeholder {
  color: var(--colors-neutral-400);
}

.search-clear {
  position: absolute;
  right: var(--spacing-2);
  width: 24px;
  height: 24px;
  border-radius: var(--borders-radius-full);
  border: none;
  background: transparent;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  color: var(--colors-neutral-400);
  transition: all var(--animation-duration-fast);
}

.search-clear:hover {
  background: var(--colors-neutral-100);
  color: var(--colors-neutral-600);
}

.search-clear svg {
  width: 14px;
  height: 14px;
}

.filter-btn {
  width: 36px;
  height: 36px;
  border-radius: var(--borders-radius-md);
  border: 1px solid var(--colors-neutral-200);
  background: oklch(1 0 0 / 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all var(--animation-duration-fast);
  color: var(--colors-neutral-500);
  flex-shrink: 0;
}

.filter-btn:hover {
  border-color: oklch(0.558 0.166 277);
  color: oklch(0.558 0.166 277);
}

.filter-btn.active {
  background: oklch(0.558 0.166 277);
  border-color: oklch(0.558 0.166 277);
  color: white;
}

.filter-btn svg {
  width: 16px;
  height: 16px;
}

.history-list {
  flex: 1;
  overflow-y: auto;
  padding: var(--spacing-2);
  margin: 0 calc(-1 * var(--spacing-2));
  display: flex;
  flex-direction: column;
  gap: var(--spacing-3);
}

.history-list::-webkit-scrollbar {
  width: 6px;
}

.history-list::-webkit-scrollbar-track {
  background: transparent;
}

.history-list::-webkit-scrollbar-thumb {
  background: var(--colors-neutral-300);
  border-radius: var(--borders-radius-full);
}

.history-list::-webkit-scrollbar-thumb:hover {
  background: var(--colors-neutral-400);
}

.history-item {
  display: flex;
  gap: var(--spacing-3);
  padding: var(--spacing-3);
  background: oklch(1 0 0 / 0.6);
  border: 1px solid var(--colors-neutral-200);
  border-radius: var(--borders-radius-lg);
  cursor: pointer;
  transition: all var(--animation-duration-fast) var(--animation-easing-smooth);
  position: relative;
}

.history-item:hover {
  border-color: oklch(0.558 0.166 277);
  background: oklch(1 0 0 / 0.9);
  box-shadow: 0 4px 16px oklch(0.558 0.166 277 / 0.12);
  transform: translateY(-1px);
}

.item-image {
  width: 72px;
  height: 72px;
  border-radius: var(--borders-radius-md);
  overflow: hidden;
  flex-shrink: 0;
  position: relative;
  background: var(--colors-neutral-100);
}

.item-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform var(--animation-duration-slow) var(--animation-easing-smooth);
}

.history-item:hover .item-image img {
  transform: scale(1.05);
}

.item-overlay {
  position: absolute;
  inset: 0;
  background: oklch(0 0 0 / 0.4);
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 0;
  transition: opacity var(--animation-duration-fast);
}

.history-item:hover .item-overlay {
  opacity: 1;
}

.overlay-text {
  font-size: var(--typography-fontSize-xs);
  font-weight: 600;
  color: oklch(1 0 0);
  padding: var(--spacing-1) var(--spacing-2);
  background: oklch(0 0 0 / 0.5);
  border-radius: var(--borders-radius-sm);
}

.item-content {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  padding: var(--spacing-1) 0;
}

.item-prompt {
  font-size: var(--typography-fontSize-sm);
  color: var(--colors-neutral-700);
  margin: 0;
  line-height: 1.5;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.item-meta {
  display: flex;
  align-items: center;
  gap: var(--spacing-2);
}

.item-date {
  display: flex;
  align-items: center;
  gap: var(--spacing-1);
  font-size: var(--typography-fontSize-xs);
  color: var(--colors-neutral-400);
}

.item-date svg {
  width: 12px;
  height: 12px;
}

.favorite-btn {
  width: 28px;
  height: 28px;
  border-radius: var(--borders-radius-md);
  border: none;
  background: transparent;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  color: var(--colors-neutral-400);
  transition: all var(--animation-duration-fast);
  opacity: 0;
  position: absolute;
  top: var(--spacing-2);
  right: calc(var(--spacing-2) + 32px);
}

.history-item:hover .favorite-btn {
  opacity: 1;
}

.favorite-btn:hover {
  color: oklch(0.75 0.15 85);
}

.favorite-btn.active {
  color: oklch(0.75 0.15 85);
  opacity: 1;
}

.favorite-btn svg {
  width: 14px;
  height: 14px;
}

.delete-btn {
  width: 28px;
  height: 28px;
  border-radius: var(--borders-radius-md);
  border: none;
  background: transparent;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  color: var(--colors-neutral-400);
  transition: all var(--animation-duration-fast);
  opacity: 0;
  position: absolute;
  top: var(--spacing-2);
  right: var(--spacing-2);
}

.history-item:hover .delete-btn {
  opacity: 1;
}

.delete-btn:hover {
  background: var(--colors-semantic-error-light);
  color: var(--colors-semantic-error-base);
}

.delete-btn svg {
  width: 14px;
  height: 14px;
}

/* Modal Styles */
.modal-overlay {
  position: fixed;
  inset: 0;
  z-index: 9999;
  background: oklch(0 0 0 / 0.5);
  backdrop-filter: blur(8px);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: var(--spacing-4);
}

.modal-content {
  background: oklch(1 0 0);
  border-radius: var(--borders-radius-xl);
  padding: var(--spacing-6);
  max-width: 400px;
  width: 100%;
  text-align: center;
  box-shadow: 0 24px 80px oklch(0 0 0 / 0.2);
}

.modal-icon {
  width: 56px;
  height: 56px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto var(--spacing-4);
}

.modal-icon.warning {
  background: oklch(0.94 0.05 85);
  color: var(--colors-semantic-warning-base);
}

.modal-icon svg {
  width: 28px;
  height: 28px;
}

.modal-title {
  font-size: var(--typography-textStyles-h5-fontSize);
  font-weight: var(--typography-textStyles-h5-fontWeight);
  color: var(--colors-neutral-900);
  margin: 0 0 var(--spacing-2) 0;
}

.modal-desc {
  font-size: var(--typography-fontSize-sm);
  color: var(--colors-neutral-500);
  margin: 0 0 var(--spacing-6) 0;
  line-height: 1.6;
}

.modal-actions {
  display: flex;
  gap: var(--spacing-3);
  justify-content: center;
}

.modal-actions :deep(.btn.danger) {
  background: var(--colors-semantic-error-base);
  border-color: var(--colors-semantic-error-base);
}

.modal-actions :deep(.btn.danger:hover) {
  background: var(--colors-semantic-error-dark);
  border-color: var(--colors-semantic-error-dark);
}

/* Slide animation */
.slide-right-enter-active,
.slide-right-leave-active {
  transition: transform var(--animation-duration-slow) var(--animation-easing-smooth),
              opacity var(--animation-duration-slow);
}

.slide-right-enter-from,
.slide-right-leave-to {
  transform: translateX(30px);
  opacity: 0;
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
  .history-view {
    max-width: 100%;
    padding: var(--spacing-2);
  }

  .history-card {
    border-radius: var(--borders-radius-lg);
  }

  .item-image {
    width: 60px;
    height: 60px;
  }

  .delete-btn {
    opacity: 1;
    position: static;
    align-self: flex-start;
  }

  .favorite-btn {
    opacity: 1;
    position: static;
    align-self: flex-start;
  }
}
</style>