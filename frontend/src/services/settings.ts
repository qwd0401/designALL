import { ref, watch } from 'vue'

const STORAGE_KEY = 'image-gen-settings'

export interface AppSettings {
  customStylePrefix: string
  customStyleEnabled: boolean
}

const defaults: AppSettings = {
  customStylePrefix: '',
  customStyleEnabled: false
}

function loadSettings(): AppSettings {
  try {
    const data = localStorage.getItem(STORAGE_KEY)
    if (!data) return { ...defaults }
    return { ...defaults, ...JSON.parse(data) }
  } catch {
    return { ...defaults }
  }
}

function saveSettings(settings: AppSettings): void {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(settings))
  } catch {
    // Ignore
  }
}

const settings = ref<AppSettings>(loadSettings())

watch(settings, (val) => saveSettings(val), { deep: true })

export function useSettings() {
  function setCustomStyle(prefix: string) {
    settings.value.customStylePrefix = prefix
  }

  function toggleCustomStyle(enabled: boolean) {
    settings.value.customStyleEnabled = enabled
  }

  function getEffectivePrompt(prompt: string): string {
    if (settings.value.customStyleEnabled && settings.value.customStylePrefix.trim()) {
      return `${settings.value.customStylePrefix.trim()}, ${prompt}`
    }
    return prompt
  }

  return {
    settings,
    setCustomStyle,
    toggleCustomStyle,
    getEffectivePrompt
  }
}
