<script setup lang="ts">
/** Home page: a list of every metric, each linking to its page. */
import { onMounted, ref } from 'vue'
import { api, type Metric } from './api'

const metrics = ref<Metric[]>([])
const loading = ref(true)
const error = ref('')

onMounted(async () => {
  // TODO: load the metrics, setting error on failure and loading to false at the end
})
</script>

<template>
  <!-- TODO: loading / error / empty / list states (see the README) -->
  <div />
</template>
