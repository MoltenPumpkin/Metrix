<script setup lang="ts">
/**
 * Current streak, best streak and days done, as three stat tiles.
 */
import { computed } from 'vue'
import StatTile from './StatTile.vue'

const props = defineProps<{
  current: number
  longest: number
  daysDone: number
}>()

const tiles = computed(() => [
  { label: 'Current streak', value: `${props.current} d` },
  { label: 'Best streak', value: `${props.longest} d` },
  { label: 'Days done', value: props.daysDone },
])

/** The current streak is the best ever. */
const isRecord = computed(() => props.current > 0 && props.current === props.longest)
</script>

<template>
  <div class="streak-summary">
    <StatTile v-for="tile in tiles" :key="tile.label" :label="tile.label" :value="tile.value" />
    <p v-if="isRecord" class="record">New record!</p>
  </div>
</template>
