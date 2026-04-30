import type { HistoryItem } from '../types'

const STORAGE_KEY = 'image-gen-history'
const MAX_HISTORY_ITEMS = 50

export const historyService = {
  getHistory(): HistoryItem[] {
    try {
      const data = localStorage.getItem(STORAGE_KEY)
      if (!data) return []
      const parsed = JSON.parse(data) as HistoryItem[]
      return parsed.sort((a, b) => b.timestamp - a.timestamp)
    } catch {
      return []
    }
  },

  addItem(item: Omit<HistoryItem, 'id' | 'timestamp'>): HistoryItem {
    const newItem: HistoryItem = {
      ...item,
      id: `${Date.now()}-${Math.random().toString(36).substr(2, 9)}`,
      timestamp: Date.now()
    }

    const history = this.getHistory()
    const updatedHistory = [newItem, ...history].slice(0, MAX_HISTORY_ITEMS)

    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(updatedHistory))
    } catch {
      // Ignore storage errors
    }

    return newItem
  },

  removeItem(id: string): void {
    const history = this.getHistory()
    const updatedHistory = history.filter(item => item.id !== id)
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(updatedHistory))
    } catch {
      // Ignore storage errors
    }
  },

  clearHistory(): void {
    try {
      localStorage.removeItem(STORAGE_KEY)
    } catch {
      // Ignore storage errors
    }
  },

  exportHistory(): string {
    const history = this.getHistory()
    return JSON.stringify(history, null, 2)
  },

  toggleFavorite(id: string): void {
    const history = this.getHistory()
    const updatedHistory = history.map(item =>
      item.id === id ? { ...item, isFavorite: !item.isFavorite } : item
    )
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(updatedHistory))
    } catch {
      // Ignore storage errors
    }
  },

  searchHistory(query: string, favoritesOnly: boolean = false): HistoryItem[] {
    const history = this.getHistory()
    let filtered = history
    if (favoritesOnly) {
      filtered = filtered.filter(item => item.isFavorite)
    }
    if (query.trim()) {
      const lower = query.toLowerCase()
      filtered = filtered.filter(item => item.prompt.toLowerCase().includes(lower))
    }
    return filtered
  }
}
