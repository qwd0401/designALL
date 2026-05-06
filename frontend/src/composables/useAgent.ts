import { reactive, ref, watch } from 'vue'
import type { Ref } from 'vue'
import { api } from '../services/api'
import { historyService } from '../services/history'
import { useSettings } from '../services/settings'
import { useAnalytics } from '../services/analytics'
import { useSessionPersistence } from './useSessionPersistence'
import { useRateLimit } from './useRateLimit'
import type { AgentState, VariantImage, HistoryItem, RemixStyleOption, StyleOption, RefinementMessage, AnalysisSuggestion, HistoryEntry } from '../types'

const initialState: AgentState = {
  sessionId: null,
  flowState: 'INIT',
  questions: [],
  previewPrompt: '',
  imageUrl: null,
  error: null,
  isLoading: false,
  showHistory: false as boolean,
  originalInput: ''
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
const refinementMessages = ref<RefinementMessage[]>([])
const isRefining = ref(false)
const analysisSuggestions = ref<AnalysisSuggestion[]>([])
const isAnalyzing = ref(false)
const showAnalysis = ref(false)
const isInpainting = ref(false)
const showInpaintEditor = ref(false)
const isUpscaling = ref(false)
const showUpscalePanel = ref(false)
const upscaleResult = ref<{ url: string; originalSize: string; newSize: string } | null>(null)
const isReferenceGenerating = ref(false)
const showReferencePanel = ref(false)
const referenceResult = ref<{ url: string; prompt: string } | null>(null)
const isRemovingBackground = ref(false)
const showBackgroundPanel = ref(false)
const backgroundRemovedUrl = ref<string | null>(null)
const backgroundReplacedUrl = ref<string | null>(null)
const unifiedHistory = ref<HistoryEntry[]>([])
const isLoadingHistory = ref(false)
const operationError = ref<string | null>(null)
const lastFailedOperation = ref<{ type: string; params: any } | null>(null)
const clarificationEnabled = ref(false)
const pendingBatchCount = ref(1)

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
  refinementMessages: Ref<RefinementMessage[]>
  isRefining: Ref<boolean>
  analysisSuggestions: Ref<AnalysisSuggestion[]>
  isAnalyzing: Ref<boolean>
  showAnalysis: Ref<boolean>
  isInpainting: Ref<boolean>
  showInpaintEditor: Ref<boolean>
  unifiedHistory: Ref<HistoryEntry[]>
  isLoadingHistory: Ref<boolean>
  operationError: Ref<string | null>
  lastFailedOperation: Ref<{ type: string; params: any } | null>
  clarificationEnabled: Ref<boolean>
  submitInput: (text: string, negativePrompt?: string, options?: { enableClarification?: boolean; imageSize?: string; quality?: string; batchCount?: number }) => Promise<void>
  submitClarification: (answers: Record<string, string>) => Promise<void>
  retryClarification: (answers: Record<string, string>) => Promise<void>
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
  refine: (feedback: string) => Promise<void>
  clearRefinementHistory: () => void
  analyzeImage: () => Promise<void>
  applyAnalysisSuggestion: (suggestion: AnalysisSuggestion) => Promise<void>
  closeAnalysis: () => void
  inpaint: (maskData: string, editPrompt: string) => Promise<void>
  openInpaintEditor: () => void
  closeInpaintEditor: () => void
  upscale: (factor?: number) => Promise<void>
  isUpscaling: Ref<boolean>
  showUpscalePanel: Ref<boolean>
  upscaleResult: Ref<{ url: string; originalSize: string; newSize: string } | null>
  openUpscalePanel: () => void
  closeUpscalePanel: () => void
  applyUpscaleResult: () => void
  referenceGenerate: (referenceImage: string, description: string, strength?: number) => Promise<void>
  isReferenceGenerating: Ref<boolean>
  showReferencePanel: Ref<boolean>
  referenceResult: Ref<{ url: string; prompt: string } | null>
  openReferencePanel: () => void
  closeReferencePanel: () => void
  applyReferenceResult: () => void
  removeBackground: () => Promise<void>
  replaceBackground: (description: string) => Promise<void>
  isRemovingBackground: Ref<boolean>
  showBackgroundPanel: Ref<boolean>
  backgroundRemovedUrl: Ref<string | null>
  backgroundReplacedUrl: Ref<string | null>
  openBackgroundPanel: () => void
  closeBackgroundPanel: () => void
  applyBackgroundResult: () => void
  reset: () => Promise<void>
  createSession: () => Promise<void>
  selectFromHistory: (item: HistoryItem) => void
  loadHistory: () => Promise<void>
  restoreFromHistory: (historyId: string) => Promise<void>
  retryLastOperation: () => Promise<void>
  resetToStable: () => Promise<void>
  clearOperationError: () => void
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

  async function submitInput(text: string, negativePrompt?: string, options?: { enableClarification?: boolean; imageSize?: string; quality?: string; batchCount?: number }) {
    clarificationEnabled.value = options?.enableClarification === true
    const batchCount = options?.batchCount || 1
    pendingBatchCount.value = batchCount
    if (!state.sessionId) {
      await createSession()
    }
    state.isLoading = true
    state.originalInput = text
    const { getEffectivePrompt } = useSettings()
    const effectiveText = getEffectivePrompt(text)
    const startTime = Date.now()

    try {
      const result = await api.processInput(state.sessionId!, effectiveText, negativePrompt, options)
      if (result.questions?.length) {
        state.flowState = 'CLARIFYING'
        state.questions = result.questions
      } else if (batchCount > 1) {
        await generateBatch(batchCount)
      } else if (result.image_url) {
        const duration = Date.now() - startTime
        state.flowState = 'DONE'
        state.imageUrl = result.image_url
        trackGeneration(duration, true)
      } else {
        state.flowState = 'GENERATING'
        const genResult = await api.generate(state.sessionId!)
        const duration = Date.now() - startTime

        if (genResult.image_url) {
          state.flowState = 'DONE'
          state.imageUrl = genResult.image_url
          trackGeneration(duration, true)
        } else {
          state.error = genResult.error || 'Generation failed'
          state.flowState = 'ERROR'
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

  async function retryClarification(answers: Record<string, string>) {
    if (!state.sessionId || !Object.keys(answers).length) return
    state.error = null
    await submitClarification(answers)
  }

  async function submitClarification(answers: Record<string, string>) {
    state.isLoading = true
    try {
      const result = await api.submitClarification(state.sessionId!, answers)
      state.previewPrompt = result.preview_prompt || ''
      if (pendingBatchCount.value > 1) {
        await generateBatch(pendingBatchCount.value)
      } else {
        state.flowState = 'GENERATING'
        const genResult = await api.generate(state.sessionId!)
        if (genResult.image_url) {
          state.flowState = 'DONE'
          state.imageUrl = genResult.image_url
          historyService.addItem({
            prompt: state.previewPrompt || 'Generated image',
            imageUrl: genResult.image_url,
            parameters: {}
          })
          loadHistory()
        } else {
          state.error = genResult.error || 'Generation failed'
          state.flowState = 'ERROR'
        }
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
    clarificationEnabled.value = false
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

  async function refine(feedback: string) {
    if (!state.sessionId) return
    isRefining.value = true
    operationError.value = null

    // Add user message
    refinementMessages.value.push({
      role: 'user',
      content: feedback,
      timestamp: Date.now()
    })

    try {
      const result = await api.refine(state.sessionId, feedback)
      if (result.action === 'complete' && result.image_url) {
        previousImageUrl.value = state.imageUrl
        state.imageUrl = result.image_url
        if (result.refined_prompt) {
          state.previewPrompt = result.refined_prompt
        }
        lastFailedOperation.value = null
        // Add assistant message
        refinementMessages.value.push({
          role: 'assistant',
          content: `已根据您的反馈优化图片：「${feedback}」`,
          timestamp: Date.now(),
          imageUrl: result.image_url
        })
        historyService.addItem({
          prompt: result.refined_prompt || feedback,
          imageUrl: result.image_url,
          parameters: { refinement: 'true' }
        })
        loadHistory()
      } else {
        const errMsg = result.error || '未知错误'
        operationError.value = `优化失败：${errMsg}`
        lastFailedOperation.value = { type: 'refine', params: { feedback } }
        refinementMessages.value.push({
          role: 'assistant',
          content: `优化失败：${errMsg}`,
          timestamp: Date.now()
        })
      }
    } catch (e) {
      if (!handleRateLimit(e)) {
        const errMsg = String(e)
        operationError.value = `优化出错：${errMsg}`
        lastFailedOperation.value = { type: 'refine', params: { feedback } }
        refinementMessages.value.push({
          role: 'assistant',
          content: `优化出错：${errMsg}`,
          timestamp: Date.now()
        })
      }
    } finally {
      isRefining.value = false
    }
  }

  function clearRefinementHistory() {
    refinementMessages.value = []
  }

  async function analyzeImage() {
    if (!state.sessionId) return
    isAnalyzing.value = true
    analysisSuggestions.value = []
    operationError.value = null
    trackFeatureUse('analyze', true)

    try {
      const result = await api.analyze(state.sessionId)
      if (result.action === 'complete') {
        analysisSuggestions.value = result.suggestions
        showAnalysis.value = true
        lastFailedOperation.value = null
      } else {
        const errMsg = result.error || 'Analysis failed'
        operationError.value = `分析失败：${errMsg}`
        lastFailedOperation.value = { type: 'analyze', params: {} }
        trackFeatureUse('analyze', false)
      }
    } catch (e) {
      if (!handleRateLimit(e)) {
        const errMsg = String(e)
        operationError.value = `分析出错：${errMsg}`
        lastFailedOperation.value = { type: 'analyze', params: {} }
        trackFeatureUse('analyze', false)
      }
    } finally {
      isAnalyzing.value = false
    }
  }

  async function applyAnalysisSuggestion(suggestion: AnalysisSuggestion) {
    showAnalysis.value = false
    previousImageUrl.value = state.imageUrl
    state.flowState = 'GENERATING'
    trackFeatureUse('applySuggestion', true)

    try {
      await createSession()
      const result = await api.processInput(state.sessionId!, suggestion.suggested_prompt)
      if (result.questions?.length) {
        state.flowState = 'CLARIFYING'
        state.questions = result.questions
      } else {
        const genResult = await api.generate(state.sessionId!)
        if (genResult.image_url) {
          state.flowState = 'DONE'
          state.imageUrl = genResult.image_url
          historyService.addItem({
            prompt: suggestion.suggested_prompt,
            imageUrl: genResult.image_url,
            parameters: { analysis: suggestion.dimension }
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

  function closeAnalysis() {
    showAnalysis.value = false
  }

  async function inpaint(maskData: string, editPrompt: string) {
    if (!state.sessionId) return
    isInpainting.value = true
    previousImageUrl.value = state.imageUrl
    operationError.value = null
    trackFeatureUse('inpaint', true)

    try {
      const result = await api.inpaint(state.sessionId, maskData, editPrompt, state.imageUrl || undefined)
      if (result.action === 'complete' && result.edited_image_url) {
        state.imageUrl = result.edited_image_url
        showInpaintEditor.value = false
        lastFailedOperation.value = null
        historyService.addItem({
          prompt: `Inpaint: ${editPrompt}`,
          imageUrl: result.edited_image_url,
          parameters: { inpaint: 'true' }
        })
        loadHistory()
      } else {
        const errMsg = result.error || 'Inpainting failed'
        operationError.value = `局部重绘失败：${errMsg}`
        lastFailedOperation.value = { type: 'inpaint', params: { maskData, editPrompt } }
        trackFeatureUse('inpaint', false)
      }
    } catch (e) {
      if (!handleRateLimit(e)) {
        const errMsg = String(e)
        operationError.value = `局部重绘出错：${errMsg}`
        lastFailedOperation.value = { type: 'inpaint', params: { maskData, editPrompt } }
        trackFeatureUse('inpaint', false)
      }
    } finally {
      isInpainting.value = false
    }
  }

  function openInpaintEditor() {
    showInpaintEditor.value = true
  }

  function closeInpaintEditor() {
    showInpaintEditor.value = false
  }

  async function upscale(factor: number = 2) {
    if (!state.sessionId) return
    isUpscaling.value = true
    previousImageUrl.value = state.imageUrl
    operationError.value = null
    trackFeatureUse('upscale', true)

    try {
      const result = await api.upscale(state.sessionId, factor)
      if (result.action === 'complete' && result.upscaled_image_url) {
        upscaleResult.value = {
          url: result.upscaled_image_url,
          originalSize: result.original_size || '1024x1024',
          newSize: result.new_size || `${1024 * factor}x${1024 * factor}`
        }
        lastFailedOperation.value = null
        historyService.addItem({
          prompt: `Upscale ${factor}x`,
          imageUrl: result.upscaled_image_url,
          parameters: { upscale: String(factor) }
        })
        loadHistory()
      } else {
        const errMsg = result.error || 'Upscale failed'
        operationError.value = `超分辨率失败：${errMsg}`
        lastFailedOperation.value = { type: 'upscale', params: { factor } }
        trackFeatureUse('upscale', false)
      }
    } catch (e) {
      if (!handleRateLimit(e)) {
        const errMsg = String(e)
        operationError.value = `超分辨率出错：${errMsg}`
        lastFailedOperation.value = { type: 'upscale', params: { factor } }
        trackFeatureUse('upscale', false)
      }
    } finally {
      isUpscaling.value = false
    }
  }

  function openUpscalePanel() {
    showUpscalePanel.value = true
    upscaleResult.value = null
  }

  function closeUpscalePanel() {
    showUpscalePanel.value = false
    upscaleResult.value = null
  }

  function applyUpscaleResult() {
    if (upscaleResult.value) {
      state.imageUrl = upscaleResult.value.url
      closeUpscalePanel()
    }
  }

  async function referenceGenerate(referenceImage: string, description: string, strength: number = 0.5) {
    if (!state.sessionId) return
    isReferenceGenerating.value = true
    previousImageUrl.value = state.imageUrl
    operationError.value = null
    trackFeatureUse('reference-generate', true)

    try {
      const result = await api.referenceGenerate(state.sessionId, referenceImage, description, strength)
      if (result.action === 'complete' && result.generated_image_url) {
        referenceResult.value = {
          url: result.generated_image_url,
          prompt: result.used_prompt || description
        }
        lastFailedOperation.value = null
        historyService.addItem({
          prompt: `Reference: ${description}`,
          imageUrl: result.generated_image_url,
          parameters: { reference: 'true' }
        })
        loadHistory()
      } else {
        const errMsg = result.error || 'Reference generation failed'
        operationError.value = `参考图生成失败：${errMsg}`
        lastFailedOperation.value = { type: 'reference-generate', params: { referenceImage, description, strength } }
        trackFeatureUse('reference-generate', false)
      }
    } catch (e) {
      if (!handleRateLimit(e)) {
        const errMsg = String(e)
        operationError.value = `参考图生成出错：${errMsg}`
        lastFailedOperation.value = { type: 'reference-generate', params: { referenceImage, description, strength } }
        trackFeatureUse('reference-generate', false)
      }
    } finally {
      isReferenceGenerating.value = false
    }
  }

  function openReferencePanel() {
    showReferencePanel.value = true
    referenceResult.value = null
  }

  function closeReferencePanel() {
    showReferencePanel.value = false
    referenceResult.value = null
  }

  function applyReferenceResult() {
    if (referenceResult.value) {
      state.imageUrl = referenceResult.value.url
      state.previewPrompt = referenceResult.value.prompt
      closeReferencePanel()
    }
  }

  async function removeBackground() {
    if (!state.sessionId) return
    isRemovingBackground.value = true
    previousImageUrl.value = state.imageUrl
    operationError.value = null
    trackFeatureUse('remove-background', true)

    try {
      const result = await api.removeBackground(state.sessionId)
      if (result.action === 'complete' && result.image_url) {
        backgroundRemovedUrl.value = result.image_url
        lastFailedOperation.value = null
        historyService.addItem({
          prompt: 'Remove background',
          imageUrl: result.image_url,
          parameters: { background: 'removed' }
        })
        loadHistory()
      } else {
        const errMsg = result.error || 'Background removal failed'
        operationError.value = `抠图失败：${errMsg}`
        lastFailedOperation.value = { type: 'remove-background', params: {} }
        trackFeatureUse('remove-background', false)
      }
    } catch (e) {
      if (!handleRateLimit(e)) {
        const errMsg = String(e)
        operationError.value = `抠图出错：${errMsg}`
        lastFailedOperation.value = { type: 'remove-background', params: {} }
        trackFeatureUse('remove-background', false)
      }
    } finally {
      isRemovingBackground.value = false
    }
  }

  async function replaceBackground(description: string) {
    if (!state.sessionId) return
    isRemovingBackground.value = true
    previousImageUrl.value = state.imageUrl
    operationError.value = null
    trackFeatureUse('replace-background', true)

    try {
      const result = await api.replaceBackground(state.sessionId, description)
      if (result.action === 'complete' && result.image_url) {
        backgroundReplacedUrl.value = result.image_url
        lastFailedOperation.value = null
        historyService.addItem({
          prompt: `Replace background: ${description}`,
          imageUrl: result.image_url,
          parameters: { background: 'replaced' }
        })
        loadHistory()
      } else {
        const errMsg = result.error || 'Background replacement failed'
        operationError.value = `背景替换失败：${errMsg}`
        lastFailedOperation.value = { type: 'replace-background', params: { description } }
        trackFeatureUse('replace-background', false)
      }
    } catch (e) {
      if (!handleRateLimit(e)) {
        const errMsg = String(e)
        operationError.value = `背景替换出错：${errMsg}`
        lastFailedOperation.value = { type: 'replace-background', params: { description } }
        trackFeatureUse('replace-background', false)
      }
    } finally {
      isRemovingBackground.value = false
    }
  }

  function openBackgroundPanel() {
    showBackgroundPanel.value = true
    backgroundRemovedUrl.value = null
    backgroundReplacedUrl.value = null
  }

  function closeBackgroundPanel() {
    showBackgroundPanel.value = false
    backgroundRemovedUrl.value = null
    backgroundReplacedUrl.value = null
  }

  function applyBackgroundResult() {
    const url = backgroundReplacedUrl.value || backgroundRemovedUrl.value
    if (url) {
      state.imageUrl = url
      closeBackgroundPanel()
    }
  }

  async function loadHistory() {
    if (!state.sessionId) return
    isLoadingHistory.value = true
    try {
      const result = await api.getHistory(state.sessionId)
      unifiedHistory.value = result.history
    } catch {
      // silently fail - history is non-critical
    } finally {
      isLoadingHistory.value = false
    }
  }

  async function restoreFromHistory(historyId: string) {
    if (!state.sessionId) return
    state.isLoading = true
    try {
      const result = await api.restoreHistory(state.sessionId, historyId)
      if (result.action === 'complete' && result.image_url) {
        previousImageUrl.value = state.imageUrl
        state.imageUrl = result.image_url
        if (result.prompt) {
          state.previewPrompt = result.prompt
        }
        state.flowState = 'DONE'
        operationError.value = null
        lastFailedOperation.value = null
        // Refresh history to update current markers
        await loadHistory()
      } else {
        state.error = result.error || 'Restore failed'
      }
    } catch (e) {
      state.error = String(e)
    } finally {
      state.isLoading = false
    }
  }

  async function retryLastOperation() {
    const op = lastFailedOperation.value
    if (!op) return
    operationError.value = null
    lastFailedOperation.value = null
    switch (op.type) {
      case 'refine':
        await refine(op.params.feedback)
        break
      case 'analyze':
        await analyzeImage()
        break
      case 'inpaint':
        await inpaint(op.params.maskData, op.params.editPrompt)
        break
    }
  }

  async function resetToStable() {
    if (!state.sessionId) return
    state.isLoading = true
    try {
      const result = await api.resetToStable(state.sessionId)
      if (result.action === 'complete' && result.image_url) {
        state.imageUrl = result.image_url
        if (result.prompt) {
          state.previewPrompt = result.prompt
        }
        operationError.value = null
        lastFailedOperation.value = null
        state.flowState = 'DONE'
      }
    } catch {
      // silent
    } finally {
      state.isLoading = false
    }
  }

  function clearOperationError() {
    operationError.value = null
    lastFailedOperation.value = null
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
    refinementMessages,
    isRefining,
    analysisSuggestions,
    isAnalyzing,
    showAnalysis,
    isInpainting,
    showInpaintEditor,
    submitInput,
    submitClarification,
    retryClarification,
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
    refine,
    clearRefinementHistory,
    analyzeImage,
    applyAnalysisSuggestion,
    closeAnalysis,
    inpaint,
    openInpaintEditor,
    closeInpaintEditor,
    upscale,
    isUpscaling,
    showUpscalePanel,
    upscaleResult,
    openUpscalePanel,
    closeUpscalePanel,
    applyUpscaleResult,
    referenceGenerate,
    isReferenceGenerating,
    showReferencePanel,
    referenceResult,
    openReferencePanel,
    closeReferencePanel,
    applyReferenceResult,
    removeBackground,
    replaceBackground,
    isRemovingBackground,
    showBackgroundPanel,
    backgroundRemovedUrl,
    backgroundReplacedUrl,
    openBackgroundPanel,
    closeBackgroundPanel,
    applyBackgroundResult,
    reset,
    createSession,
    selectFromHistory,
    unifiedHistory,
    isLoadingHistory,
    operationError,
    lastFailedOperation,
    clarificationEnabled,
    loadHistory,
    restoreFromHistory,
    retryLastOperation,
    resetToStable,
    clearOperationError
  }
}
