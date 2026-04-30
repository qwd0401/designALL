import { ref, onMounted, onUnmounted, watch, Ref } from 'vue'

interface LazyImageOptions {
  rootMargin?: string
  threshold?: number
}

export function useLazyImage(
  src: Ref<string>,
  options: LazyImageOptions = {}
) {
  const { rootMargin = '100px', threshold = 0.1 } = options
  const imageRef = ref<HTMLImageElement | null>(null)
  const isLoaded = ref(false)
  const isIntersected = ref(false)
  const currentSrc = ref('')

  let observer: IntersectionObserver | null = null

  function setupObserver() {
    if (!imageRef.value) return

    observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            isIntersected.value = true
            observer?.unobserve(entry.target)
          }
        })
      },
      { rootMargin, threshold }
    )

    observer.observe(imageRef.value)
  }

  function loadImage() {
    if (isLoaded.value) return
    if (!src.value) return

    const img = new Image()
    img.onload = () => {
      currentSrc.value = src.value
      isLoaded.value = true
    }
    img.src = src.value
  }

  onMounted(() => {
    setupObserver()
  })

  onUnmounted(() => {
    observer?.disconnect()
  })

  watch(
    [isIntersected, src],
    ([intersected, s]) => {
      if (intersected && s) {
        loadImage()
      }
    },
    { immediate: true }
  )

  return {
    imageRef,
    isLoaded,
    currentSrc
  }
}
