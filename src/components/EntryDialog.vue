<script setup lang="ts">
/**
 * Dialog for logging, editing or clearing one day's entry of a metric.
 *
 * Open it by setting `day`; it emits `close` when dismissed and `saved` after
 * the entry was saved or cleared (the parent should then reload its data).
 */
import { ref, watch } from 'vue'
import { api, type Entry, type Metric } from '@/api'
import { formatDay } from '@/utils/dates'

const props = defineProps<{
  metric: Metric
  /** The day being edited (`YYYY-MM-DD`). The dialog is open while this is set. */
  day: string | null
  /** The day's existing entry, if any. */
  entry?: Entry
}>()

const emit = defineEmits<{
  close: []
  saved: []
}>()

const value = ref(1)
const note = ref('')
const saving = ref(false)
const error = ref('')

// Reset the form from the entry each time the dialog opens on a day.
watch(
  () => [props.day, props.entry],
  () => {
    value.value = props.entry?.value ?? (props.metric.kind === 'boolean' ? 1 : 0)
    note.value = props.entry?.note ?? ''
    error.value = ''
  },
  { immediate: true },
)

/** Run an API call, showing its error in the dialog if it fails. */
async function submit(action: () => Promise<unknown>): Promise<void> {
  saving.value = true
  try {
    await action()
    emit('saved')
  } catch (e) {
    error.value = (e as Error).message
  } finally {
    saving.value = false
  }
}

function save(): void {
  const day = props.day
  if (!day) return
  // An emptied number field gives '' at runtime despite the `number` type.
  if (!Number.isFinite(value.value)) {
    error.value = 'Enter a number.'
    return
  }
  void submit(() => api.setEntry(props.metric.id, day, value.value, note.value))
}

function clear(): void {
  const day = props.day
  if (day) void submit(() => api.deleteEntry(props.metric.id, day))
}
</script>

<template>
  <v-dialog :model-value="day !== null" max-width="420" @update:model-value="emit('close')">
    <v-card v-if="day" :title="metric.name" :subtitle="formatDay(day)">
      <v-card-text>
        <v-switch
          v-if="metric.kind === 'boolean'"
          :model-value="value > 0"
          label="Done"
          color="primary"
          @update:model-value="value = $event ? 1 : 0"
        />
        <v-text-field
          v-else
          v-model.number="value"
          type="number"
          label="Value"
          :suffix="metric.unit"
          :hint="metric.goal === null ? '' : `Goal: ${metric.goal} ${metric.unit}`"
          persistent-hint
          autofocus
        />
        <v-textarea v-model="note" label="Note" rows="2" auto-grow class="mt-2" />
        <v-alert v-if="error" type="error" density="compact">{{ error }}</v-alert>
      </v-card-text>
      <v-card-actions>
        <v-btn v-if="entry" color="error" variant="text" :disabled="saving" @click="clear">
          Clear
        </v-btn>
        <v-spacer />
        <v-btn variant="text" @click="emit('close')">Cancel</v-btn>
        <v-btn color="primary" :loading="saving" @click="save">Save</v-btn>
      </v-card-actions>
    </v-card>
  </v-dialog>
</template>
