import { ref, readonly } from 'vue'

export interface AnalyticsEvent {
  category: string
  action: string
  label?: string
  value?: number
  timestamp: number
}

export interface AnalyticsConfig {
  enabled: boolean
  respectDoNotTrack: boolean
  endpoint?: string
  anonymizeIp: boolean
}

const STORAGE_KEY = 'image-gen-analytics-config'

// Default config respects privacy
const defaultConfig: AnalyticsConfig = {
  enabled: true,
  respectDoNotTrack: true,
  anonymizeIp: true
}

const config = ref<AnalyticsConfig>(loadConfig())
const events = ref<AnalyticsEvent[]>([])
const isEnabled = ref(shouldEnableAnalytics())

function loadConfig(): AnalyticsConfig {
  try {
    const stored = localStorage.getItem(STORAGE_KEY)
    return stored ? { ...defaultConfig, ...JSON.parse(stored) } : { ...defaultConfig }
  } catch {
    return { ...defaultConfig }
  }
}

function shouldEnableAnalytics(): boolean {
  // Respect Do Not Track
  if (config.value.respectDoNotTrack && navigator.doNotTrack === '1') {
    return false
  }

  // Respect DNT global setting
  if (navigator.doNotTrack === '1' || (window as any).doNotTrack === '1') {
    return false
  }

  return config.value.enabled
}

function saveConfig(): void {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(config.value))
  } catch {
    // Silent fail
  }
}

export function useAnalytics() {
  function trackEvent(
    category: string,
    action: string,
    label?: string,
    value?: number
  ): void {
    if (!isEnabled.value) return

    const event: AnalyticsEvent = {
      category,
      action,
      label,
      value,
      timestamp: Date.now()
    }

    events.value.push(event)

    // Log to console in dev mode
    if (import.meta.env.DEV) {
      console.log('[Analytics]', event)
    }

    // In production, would send to endpoint (Plausible, PostHog, etc.)
    if (config.value.endpoint) {
      sendToEndpoint(event).catch(console.error)
    }

    // Keep only last 100 events in memory
    if (events.value.length > 100) {
      events.value = events.value.slice(-100)
    }
  }

  function trackPageView(pageName: string): void {
    trackEvent('pageview', 'view', pageName)
  }

  function trackFeatureUse(featureName: string, success: boolean = true): void {
    trackEvent('feature', 'use', featureName, success ? 1 : 0)
  }

  function trackGeneration(
    duration: number,
    success: boolean,
    options?: { style?: string; hasNegativePrompt?: boolean }
  ): void {
    trackEvent('generation', success ? 'complete' : 'failed', options?.style, duration)
  }

  async function sendToEndpoint(event: AnalyticsEvent): Promise<void> {
    if (!config.value.endpoint) return

    try {
      await fetch(config.value.endpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          event: event.action,
          category: event.category,
          label: event.label,
          value: event.value,
          timestamp: event.timestamp,
          // Anonymize IP if configured
          ...(config.value.anonymizeIp ? { ip_override: '0.0.0.0' } : {})
        })
      })
    } catch {
      // Silent fail - analytics shouldn't break the app
    }
  }

  function setEnabled(enabled: boolean): void {
    config.value.enabled = enabled
    isEnabled.value = shouldEnableAnalytics()
    saveConfig()
  }

  function clearEvents(): void {
    events.value = []
  }

  function getEvents(): AnalyticsEvent[] {
    return [...events.value]
  }

  return {
    config: readonly(config),
    isEnabled: readonly(isEnabled),
    events: readonly(events),
    trackEvent,
    trackPageView,
    trackFeatureUse,
    trackGeneration,
    setEnabled,
    clearEvents,
    getEvents
  }
}
