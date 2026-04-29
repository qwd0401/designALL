<script setup lang="ts">
defineProps<{
  name?: string
  mode?: 'default' | 'out-in' | 'in-out'
  appear?: boolean
}>()
</script>

<template>
  <Transition
    :name="name || 'fade'"
    :mode="mode || 'default'"
    :appear="appear"
  >
    <slot />
  </Transition>
</template>

<style>
/* Fade */
.fade-enter-active,
.fade-leave-active {
  transition: opacity var(--animation-duration-fast) var(--animation-easing-easeOut);
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

/* Slide Up */
.slide-up-enter-active,
.slide-up-leave-active {
  transition: all var(--animation-duration-fast) var(--animation-easing-easeOut);
}

.slide-up-enter-from,
.slide-up-leave-to {
  opacity: 0;
  transform: translateY(10px);
}

/* Slide Right */
.slide-right-enter-active,
.slide-right-leave-active {
  transition: all var(--animation-duration-fast) var(--animation-easing-easeOut);
}

.slide-right-enter-from,
.slide-right-leave-to {
  opacity: 0;
  transform: translateX(-20px);
}

/* Scale */
.scale-enter-active,
.scale-leave-active {
  transition: all var(--animation-duration-fast) var(--animation-easing-easeOut);
}

.scale-enter-from,
.scale-leave-to {
  opacity: 0;
  transform: scale(0.95);
}

/* List */
.list-enter-active,
.list-leave-active {
  transition: all var(--animation-duration-fast) var(--animation-easing-easeOut);
}

.list-enter-from,
.list-leave-to {
  opacity: 0;
  transform: translateX(-10px);
}

.list-move {
  transition: transform var(--animation-duration-fast) var(--animation-easing-easeOut);
}
</style>
