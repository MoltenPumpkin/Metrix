<script setup lang="ts">
/**
 * Home page: a card for every metric, plus buttons to create metrics and log days.
 */
import { onMounted, ref } from 'vue'
import { api, type Entry, type Metric, type MetricStats } from '@/api'
import EntryDialog from '@/components/EntryDialog.vue'
import MetricCard from '@/components/MetricCard.vue'
import MetricFormDialog from '@/components/MetricFormDialog.vue'

const metrics = ref<Metric[]>([])
/** Entries and stats are kept per metric id so one card can reload on its own. */
const entriesById = ref<Record<number, Entry[]>>({})
const statsById = ref<Record<number, MetricStats>>({})

const loading = ref(true)
const error = ref('')
const creating = ref(false)
/** The metric and day being logged in the entry dialog, if it's open. */
const logging = ref<{ metric: Metric; day: string } | null>(null)

/** Fetch the entries and stats shown on one metric's card. */
async function loadMetricData(metric: Metric): Promise<void> {
  const [entries, stats] = await Promise.all([api.listEntries(metric.id), api.getStats(metric.id)])
  entriesById.value[metric.id] = entries
  statsById.value[metric.id] = stats
}

/** Fetch every metric and its card data. */
async function loadAll(): Promise<void> {
  try {
    metrics.value = await api.listMetrics()
    await Promise.all(metrics.value.map(loadMetricData))
    error.value = ''
  } catch (e) {
    error.value = `Could not reach the server: ${(e as Error).message}`
  } finally {
    loading.value = false
  }
}

function onMetricCreated(metric: Metric): void {
  creating.value = false
  metrics.value.push(metric)
  void loadMetricData(metric)
}

async function onEntrySaved(): Promise<void> {
  if (!logging.value) return
  await loadMetricData(logging.value.metric)
  logging.value = null
}

/** The existing entry for the day being logged, if any. */
function loggedEntry(): Entry | undefined {
  const current = logging.value
  if (!current) return undefined
  return entriesById.value[current.metric.id]?.find((e) => e.day === current.day)
}

onMounted(loadAll)
</script>

<template>
  <v-container>
    <div class="d-flex align-center mb-4">
      <h1 class="text-h5">Dashboard</h1>
      <v-spacer />
      <v-btn color="primary" prepend-icon="mdi-plus" @click="creating = true">New metric</v-btn>
    </div>

    <v-alert v-if="error" type="error" class="mb-4">{{ error }}</v-alert>
    <v-progress-linear v-if="loading" indeterminate />

    <v-empty-state
      v-else-if="metrics.length === 0 && !error"
      icon="mdi-chart-box-plus-outline"
      title="No metrics yet"
      text="Create a habit or a number to track every day."
    >
      <template #actions>
        <v-btn color="primary" @click="creating = true">Create a metric</v-btn>
      </template>
    </v-empty-state>

    <v-row v-else>
      <v-col v-for="metric in metrics" :key="metric.id" cols="12" md="6" xl="4">
        <MetricCard
          :metric="metric"
          :entries="entriesById[metric.id] ?? []"
          :stats="statsById[metric.id] ?? null"
          @changed="loadMetricData(metric)"
          @log="logging = { metric, day: $event }"
        />
      </v-col>
    </v-row>

    <MetricFormDialog :open="creating" @close="creating = false" @saved="onMetricCreated" />
    <EntryDialog
      v-if="logging"
      :metric="logging.metric"
      :day="logging.day"
      :entry="loggedEntry()"
      @close="logging = null"
      @saved="onEntrySaved"
    />
  </v-container>
</template>
