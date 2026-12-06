<script setup lang="ts">
/**
 * Calendar heatmap: one square per day, one column per week (Monday at the
 * top), the most recent week on the right.
 *
 * Squares are coloured in the metric's colour at 4 strengths: the closer a
 * day's value is to the goal (or to the largest value shown, when there is no
 * goal), the stronger the colour. Empty days are grey.
 *
 * Emits `select` with the day (`YYYY-MM-DD`) when a past or present square is clicked.
 */
import { computed, ref } from 'vue'
import { formatValue, isDone, type Entry, type Metric } from '@/api'
import { addDays, formatDay, fromISODate, today, toISODate } from '@/utils/dates'

const props = withDefaults(
  defineProps<{
    /** The metric being shown; supplies the colour, goal and value format. */
    metric: Metric
    /** Entries to plot. Days without an entry show as empty. */
    entries: Entry[]
    /** Last day shown, as `YYYY-MM-DD`. */
    end: string
    /** Number of week columns. 53 covers a full year. */
    weeks?: number
    /** Size of one square in SVG units. */
    cellSize?: number
    /** Hide the month/weekday labels and the legend (for small cards). */
    compact?: boolean
  }>(),
  { weeks: 53, cellSize: 12, compact: false },
)

const emit = defineEmits<{
  /** A day was clicked. */
  select: [day: string]
}>()

/** Space between squares. */
const GAP = 2
/** Opacity for strength levels 1–4. Level 0 ("no entry") uses the grey `.empty` style instead. */
const LEVEL_OPACITY = [0, 0.3, 0.55, 0.8, 1]
const WEEKDAY_LABELS = ['Mon', '', 'Wed', '', 'Fri', '', '']

/** One square of the grid. */
interface Cell {
  day: string
  x: number
  y: number
  level: number
  entry: Entry | undefined
  isFuture: boolean
}

const leftMargin = computed(() => (props.compact ? 0 : 28))
const topMargin = computed(() => (props.compact ? 0 : 16))
const pitch = computed(() => props.cellSize + GAP)
const width = computed(() => leftMargin.value + props.weeks * pitch.value)
const height = computed(() => topMargin.value + 7 * pitch.value)

/** Value that gets full colour strength: the goal, else the largest value. */
const fullStrengthValue = computed(() => {
  if (props.metric.kind === 'boolean') return 1
  return props.metric.goal ?? Math.max(1, ...props.entries.map((e) => e.value))
})

/**
 * Pick a colour strength (0–4) for a day.
 * Days below the goal never get more than level 1, so done days stand out.
 */
function levelFor(entry: Entry | undefined): number {
  if (!entry || entry.value <= 0) return 0
  if (!isDone(entry.value, props.metric.goal)) return 1
  const ratio = Math.min(entry.value / fullStrengthValue.value, 1)
  return Math.max(2, Math.ceil(ratio * 4))
}

/** The squares plus the month labels along the top. */
const grid = computed(() => {
  const entriesByDay = new Map(props.entries.map((e) => [e.day, e]))
  const endDate = fromISODate(props.end)
  const endRow = (endDate.getDay() + 6) % 7 // Monday = 0 … Sunday = 6
  const firstDay = addDays(endDate, -((props.weeks - 1) * 7 + endRow))
  const todayText = today()

  const cells: Cell[] = []
  const months: { x: number; label: string }[] = []
  for (let week = 0; week < props.weeks; week++) {
    const x = leftMargin.value + week * pitch.value
    const monday = addDays(firstDay, week * 7)
    // Label a column when it is the first week of a month (skip the last
    // couple of columns so the label isn't cut off at the right edge).
    if (monday.getDate() <= 7 && week < props.weeks - 2) {
      months.push({ x, label: monday.toLocaleDateString(undefined, { month: 'short' }) })
    }
    for (let row = 0; row < 7; row++) {
      const date = addDays(monday, row)
      if (date > endDate) break
      const day = toISODate(date)
      const entry = entriesByDay.get(day)
      cells.push({
        day,
        x,
        y: topMargin.value + row * pitch.value,
        level: levelFor(entry),
        entry,
        isFuture: day > todayText,
      })
    }
  }
  return { cells, months }
})

/** The square under the mouse, shown in the tooltip. */
const hovered = ref<Cell | null>(null)

const tooltipText = computed(() => {
  const cell = hovered.value
  if (!cell) return ''
  const value = cell.entry ? formatValue(props.metric, cell.entry.value) : 'No entry'
  return `${formatDay(cell.day)} · ${value}`
})

function onClick(cell: Cell): void {
  if (!cell.isFuture) emit('select', cell.day)
}
</script>

<template>
  <div class="heatmap" :style="compact ? { maxWidth: `${width}px` } : undefined">
    <div class="plot">
      <svg
        :viewBox="`0 0 ${width} ${height}`"
        width="100%"
        role="img"
        :aria-label="`${metric.name}: one square per day`"
        @mouseleave="hovered = null"
      >
        <template v-if="!compact">
          <text v-for="month in grid.months" :key="month.x" :x="month.x" y="10" class="label">
            {{ month.label }}
          </text>
          <text
            v-for="(label, row) in WEEKDAY_LABELS"
            :key="row"
            x="0"
            :y="topMargin + row * pitch + cellSize - 2"
            class="label"
          >
            {{ label }}
          </text>
        </template>
        <rect
          v-for="cell in grid.cells"
          :key="cell.day"
          :x="cell.x"
          :y="cell.y"
          :width="cellSize"
          :height="cellSize"
          rx="2"
          :class="[
            'cell',
            { empty: !cell.level, future: cell.isFuture, hovered: hovered === cell },
          ]"
          :fill="cell.level ? metric.color : undefined"
          :fill-opacity="cell.level ? LEVEL_OPACITY[cell.level] : undefined"
          @mouseenter="hovered = cell"
          @click="onClick(cell)"
        />
      </svg>
      <div
        v-if="hovered"
        class="tooltip"
        :style="{
          left: `${((hovered.x + cellSize / 2) / width) * 100}%`,
          top: `calc(${((hovered.y + cellSize) / height) * 100}% + 6px)`,
        }"
      >
        {{ tooltipText }}
      </div>
    </div>

    <div v-if="!compact" class="legend">
      <span>Less</span>
      <svg v-for="level in [0, 1, 2, 3, 4]" :key="level" :width="cellSize" :height="cellSize">
        <rect
          :width="cellSize"
          :height="cellSize"
          rx="2"
          :class="['cell', { empty: !level }]"
          :fill="level ? metric.color : undefined"
          :fill-opacity="level ? LEVEL_OPACITY[level] : undefined"
        />
      </svg>
      <span>More</span>
    </div>
  </div>
</template>

<style scoped>
.heatmap {
  width: 100%;
}
.plot {
  position: relative;
  line-height: 0;
}
.label {
  font-size: 9px;
  fill: rgba(var(--v-theme-on-surface), 0.6);
}
.cell {
  cursor: pointer;
}
.cell.empty {
  fill: rgba(var(--v-theme-on-surface), 0.08);
}
.cell.future {
  opacity: 0.3;
  cursor: default;
}
.cell.hovered {
  stroke: rgb(var(--v-theme-on-surface));
  stroke-width: 1;
}
.tooltip {
  position: absolute;
  transform: translateX(-50%);
  z-index: 1;
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 12px;
  line-height: 1.5;
  white-space: nowrap;
  pointer-events: none;
  background: rgb(var(--v-theme-on-surface));
  color: rgb(var(--v-theme-surface));
}
.legend {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 3px;
  margin-top: 4px;
  font-size: 11px;
  opacity: 0.8;
}
.legend span {
  margin: 0 4px;
}
</style>
