<script setup lang="ts">
import { ref, watch } from 'vue'
import { api, type Entry, type Metric } from '@/api'
import { formatDay } from '@/utils/dates'

const props = defineProps<{ metric: Metric; day: string | null; entry?: Entry }>()
const emit = defineEmits<{ close: []; saved: [] }>()

const value = ref<number>(1)
const note = ref('')
const saving = ref(false)
const error = ref('')

watch(
  () => [props.day, props.entry],
  () => {
    value.value = props.entry?.value ?? (props.metric.kind === 'boolean' ? 1 : 0)
    note.value = props.entry?.note ?? ''
    error.value = ''
  },
  { immediate: true },
)

const readOnly = () => props.metric.source !== 'manual'

async function save() {
  if (!props.day) return
  saving.value = true
  try {
    await api.setEntry(props.metric.id, props.day, Number(value.value), note.value)
    emit('saved')
  } catch (e) {
    error.value = (e as Error).message
  } finally {
    saving.value = false
  }
}

async function remove() {
  if (!props.day) return
  await api.deleteEntry(props.metric.id, props.day)
  emit('saved')
}
</script>

<template>
  <v-dialog :model-value="!!day" max-width="420" @update:model-value="emit('close')">
    <v-card v-if="day" :title="metric.name" :subtitle="formatDay(day)">
      <v-card-text>
        <v-alert v-if="readOnly()" type="info" variant="tonal" density="compact" class="mb-3">
          This metric is synced from your activities and can't be edited here.
        </v-alert>
        <v-switch
          v-if="metric.kind === 'boolean'"
          :model-value="value > 0"
          :disabled="readOnly()"
          label="Done"
          color="primary"
          @update:model-value="value = $event ? 1 : 0"
        />
        <v-text-field
          v-else
          v-model.number="value"
          type="number"
          :label="metric.kind === 'duration' ? 'Minutes' : 'Value'"
          :suffix="metric.unit"
          :hint="metric.goal != null ? `Goal: ${metric.goal} ${metric.unit}` : ''"
          persistent-hint
          :disabled="readOnly()"
          autofocus
        />
        <v-textarea
          v-model="note"
          label="Note"
          rows="2"
          auto-grow
          class="mt-2"
          :disabled="readOnly()"
        />
        <v-alert v-if="error" type="error" density="compact">{{ error }}</v-alert>
      </v-card-text>
      <v-card-actions>
        <v-btn v-if="entry && !readOnly()" color="error" variant="text" @click="remove">
          Clear
        </v-btn>
        <v-spacer />
        <v-btn variant="text" @click="emit('close')">Cancel</v-btn>
        <v-btn v-if="!readOnly()" color="primary" :loading="saving" @click="save">Save</v-btn>
      </v-card-actions>
    </v-card>
  </v-dialog>
</template>
