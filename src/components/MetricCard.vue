<script setup lang="ts">
/**
 * Dashboard card for one metric: name, a half-year heatmap, streaks, and a
 * button to log today.
 *
 * Clicking the card header opens the metric's page. For yes/no habits the
 * button toggles today directly; for number metrics it emits `log` so the
 * parent can open the entry dialog.
 */
import { computed } from 'vue'
import { api, formatValue, isDone, type Entry, type Metric, type MetricStats } from '@/api'
import { today } from '@/utils/dates'
import YearHeatmap from './YearHeatmap.vue'

const props = defineProps<{
  metric: Metric
  /** The metric's recent entries (at least the last 26 weeks). */
  entries: Entry[]
  /** The metric's stats, or `null` while loading. */
  stats: MetricStats | null
}>()

const emit = defineEmits<{
  /** Today's entry was toggled; the parent should reload this metric. */
  changed: []
  /** The user wants to log or edit `day`. */
  log: [day: string]
}>()

const todayText = today()
const todayEntry = computed(() => props.entries.find((e) => e.day === todayText))
const doneToday = computed(
  () => todayEntry.value !== undefined && isDone(todayEntry.value.value, props.metric.goal),
)

/** Mark today done, or undo it. Only used for yes/no habits. */
async function toggleToday(): Promise<void> {
  if (doneToday.value) await api.deleteEntry(props.metric.id, todayText)
  else await api.setEntry(props.metric.id, todayText, 1)
  emit('changed')
}
</script>

<template>
  <v-card class="h-100">
    <v-card-item :to="{ name: 'metric', params: { id: metric.id } }">
      <template #prepend>
        <v-avatar :color="metric.color" variant="tonal" rounded="lg">
          <v-icon :icon="metric.icon" />
        </v-avatar>
      </template>
      <v-card-title>{{ metric.name }}</v-card-title>
      <v-card-subtitle>{{ metric.description }}</v-card-subtitle>
      <template #append>
        <v-btn
          v-if="metric.kind === 'boolean'"
          :icon="doneToday ? 'mdi-check-circle' : 'mdi-circle-outline'"
          :color="doneToday ? metric.color : undefined"
          variant="text"
          :aria-label="doneToday ? 'Mark today not done' : 'Mark today done'"
          @click.prevent.stop="toggleToday"
        />
        <v-btn
          v-else
          variant="tonal"
          size="small"
          :color="doneToday ? metric.color : undefined"
          @click.prevent.stop="emit('log', todayText)"
        >
          {{ todayEntry ? formatValue(metric, todayEntry.value) : 'Log today' }}
        </v-btn>
      </template>
    </v-card-item>

    <v-card-text>
      <YearHeatmap
        :metric="metric"
        :entries="entries"
        :end="todayText"
        :weeks="26"
        :cell-size="10"
        compact
        @select="emit('log', $event)"
      />
      <div v-if="stats" class="d-flex ga-6 mt-3 text-body-2">
        <div>
          <div class="text-h6">{{ stats.current_streak }}</div>
          <div class="text-medium-emphasis">current streak</div>
        </div>
        <div>
          <div class="text-h6">{{ stats.longest_streak }}</div>
          <div class="text-medium-emphasis">best streak</div>
        </div>
        <div>
          <div class="text-h6">{{ stats.days_done }}</div>
          <div class="text-medium-emphasis">days in past year</div>
        </div>
      </div>
    </v-card-text>
  </v-card>
</template>
