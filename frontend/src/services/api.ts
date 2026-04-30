import type { SessionResponse, TemplatesResponse, VariantsResponse, BatchGenerateResponse, EnhancePromptResponse, RemixResponse, StyleTransferResponse, StyleOption } from '../types'
import { useAnalytics } from './analytics'

const API_BASE = import.meta.env.DEV ? 'http://localhost:8001' : ''

// Track API calls for analytics
function trackApiCall(action: string, success: boolean, duration: number) {
  const { trackEvent } = useAnalytics()
  trackEvent('api', action, success ? 'success' : 'failed', duration)
}

export const api = {
  async createSession(): Promise<SessionResponse> {
    const start = Date.now()
    const res = await fetch(`${API_BASE}/api/sessions`, { method: 'POST' })
    trackApiCall('createSession', res.ok, Date.now() - start)
    return res.json()
  },

  async processInput(sessionId: string, text: string, negativePrompt?: string): Promise<SessionResponse> {
    const res = await fetch(`${API_BASE}/api/sessions/${sessionId}/input`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text, negative_prompt: negativePrompt || undefined })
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
    const res = await fetch(`${API_BASE}/api/sessions/${sessionId}/generate`, {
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
    const res = await fetch(`${API_BASE}/api/enhance-prompt`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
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
  }
}
