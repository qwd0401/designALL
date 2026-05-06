import type { SessionResponse, TemplatesResponse, VariantsResponse, BatchGenerateResponse, EnhancePromptResponse, RemixResponse, StyleTransferResponse, StyleOption, RefineResponse, AnalyzeResponse, InpaintResponse, HistoryListResponse, HistoryRestoreResponse } from '../types'
import { RateLimitError } from '../types'
import { useAnalytics } from './analytics'

const API_BASE = import.meta.env.DEV ? 'http://localhost:8001' : ''

// Retry configuration
const MAX_RETRIES = 3
const BASE_DELAY = 1000 // 1 second

// Track API calls for analytics
function trackApiCall(action: string, success: boolean, duration: number) {
  const { trackEvent } = useAnalytics()
  trackEvent('api', action, success ? 'success' : 'failed', duration)
}

// Delay helper
function delay(ms: number): Promise<void> {
  return new Promise(resolve => setTimeout(resolve, ms))
}

// Determine if error is retryable (4xx client errors should not retry, except 429)
function isRetryableError(res: Response): boolean {
  return res.status >= 500 || res.status === 429
}

// Retry wrapper for fetch calls
async function fetchWithRetry(
  url: string,
  options: RequestInit = {},
  retries: number = MAX_RETRIES
): Promise<Response> {
  let lastError: Error | null = null

  for (let attempt = 0; attempt <= retries; attempt++) {
    try {
      const res = await fetch(url, {
        ...options,
        headers: {
          'Content-Type': 'application/json',
          ...options.headers
        }
      })

      // Handle 429 Rate Limit - throw immediately with retry info
      if (res.status === 429) {
        const retryAfter = parseInt(res.headers.get('Retry-After') || '60', 10)
        throw new RateLimitError(retryAfter)
      }

      // Don't retry on success or non-retryable errors
      if (res.ok || !isRetryableError(res) || attempt >= retries) {
        return res
      }

      // Retryable error - wait with exponential backoff
      const backoffDelay = BASE_DELAY * Math.pow(2, attempt)
      await delay(backoffDelay)
    } catch (e) {
      if (e instanceof RateLimitError) throw e
      lastError = e as Error
      if (attempt >= retries) throw lastError
      const backoffDelay = BASE_DELAY * Math.pow(2, attempt)
      await delay(backoffDelay)
    }
  }

  throw lastError || new Error('Max retries exceeded')
}

export const api = {
  async createSession(): Promise<SessionResponse> {
    const start = Date.now()
    const res = await fetchWithRetry(`${API_BASE}/api/sessions`, { method: 'POST' })
    trackApiCall('createSession', res.ok, Date.now() - start)
    return res.json()
  },

  async processInput(sessionId: string, text: string, negativePrompt?: string,
    options?: { enableClarification?: boolean; imageSize?: string; quality?: string }): Promise<SessionResponse> {
    const res = await fetch(`${API_BASE}/api/sessions/${sessionId}/input`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        text,
        negative_prompt: negativePrompt || undefined,
        enable_clarification: options?.enableClarification ?? false,
        image_size: options?.imageSize || '1024x1024',
        quality: options?.quality || 'auto'
      })
    })
    return res.json()
  },

  async submitClarification(sessionId: string, answers: Record<string, string>): Promise<SessionResponse> {
    const res = await fetch(`${API_BASE}/api/sessions/${sessionId}/clarify`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ answers })
    })
    return res.json()
  },

  async modifyIntent(sessionId: string, modifications: Record<string, string>): Promise<SessionResponse> {
    const res = await fetch(`${API_BASE}/api/sessions/${sessionId}/modify`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ modifications })
    })
    return res.json()
  },

  async generate(sessionId: string): Promise<SessionResponse> {
    const start = Date.now()
    const res = await fetchWithRetry(`${API_BASE}/api/sessions/${sessionId}/generate`, {
      method: 'POST'
    })
    trackApiCall('generate', res.ok, Date.now() - start)
    return res.json()
  },

  async deleteSession(sessionId: string): Promise<void> {
    await fetch(`${API_BASE}/api/sessions/${sessionId}`, { method: 'DELETE' })
  },

  async getSuggestions(): Promise<{ prompts: string[] }> {
    const res = await fetch(`${API_BASE}/api/prompts/suggestions`)
    return res.json()
  },

  async getRandomPoolQuestions(count: number = 5, dimension?: string): Promise<{ entries: Array<{ question: string; dimension: string; options?: string[] }> }> {
    const params = new URLSearchParams({ count: String(count) })
    if (dimension) params.set('dimension', dimension)
    const res = await fetch(`${API_BASE}/api/question-pool/random?${params}`)
    return res.json()
  },

  async upscale(sessionId: string, factor: number = 2): Promise<{ action: string; upscaled_image_url?: string; original_size?: string; new_size?: string; error?: string }> {
    const res = await fetchWithRetry(`${API_BASE}/api/sessions/${sessionId}/upscale`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ upscale_factor: factor })
    })
    return res.json()
  },

  async referenceGenerate(sessionId: string, referenceImage: string, description: string, strength: number = 0.5): Promise<{ action: string; generated_image_url?: string; used_prompt?: string; error?: string }> {
    const res = await fetchWithRetry(`${API_BASE}/api/sessions/${sessionId}/reference-generate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ reference_image: referenceImage, description, reference_strength: strength })
    })
    return res.json()
  },

  async removeBackground(sessionId: string): Promise<{ action: string; image_url?: string; error?: string }> {
    const res = await fetchWithRetry(`${API_BASE}/api/sessions/${sessionId}/remove-background`, {
      method: 'POST'
    })
    return res.json()
  },

  async replaceBackground(sessionId: string, description: string): Promise<{ action: string; image_url?: string; error?: string }> {
    const res = await fetchWithRetry(`${API_BASE}/api/sessions/${sessionId}/replace-background`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ background_description: description })
    })
    return res.json()
  },

  async getTemplates(): Promise<TemplatesResponse> {
    const res = await fetch(`${API_BASE}/api/templates`)
    return res.json()
  },

  async generateVariants(sessionId: string): Promise<VariantsResponse> {
    const res = await fetch(`${API_BASE}/api/sessions/${sessionId}/variants`, {
      method: 'POST'
    })
    return res.json()
  },

  async generateBatch(sessionId: string, count: number = 4): Promise<BatchGenerateResponse> {
    const res = await fetch(`${API_BASE}/api/sessions/${sessionId}/generate-batch?count=${count}`, {
      method: 'POST'
    })
    return res.json()
  },

  async enhancePrompt(prompt: string): Promise<EnhancePromptResponse> {
    const res = await fetchWithRetry(`${API_BASE}/api/enhance-prompt`, {
      method: 'POST',
      body: JSON.stringify({ prompt })
    })
    return res.json()
  },

  async remix(sessionId: string): Promise<RemixResponse> {
    const res = await fetch(`${API_BASE}/api/sessions/${sessionId}/remix`, {
      method: 'POST'
    })
    return res.json()
  },

  async getStyles(): Promise<{ styles: StyleOption[] }> {
    const res = await fetch(`${API_BASE}/api/styles`)
    return res.json()
  },

  async styleTransfer(sessionId: string, style: string): Promise<StyleTransferResponse> {
    const res = await fetch(`${API_BASE}/api/sessions/${sessionId}/style-transfer`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ style })
    })
    return res.json()
  },

  async refine(sessionId: string, feedback: string): Promise<RefineResponse> {
    const start = Date.now()
    const res = await fetchWithRetry(`${API_BASE}/api/sessions/${sessionId}/refine`, {
      method: 'POST',
      body: JSON.stringify({ feedback })
    })
    trackApiCall('refine', res.ok, Date.now() - start)
    return res.json()
  },

  async analyze(sessionId: string): Promise<AnalyzeResponse> {
    const start = Date.now()
    const res = await fetchWithRetry(`${API_BASE}/api/sessions/${sessionId}/analyze`, {
      method: 'POST'
    })
    trackApiCall('analyze', res.ok, Date.now() - start)
    return res.json()
  },

  async inpaint(sessionId: string, maskData: string, editPrompt: string, imageUrl?: string): Promise<InpaintResponse> {
    const start = Date.now()
    const res = await fetchWithRetry(`${API_BASE}/api/sessions/${sessionId}/inpaint`, {
      method: 'POST',
      body: JSON.stringify({ mask_data: maskData, edit_prompt: editPrompt, image_url: imageUrl })
    })
    trackApiCall('inpaint', res.ok, Date.now() - start)
    return res.json()
  },

  async getHistory(sessionId: string): Promise<HistoryListResponse> {
    const res = await fetch(`${API_BASE}/api/sessions/${sessionId}/history`)
    return res.json()
  },

  async restoreHistory(sessionId: string, historyId: string): Promise<HistoryRestoreResponse> {
    const res = await fetch(`${API_BASE}/api/sessions/${sessionId}/history/${historyId}/restore`, {
      method: 'POST'
    })
    return res.json()
  },

  async resetToStable(sessionId: string): Promise<HistoryRestoreResponse> {
    const res = await fetch(`${API_BASE}/api/sessions/${sessionId}/reset-stable`, {
      method: 'POST'
    })
    return res.json()
  }
}
