<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { api, type Entry, type Metric, type MetricStats } from '@/api'
import { addDays, toISO } from '@/utils/dates'
import MetricCard from '@/components/MetricCard.vue'
import MetricFormDialog from '@/components/MetricFormDialog.vue'
import EntryDialog from '@/components/EntryDialog.vue'

const metrics = ref<Metric[]>([])
const entries = ref<Record<number, Entry[]>>({})
const stats = ref<Record<number, MetricStats>>({})
const loading = ref(true)
const error = ref('')
const creating = ref(false)
const logging = ref<{ metric: Metric; day: string } | null>(null)

const start = toISO(addDays(new Date(), -364))

async function loadMetric(m: Metric) {
  const [e, s] = await Promise.all([api.entries(m.id, start), api.stats(m.id)])
  entries.value[m.id] = e
  stats.value[m.id] = s
}

async function load() {
  try {
    metrics.value = await api.listMetrics()
    await Promise.all(metrics.value.map(loadMetric))
    error.value = ''
  } catch (e) {
    error.value = `Could not reach the server: ${(e as Error).message}`
  } finally {
    loading.value = false
  }
}

function onCreated(m: Metric) {
  creating.value = false
  metrics.value.push(m)
  loadMetric(m)
}

onMounted(load)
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
      v-else-if="!metrics.length && !error"
      icon="mdi-chart-box-plus-outline"
      title="No metrics yet"
      text="Create a habit to log by hand, or connect Strava and track days you ran."
    >
      <template #actions>
        <v-btn color="primary" @click="creating = true">Create a metric</v-btn>
        <v-btn :to="{ name: 'integrations' }" variant="tonal">Connect Strava</v-btn>
      </template>
    </v-empty-state>

    <v-row v-else>
      <v-col v-for="m in metrics" :key="m.id" cols="12" md="6" xl="4">
        <MetricCard
          :metric="m"
          :entries="entries[m.id] ?? []"
          :stats="stats[m.id] ?? null"
          @changed="loadMetric(m)"
          @log="logging = { metric: m, day: $event }"
        />
      </v-col>
    </v-row>

    <MetricFormDialog :open="creating" @close="creating = false" @saved="onCreated" />
    <EntryDialog
      v-if="logging"
      :metric="logging.metric"
      :day="logging.day"
      :entry="(entries[logging.metric.id] ?? []).find((e) => e.day === logging!.day)"
      @close="logging = null"
      @saved="loadMetric(logging!.metric).then(() => (logging = null))"
    />
  </v-container>
</template>
