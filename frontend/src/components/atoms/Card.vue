<script setup lang="ts">
defineProps<{
  elevation?: 'none' | 'sm' | 'default' | 'md' | 'lg' | 'xl'
  padding?: 'none' | 'sm' | 'md' | 'lg' | 'xl'
  hover?: boolean
  glass?: boolean
}>()
</script>

<template>
  <div
    class="card"
    :class="[
      `elevation-${elevation || 'default'}`,
      `padding-${padding || 'md'}`,
      { 'hover-effect': hover, 'glass-card': glass }
    ]"
  >
    <slot />
  </div>
</template>

<style scoped>
.card {
  background: var(--colors-surface-card);
  border-radius: var(--borders-radius-lg);
  transition: all var(--animation-duration-DEFAULT) var(--animation-easing-smooth);
}

.elevation-none {
  box-shadow: var(--shadows-none);
  border: var(--borders-width-thin) solid var(--colors-surface-divider);
}

.elevation-sm {
  box-shadow: var(--shadows-sm);
  border: var(--borders-width-thin) solid transparent;
}

.elevation-default {
  box-shadow: var(--shadows-DEFAULT);
  border: var(--borders-width-thin) solid transparent;
}

.elevation-md {
  box-shadow: var(--shadows-md);
  border: var(--borders-width-thin) solid transparent;
}

.elevation-lg {
  box-shadow: var(--shadows-lg);
  border: var(--borders-width-thin) solid transparent;
}

.elevation-xl {
  box-shadow: var(--shadows-xl);
  border: var(--borders-width-thin) solid transparent;
}

.padding-none { padding: 0; }
.padding-sm { padding: var(--spacing-3); }
.padding-md { padding: var(--spacing-5); }
.padding-lg { padding: var(--spacing-7); }
.padding-xl { padding: var(--spacing-9); }

.glass-card {
  background: var(--colors-surface-card-glass);
  backdrop-filter: blur(20px) saturate(180%);
  -webkit-backdrop-filter: blur(20px) saturate(180%);
  border: 1px solid oklch(1 0 0 / 0.18);
  box-shadow: var(--shadows-lg),
              inset 0 1px 0 oklch(1 0 0 / 0.1);
}

@media (prefers-color-scheme: dark) {
  .glass-card {
    background: oklch(0.2 0.015 265 / 0.55);
    border: 1px solid oklch(1 0 0 / 0.06);
    box-shadow: var(--shadows-lg),
                inset 0 1px 0 oklch(1 0 0 / 0.04);
  }
}

.hover-effect {
  cursor: pointer;
}

.hover-effect:hover {
  transform: translateY(-2px);
}

.hover-effect:hover.elevation-none {
  border-color: var(--colors-neutral-300);
}

.hover-effect:hover:not(.elevation-none) {
  box-shadow: var(--shadows-xl);
}

.hover-effect:hover.glass-card {
  box-shadow: var(--shadows-xl),
              inset 0 1px 0 oklch(1 0 0 / 0.15);
  border-color: oklch(1 0 0 / 0.25);
}

.hover-effect:active {
  transform: translateY(0);
}
</style>
