<script setup lang="ts">
/** One metric's page: its name and summary numbers. */
import { computed, ref, watch } from 'vue'
import { api, type Metric, type MetricStats } from './api'
import StatTile from './StatTile.vue'

const props = defineProps<{
  /** From the `/metrics/:id` route. */
  id: number
}>()

const metric = ref<Metric | null>(null)
const stats = ref<MetricStats | null>(null)
const error = ref('')

async function load(): Promise<void> {
  error.value = ''
  try {
    const [m, s] = await Promise.all([api.getMetric(props.id), api.getStats(props.id)])
    metric.value = m
    stats.value = s
  } catch (e) {
    error.value = (e as Error).message
  }
}

// Runs once now, and again when the router reuses this page for another id.
watch(() => props.id, load, { immediate: true })

const tiles = computed(() => {
  const s = stats.value
  if (!s) return []
  return [
    { label: 'Current streak', value: `${s.current_streak} d` },
    { label: 'Best streak', value: `${s.longest_streak} d` },
    { label: 'Completion', value: `${Math.round(s.completion_rate * 100)}%` },
  ]
})
</script>

<template>
  <p v-if="error" class="error">{{ error }}</p>
  <section v-else-if="metric">
    <h1>{{ metric.name }}</h1>
    <StatTile v-for="tile in tiles" :key="tile.label" :label="tile.label" :value="tile.value" />
  </section>
</template>
