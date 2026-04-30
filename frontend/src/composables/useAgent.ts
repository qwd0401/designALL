import { reactive, ref } from 'vue'
import { api } from '../services/api'
import { historyService } from '../services/history'
import type { AgentState, VariantImage, HistoryItem } from '../types'

const initialState: AgentState = {
  sessionId: null,
  flowState: 'INIT',
  questions: [],
  previewPrompt: '',
  imageUrl: null,
  error: null,
  isLoading: false
}

const variants = ref<VariantImage[]>([])
const showVariants = ref(false)
const isGeneratingVariants = ref(false)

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
        // Save to history
        historyService.addItem({
          prompt: state.previewPrompt || 'Generated image',
          imageUrl: genResult.image_url,
          parameters: {}
        })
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

  async function generateVariants() {
    if (!state.sessionId) return
    isGeneratingVariants.value = true
    variants.value = []
    try {
      const result = await api.generateVariants(state.sessionId)
      variants.value = result.variants
      showVariants.value = true
    } catch (e) {
      state.error = String(e)
    } finally {
      isGeneratingVariants.value = false
    }
  }

  function selectVariant(variant: VariantImage) {
    state.imageUrl = variant.image_url
    showVariants.value = false
  }

  function closeVariants() {
    showVariants.value = false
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
    variants.value = []
    showVariants.value = false
    isGeneratingVariants.value = false
  }

  function selectFromHistory(item: HistoryItem) {
    // Reset state first
    Object.assign(state, { ...initialState, sessionId: null })
    // Set to DONE state with the historical image
    state.flowState = 'DONE'
    state.imageUrl = item.imageUrl
    state.previewPrompt = item.prompt
  }

  return {
    state,
    variants,
    showVariants,
    isGeneratingVariants,
    submitInput,
    submitClarification,
    generateVariants,
    selectVariant,
    closeVariants,
    reset,
    createSession,
    selectFromHistory
  }
}
