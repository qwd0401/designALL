import { ref, readonly } from 'vue'
import { RateLimitError } from '../types'

const isRateLimited = ref(false)
const retryAfter = ref(0)
let countdownTimer: ReturnType<typeof setInterval> | null = null

export function useRateLimit() {
  function handleRateLimit(error: unknown) {
    if (!(error instanceof RateLimitError)) return false

    isRateLimited.value = true
    retryAfter.value = error.retryAfter

    // Start countdown
    if (countdownTimer) clearInterval(countdownTimer)
    countdownTimer = setInterval(() => {
      retryAfter.value--
      if (retryAfter.value <= 0) {
        clearRateLimit()
      }
    }, 1000)

    return true
  }

  function clearRateLimit() {
    isRateLimited.value = false
    retryAfter.value = 0
    if (countdownTimer) {
      clearInterval(countdownTimer)
      countdownTimer = null
    }
  }

  return {
    isRateLimited: readonly(isRateLimited),
    retryAfter: readonly(retryAfter),
    handleRateLimit,
    clearRateLimit
  }
}
