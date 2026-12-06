<script setup lang="ts">
/**
 * GitHub-style calendar heatmap: one column per week, one row per weekday.
 * Sequential encoding in a single hue (the metric's color), 4 intensity steps.
 */
import { computed, ref } from 'vue'
import type { Entry, Metric } from '@/api'
import { formatValue, isDone } from '@/api'
import { addDays, formatDay, fromISO, toISO } from '@/utils/dates'

const props = withDefaults(
  defineProps<{
    metric: Metric
    entries: Entry[]
    end: string // last day shown (inclusive)
    weeks?: number
    cell?: number
    compact?: boolean
  }>(),
  { weeks: 53, cell: 12, compact: false },
)
const emit = defineEmits<{ select: [day: string] }>()

const GAP = 2
const LEFT = computed(() => (props.compact ? 0 : 28))
const TOP = computed(() => (props.compact ? 0 : 16))
const pitch = computed(() => props.cell + GAP)

const byDay = computed(() => new Map(props.entries.map((e) => [e.day, e])))

/** Reference value for full intensity: the goal, or the max in range. */
const ref100 = computed(() => {
  if (props.metric.kind === 'boolean') return 1
  if (props.metric.goal) return props.metric.goal
  return Math.max(1, ...props.entries.map((e) => e.value))
})

interface Cell {
  day: string
  x: number
  y: number
  level: number // 0 = none, 1..4
  entry?: Entry
  future: boolean
}

const grid = computed(() => {
  const endDate = fromISO(props.end)
  // Monday-first rows: 0 = Mon ... 6 = Sun
  const endRow = (endDate.getDay() + 6) % 7
  const start = addDays(endDate, -((props.weeks - 1) * 7 + endRow))
  const todayIso = toISO(new Date())
  const cells: Cell[] = []
  const months: { x: number; label: string }[] = []
  let lastMonth = -1
  for (let w = 0; w < props.weeks; w++) {
    for (let r = 0; r < 7; r++) {
      const d = addDays(start, w * 7 + r)
      if (d > endDate) break
      const day = toISO(d)
      if (r === 0 && d.getMonth() !== lastMonth) {
        lastMonth = d.getMonth()
        if (w < props.weeks - 2)
          months.push({
            x: LEFT.value + w * pitch.value,
            label: d.toLocaleDateString(undefined, { month: 'short' }),
          })
      }
      const entry = byDay.value.get(day)
      let level = 0
      if (entry && entry.value > 0) {
        level = isDone(entry.value, props.metric.goal)
          ? Math.max(2, Math.ceil(4 * Math.min(entry.value / ref100.value, 1)))
          : 1
        if (props.metric.kind === 'boolean') level = 4
      }
      cells.push({
        day,
        x: LEFT.value + w * pitch.value,
        y: TOP.value + r * pitch.value,
        level,
        entry,
        future: day > todayIso,
      })
    }
  }
  return { cells, months }
})

const width = computed(() => LEFT.value + props.weeks * pitch.value)
const height = computed(() => TOP.value + 7 * pitch.value)
const OPACITY = [0, 0.3, 0.55, 0.8, 1]

const hover = ref<Cell | null>(null)
const tooltip = computed(() => {
  const c = hover.value
  if (!c) return ''
  const v = c.entry ? formatValue(props.metric, c.entry.value) : 'No entry'
  return `${formatDay(c.day)} · ${v}`
})
</script>

<template>
  <div class="heatmap" :style="compact ? { maxWidth: width + 'px' } : undefined">
    <div class="plot">
      <svg
        :viewBox="`0 0 ${width} ${height}`"
        width="100%"
        role="img"
        :aria-label="`${metric.name} calendar heatmap`"
        @mouseleave="hover = null"
      >
        <template v-if="!compact">
          <text v-for="m in grid.months" :key="m.x" :x="m.x" y="10" class="axis-label">
            {{ m.label }}
          </text>
          <text
            v-for="(lbl, r) in ['Mon', '', 'Wed', '', 'Fri', '', '']"
            :key="r"
            x="0"
            :y="TOP + r * pitch + cell - 2"
            class="axis-label"
          >
            {{ lbl }}
          </text>
        </template>
        <rect
          v-for="c in grid.cells"
          :key="c.day"
          :x="c.x"
          :y="c.y"
          :width="cell"
          :height="cell"
          rx="2"
          :class="['cell', { empty: c.level === 0, future: c.future, hovered: hover === c }]"
          :fill="c.level ? metric.color : undefined"
          :fill-opacity="c.level ? OPACITY[c.level] : undefined"
          @mouseenter="hover = c"
          @click="!c.future && emit('select', c.day)"
        />
      </svg>
      <div
        v-if="hover"
        class="tooltip"
        :style="{
          left: `${((hover.x + cell / 2) / width) * 100}%`,
          top: `calc(${((hover.y + cell) / height) * 100}% + 6px)`,
        }"
      >
        {{ tooltip }}
      </div>
    </div>
    <div v-if="!compact" class="legend">
      <span>Less</span>
      <svg v-for="l in [0, 1, 2, 3, 4]" :key="l" :width="cell" :height="cell">
        <rect
          :width="cell"
          :height="cell"
          rx="2"
          :class="['cell', { empty: l === 0 }]"
          :fill="l ? metric.color : undefined"
          :fill-opacity="OPACITY[l]"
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
.axis-label {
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
  white-space: nowrap;
  pointer-events: none;
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 12px;
  background: rgb(var(--v-theme-on-surface));
  color: rgb(var(--v-theme-surface));
  line-height: 1.5;
  z-index: 2;
}
.legend {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 3px;
  font-size: 11px;
  opacity: 0.8;
  margin-top: 4px;
}
.legend span {
  margin: 0 4px;
}
</style>
