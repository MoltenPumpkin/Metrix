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

// Start from `initial`, and start again whenever the parent passes a new one.
// Copy it, so typing in the form never changes the parent's object.
watch(
  () => props.initial,
  (initial) => {
    form.value = initial ? { ...initial } : blankMetric()
  },
  { immediate: true },
)

const canSave = computed(() => form.value.name.trim().length > 0)

const goalPreview = computed(() => {
  const { kind, goal, unit } = form.value
  if (kind !== 'number' || goal === null || (goal as unknown) === '') return ''
  return `Goal: ${goal}${unit ? ` ${unit}` : ''} per day`
})

/** Clean up the form values before sending them. */
function toRequestBody(): MetricInput {
  const body = { ...form.value, name: form.value.name.trim() }
  // An emptied number field gives '' rather than null.
  const goal = body.goal as number | string | null
  body.goal = goal === '' || goal === null ? null : Number(goal)
  // Goals and units only mean something for number metrics.
  if (body.kind === 'boolean') {
    body.goal = null
    body.unit = ''
  }
  return body
}

function onSubmit(): void {
  emit('submit', toRequestBody())
}
</script>

<template>
  <form class="metric-form" @submit.prevent="onSubmit">
    <label>
      Name
      <input v-model="form.name" name="name" />
    </label>
    <label>
      Description
      <input v-model="form.description" name="description" />
    </label>
    <label>
      Type
      <select v-model="form.kind" name="kind">
        <option value="boolean">Yes / no habit</option>
        <option value="number">Number</option>
      </select>
    </label>

    <template v-if="form.kind === 'number'">
      <label>
        Unit
        <input v-model="form.unit" name="unit" placeholder="km, pages, glasses…" />
      </label>
      <label>
        Daily goal
        <input v-model.number="form.goal" name="goal" type="number" />
      </label>
      <p v-if="goalPreview" class="goal-preview">{{ goalPreview }}</p>
    </template>

    <button type="button" class="cancel" @click="emit('cancel')">Cancel</button>
    <button type="submit" :disabled="!canSave">Save</button>
  </form>
</template>

<style scoped>
.metric-form {
  display: grid;
  gap: 8px;
  max-width: 320px;
}
label {
  display: grid;
}
</style>
