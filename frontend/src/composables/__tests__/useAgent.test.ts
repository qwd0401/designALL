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
    styleTransfer: vi.fn(),
    refine: vi.fn(),
    analyze: vi.fn(),
    inpaint: vi.fn()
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

  describe('refine', () => {
    beforeEach(() => {
      // Clear refinement messages before each refine test
      const { clearRefinementHistory } = useAgent()
      clearRefinementHistory()
    })

    it('should refine image with feedback', async () => {
      vi.mocked(api.refine).mockResolvedValue({
        action: 'complete',
        refined_prompt: 'a fat cat on windowsill',
        image_url: 'http://test.com/refined.jpg',
        refinement_history: [
          { feedback: 'make it fatter', refined_prompt: 'a fat cat on windowsill' }
        ]
      })

      const { state, refine, refinementMessages, isRefining } = useAgent()
      state.sessionId = 'test-session'
      state.imageUrl = 'http://test.com/original.jpg'

      await refine('make it fatter')

      expect(isRefining.value).toBe(false)
      expect(state.imageUrl).toBe('http://test.com/refined.jpg')
      expect(state.previewPrompt).toBe('a fat cat on windowsill')
      expect(refinementMessages.value).toHaveLength(2)
      expect(refinementMessages.value[0].role).toBe('user')
      expect(refinementMessages.value[0].content).toBe('make it fatter')
      expect(refinementMessages.value[1].role).toBe('assistant')
      expect(refinementMessages.value[1].imageUrl).toBe('http://test.com/refined.jpg')
      expect(historyService.addItem).toHaveBeenCalled()
    })

    it('should not refine without session', async () => {
      const { refine } = useAgent()

      await refine('test')

      expect(api.refine).not.toHaveBeenCalled()
    })

    it('should handle refine error response', async () => {
      vi.mocked(api.refine).mockResolvedValue({
        action: 'error',
        refinement_history: [],
        error: 'Refine failed'
      })

      const { state, refine, refinementMessages } = useAgent()
      state.sessionId = 'test-session'

      await refine('test feedback')

      // Find the last assistant message
      const lastAssistant = [...refinementMessages.value].reverse().find(m => m.role === 'assistant')
      expect(lastAssistant).toBeDefined()
      expect(lastAssistant!.content).toContain('优化失败')
    })

    it('should handle refine API error', async () => {
      vi.mocked(api.refine).mockRejectedValue(new Error('Network error'))

      const { state, refine, refinementMessages } = useAgent()
      state.sessionId = 'test-session'

      await refine('test feedback')

      const lastAssistant = [...refinementMessages.value].reverse().find(m => m.role === 'assistant')
      expect(lastAssistant).toBeDefined()
      expect(lastAssistant!.content).toContain('优化出错')
    })

    it('should preserve previous image URL', async () => {
      vi.mocked(api.refine).mockResolvedValue({
        action: 'complete',
        refined_prompt: 'refined',
        image_url: 'http://test.com/new.jpg',
        refinement_history: []
      })

      const { state, refine, previousImageUrl } = useAgent()
      state.sessionId = 'test-session'
      state.imageUrl = 'http://test.com/old.jpg'

      await refine('change something')

      expect(previousImageUrl.value).toBe('http://test.com/old.jpg')
      expect(state.imageUrl).toBe('http://test.com/new.jpg')
    })
  })

  describe('clearRefinementHistory', () => {
    it('should clear refinement messages', async () => {
      vi.mocked(api.refine).mockResolvedValue({
        action: 'complete',
        refined_prompt: 'test',
        image_url: 'http://test.com/img.jpg',
        refinement_history: []
      })

      const { state, refine, clearRefinementHistory, refinementMessages } = useAgent()
      state.sessionId = 'test-session'

      await refine('feedback')
      expect(refinementMessages.value.length).toBeGreaterThan(0)

      clearRefinementHistory()
      expect(refinementMessages.value).toEqual([])
    })
  })

  describe('analyzeImage', () => {
    it('should analyze image and show suggestions', async () => {
      vi.mocked(api.analyze).mockResolvedValue({
        action: 'complete',
        suggestions: [
          { dimension: '构图', description: 'Off-center', suggested_prompt: 'centered' },
          { dimension: '色调', description: 'Too cold', suggested_prompt: 'warm tones' }
        ]
      })

      const { state, analyzeImage, analysisSuggestions, showAnalysis, isAnalyzing } = useAgent()
      state.sessionId = 'test-session'

      await analyzeImage()

      expect(isAnalyzing.value).toBe(false)
      expect(showAnalysis.value).toBe(true)
      expect(analysisSuggestions.value).toHaveLength(2)
      expect(analysisSuggestions.value[0].dimension).toBe('构图')
    })

    it('should not analyze without session', async () => {
      const { analyzeImage } = useAgent()

      await analyzeImage()

      expect(api.analyze).not.toHaveBeenCalled()
    })

    it('should handle analyze error response', async () => {
      vi.mocked(api.analyze).mockResolvedValue({
        action: 'error',
        suggestions: [],
        error: 'No image to analyze'
      })

      const { state, analyzeImage, showAnalysis } = useAgent()
      state.sessionId = 'test-session'

      await analyzeImage()

      // showAnalysis stays false when error occurs (it was never set to true)
      expect(state.error).toBe('No image to analyze')
    })

    it('should handle analyze API error', async () => {
      vi.mocked(api.analyze).mockRejectedValue(new Error('API error'))

      const { state, analyzeImage } = useAgent()
      state.sessionId = 'test-session'

      await analyzeImage()

      expect(state.error).toBe('Error: API error')
    })
  })

  describe('applyAnalysisSuggestion', () => {
    it('should apply suggestion and regenerate image', async () => {
      vi.mocked(api.createSession).mockResolvedValue({ session_id: 'new-session', state: 'INIT' })
      vi.mocked(api.processInput).mockResolvedValue({
        session_id: 'new-session',
        state: 'GENERATING',
        questions: [],
        preview_prompt: 'centered composition'
      })
      vi.mocked(api.generate).mockResolvedValue({
        session_id: 'new-session',
        state: 'DONE',
        image_url: 'http://test.com/analyzed.jpg'
      })

      const { state, applyAnalysisSuggestion, showAnalysis, previousImageUrl } = useAgent()
      state.sessionId = 'old-session'
      state.imageUrl = 'http://test.com/original.jpg'

      await applyAnalysisSuggestion({
        dimension: '构图',
        description: 'Off-center',
        suggested_prompt: 'centered composition'
      })

      expect(showAnalysis.value).toBe(false)
      expect(previousImageUrl.value).toBe('http://test.com/original.jpg')
      expect(state.flowState).toBe('DONE')
      expect(state.imageUrl).toBe('http://test.com/analyzed.jpg')
      expect(historyService.addItem).toHaveBeenCalled()
    })

    it('should handle generation failure', async () => {
      vi.mocked(api.createSession).mockResolvedValue({ session_id: 'new-session', state: 'INIT' })
      vi.mocked(api.processInput).mockResolvedValue({
        session_id: 'new-session',
        state: 'GENERATING',
        questions: [],
        preview_prompt: 'test'
      })
      vi.mocked(api.generate).mockResolvedValue({
        session_id: 'new-session',
        state: 'ERROR',
        error: 'Generation failed'
      })

      const { state, applyAnalysisSuggestion } = useAgent()

      await applyAnalysisSuggestion({
        dimension: 'test',
        description: 'test',
        suggested_prompt: 'test prompt'
      })

      expect(state.flowState).toBe('ERROR')
      expect(state.error).toBe('Generation failed')
    })
  })

  describe('closeAnalysis', () => {
    it('should close analysis panel', () => {
      const { closeAnalysis, showAnalysis } = useAgent()
      showAnalysis.value = true

      closeAnalysis()

      expect(showAnalysis.value).toBe(false)
    })
  })

  describe('inpaint', () => {
    it('should inpaint image with mask and prompt', async () => {
      vi.mocked(api.inpaint).mockResolvedValue({
        action: 'complete',
        edited_image_url: 'http://test.com/inpainted.jpg'
      })

      const { state, inpaint, previousImageUrl, showInpaintEditor } = useAgent()
      state.sessionId = 'test-session'
      state.imageUrl = 'http://test.com/original.jpg'
      showInpaintEditor.value = true

      await inpaint('base64mask', 'change eyes to blue')

      expect(state.imageUrl).toBe('http://test.com/inpainted.jpg')
      expect(previousImageUrl.value).toBe('http://test.com/original.jpg')
      expect(showInpaintEditor.value).toBe(false)
      expect(historyService.addItem).toHaveBeenCalled()
    })

    it('should not inpaint without session', async () => {
      const { inpaint } = useAgent()

      await inpaint('mask', 'edit')

      expect(api.inpaint).not.toHaveBeenCalled()
    })

    it('should handle inpaint error response', async () => {
      vi.mocked(api.inpaint).mockResolvedValue({
        action: 'error',
        error: 'Inpainting failed'
      })

      const { state, inpaint } = useAgent()
      state.sessionId = 'test-session'

      await inpaint('mask', 'edit')

      expect(state.error).toBe('Inpainting failed')
    })

    it('should handle inpaint API error', async () => {
      vi.mocked(api.inpaint).mockRejectedValue(new Error('Network error'))

      const { state, inpaint } = useAgent()
      state.sessionId = 'test-session'

      await inpaint('mask', 'edit')

      expect(state.error).toBe('Error: Network error')
    })
  })

  describe('openInpaintEditor', () => {
    it('should open inpaint editor', () => {
      const { openInpaintEditor, showInpaintEditor } = useAgent()

      openInpaintEditor()

      expect(showInpaintEditor.value).toBe(true)
    })
  })

  describe('closeInpaintEditor', () => {
    it('should close inpaint editor', () => {
      const { closeInpaintEditor, showInpaintEditor } = useAgent()
      showInpaintEditor.value = true

      closeInpaintEditor()

      expect(showInpaintEditor.value).toBe(false)
    })
  })
})