<script setup lang="ts">
/**
 * Calendar heatmap: one square per day, one column per week.
 * Emits `select` with the day when a past or present square is clicked.
 */
import { computed } from 'vue'
import { buildGrid, formatDay, type Cell, type Entry } from './heatmap'
import { formatValue, type Metric } from './metrics'
import { toISODate } from './dates'

// TODO: props (metric, entries, end, weeks = 53, today = today's date) with withDefaults
// TODO: emits (select: [day: string])

/** Opacity for levels 1–4 (index 0 is unused: level 0 is drawn grey). */
const LEVEL_OPACITY = [0, 0.3, 0.55, 0.8, 1]
/** Size of a square plus the gap after it. */
const PITCH = 14

// TODO: cells = computed(() => buildGrid(...))
// TODO: width and height of the drawing
// TODO: a function for each cell's tooltip text, and a click handler
</script>

<template>
  <!-- TODO: the <svg> with one <rect class="cell"> per cell -->
  <svg />
</template>

<style scoped>
.cell {
  cursor: pointer;
}
.cell.empty {
  fill: rgba(128, 128, 128, 0.2);
}
</style>
