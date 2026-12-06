<script setup lang="ts">
/** One metric's page: its name and summary numbers. */
import { computed, ref, watch } from 'vue'
import { api, type Metric, type MetricStats } from './api'
import StatTile from './StatTile.vue'

// TODO: the id prop

const metric = ref<Metric | null>(null)
const stats = ref<MetricStats | null>(null)
const error = ref('')

// TODO: load(): fetch the metric and its stats together
// TODO: call load now and whenever the id changes
// TODO: tiles, the three StatTiles' labels and values
</script>

<template>
  <!-- TODO: the error message, or the <h1> and three StatTiles -->
  <div />
</template>
