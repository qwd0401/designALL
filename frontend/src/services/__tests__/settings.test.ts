import { describe, it, expect, beforeEach, vi } from 'vitest'
import { nextTick } from 'vue'

// Mock localStorage before importing the module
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

// Reset modules before each test to get fresh state
beforeEach(() => {
  localStorageMock.clear()
  vi.clearAllMocks()
  vi.resetModules()
})

describe('useSettings', () => {
  describe('settings', () => {
    it('should have default values', async () => {
      const { useSettings } = await import('../settings')
      const { settings } = useSettings()

      expect(settings.value.customStylePrefix).toBe('')
      expect(settings.value.customStyleEnabled).toBe(false)
    })

    it('should load settings from localStorage', async () => {
      const storedSettings = {
        customStylePrefix: 'cinematic, 4k',
        customStyleEnabled: true
      }
      localStorageMock.setItem('image-gen-settings', JSON.stringify(storedSettings))

      const { useSettings } = await import('../settings')
      const { settings } = useSettings()

      expect(settings.value.customStylePrefix).toBe('cinematic, 4k')
      expect(settings.value.customStyleEnabled).toBe(true)
    })

    it('should merge with defaults when loading partial settings', async () => {
      const storedSettings = {
        customStylePrefix: 'test'
      }
      localStorageMock.setItem('image-gen-settings', JSON.stringify(storedSettings))

      const { useSettings } = await import('../settings')
      const { settings } = useSettings()

      expect(settings.value.customStylePrefix).toBe('test')
      expect(settings.value.customStyleEnabled).toBe(false)
    })
  })

  describe('setCustomStyle', () => {
    it('should update custom style prefix', async () => {
      const { useSettings } = await import('../settings')
      const { settings, setCustomStyle } = useSettings()

      setCustomStyle('cinematic, 4k')

      expect(settings.value.customStylePrefix).toBe('cinematic, 4k')
    })

    it('should persist to localStorage', async () => {
      const { useSettings } = await import('../settings')
      const { setCustomStyle } = useSettings()

      setCustomStyle('cinematic, 4k')
      await nextTick()

      expect(localStorageMock.setItem).toHaveBeenCalledWith(
        'image-gen-settings',
        expect.stringContaining('"customStylePrefix":"cinematic, 4k"')
      )
    })
  })

  describe('toggleCustomStyle', () => {
    it('should toggle custom style enabled', async () => {
      const { useSettings } = await import('../settings')
      const { settings, toggleCustomStyle } = useSettings()

      toggleCustomStyle(true)

      expect(settings.value.customStyleEnabled).toBe(true)
    })

    it('should persist to localStorage', async () => {
      const { useSettings } = await import('../settings')
      const { toggleCustomStyle } = useSettings()

      toggleCustomStyle(true)
      await nextTick()

      expect(localStorageMock.setItem).toHaveBeenCalledWith(
        'image-gen-settings',
        expect.stringContaining('"customStyleEnabled":true')
      )
    })
  })

  describe('getEffectivePrompt', () => {
    it('should return original prompt when custom style disabled', async () => {
      const { useSettings } = await import('../settings')
      const { getEffectivePrompt } = useSettings()

      const result = getEffectivePrompt('a cat')

      expect(result).toBe('a cat')
    })

    it('should prepend style prefix when enabled', async () => {
      const { useSettings } = await import('../settings')
      const { setCustomStyle, toggleCustomStyle, getEffectivePrompt } = useSettings()

      setCustomStyle('cinematic, 4k')
      toggleCustomStyle(true)

      const result = getEffectivePrompt('a cat')

      expect(result).toBe('cinematic, 4k, a cat')
    })

    it('should handle empty prefix', async () => {
      const { useSettings } = await import('../settings')
      const { setCustomStyle, toggleCustomStyle, getEffectivePrompt } = useSettings()

      setCustomStyle('')
      toggleCustomStyle(true)

      const result = getEffectivePrompt('a cat')

      expect(result).toBe('a cat')
    })

    it('should handle whitespace-only prefix', async () => {
      const { useSettings } = await import('../settings')
      const { setCustomStyle, toggleCustomStyle, getEffectivePrompt } = useSettings()

      setCustomStyle('   ')
      toggleCustomStyle(true)

      const result = getEffectivePrompt('a cat')

      expect(result).toBe('a cat')
    })
  })
})