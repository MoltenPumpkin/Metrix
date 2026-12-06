<script setup lang="ts">
/**
 * A number with a label underneath, e.g. "3 d / Current streak".
 */
defineProps<{
  label: string
  value: string | number
}>()
</script>

<template>
  <div class="stat-tile">
    <div class="value">{{ value }}</div>
    <div class="label">{{ label }}</div>
  </div>
</template>

<style scoped>
.stat-tile {
  display: inline-block;
  padding: 8px 12px;
}
.value {
  font-size: 1.25rem;
  font-weight: 600;
}
.label {
  opacity: 0.7;
}
</style>
