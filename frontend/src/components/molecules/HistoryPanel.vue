<script setup lang="ts">
import { computed } from 'vue'
import type { HistoryEntry } from '../../types'
import Button from '../atoms/Button.vue'

const props = defineProps<{
  history: HistoryEntry[]
  isLoading: boolean
}>()

const emit = defineEmits<{
  restore: [historyId: string]
  close: []
}>()

const actionLabels: Record<string, string> = {
  initial_generate: '首次生成',
  refinement: '迭代优化',
  inpaint: '局部重绘',
  analysis_suggestion: '建议采纳',
  style_transfer: '风格迁移',
  variant_select: '变体选择',
  history_restore: '版本恢复'
}

const actionIcons: Record<string, string> = {
  initial_generate: '🎨',
  refinement: '💬',
  inpaint: '🖌️',
  analysis_suggestion: '💡',
  style_transfer: '🎭',
  variant_select: '🔄',
  history_restore: '↩️'
}

const sortedHistory = computed(() => {
  return [...props.history].sort((a, b) =>
    new Date(b.created_at).getTime() - new Date(a.created_at).getTime()
  )
})

function formatTime(dateStr: string): string {
  const d = new Date(dateStr)
  return d.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit', second: '2-digit' })
}

function handleRestore(entry: HistoryEntry) {
  if (confirm(`确定要恢复到此版本吗？\n操作类型：${actionLabels[entry.action_type] || entry.action_type}`)) {
    emit('restore', entry.id)
  }
}
</script>

<template>
  <div class="history-overlay" @click.self="emit('close')">
    <div class="history-panel">
      <div class="panel-header">
        <h3 class="panel-title">历史版本</h3>
        <button class="close-btn" @click="emit('close')">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <line x1="18" y1="6" x2="6" y2="18" />
            <line x1="6" y1="6" x2="18" y2="18" />
          </svg>
        </button>
      </div>

      <div v-if="isLoading" class="loading-state">
        <span>加载历史记录中...</span>
      </div>

      <div v-else-if="sortedHistory.length === 0" class="empty-state">
        <span>暂无历史记录</span>
      </div>

      <div v-else class="history-list">
        <div
          v-for="entry in sortedHistory"
          :key="entry.id"
          class="history-item"
          :class="{ 'is-current': entry.is_current, 'is-failed': entry.status === 'failed' }"
        >
          <div class="item-thumbnail">
            <img
              v-if="entry.result_image_url && entry.status === 'success'"
              :src="entry.result_image_url"
              alt="History thumbnail"
              loading="lazy"
            />
            <div v-else class="thumbnail-placeholder">
              {{ entry.status === 'failed' ? '❌' : '—' }}
            </div>
          </div>

          <div class="item-info">
            <div class="item-header">
              <span class="action-icon">{{ actionIcons[entry.action_type] || '📋' }}</span>
              <span class="action-label">{{ actionLabels[entry.action_type] || entry.action_type }}</span>
              <span v-if="entry.is_current" class="current-badge">当前</span>
              <span v-if="entry.status === 'failed'" class="failed-badge">失败</span>
            </div>
            <div v-if="entry.user_instruction" class="item-instruction">
              {{ entry.user_instruction }}
            </div>
            <div v-if="entry.error_message" class="item-error">
              {{ entry.error_message }}
            </div>
            <div class="item-time">{{ formatTime(entry.created_at) }}</div>
          </div>

          <div class="item-actions">
            <Button
              v-if="entry.status === 'success' && !entry.is_current"
              variant="secondary"
              size="sm"
              @click="handleRestore(entry)"
            >
              恢复
            </Button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.history-overlay {
  position: fixed;
  inset: 0;
  z-index: 1000;
  background: oklch(0 0 0 / 0.6);
  backdrop-filter: blur(10px);
  display: flex;
  align-items: center;
  justify-content: flex-end;
}

.history-panel {
  background: oklch(1 0 0 / 0.98);
  width: 380px;
  max-width: 90vw;
  height: 100vh;
  display: flex;
  flex-direction: column;
  box-shadow: -4px 0 20px oklch(0 0 0 / 0.1);
}

.panel-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: var(--spacing-4) var(--spacing-5);
  border-bottom: 1px solid var(--colors-neutral-200);
}

.panel-title {
  font-size: var(--typography-textStyles-h4-fontSize);
  font-weight: var(--typography-textStyles-h4-fontWeight);
  color: var(--colors-neutral-900);
  margin: 0;
}

.close-btn {
  width: 32px;
  height: 32px;
  border-radius: var(--borders-radius-full);
  border: 1px solid var(--colors-neutral-200);
  background: transparent;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  color: var(--colors-neutral-500);
}

.close-btn:hover {
  background: oklch(0.558 0.166 277 / 0.08);
  color: oklch(0.558 0.166 277);
}

.close-btn svg {
  width: 16px;
  height: 16px;
}

.loading-state,
.empty-state {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--colors-neutral-400);
  font-size: var(--typography-fontSize-sm);
}

.history-list {
  flex: 1;
  overflow-y: auto;
  padding: var(--spacing-3);
}

.history-item {
  display: flex;
  gap: var(--spacing-3);
  padding: var(--spacing-3);
  border-radius: var(--borders-radius-lg);
  transition: background var(--animation-duration-fast);
  align-items: flex-start;
}

.history-item:hover {
  background: oklch(0.558 0.166 277 / 0.04);
}

.history-item.is-current {
  background: oklch(0.558 0.166 277 / 0.08);
  border: 1px solid oklch(0.558 0.166 277 / 0.2);
}

.history-item.is-failed {
  opacity: 0.7;
}

.item-thumbnail {
  width: 56px;
  height: 56px;
  border-radius: var(--borders-radius-md);
  overflow: hidden;
  flex-shrink: 0;
  background: var(--colors-neutral-100);
}

.item-thumbnail img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.thumbnail-placeholder {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
}

.item-info {
  flex: 1;
  min-width: 0;
}

.item-header {
  display: flex;
  align-items: center;
  gap: var(--spacing-1);
  margin-bottom: var(--spacing-1);
}

.action-icon {
  font-size: 14px;
}

.action-label {
  font-size: var(--typography-fontSize-sm);
  font-weight: 600;
  color: var(--colors-neutral-800);
}

.current-badge {
  font-size: 10px;
  padding: 1px 6px;
  border-radius: var(--borders-radius-full);
  background: oklch(0.558 0.166 277);
  color: white;
  font-weight: 600;
}

.failed-badge {
  font-size: 10px;
  padding: 1px 6px;
  border-radius: var(--borders-radius-full);
  background: oklch(0.55 0.2 25);
  color: white;
  font-weight: 600;
}

.item-instruction {
  font-size: var(--typography-fontSize-xs);
  color: var(--colors-neutral-600);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  margin-bottom: 2px;
}

.item-error {
  font-size: var(--typography-fontSize-xs);
  color: oklch(0.55 0.2 25);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.item-time {
  font-size: var(--typography-fontSize-xs);
  color: var(--colors-neutral-400);
}

.item-actions {
  flex-shrink: 0;
  display: flex;
  align-items: center;
}

@media (prefers-color-scheme: dark) {
  .history-panel {
    background: oklch(0.15 0 0 / 0.98);
  }

  .panel-header {
    border-color: oklch(0.3 0 0);
  }

  .panel-title {
    color: oklch(0.9 0 0);
  }

  .history-item.is-current {
    background: oklch(0.558 0.166 277 / 0.12);
    border-color: oklch(0.558 0.166 277 / 0.3);
  }

  .action-label {
    color: oklch(0.85 0 0);
  }
}
</style>
