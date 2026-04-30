import { describe, it, expect, beforeEach, vi } from 'vitest'
import { historyService } from '../history'

// Mock localStorage
const localStorageMock = (() => {
  let store: Record<string, string> = {}
  return {
    getItem: vi.fn((key: string) => store[key] || null),
    setItem: vi.fn((key: string, value: string) => {
      store[key] = value
    }),
    removeItem: vi.fn((key: string) => {
      delete store[key]
    }),
    clear: vi.fn(() => {
      store = {}
    })
  }
})()

Object.defineProperty(window, 'localStorage', {
  value: localStorageMock
})

describe('historyService', () => {
  beforeEach(() => {
    localStorageMock.clear()
    vi.clearAllMocks()
  })

  describe('getHistory', () => {
    it('should return empty array when no history', () => {
      const history = historyService.getHistory()
      expect(history).toEqual([])
    })

    it('should return sorted history (newest first)', () => {
      const items = [
        { id: '1', prompt: 'test1', imageUrl: 'url1', timestamp: 1000, parameters: {} },
        { id: '2', prompt: 'test2', imageUrl: 'url2', timestamp: 2000, parameters: {} }
      ]
      localStorageMock.setItem('image-gen-history', JSON.stringify(items))

      const history = historyService.getHistory()
      expect(history).toHaveLength(2)
      expect(history[0].id).toBe('2')
      expect(history[1].id).toBe('1')
    })

    it('should return empty array on parse error', () => {
      localStorageMock.setItem('image-gen-history', 'invalid json')
      const history = historyService.getHistory()
      expect(history).toEqual([])
    })
  })

  describe('addItem', () => {
    it('should add item to history', () => {
      const item = {
        prompt: 'test prompt',
        imageUrl: 'http://example.com/image.jpg',
        parameters: { style: 'realistic' }
      }

      const addedItem = historyService.addItem(item)

      expect(addedItem.id).toBeDefined()
      expect(addedItem.timestamp).toBeDefined()
      expect(addedItem.prompt).toBe(item.prompt)
      expect(addedItem.imageUrl).toBe(item.imageUrl)
      expect(addedItem.parameters).toEqual(item.parameters)

      const history = historyService.getHistory()
      expect(history).toHaveLength(1)
      expect(history[0]).toEqual(addedItem)
    })

    it('should limit history to MAX_HISTORY_ITEMS', () => {
      // Add 55 items (more than MAX_HISTORY_ITEMS which is 50)
      for (let i = 0; i < 55; i++) {
        historyService.addItem({
          prompt: `test ${i}`,
          imageUrl: `url ${i}`,
          parameters: {}
        })
      }

      const history = historyService.getHistory()
      expect(history).toHaveLength(50)
      // Should have the most recent items
      expect(history[0].prompt).toBe('test 54')
    })
  })

  describe('removeItem', () => {
    it('should remove item by id', () => {
      const item1 = historyService.addItem({
        prompt: 'test1',
        imageUrl: 'url1',
        parameters: {}
      })
      const item2 = historyService.addItem({
        prompt: 'test2',
        imageUrl: 'url2',
        parameters: {}
      })

      const history = historyService.getHistory()
      expect(history).toHaveLength(2)

      // Remove the first item (item2 is newest since history is sorted newest first)
      historyService.removeItem(history[0].id)

      const updatedHistory = historyService.getHistory()
      expect(updatedHistory).toHaveLength(1)
      expect(updatedHistory[0].id).toBe(item1.id)
    })
  })

  describe('clearHistory', () => {
    it('should clear all history', () => {
      historyService.addItem({
        prompt: 'test',
        imageUrl: 'url',
        parameters: {}
      })

      expect(historyService.getHistory()).toHaveLength(1)

      historyService.clearHistory()

      expect(historyService.getHistory()).toHaveLength(0)
      expect(localStorageMock.removeItem).toHaveBeenCalledWith('image-gen-history')
    })
  })

  describe('exportHistory', () => {
    it('should export history as JSON string', () => {
      historyService.addItem({
        prompt: 'test',
        imageUrl: 'url',
        parameters: {}
      })

      const exported = historyService.exportHistory()
      const parsed = JSON.parse(exported)

      expect(Array.isArray(parsed)).toBe(true)
      expect(parsed).toHaveLength(1)
      expect(parsed[0].prompt).toBe('test')
    })
  })

  describe('toggleFavorite', () => {
    it('should toggle favorite status', () => {
      historyService.addItem({
        prompt: 'test',
        imageUrl: 'url',
        parameters: {}
      })

      const history = historyService.getHistory()
      expect(history[0].isFavorite).toBeFalsy()

      historyService.toggleFavorite(history[0].id)

      const updatedHistory = historyService.getHistory()
      expect(updatedHistory[0].isFavorite).toBe(true)

      historyService.toggleFavorite(history[0].id)

      const finalHistory = historyService.getHistory()
      expect(finalHistory[0].isFavorite).toBe(false)
    })
  })

  describe('searchHistory', () => {
    it('should filter by query', () => {
      historyService.addItem({
        prompt: 'cat in space',
        imageUrl: 'url1',
        parameters: {}
      })
      historyService.addItem({
        prompt: 'dog on beach',
        imageUrl: 'url2',
        parameters: {}
      })

      const results = historyService.searchHistory('cat')
      expect(results).toHaveLength(1)
      expect(results[0].prompt).toBe('cat in space')
    })

    it('should filter by favorites only', () => {
      historyService.addItem({
        prompt: 'test1',
        imageUrl: 'url1',
        parameters: {}
      })
      historyService.addItem({
        prompt: 'test2',
        imageUrl: 'url2',
        parameters: {}
      })

      const history = historyService.getHistory()
      historyService.toggleFavorite(history[0].id)

      const results = historyService.searchHistory('', true)
      expect(results).toHaveLength(1)
    })

    it('should combine query and favorites filter', () => {
      historyService.addItem({
        prompt: 'cat in space',
        imageUrl: 'url1',
        parameters: {}
      })
      historyService.addItem({
        prompt: 'cat on beach',
        imageUrl: 'url2',
        parameters: {}
      })

      const history = historyService.getHistory()
      historyService.toggleFavorite(history[0].id)

      const results = historyService.searchHistory('cat', true)
      expect(results).toHaveLength(1)
    })
  })
})