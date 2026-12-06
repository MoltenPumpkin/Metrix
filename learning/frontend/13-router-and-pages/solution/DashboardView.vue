<script setup lang="ts">
/** Home page: a list of every metric, each linking to its page. */
import { onMounted, ref } from 'vue'
import { api, type Metric } from './api'

const metrics = ref<Metric[]>([])
const loading = ref(true)
const error = ref('')

onMounted(async () => {
  try {
    metrics.value = await api.listMetrics()
  } catch (e) {
    error.value = (e as Error).message
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <section>
    <h1>Dashboard</h1>
    <p v-if="loading" class="loading">Loading…</p>
    <p v-else-if="error" class="error">Could not load metrics: {{ error }}</p>
    <p v-else-if="metrics.length === 0" class="empty">No metrics yet.</p>
    <ul v-else>
      <li v-for="metric in metrics" :key="metric.id">
        <RouterLink :to="{ name: 'metric', params: { id: metric.id } }">{{ metric.name }}</RouterLink>
      </li>
    </ul>
  </section>
</template>
