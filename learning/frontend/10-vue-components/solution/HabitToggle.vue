<script setup lang="ts">
/**
 * A button that shows whether a habit is done today. Clicking it asks the
 * parent to change the state by emitting `toggle` with the new value.
 */
const props = defineProps<{
  /** Whether the habit is done. Owned by the parent. */
  done: boolean
  label: string
}>()

const emit = defineEmits<{
  /** The user clicked; `done` is the state they want. */
  toggle: [done: boolean]
}>()

function onClick(): void {
  emit('toggle', !props.done)
}
</script>

<template>
  <button type="button" :aria-pressed="done" @click="onClick">
    {{ done ? '✓' : '○' }} {{ label }}
  </button>
</template>
