<script setup lang="ts">
/**
 * Detail page for one metric: summary numbers, a full-year heatmap and a
 * table of entries. Clicking a day or a row opens the entry dialog.
 */
import { computed, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { api, formatValue, type Entry, type Metric, type MetricStats } from '@/api'
import EntryDialog from '@/components/EntryDialog.vue'
import MetricFormDialog from '@/components/MetricFormDialog.vue'
import YearHeatmap from '@/components/YearHeatmap.vue'
import { formatDay, today } from '@/utils/dates'

const props = defineProps<{
  /** The metric's id, from the `/metrics/:id` route. */
  id: number
}>()

const router = useRouter()

const metric = ref<Metric | null>(null)
const entries = ref<Entry[]>([])
const stats = ref<MetricStats | null>(null)
const error = ref('')

const editing = ref(false)
const confirmingDelete = ref(false)
/** The day open in the entry dialog, or `null` when it's closed. */
const selectedDay = ref<string | null>(null)

/** Fetch the metric, its entries and its stats (last 365 days). */
async function load(): Promise<void> {
  try {
    const [m, e, s] = await Promise.all([
      api.getMetric(props.id),
      api.listEntries(props.id),
      api.getStats(props.id),
    ])
    metric.value = m
    entries.value = e
    stats.value = s
  } catch (e) {
    error.value = (e as Error).message
  }
}
watch(() => props.id, load, { immediate: true })

/** Newest entries first, for the table. */
const entriesNewestFirst = computed(() => entries.value.toReversed())

const tableHeaders = [
  { title: 'Day', key: 'day' },
  { title: 'Value', key: 'value' },
  { title: 'Note', key: 'note', sortable: false },
]

/** Description, goal and unit joined into one line under the title. */
const subtitle = computed(() => {
  const m = metric.value
  if (!m) return ''
  const parts = [m.description]
  if (m.goal !== null) parts.push(`Goal ${formatValue(m, m.goal)} / day`)
  return parts.filter(Boolean).join(' · ')
})

/** The numbers shown in the row of tiles. Totals only make sense for numbers. */
const tiles = computed(() => {
  const s = stats.value
  const m = metric.value
  if (!s || !m) return []
  const result = [
    { label: 'Current streak', value: `${s.current_streak} d` },
    { label: 'Longest streak', value: `${s.longest_streak} d` },
    { label: 'Days done', value: `${s.days_done} / ${s.days_in_range}` },
    { label: 'Completion', value: `${Math.round(s.completion_rate * 100)}%` },
  ]
  if (m.kind === 'number') {
    result.push({ label: 'Total', value: formatValue(m, Math.round(s.total * 10) / 10) })
    result.push({ label: 'Average', value: formatValue(m, Math.round(s.average * 10) / 10) })
  }
  return result
})

function onEdited(): void {
  editing.value = false
  void load()
}

function onEntrySaved(): void {
  selectedDay.value = null
  void load()
}

async function deleteMetric(): Promise<void> {
  await api.deleteMetric(props.id)
  await router.push({ name: 'dashboard' })
}
</script>

<template>
  <v-container v-if="metric">
    <div class="d-flex align-center ga-3 mb-4">
      <v-btn icon="mdi-arrow-left" variant="text" :to="{ name: 'dashboard' }" aria-label="Back" />
      <v-avatar :color="metric.color" variant="tonal" rounded="lg">
        <v-icon :icon="metric.icon" />
      </v-avatar>
      <div>
        <h1 class="text-h5">{{ metric.name }}</h1>
        <div class="text-medium-emphasis text-body-2">{{ subtitle }}</div>
      </div>
      <v-spacer />
      <v-btn icon="mdi-pencil" variant="text" aria-label="Edit" @click="editing = true" />
      <v-btn
        icon="mdi-delete"
        variant="text"
        aria-label="Delete"
        @click="confirmingDelete = true"
      />
    </div>

    <v-row dense class="mb-2">
      <v-col v-for="tile in tiles" :key="tile.label" cols="6" sm="4" md="2">
        <v-card variant="tonal" class="pa-3">
          <div class="text-h6">{{ tile.value }}</div>
          <div class="text-caption text-medium-emphasis">{{ tile.label }}</div>
        </v-card>
      </v-col>
    </v-row>

    <v-card class="pa-4 mb-4">
      <YearHeatmap
        :metric="metric"
        :entries="entries"
        :end="today()"
        @select="selectedDay = $event"
      />
      <div class="text-caption text-medium-emphasis mt-1">Click a day to log or edit it.</div>
    </v-card>

    <v-card title="Entries">
      <v-data-table
        :headers="tableHeaders"
        :items="entriesNewestFirst"
        density="compact"
        :items-per-page="10"
        @click:row="(_: unknown, row: { item: Entry }) => (selectedDay = row.item.day)"
      >
        <template #[`item.day`]="{ item }">{{ formatDay(item.day) }}</template>
        <template #[`item.value`]="{ item }">{{ formatValue(metric, item.value) }}</template>
      </v-data-table>
    </v-card>

    <MetricFormDialog :open="editing" :metric="metric" @close="editing = false" @saved="onEdited" />
    <EntryDialog
      :metric="metric"
      :day="selectedDay"
      :entry="entries.find((e) => e.day === selectedDay)"
      @close="selectedDay = null"
      @saved="onEntrySaved"
    />
    <v-dialog v-model="confirmingDelete" max-width="400">
      <v-card
        title="Delete metric?"
        :text="`This permanently deletes ${metric.name} and all its entries.`"
      >
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="confirmingDelete = false">Cancel</v-btn>
          <v-btn color="error" @click="deleteMetric">Delete</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </v-container>

  <v-container v-else-if="error">
    <v-alert type="error">{{ error }}</v-alert>
  </v-container>
</template>
