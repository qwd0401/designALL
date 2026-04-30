import { reactive, ref } from 'vue'
import type { Ref } from 'vue'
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
  isLoading: false,
  showHistory: false as boolean
}

const variants = ref<VariantImage[]>([])
const showVariants = ref(false)
const isGeneratingVariants = ref(false)
const batchImageUrls = ref<string[]>([])
const isBatchGenerating = ref(false)

export interface UseAgentReturn {
  state: AgentState
  variants: Ref<VariantImage[]>
  showVariants: Ref<boolean>
  isGeneratingVariants: Ref<boolean>
  batchImageUrls: Ref<string[]>
  isBatchGenerating: Ref<boolean>
  submitInput: (text: string) => Promise<void>
  submitClarification: (answers: Record<string, string>) => Promise<void>
  generateVariants: () => Promise<void>
  selectVariant: (variant: VariantImage) => void
  closeVariants: () => void
  generateBatch: (count: number) => Promise<void>
  selectBatchImage: (url: string) => void
  closeBatchView: () => void
  reset: () => Promise<void>
  createSession: () => Promise<void>
  selectFromHistory: (item: HistoryItem) => void
}

export function useAgent(): UseAgentReturn {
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

  async function generateBatch(count: number = 4) {
    if (!state.sessionId) return
    isBatchGenerating.value = true
    batchImageUrls.value = []
    state.flowState = 'GENERATING'
    try {
      const result = await api.generateBatch(state.sessionId, count)
      batchImageUrls.value = result.image_urls
      state.flowState = 'DONE'
      // Save first image to history
      if (result.image_urls.length > 0) {
        historyService.addItem({
          prompt: result.prompt || 'Batch generated images',
          imageUrl: result.image_urls[0],
          parameters: { batchCount: String(result.count) }
        })
      }
    } catch (e) {
      state.error = String(e)
      state.flowState = 'ERROR'
    } finally {
      isBatchGenerating.value = false
    }
  }

  function selectBatchImage(url: string) {
    state.imageUrl = url
    batchImageUrls.value = []
  }

  function closeBatchView() {
    batchImageUrls.value = []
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
    batchImageUrls,
    isBatchGenerating,
    submitInput,
    submitClarification,
    generateVariants,
    selectVariant,
    closeVariants,
    generateBatch,
    selectBatchImage,
    closeBatchView,
    reset,
    createSession,
    selectFromHistory
  }
}
