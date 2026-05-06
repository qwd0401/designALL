import { describe, it, expect, beforeEach, vi } from 'vitest'

// Mock fetch globally - make it succeed immediately for non-retry tests
const mockFetch = vi.fn()
global.fetch = mockFetch

// Mock analytics
vi.mock('../analytics', () => ({
  useAnalytics: () => ({
    trackEvent: vi.fn()
  })
}))

// Import after mocks
import { api } from '../api'

describe('api', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    mockFetch.mockReset()
    // Default: all fetches succeed immediately
    mockFetch.mockResolvedValue({
      ok: true,
      status: 200,
      headers: new Map(),
      json: () => Promise.resolve({})
    })
  })

  describe('createSession', () => {
    it('should create session successfully', async () => {
      mockFetch.mockResolvedValueOnce({
        ok: true,
        status: 200,
        headers: new Map(),
        json: () => Promise.resolve({ session_id: 'test-123', state: 'INIT' })
      })

      const result = await api.createSession()
      expect(result.session_id).toBe('test-123')
      expect(result.state).toBe('INIT')
    })
  })

  describe('refine', () => {
    it('should send feedback and return refined result', async () => {
      const mockResponse = {
        action: 'complete',
        refined_prompt: 'a fat cat, sitting on windowsill',
        image_url: 'http://example.com/refined.jpg',
        refinement_history: [
          { feedback: 'make it fatter', refined_prompt: 'a fat cat, sitting on windowsill' }
        ]
      }

      mockFetch.mockResolvedValueOnce({
        ok: true,
        status: 200,
        headers: new Map(),
        json: () => Promise.resolve(mockResponse)
      })

      const result = await api.refine('session-123', 'make it fatter')

      expect(result.action).toBe('complete')
      expect(result.refined_prompt).toBe('a fat cat, sitting on windowsill')
      expect(result.image_url).toBe('http://example.com/refined.jpg')
      expect(result.refinement_history).toHaveLength(1)
      expect(mockFetch).toHaveBeenCalledWith(
        expect.stringContaining('/api/sessions/session-123/refine'),
        expect.objectContaining({
          method: 'POST',
          body: JSON.stringify({ feedback: 'make it fatter' })
        })
      )
    })

    it('should handle refine error', async () => {
      mockFetch.mockResolvedValueOnce({
        ok: true,
        status: 200,
        headers: new Map(),
        json: () => Promise.resolve({ action: 'error', error: 'Refine failed' })
      })

      const result = await api.refine('session-123', 'test feedback')
      expect(result.action).toBe('error')
      expect(result.error).toBe('Refine failed')
    })
  })

  describe('analyze', () => {
    it('should return analysis suggestions', async () => {
      const mockResponse = {
        action: 'complete',
        suggestions: [
          { dimension: '构图', description: 'Subject is off-center', suggested_prompt: 'centered composition' },
          { dimension: '色调', description: 'Colors are too cold', suggested_prompt: 'warm color palette' },
          { dimension: '细节', description: 'Lacks fine details', suggested_prompt: 'highly detailed' },
          { dimension: '主体占比', description: 'Subject too small', suggested_prompt: 'close-up view' }
        ]
      }

      mockFetch.mockResolvedValueOnce({
        ok: true,
        status: 200,
        headers: new Map(),
        json: () => Promise.resolve(mockResponse)
      })

      const result = await api.analyze('session-123')

      expect(result.action).toBe('complete')
      expect(result.suggestions).toHaveLength(4)
      expect(result.suggestions[0].dimension).toBe('构图')
      expect(result.suggestions[0].suggested_prompt).toBe('centered composition')
      expect(mockFetch).toHaveBeenCalledWith(
        expect.stringContaining('/api/sessions/session-123/analyze'),
        expect.objectContaining({ method: 'POST' })
      )
    })

    it('should handle analyze error', async () => {
      mockFetch.mockResolvedValueOnce({
        ok: true,
        status: 200,
        headers: new Map(),
        json: () => Promise.resolve({ action: 'error', error: 'No image to analyze' })
      })

      const result = await api.analyze('session-123')
      expect(result.action).toBe('error')
      expect(result.error).toBe('No image to analyze')
    })
  })

  describe('inpaint', () => {
    it('should send mask and edit prompt', async () => {
      const mockResponse = {
        action: 'complete',
        edited_image_url: 'http://example.com/edited.jpg'
      }

      mockFetch.mockResolvedValueOnce({
        ok: true,
        status: 200,
        headers: new Map(),
        json: () => Promise.resolve(mockResponse)
      })

      const maskData = 'base64maskdata'
      const editPrompt = 'change eyes to blue'
      const result = await api.inpaint('session-123', maskData, editPrompt, 'http://example.com/original.jpg')

      expect(result.action).toBe('complete')
      expect(result.edited_image_url).toBe('http://example.com/edited.jpg')
      expect(mockFetch).toHaveBeenCalledWith(
        expect.stringContaining('/api/sessions/session-123/inpaint'),
        expect.objectContaining({
          method: 'POST',
          body: JSON.stringify({
            mask_data: maskData,
            edit_prompt: editPrompt,
            image_url: 'http://example.com/original.jpg'
          })
        })
      )
    })

    it('should handle inpaint error', async () => {
      mockFetch.mockResolvedValueOnce({
        ok: true,
        status: 200,
        headers: new Map(),
        json: () => Promise.resolve({ action: 'error', error: 'Inpainting failed' })
      })

      const result = await api.inpaint('session-123', 'mask', 'edit')
      expect(result.action).toBe('error')
      expect(result.error).toBe('Inpainting failed')
    })

    it('should work without optional image_url', async () => {
      mockFetch.mockResolvedValueOnce({
        ok: true,
        status: 200,
        headers: new Map(),
        json: () => Promise.resolve({ action: 'complete', edited_image_url: 'edited.jpg' })
      })

      await api.inpaint('session-123', 'mask', 'edit')

      expect(mockFetch).toHaveBeenCalledWith(
        expect.any(String),
        expect.objectContaining({
          body: JSON.stringify({ mask_data: 'mask', edit_prompt: 'edit', image_url: undefined })
        })
      )
    })
  })
})
