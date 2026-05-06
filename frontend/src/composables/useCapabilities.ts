import { ref, computed } from 'vue'
import type { Ref } from 'vue'
import { api } from '../services/api'

interface CapabilityInfo {
  status: 'available' | 'unavailable' | 'unknown'
  message: string
}

interface Capabilities {
  image_generation: CapabilityInfo
  image_editing: CapabilityInfo
  image_analysis: CapabilityInfo
}

const capabilities = ref<Capabilities | null>(null)
const isLoading = ref(false)
const isLoaded = ref(false)

export interface UseCapabilitiesReturn {
  capabilities: Ref<Capabilities | null>
  isLoading: Ref<boolean>
  isLoaded: Ref<boolean>
  isImageGenerationAvailable: Ref<boolean>
  isImageEditingAvailable: Ref<boolean>
  isImageAnalysisAvailable: Ref<boolean>
  loadCapabilities: () => Promise<void>
}

export function useCapabilities(): UseCapabilitiesReturn {
  async function loadCapabilities() {
    if (isLoaded.value) return
    isLoading.value = true
    try {
      const res = await fetch(`${import.meta.env.DEV ? 'http://localhost:8001' : ''}/api/capabilities`)
      capabilities.value = await res.json()
      isLoaded.value = true
    } catch {
      // On error, assume unknown
      capabilities.value = {
        image_generation: { status: 'unknown', message: '无法检测服务状态' },
        image_editing: { status: 'unknown', message: '无法检测服务状态' },
        image_analysis: { status: 'unknown', message: '无法检测服务状态' }
      }
    } finally {
      isLoading.value = false
    }
  }

  const isImageGenerationAvailable = computed(() =>
    capabilities.value?.image_generation.status === 'available'
  )

  const isImageEditingAvailable = computed(() =>
    capabilities.value?.image_editing.status === 'available'
  )

  const isImageAnalysisAvailable = computed(() =>
    capabilities.value?.image_analysis.status === 'available'
  )

  return {
    capabilities,
    isLoading,
    isLoaded,
    isImageGenerationAvailable,
    isImageEditingAvailable,
    isImageAnalysisAvailable,
    loadCapabilities
  }
}
