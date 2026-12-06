<script setup lang="ts">
/**
 * Dialog for creating a metric, or editing one when `metric` is passed.
 *
 * Emits `saved` with the metric returned by the server, and `close` when dismissed.
 */
import { computed, ref, watch } from 'vue'
import { api, type Metric, type MetricInput } from '@/api'

const props = defineProps<{
  /** Whether the dialog is shown. */
  open: boolean
  /** The metric to edit. Leave unset to create a new one. */
  metric?: Metric | null
}>()

const emit = defineEmits<{
  close: []
  saved: [metric: Metric]
}>()

/** Colours to choose from: 8 hues picked to stay distinguishable for colour-blind people. */
const COLORS = [
  '#338ced',
  '#e76624',
  '#00a888',
  '#d28e05',
  '#e24d8b',
  '#0aac23',
  '#9887ef',
  '#eb6263',
]

/** Icons to choose from (https://pictogrammers.com/library/mdi/). */
const ICONS = [
  'mdi-check-circle',
  'mdi-run',
  'mdi-bike',
  'mdi-dumbbell',
  'mdi-meditation',
  'mdi-book-open-variant',
  'mdi-water',
  'mdi-bed',
  'mdi-food-apple',
  'mdi-scale-bathroom',
  'mdi-emoticon-happy',
  'mdi-code-braces',
]

const KINDS = [
  { title: 'Yes / no habit', value: 'boolean' },
  { title: 'Number', value: 'number' },
]

/** Default values for a new metric. */
function blankMetric(): MetricInput {
  return {
    name: '',
    description: '',
    kind: 'boolean',
    unit: '',
    goal: null,
    color: COLORS[0] ?? '#338ced',
    icon: ICONS[0] ?? 'mdi-check-circle',
  }
}

const form = ref<MetricInput>(blankMetric())
const saving = ref(false)
const error = ref('')

const isEditing = computed(() => !!props.metric)
const canSave = computed(() => form.value.name.trim().length > 0)

// Fill the form each time the dialog opens.
watch(
  () => props.open,
  (open) => {
    if (!open) return
    error.value = ''
    form.value = props.metric ? { ...props.metric } : blankMetric()
  },
)

/** Clean up the form values before sending them to the server. */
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

async function save(): Promise<void> {
  saving.value = true
  error.value = ''
  try {
    const body = toRequestBody()
    const saved = props.metric
      ? await api.updateMetric(props.metric.id, body)
      : await api.createMetric(body)
    emit('saved', saved)
  } catch (e) {
    error.value = (e as Error).message
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <v-dialog :model-value="open" max-width="520" @update:model-value="emit('close')">
    <v-card :title="isEditing ? 'Edit metric' : 'New metric'">
      <v-card-text>
        <v-text-field v-model="form.name" label="Name" autofocus />
        <v-text-field v-model="form.description" label="Description (optional)" />
        <v-select v-model="form.kind" :items="KINDS" label="Type" />

        <v-row v-if="form.kind === 'number'" dense>
          <v-col cols="6">
            <v-text-field v-model="form.unit" label="Unit" placeholder="km, pages, glasses…" />
          </v-col>
          <v-col cols="6">
            <v-text-field
              v-model.number="form.goal"
              type="number"
              label="Daily goal (optional)"
              clearable
            />
          </v-col>
        </v-row>

        <div class="text-caption mb-1">Colour</div>
        <div class="d-flex flex-wrap ga-2 mb-4">
          <v-btn
            v-for="color in COLORS"
            :key="color"
            :color="color"
            icon
            size="32"
            :aria-label="`Colour ${color}`"
            @click="form.color = color"
          >
            <v-icon v-if="form.color === color" size="18">mdi-check</v-icon>
          </v-btn>
        </div>

        <div class="text-caption mb-1">Icon</div>
        <div class="d-flex flex-wrap ga-1">
          <v-btn
            v-for="icon in ICONS"
            :key="icon"
            :icon="icon"
            size="36"
            :variant="form.icon === icon ? 'tonal' : 'text'"
            :color="form.icon === icon ? form.color : undefined"
            :aria-label="icon"
            @click="form.icon = icon"
          />
        </div>

        <v-alert v-if="error" type="error" density="compact" class="mt-3">{{ error }}</v-alert>
      </v-card-text>
      <v-card-actions>
        <v-spacer />
        <v-btn variant="text" @click="emit('close')">Cancel</v-btn>
        <v-btn color="primary" :disabled="!canSave" :loading="saving" @click="save">
          {{ isEditing ? 'Save' : 'Create' }}
        </v-btn>
      </v-card-actions>
    </v-card>
  </v-dialog>
</template>
