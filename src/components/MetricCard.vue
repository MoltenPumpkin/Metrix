<script setup lang="ts">
import { computed } from 'vue'
import { api, formatValue, isDone, type Entry, type Metric, type MetricStats } from '@/api'
import YearHeatmap from './YearHeatmap.vue'
import { today } from '@/utils/dates'

const props = defineProps<{ metric: Metric; entries: Entry[]; stats: MetricStats | null }>()
const emit = defineEmits<{ changed: []; log: [day: string] }>()

const todayIso = today()
const todayEntry = computed(() => props.entries.find((e) => e.day === todayIso))
const doneToday = computed(
  () => !!todayEntry.value && isDone(todayEntry.value.value, props.metric.goal),
)

async function toggleToday() {
  if (doneToday.value) await api.deleteEntry(props.metric.id, todayIso)
  else await api.setEntry(props.metric.id, todayIso, 1)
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
      <v-card-subtitle>
        <template v-if="metric.source === 'activity'">
          <v-icon size="x-small" icon="mdi-sync" /> Synced
        </template>
        <template v-else>{{ metric.description || 'Manual' }}</template>
      </v-card-subtitle>
      <template #append>
        <template v-if="metric.source === 'manual'">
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
            @click.prevent.stop="emit('log', todayIso)"
          >
            {{ todayEntry ? formatValue(metric, todayEntry.value) : 'Log today' }}
          </v-btn>
        </template>
      </template>
    </v-card-item>

    <v-card-text>
      <YearHeatmap
        :metric="metric"
        :entries="entries"
        :end="todayIso"
        :weeks="26"
        :cell="10"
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
