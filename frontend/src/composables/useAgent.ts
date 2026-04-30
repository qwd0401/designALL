import { reactive, ref } from 'vue'
import type { Ref } from 'vue'
import { api } from '../services/api'
import { historyService } from '../services/history'
import type { AgentState, VariantImage, HistoryItem, RemixStyleOption } from '../types'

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
const previousImageUrl = ref<string | null>(null)
const remixOptions = ref<RemixStyleOption[]>([])
const isRemixing = ref(false)
const showRemix = ref(false)

export interface UseAgentReturn {
  state: AgentState
  variants: Ref<VariantImage[]>
  showVariants: Ref<boolean>
  isGeneratingVariants: Ref<boolean>
  batchImageUrls: Ref<string[]>
  isBatchGenerating: Ref<boolean>
  previousImageUrl: Ref<string | null>
  remixOptions: Ref<RemixStyleOption[]>
  isRemixing: Ref<boolean>
  showRemix: Ref<boolean>
  submitInput: (text: string, negativePrompt?: string) => Promise<void>
  submitClarification: (answers: Record<string, string>) => Promise<void>
  generateVariants: () => Promise<void>
  selectVariant: (variant: VariantImage) => void
  closeVariants: () => void
  generateBatch: (count: number) => Promise<void>
  selectBatchImage: (url: string) => void
  closeBatchView: () => void
  generateRemix: () => Promise<void>
  selectRemixOption: (option: RemixStyleOption) => Promise<void>
  closeRemix: () => void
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

  async function submitInput(text: string, negativePrompt?: string) {
    if (!state.sessionId) {
      await createSession()
    }
    state.isLoading = true
    try {
      const result = await api.processInput(state.sessionId!, text, negativePrompt)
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
    previousImageUrl.value = state.imageUrl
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
    previousImageUrl.value = state.imageUrl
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

  async function generateRemix() {
    if (!state.sessionId) return
    isRemixing.value = true
    remixOptions.value = []
    try {
      const result = await api.remix(state.sessionId)
      remixOptions.value = result.options
      showRemix.value = true
    } catch (e) {
      state.error = String(e)
    } finally {
      isRemixing.value = false
    }
  }

  async function selectRemixOption(option: RemixStyleOption) {
    showRemix.value = false
    previousImageUrl.value = state.imageUrl
    state.flowState = 'GENERATING'
    try {
      // Create a new session with the remixed prompt
      await createSession()
      const result = await api.processInput(state.sessionId!, option.prompt)
      if (result.questions?.length) {
        state.flowState = 'CLARIFYING'
        state.questions = result.questions
      } else {
        const genResult = await api.generate(state.sessionId!)
        if (genResult.image_url) {
          state.flowState = 'DONE'
          state.imageUrl = genResult.image_url
          historyService.addItem({
            prompt: option.prompt,
            imageUrl: genResult.image_url,
            parameters: { style: option.style }
          })
        } else {
          state.error = genResult.error || 'Generation failed'
          state.flowState = 'ERROR'
        }
      }
    } catch (e) {
      state.error = String(e)
      state.flowState = 'ERROR'
    }
  }

  function closeRemix() {
    showRemix.value = false
  }

  return {
    state,
    variants,
    showVariants,
    isGeneratingVariants,
    batchImageUrls,
    isBatchGenerating,
    previousImageUrl,
    remixOptions,
    isRemixing,
    showRemix,
    submitInput,
    submitClarification,
    generateVariants,
    selectVariant,
    closeVariants,
    generateBatch,
    selectBatchImage,
    closeBatchView,
    generateRemix,
    selectRemixOption,
    closeRemix,
    reset,
    createSession,
    selectFromHistory
  }
}
