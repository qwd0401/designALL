import { ref, watch } from 'vue'
import type { AgentState } from '../types'

const STORAGE_KEY = 'image-gen-session'
const EXPIRY_HOURS = 24

interface PersistedSession {
  state: Partial<AgentState>
  timestamp: number
}

export function useSessionPersistence() {
  const lastPersistedState = ref<PersistedSession | null>(null)

  function loadPersistedSession(): Partial<AgentState> | null {
    try {
      const data = localStorage.getItem(STORAGE_KEY)
      if (!data) return null

      const parsed = JSON.parse(data) as PersistedSession
      const hoursSincePersist = (Date.now() - parsed.timestamp) / (1000 * 60 * 60)

      if (hoursSincePersist > EXPIRY_HOURS) {
        localStorage.removeItem(STORAGE_KEY)
        return null
      }

      return parsed.state
    } catch {
      return null
    }
  }

  function persistSession(state: Partial<AgentState>): void {
    try {
      const session: PersistedSession = {
        state: {
          sessionId: state.sessionId,
          flowState: state.flowState,
          imageUrl: state.imageUrl,
          previewPrompt: state.previewPrompt
        },
        timestamp: Date.now()
      }
      localStorage.setItem(STORAGE_KEY, JSON.stringify(session))
      lastPersistedState.value = session
    } catch {
      // Ignore storage errors
    }
  }

  function clearPersistedSession(): void {
    try {
      localStorage.removeItem(STORAGE_KEY)
      lastPersistedState.value = null
    } catch {
      // Ignore
    }
  }

  function shouldRestoreSession(): boolean {
    const persisted = loadPersistedSession()
    if (!persisted) return false

    // Only restore if we have a valid session
    return !!(persisted.sessionId && persisted.flowState)
  }

  return {
    loadPersistedSession,
    persistSession,
    clearPersistedSession,
    shouldRestoreSession,
    lastPersistedState
  }
}