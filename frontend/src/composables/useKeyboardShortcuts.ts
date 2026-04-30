import { onMounted, onUnmounted } from 'vue'

export interface KeyboardShortcut {
  key: string
  ctrl?: boolean
  shift?: boolean
  alt?: boolean
  meta?: boolean
  handler: () => void
  description: string
}

export function useKeyboardShortcuts(shortcuts: KeyboardShortcut[]) {
  function handleKeydown(event: KeyboardEvent) {
    for (const shortcut of shortcuts) {
      const keyMatch = event.key.toLowerCase() === shortcut.key.toLowerCase()
      const ctrlMatch = !!shortcut.ctrl === (event.ctrlKey || event.metaKey)
      const shiftMatch = !!shortcut.shift === event.shiftKey
      const altMatch = !!shortcut.alt === event.altKey

      if (keyMatch && ctrlMatch && shiftMatch && altMatch) {
        event.preventDefault()
        shortcut.handler()
        return
      }
    }
  }

  onMounted(() => {
    window.addEventListener('keydown', handleKeydown)
  })

  onUnmounted(() => {
    window.removeEventListener('keydown', handleKeydown)
  })

  return {
    shortcuts
  }
}

// Common shortcuts preset for the image generator
export function useImageGeneratorShortcuts(options: {
  onNewImage: () => void
  onRegenerate: () => void
  onDownload: () => void
  onZoom: () => void
  onHistory: () => void
  onTemplates: () => void
}) {
  return useKeyboardShortcuts([
    {
      key: 'n',
      handler: options.onNewImage,
      description: 'New image'
    },
    {
      key: 'r',
      handler: options.onRegenerate,
      description: 'Regenerate'
    },
    {
      key: 'd',
      handler: options.onDownload,
      description: 'Download'
    },
    {
      key: 'z',
      handler: options.onZoom,
      description: 'Zoom'
    },
    {
      key: 'h',
      handler: options.onHistory,
      description: 'Toggle history'
    },
    {
      key: 't',
      handler: options.onTemplates,
      description: 'Templates'
    },
    {
      key: '?',
      shift: true,
      handler: () => {}, // Handled separately
      description: 'Show shortcuts help'
    }
  ])
}