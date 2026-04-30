export interface ClarificationQuestion {
  dimension: string
  question: string
  options?: string[]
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
