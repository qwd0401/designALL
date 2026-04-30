import { reactive, ref, watch } from 'vue'
import type { Ref } from 'vue'
import { api } from '../services/api'
import { historyService } from '../services/history'
import { useSettings } from '../services/settings'
import { useAnalytics } from '../services/analytics'
import { useSessionPersistence } from './useSessionPersistence'
import { useRateLimit } from './useRateLimit'
import type { AgentState, VariantImage, HistoryItem, RemixStyleOption, StyleOption } from '../types'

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
const styleOptions = ref<StyleOption[]>([])
const showStyleTransfer = ref(false)
const isStyleTransferring = ref(false)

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
  styleOptions: Ref<StyleOption[]>
  showStyleTransfer: Ref<boolean>
  isStyleTransferring: Ref<boolean>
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
  openStyleTransfer: () => Promise<void>
  applyStyleTransfer: (style: StyleOption) => Promise<void>
  closeStyleTransfer: () => void
  reset: () => Promise<void>
  createSession: () => Promise<void>
  selectFromHistory: (item: HistoryItem) => void
}

export function useAgent(): UseAgentReturn {
  const state = reactive<AgentState>({ ...initialState })
  let ws: WebSocket | null = null
  const { trackGeneration, trackFeatureUse } = useAnalytics()
  const { persistSession, loadPersistedSession, clearPersistedSession, shouldRestoreSession } = useSessionPersistence()
  const { handleRateLimit } = useRateLimit()

  // Auto-persist session state on changes
  watch(
    () => ({
      sessionId: state.sessionId,
      flowState: state.flowState,
      imageUrl: state.imageUrl,
      previewPrompt: state.previewPrompt
    }),
    (newState) => {
      if (newState.sessionId && newState.flowState !== 'INIT') {
        persistSession(newState)
      }
    },
    { deep: true }
  )

  // Restore session on initialization
  function restoreSession() {
    if (shouldRestoreSession()) {
      const persisted = loadPersistedSession()
      if (persisted) {
        Object.assign(state, persisted)
      }
    }
  }

  // Call restore on first use
  restoreSession()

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
    const { getEffectivePrompt } = useSettings()
    const effectiveText = getEffectivePrompt(text)
    const startTime = Date.now()

    try {
      const result = await api.processInput(state.sessionId!, effectiveText, negativePrompt)
      if (result.questions?.length) {
        state.flowState = 'CLARIFYING'
        state.questions = result.questions
      } else {
        // 无需澄清，直接生成
        state.flowState = 'GENERATING'
        const genResult = await api.generate(state.sessionId!)
        const duration = Date.now() - startTime

        if (genResult.image_url) {
          state.flowState = 'DONE'
          state.imageUrl = genResult.image_url
          // Track successful generation
          trackGeneration(duration, true)
        } else {
          state.error = genResult.error || 'Generation failed'
          state.flowState = 'ERROR'
          // Track failed generation
          trackGeneration(duration, false)
        }
      }
    } catch (e) {
      const duration = Date.now() - startTime
      if (handleRateLimit(e)) {
        state.flowState = state.flowState === 'GENERATING' ? 'CONFIRMED' : state.flowState
        state.isLoading = false
        return
      }
      state.error = String(e)
      state.flowState = 'ERROR'
      trackGeneration(duration, false)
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
      if (handleRateLimit(e)) {
        state.isLoading = false
        return
      }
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
      if (!handleRateLimit(e)) state.error = String(e)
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
      if (handleRateLimit(e)) {
        state.flowState = 'DONE'
        return
      }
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
    clearPersistedSession()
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
    trackFeatureUse('remix', true)

    try {
      const result = await api.remix(state.sessionId)
      remixOptions.value = result.options
      showRemix.value = true
    } catch (e) {
      if (!handleRateLimit(e)) {
        state.error = String(e)
        trackFeatureUse('remix', false)
      }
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

  async function openStyleTransfer() {
    if (styleOptions.value.length === 0) {
      try {
        const result = await api.getStyles()
        styleOptions.value = result.styles
      } catch (e) {
        state.error = String(e)
        return
      }
    }
    showStyleTransfer.value = true
    trackFeatureUse('styleTransfer', true)
  }

  async function applyStyleTransfer(style: StyleOption) {
    if (!state.sessionId) return
    showStyleTransfer.value = false
    isStyleTransferring.value = true
    previousImageUrl.value = state.imageUrl
    try {
      const result = await api.styleTransfer(state.sessionId, style.id)
      // Generate image with the styled prompt
      state.flowState = 'GENERATING'
      await createSession()
      const inputResult = await api.processInput(state.sessionId!, result.styled_prompt)
      if (inputResult.questions?.length) {
        state.flowState = 'CLARIFYING'
        state.questions = inputResult.questions
      } else {
        const genResult = await api.generate(state.sessionId!)
        if (genResult.image_url) {
          state.flowState = 'DONE'
          state.imageUrl = genResult.image_url
          historyService.addItem({
            prompt: result.styled_prompt,
            imageUrl: genResult.image_url,
            parameters: { style: style.id }
          })
        } else {
          state.error = genResult.error || 'Generation failed'
          state.flowState = 'ERROR'
        }
      }
    } catch (e) {
      state.error = String(e)
      state.flowState = 'ERROR'
    } finally {
      isStyleTransferring.value = false
    }
  }

  function closeStyleTransfer() {
    showStyleTransfer.value = false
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
    styleOptions,
    showStyleTransfer,
    isStyleTransferring,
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
    openStyleTransfer,
    applyStyleTransfer,
    closeStyleTransfer,
    reset,
    createSession,
    selectFromHistory
  }
}
