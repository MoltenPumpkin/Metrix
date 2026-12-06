<script setup lang="ts">
/** Days done per month (or total value per month) as simple bars. */
import { computed, ref } from 'vue'
import { isDone, type Entry, type Metric } from '@/api'
import { fromISO } from '@/utils/dates'

const props = defineProps<{ metric: Metric; entries: Entry[]; start: string; end: string }>()
const mode = ref<'days' | 'total'>('days')

const months = computed(() => {
  const out: { key: string; label: string; days: number; total: number }[] = []
  const s = fromISO(props.start)
  const e = fromISO(props.end)
  const cur = new Date(s.getFullYear(), s.getMonth(), 1)
  while (cur <= e) {
    out.push({
      key: `${cur.getFullYear()}-${String(cur.getMonth() + 1).padStart(2, '0')}`,
      label: cur.toLocaleDateString(undefined, { month: 'short', year: '2-digit' }),
      days: 0,
      total: 0,
    })
    cur.setMonth(cur.getMonth() + 1)
  }
  const idx = new Map(out.map((m, i) => [m.key, i]))
  for (const en of props.entries) {
    const m = out[idx.get(en.day.slice(0, 7)) ?? -1]
    if (!m) continue
    m.total += en.value
    if (isDone(en.value, props.metric.goal)) m.days += 1
  }
  return out
})

const values = computed(() => months.value.map((m) => (mode.value === 'days' ? m.days : m.total)))
const max = computed(() => Math.max(1, ...values.value))
const W = 640
const H = 160
const PAD_B = 20
const PAD_T = 16
const slot = computed(() => W / months.value.length)
const barW = computed(() => Math.min(28, slot.value - 6))
const hover = ref<number | null>(null)

const fmt = (v: number) => (Number.isInteger(v) ? String(v) : v.toFixed(1))
</script>

<template>
  <div>
    <div class="d-flex align-center mb-2">
      <div class="text-subtitle-1">By month</div>
      <v-spacer />
      <v-btn-toggle
        v-if="metric.kind !== 'boolean'"
        v-model="mode"
        density="compact"
        mandatory
        variant="outlined"
        divided
      >
        <v-btn value="days" size="small">Days done</v-btn>
        <v-btn value="total" size="small">Total</v-btn>
      </v-btn-toggle>
    </div>
    <svg
      :viewBox="`0 0 ${W} ${H}`"
      width="100%"
      role="img"
      :aria-label="`${metric.name} by month`"
      @mouseleave="hover = null"
    >
      <line :x1="0" :x2="W" :y1="H - PAD_B" :y2="H - PAD_B" class="baseline" />
      <g v-for="(m, i) in months" :key="m.key" @mouseenter="hover = i">
        <rect :x="i * slot" y="0" :width="slot" :height="H" fill="transparent" />
        <path
          v-if="values[i]! > 0"
          :d="
            (() => {
              const h = Math.max(2, ((H - PAD_B - PAD_T) * values[i]!) / max)
              const x = i * slot + (slot - barW) / 2
              const y = H - PAD_B - h
              const r = Math.min(4, h, barW / 2)
              return `M${x},${H - PAD_B} V${y + r} Q${x},${y} ${x + r},${y} H${x + barW - r} Q${x + barW},${y} ${x + barW},${y + r} V${H - PAD_B} Z`
            })()
          "
          :fill="metric.color"
          :fill-opacity="hover === null || hover === i ? 1 : 0.5"
        />
        <text
          v-if="hover === i"
          :x="i * slot + slot / 2"
          :y="H - PAD_B - Math.max(2, ((H - PAD_B - PAD_T) * values[i]!) / max) - 4"
          text-anchor="middle"
          class="value"
        >
          {{ fmt(values[i]!)
          }}{{ mode === 'days' ? ' days' : metric.unit ? ' ' + metric.unit : '' }}
        </text>
        <text :x="i * slot + slot / 2" :y="H - 6" text-anchor="middle" class="axis">
          {{ m.label }}
        </text>
      </g>
    </svg>
  </div>
</template>

<style scoped>
.baseline {
  stroke: rgba(var(--v-theme-on-surface), 0.2);
}
.axis {
  font-size: 10px;
  fill: rgba(var(--v-theme-on-surface), 0.6);
}
.value {
  font-size: 11px;
  font-weight: 600;
  fill: rgb(var(--v-theme-on-surface));
}
</style>
