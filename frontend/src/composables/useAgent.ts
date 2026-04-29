import { ref, reactive } from 'vue'
import { api } from '../services/api'
import type { AgentState, ClarificationQuestion, FlowState } from '../types'

const initialState: AgentState = {
  sessionId: null,
  flowState: 'INIT',
  questions: [],
  previewPrompt: '',
  imageUrl: null,
  error: null,
  isLoading: false
}

export function useAgent() {
  const state = reactive<AgentState>({ ...initialState })
  let ws: WebSocket | null = null

  async function createSession() {
    state.isLoading = true
    try {
      const session = await api.createSession()
      state.sessionId = session.session_id
    } catch (e) {
      state.error = String(e)
      state.flowState = 'ERROR'
    } finally {
      state.isLoading = false
    }
  }

  async function submitInput(text: string) {
    if (!state.sessionId) {
      await createSession()
    }
    state.isLoading = true
    try {
      const result = await api.processInput(state.sessionId!, text)
      if (result.questions?.length) {
        state.flowState = 'CLARIFYING'
        state.questions = result.questions
      } else {
        // 无需澄清，直接生成
        state.flowState = 'GENERATING'
        const genResult = await api.generate(state.sessionId!)
        if (genResult.image_url) {
          state.flowState = 'DONE'
          state.imageUrl = genResult.image_url
        } else {
          state.error = genResult.error || 'Generation failed'
          state.flowState = 'ERROR'
        }
      }
    } catch (e) {
      state.error = String(e)
      state.flowState = 'ERROR'
    } finally {
      state.isLoading = false
    }
  }

  async function submitClarification(answers: Record<string, string>) {
    state.isLoading = true
    try {
      const result = await api.submitClarification(state.sessionId!, answers)
      state.previewPrompt = result.preview_prompt || ''
      // 直接进入生成阶段，跳过确认
      state.flowState = 'GENERATING'
      const genResult = await api.generate(state.sessionId!)
      if (genResult.image_url) {
        state.flowState = 'DONE'
        state.imageUrl = genResult.image_url
      } else {
        state.error = genResult.error || 'Generation failed'
        state.flowState = 'ERROR'
      }
    } catch (e) {
      state.error = String(e)
      state.flowState = 'ERROR'
    } finally {
      state.isLoading = false
    }
  }

  async function generate() {
    state.flowState = 'GENERATING'
    try {
      const result = await api.generate(state.sessionId!)
      if (result.image_url) {
        state.flowState = 'DONE'
        state.imageUrl = result.image_url
      } else {
        state.error = result.error || 'Generation failed'
        state.flowState = 'ERROR'
      }
    } catch (e) {
      state.error = String(e)
      state.flowState = 'ERROR'
    }
  }

  async function reset() {
    if (state.sessionId) {
      try {
        await api.deleteSession(state.sessionId)
      } catch {
        // ignore
      }
    }
    if (ws) {
      ws.close()
      ws = null
    }
    Object.assign(state, { ...initialState, sessionId: null })
  }

  return {
    state,
    submitInput,
    submitClarification,
    reset,
    createSession
  }
}
