export interface ClarificationQuestion {
  dimension: string
  question: string
  options?: string[]
  source?: 'pool' | 'llm'
}

export type FlowState = 'INIT' | 'CLARIFYING' | 'CONFIRMED' | 'GENERATING' | 'DONE' | 'ERROR'

export interface AgentState {
  sessionId: string | null
  flowState: FlowState
  questions: ClarificationQuestion[]
  previewPrompt: string
  imageUrl: string | null
  error: string | null
  isLoading: boolean
  showHistory: boolean
  originalInput: string
}

export interface SessionResponse {
  session_id: string
  state: string
  action?: string
  message?: string
  questions?: ClarificationQuestion[]
  preview_prompt?: string
  image_url?: string
  error?: string
}

export interface Template {
  id: string
  title: string
  description: string
  icon: string
  prompt: string
  category: string
}

export interface TemplatesResponse {
  templates: Template[]
}

export interface VariantImage {
  id: string
  image_url: string
  prompt: string
}

export interface VariantsResponse {
  variants: VariantImage[]
}

export interface HistoryItem {
  id: string
  prompt: string
  imageUrl: string
  timestamp: number
  isFavorite?: boolean
  parameters?: {
    style?: string
    size?: string
    [key: string]: string | undefined
  }
}

export interface BatchGenerateResponse {
  image_urls: string[]
  prompt: string
  count: number
}

export interface EnhancePromptRequest {
  prompt: string
}

export interface EnhancePromptResponse {
  original: string
  enhanced: string
  suggestions: string[]
}

export interface RemixStyleOption {
  style: string
  prompt: string
}

export interface RemixResponse {
  original_prompt: string
  options: RemixStyleOption[]
}

export interface StyleOption {
  id: string
  name: string
  description: string
}

export interface StyleTransferResponse {
  original_prompt: string
  styled_prompt: string
  style: string
}

export class RateLimitError extends Error {
  retryAfter: number

  constructor(retryAfter: number) {
    super(`Rate limited. Retry after ${retryAfter} seconds.`)
    this.name = 'RateLimitError'
    this.retryAfter = retryAfter
  }
}

export interface RefinementHistoryEntry {
  feedback: string
  refined_prompt: string
}

export interface RefineResponse {
  action: string
  refined_prompt?: string
  image_url?: string
  refinement_history: RefinementHistoryEntry[]
  error?: string
}

export interface RefinementMessage {
  role: 'user' | 'assistant'
  content: string
  timestamp: number
  imageUrl?: string
}

export interface AnalysisSuggestion {
  dimension: string
  description: string
  suggested_prompt: string
}

export interface AnalyzeResponse {
  action: string
  suggestions: AnalysisSuggestion[]
  error?: string
}

export interface InpaintResponse {
  action: string
  edited_image_url?: string
  error?: string
}

export type HistoryActionType = 'initial_generate' | 'refinement' | 'inpaint' | 'analysis_suggestion' | 'style_transfer' | 'variant_select' | 'history_restore'

export interface HistoryEntry {
  id: string
  session_id: string
  action_type: HistoryActionType
  source_image_url?: string
  result_image_url?: string
  source_prompt?: string
  result_prompt?: string
  user_instruction?: string
  status: 'success' | 'failed' | 'cancelled'
  error_message?: string
  created_at: string
  is_current: boolean
}

export interface HistoryListResponse {
  history: HistoryEntry[]
}

export interface HistoryRestoreResponse {
  action: string
  image_url?: string
  prompt?: string
  history_entry?: HistoryEntry
  error?: string
}
