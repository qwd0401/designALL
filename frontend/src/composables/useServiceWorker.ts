import { ref, onMounted } from 'vue'

const isOffline = ref(false)
const swRegistration = ref<ServiceWorkerRegistration | null>(null)

export function useServiceWorker() {
  async function register() {
    if ('serviceWorker' in navigator) {
      try {
        const registration = await navigator.serviceWorker.register('/sw.js', {
          scope: '/'
        })
        swRegistration.value = registration
        console.log('Service Worker registered:', registration)
      } catch (error) {
        console.error('Service Worker registration failed:', error)
      }
    }
  }

  function checkOnlineStatus() {
    isOffline.value = !navigator.onLine
  }

  function setupListeners() {
    window.addEventListener('online', () => {
      isOffline.value = false
    })

    window.addEventListener('offline', () => {
      isOffline.value = true
    })
  }

  onMounted(() => {
    register()
    checkOnlineStatus()
    setupListeners()
  })

  return {
    isOffline,
    swRegistration
  }
}