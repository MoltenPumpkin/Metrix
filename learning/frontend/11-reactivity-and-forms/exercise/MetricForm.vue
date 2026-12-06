<script setup lang="ts">
/**
 * Form for creating or editing a metric.
 *
 * Emits `submit` with the cleaned values, or `cancel`.
 */
import { computed, ref, watch } from 'vue'
import { blankMetric, type MetricInput } from './types'

const props = defineProps<{
  /** The metric being edited. Leave out to create a new one. */
  initial?: MetricInput
}>()

const emit = defineEmits<{
  submit: [body: MetricInput]
  cancel: []
}>()

/** The values being edited. */
const form = ref<MetricInput>(blankMetric())

// TODO: reset `form` from props.initial (a copy!) at the start and whenever it changes

// TODO: canSave, true when the name has something other than spaces

// TODO: goalPreview, e.g. "Goal: 8 glasses per day", or '' when there's nothing to show

/** Clean up the form values before sending them. */
function toRequestBody(): MetricInput {
  // TODO: implement (see the README)
  return { ...form.value }
}

function onSubmit(): void {
  emit('submit', toRequestBody())
}
</script>

<template>
  <form @submit.prevent="onSubmit">
    <!-- TODO: the fields from the README, bound with v-model -->

    <button type="button" class="cancel" @click="emit('cancel')">Cancel</button>
    <button type="submit">Save</button>
  </form>
</template>
