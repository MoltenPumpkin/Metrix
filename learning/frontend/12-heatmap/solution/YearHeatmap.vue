<script setup lang="ts">
/**
 * Calendar heatmap: one square per day, one column per week.
 * Emits `select` with the day when a past or present square is clicked.
 */
import { computed } from 'vue'
import { buildGrid, formatDay, type Cell, type Entry } from './heatmap'
import { formatValue, type Metric } from './metrics'
import { toISODate } from './dates'

const props = withDefaults(
  defineProps<{
    metric: Metric
    entries: Entry[]
    /** Last day shown, `YYYY-MM-DD`. */
    end: string
    /** Number of week columns. */
    weeks?: number
    /** Today, `YYYY-MM-DD`; later days can't be clicked. */
    today?: string
  }>(),
  { weeks: 53, today: () => toISODate(new Date()) },
)

const emit = defineEmits<{
  select: [day: string]
}>()

/** Opacity for levels 1–4 (index 0 is unused: level 0 is drawn grey). */
const LEVEL_OPACITY = [0, 0.3, 0.55, 0.8, 1]
/** Size of a square plus the gap after it. */
const PITCH = 14

const cells = computed(() =>
  buildGrid({
    metric: props.metric,
    entries: props.entries,
    end: props.end,
    weeks: props.weeks,
    today: props.today,
  }),
)

const width = computed(() => props.weeks * PITCH)
const height = 7 * PITCH

function tooltip(cell: Cell): string {
  const value = cell.entry ? formatValue(props.metric, cell.entry.value) : 'No entry'
  return `${formatDay(cell.day)} · ${value}`
}

function onClick(cell: Cell): void {
  if (!cell.isFuture) emit('select', cell.day)
}
</script>

<template>
  <svg
    :viewBox="`0 0 ${width} ${height}`"
    width="100%"
    role="img"
    :aria-label="`${metric.name}: one square per day`"
  >
    <rect
      v-for="cell in cells"
      :key="cell.day"
      :data-day="cell.day"
      :x="cell.week * PITCH"
      :y="cell.row * PITCH"
      width="12"
      height="12"
      rx="2"
      :class="['cell', { empty: cell.level === 0 }]"
      :fill="cell.level ? metric.color : undefined"
      :fill-opacity="cell.level ? LEVEL_OPACITY[cell.level] : undefined"
      @click="onClick(cell)"
    >
      <title>{{ tooltip(cell) }}</title>
    </rect>
  </svg>
</template>

<style scoped>
.cell {
  cursor: pointer;
}
.cell.empty {
  fill: rgba(128, 128, 128, 0.2);
}
</style>
