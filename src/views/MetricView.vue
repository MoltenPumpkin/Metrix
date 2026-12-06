<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { api, formatValue, type Entry, type Metric, type MetricStats } from '@/api'
import { addDays, formatDay, toISO, today } from '@/utils/dates'
import YearHeatmap from '@/components/YearHeatmap.vue'
import MonthlyBars from '@/components/MonthlyBars.vue'
import MetricFormDialog from '@/components/MetricFormDialog.vue'
import EntryDialog from '@/components/EntryDialog.vue'

const props = defineProps<{ id: number }>()
const router = useRouter()

const metric = ref<Metric | null>(null)
const entries = ref<Entry[]>([])
const stats = ref<MetricStats | null>(null)
const error = ref('')
const editing = ref(false)
const confirmDelete = ref(false)
const selectedDay = ref<string | null>(null)

// "past" = rolling last 12 months; otherwise a calendar year.
const thisYear = new Date().getFullYear()
const period = ref<'past' | number>('past')
const periods = [
  { title: 'Past 12 months', value: 'past' },
  ...[0, 1, 2, 3, 4].map((i) => ({ title: String(thisYear - i), value: thisYear - i })),
]
const range = computed(() => {
  if (period.value === 'past') return { start: toISO(addDays(new Date(), -364)), end: today() }
  return { start: `${period.value}-01-01`, end: `${period.value}-12-31` }
})
const weeks = computed(() => (period.value === 'past' ? 53 : 54))

async function load() {
  try {
    const { start, end } = range.value
    const [m, e, s] = await Promise.all([
      api.getMetric(props.id),
      api.entries(props.id, start, end),
      api.stats(props.id, start, end),
    ])
    metric.value = m
    entries.value = e
    stats.value = s
  } catch (e) {
    error.value = (e as Error).message
  }
}
watch([() => props.id, range], load, { immediate: true })

const recent = computed(() => [...entries.value].reverse())
const headers = [
  { title: 'Day', key: 'day' },
  { title: 'Value', key: 'value' },
  { title: 'Note', key: 'note', sortable: false },
]

function afterEdit() {
  editing.value = false
  load()
}

function afterEntry() {
  selectedDay.value = null
  load()
}

async function remove() {
  await api.deleteMetric(props.id)
  router.push({ name: 'dashboard' })
}

async function toggleArchive() {
  if (!metric.value) return
  metric.value = await api.updateMetric(props.id, { archived: !metric.value.archived })
}

const subtitle = computed(() => {
  const m = metric.value
  if (!m) return ''
  const parts = [m.description]
  if (m.goal != null) parts.push(`Goal ${formatValue(m, m.goal)} / day`)
  if (m.source === 'activity')
    parts.push(`Synced from ${m.activity_filter?.types?.join(', ') || 'all activities'}`)
  return parts.filter(Boolean).join(' · ')
})

const tiles = computed(() => {
  const s = stats.value
  const m = metric.value
  if (!s || !m) return []
  const out = [
    { label: 'Current streak', value: `${s.current_streak} d` },
    { label: 'Longest streak', value: `${s.longest_streak} d` },
    { label: 'Days done', value: `${s.days_done} / ${s.days_in_range}` },
    { label: 'Completion', value: `${Math.round(s.completion_rate * 100)}%` },
  ]
  if (m.kind !== 'boolean') {
    out.push({ label: 'Total', value: formatValue(m, Math.round(s.total * 10) / 10) })
    out.push({ label: 'Avg / logged day', value: formatValue(m, Math.round(s.average * 10) / 10) })
  }
  return out
})
</script>

<template>
  <v-container v-if="metric">
    <div class="d-flex align-center ga-3 mb-4 flex-wrap">
      <v-btn icon="mdi-arrow-left" variant="text" :to="{ name: 'dashboard' }" aria-label="Back" />
      <v-avatar :color="metric.color" variant="tonal" rounded="lg">
        <v-icon :icon="metric.icon" />
      </v-avatar>
      <div>
        <h1 class="text-h5">{{ metric.name }}</h1>
        <div class="text-medium-emphasis text-body-2">
          {{ subtitle }}
        </div>
      </div>
      <v-spacer />
      <v-select
        v-model="period"
        :items="periods"
        density="compact"
        hide-details
        variant="outlined"
        style="max-width: 190px"
      />
      <v-menu>
        <template #activator="{ props: p }">
          <v-btn v-bind="p" icon="mdi-dots-vertical" variant="text" aria-label="More" />
        </template>
        <v-list>
          <v-list-item prepend-icon="mdi-pencil" title="Edit" @click="editing = true" />
          <v-list-item
            :prepend-icon="metric.archived ? 'mdi-archive-arrow-up' : 'mdi-archive'"
            :title="metric.archived ? 'Unarchive' : 'Archive'"
            @click="toggleArchive"
          />
          <v-list-item
            prepend-icon="mdi-delete"
            title="Delete"
            base-color="error"
            @click="confirmDelete = true"
          />
        </v-list>
      </v-menu>
    </div>

    <v-row dense class="mb-2">
      <v-col v-for="t in tiles" :key="t.label" cols="6" sm="4" md="2">
        <v-card variant="tonal" class="pa-3">
          <div class="text-h6">{{ t.value }}</div>
          <div class="text-caption text-medium-emphasis">{{ t.label }}</div>
        </v-card>
      </v-col>
    </v-row>

    <v-card class="pa-4 mb-4">
      <YearHeatmap
        :metric="metric"
        :entries="entries"
        :end="range.end"
        :weeks="weeks"
        @select="selectedDay = $event"
      />
      <div class="text-caption text-medium-emphasis mt-1">Click a day to log or edit it.</div>
    </v-card>

    <v-card class="pa-4 mb-4">
      <MonthlyBars :metric="metric" :entries="entries" :start="range.start" :end="range.end" />
    </v-card>

    <v-card title="Entries">
      <v-data-table
        :headers="headers"
        :items="recent"
        density="compact"
        :items-per-page="10"
        @click:row="(_: unknown, { item }: { item: Entry }) => (selectedDay = item.day)"
      >
        <template #[`item.day`]="{ item }">{{ formatDay(item.day) }}</template>
        <template #[`item.value`]="{ item }">{{ formatValue(metric, item.value) }}</template>
      </v-data-table>
    </v-card>

    <MetricFormDialog
      :open="editing"
      :metric="metric"
      @close="editing = false"
      @saved="afterEdit"
    />
    <EntryDialog
      :metric="metric"
      :day="selectedDay"
      :entry="entries.find((e) => e.day === selectedDay)"
      @close="selectedDay = null"
      @saved="afterEntry"
    />
    <v-dialog v-model="confirmDelete" max-width="400">
      <v-card
        title="Delete metric?"
        :text="`This permanently deletes ${metric.name} and all its entries.`"
      >
        <v-card-actions>
          <v-spacer />
          <v-btn variant="text" @click="confirmDelete = false">Cancel</v-btn>
          <v-btn color="error" @click="remove">Delete</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </v-container>
  <v-container v-else-if="error">
    <v-alert type="error">{{ error }}</v-alert>
  </v-container>
</template>
