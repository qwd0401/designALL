import { describe, it, expect, beforeEach, vi } from 'vitest'
import { useAgent } from '../useAgent'

// Mock the API service
vi.mock('../../services/api', () => ({
  api: {
    createSession: vi.fn(),
    processInput: vi.fn(),
    generate: vi.fn(),
    submitClarification: vi.fn(),
    deleteSession: vi.fn(),
    generateVariants: vi.fn(),
    generateBatch: vi.fn(),
    remix: vi.fn(),
    getStyles: vi.fn(),
    styleTransfer: vi.fn()
  }
}))

// Mock the history service
vi.mock('../../services/history', () => ({
  historyService: {
    addItem: vi.fn()
  }
}))

// Mock the settings service
vi.mock('../../services/settings', () => ({
  useSettings: () => ({
    getEffectivePrompt: (text: string) => text
  })
}))

// Mock the analytics service
vi.mock('../../services/analytics', () => ({
  useAnalytics: () => ({
    trackGeneration: vi.fn(),
    trackFeatureUse: vi.fn()
  })
}))

import { api } from '../../services/api'
import { historyService } from '../../services/history'

describe('useAgent', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  describe('initial state', () => {
    it('should have correct initial state', () => {
      const { state } = useAgent()

      expect(state.sessionId).toBeNull()
      expect(state.flowState).toBe('INIT')
      expect(state.questions).toEqual([])
      expect(state.previewPrompt).toBe('')
      expect(state.imageUrl).toBeNull()
      expect(state.error).toBeNull()
      expect(state.isLoading).toBe(false)
      expect(state.showHistory).toBe(false)
    })
  })

  describe('createSession', () => {
    it('should create session successfully', async () => {
      const mockSession = { session_id: 'test-session-123', state: 'INIT' }
      vi.mocked(api.createSession).mockResolvedValue(mockSession)

      const { state, createSession } = useAgent()

      await createSession()

      expect(state.sessionId).toBe('test-session-123')
      expect(state.isLoading).toBe(false)
      expect(api.createSession).toHaveBeenCalled()
    })

    it('should handle session creation error', async () => {
      vi.mocked(api.createSession).mockRejectedValue(new Error('Network error'))

      const { state, createSession } = useAgent()

      await createSession()

      expect(state.sessionId).toBeNull()
      expect(state.error).toBe('Error: Network error')
      expect(state.flowState).toBe('ERROR')
      expect(state.isLoading).toBe(false)
    })
  })

  describe('submitInput', () => {
    it('should create session if none exists', async () => {
      vi.mocked(api.createSession).mockResolvedValue({ session_id: 'new-session', state: 'INIT' })
      vi.mocked(api.processInput).mockResolvedValue({
        session_id: 'test-session',
        state: 'CLARIFYING',
        questions: [],
        preview_prompt: 'test'
      })
      vi.mocked(api.generate).mockResolvedValue({ session_id: 'test-session', state: 'DONE', image_url: 'http://test.com/image.jpg' })

      const { state, submitInput } = useAgent()

      await submitInput('a cat')

      expect(api.createSession).toHaveBeenCalled()
      expect(state.sessionId).toBe('new-session')
    })

    it('should handle clarification questions', async () => {
      vi.mocked(api.createSession).mockResolvedValue({ session_id: 'test-session', state: 'INIT' })
      vi.mocked(api.processInput).mockResolvedValue({
        session_id: 'test-session',
        state: 'CLARIFYING',
        questions: [
          { dimension: 'style', question: 'What style?' }
        ],
        preview_prompt: ''
      })

      const { state, submitInput } = useAgent()

      await submitInput('a cat')

      expect(state.flowState).toBe('CLARIFYING')
      expect(state.questions).toHaveLength(1)
      expect(state.isLoading).toBe(false)
    })

    it('should generate image when no questions', async () => {
      vi.mocked(api.createSession).mockResolvedValue({ session_id: 'test-session', state: 'INIT' })
      vi.mocked(api.processInput).mockResolvedValue({
        session_id: 'test-session',
        state: 'GENERATING',
        questions: [],
        preview_prompt: 'a cat'
      })
      vi.mocked(api.generate).mockResolvedValue({ session_id: 'test-session', state: 'DONE', image_url: 'http://test.com/image.jpg' })

      const { state, submitInput } = useAgent()

      await submitInput('a cat')

      expect(state.flowState).toBe('DONE')
      expect(state.imageUrl).toBe('http://test.com/image.jpg')
      expect(state.isLoading).toBe(false)
    })

    it('should handle generation error', async () => {
      vi.mocked(api.createSession).mockResolvedValue({ session_id: 'test-session', state: 'INIT' })
      vi.mocked(api.processInput).mockResolvedValue({
        session_id: 'test-session',
        state: 'GENERATING',
        questions: [],
        preview_prompt: 'a cat'
      })
      vi.mocked(api.generate).mockResolvedValue({ session_id: 'test-session', state: 'ERROR', error: 'Generation failed' })

      const { state, submitInput } = useAgent()

      await submitInput('a cat')

      expect(state.flowState).toBe('ERROR')
      expect(state.error).toBe('Generation failed')
      expect(state.isLoading).toBe(false)
    })

    it('should handle API error', async () => {
      vi.mocked(api.createSession).mockResolvedValue({ session_id: 'test-session', state: 'INIT' })
      vi.mocked(api.processInput).mockRejectedValue(new Error('API Error'))

      const { state, submitInput } = useAgent()

      await submitInput('a cat')

      expect(state.flowState).toBe('ERROR')
      expect(state.error).toBe('Error: API Error')
      expect(state.isLoading).toBe(false)
    })
  })

  describe('submitClarification', () => {
    it('should generate image after clarification', async () => {
      vi.mocked(api.submitClarification).mockResolvedValue({
        session_id: 'test-session',
        state: 'CONFIRMED',
        preview_prompt: 'a cat in space'
      })
      vi.mocked(api.generate).mockResolvedValue({ session_id: 'test-session', state: 'DONE', image_url: 'http://test.com/image.jpg' })

      const { state, submitClarification } = useAgent()
      state.sessionId = 'test-session'

      await submitClarification({ q1: 'space' })

      expect(state.flowState).toBe('DONE')
      expect(state.imageUrl).toBe('http://test.com/image.jpg')
      expect(historyService.addItem).toHaveBeenCalled()
    })

    it('should handle clarification error', async () => {
      vi.mocked(api.submitClarification).mockRejectedValue(new Error('Clarification failed'))

      const { state, submitClarification } = useAgent()
      state.sessionId = 'test-session'

      await submitClarification({ q1: 'space' })

      expect(state.flowState).toBe('ERROR')
      expect(state.error).toBe('Error: Clarification failed')
    })
  })

  describe('reset', () => {
    it('should reset state to initial', async () => {
      vi.mocked(api.deleteSession).mockResolvedValue(undefined)

      const { state, reset } = useAgent()
      state.sessionId = 'test-session'
      state.flowState = 'DONE'
      state.imageUrl = 'http://test.com/image.jpg'

      await reset()

      expect(state.sessionId).toBeNull()
      expect(state.flowState).toBe('INIT')
      expect(state.imageUrl).toBeNull()
      expect(api.deleteSession).toHaveBeenCalledWith('test-session')
    })

    it('should handle delete session error gracefully', async () => {
      vi.mocked(api.deleteSession).mockRejectedValue(new Error('Delete failed'))

      const { state, reset } = useAgent()
      state.sessionId = 'test-session'

      await reset()

      expect(state.sessionId).toBeNull()
      expect(state.flowState).toBe('INIT')
    })
  })

  describe('selectFromHistory', () => {
    it('should select image from history', () => {
      const { state, selectFromHistory } = useAgent()

      selectFromHistory({
        id: '1',
        prompt: 'test prompt',
        imageUrl: 'http://test.com/image.jpg',
        timestamp: Date.now(),
        parameters: {}
      })

      expect(state.flowState).toBe('DONE')
      expect(state.imageUrl).toBe('http://test.com/image.jpg')
      expect(state.previewPrompt).toBe('test prompt')
    })
  })

  describe('generateVariants', () => {
    it('should generate variants successfully', async () => {
      vi.mocked(api.generateVariants).mockResolvedValue({
        variants: [
          { id: '1', image_url: 'variant1.jpg', prompt: 'test1' },
          { id: '2', image_url: 'variant2.jpg', prompt: 'test2' }
        ]
      })

      const { state, generateVariants, variants, showVariants } = useAgent()
      state.sessionId = 'test-session'

      await generateVariants()

      expect(variants.value).toHaveLength(2)
      expect(showVariants.value).toBe(true)
    })

    it('should not generate if no session', async () => {
      const { generateVariants } = useAgent()

      await generateVariants()

      expect(api.generateVariants).not.toHaveBeenCalled()
    })
  })

  describe('selectVariant', () => {
    it('should select variant and store previous image', () => {
      const { state, selectVariant, previousImageUrl } = useAgent()
      state.imageUrl = 'original.jpg'

      selectVariant({ id: '1', image_url: 'variant.jpg', prompt: 'test' })

      expect(state.imageUrl).toBe('variant.jpg')
      expect(previousImageUrl.value).toBe('original.jpg')
    })
  })

  describe('generateBatch', () => {
    it('should generate batch successfully', async () => {
      vi.mocked(api.generateBatch).mockResolvedValue({
        image_urls: ['batch1.jpg', 'batch2.jpg'],
        count: 2,
        prompt: 'test'
      })

      const { state, generateBatch, batchImageUrls } = useAgent()
      state.sessionId = 'test-session'

      await generateBatch(2)

      expect(batchImageUrls.value).toHaveLength(2)
      expect(state.flowState).toBe('DONE')
      expect(historyService.addItem).toHaveBeenCalled()
    })
  })

  describe('selectBatchImage', () => {
    it('should select batch image and store previous', () => {
      const { state, selectBatchImage, previousImageUrl, batchImageUrls } = useAgent()
      state.imageUrl = 'original.jpg'

      selectBatchImage('batch.jpg')

      expect(state.imageUrl).toBe('batch.jpg')
      expect(previousImageUrl.value).toBe('original.jpg')
      expect(batchImageUrls.value).toEqual([])
    })
  })
})