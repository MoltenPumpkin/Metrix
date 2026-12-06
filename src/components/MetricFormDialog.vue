<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { api, type Aggregation, type Metric, type MetricInput } from '@/api'

const props = defineProps<{ open: boolean; metric?: Metric | null }>()
const emit = defineEmits<{ close: []; saved: [metric: Metric] }>()

// Validated categorical hues (dark-surface steps).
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
const ICONS = [
  'mdi-check-circle',
  'mdi-run',
  'mdi-bike',
  'mdi-swim',
  'mdi-dumbbell',
  'mdi-meditation',
  'mdi-book-open-variant',
  'mdi-water',
  'mdi-bed',
  'mdi-food-apple',
  'mdi-scale-bathroom',
  'mdi-emoticon-happy',
  'mdi-code-braces',
  'mdi-guitar-acoustic',
  'mdi-smoking-off',
  'mdi-glass-wine',
]
const KINDS = [
  { title: 'Yes / No (habit)', value: 'boolean' },
  { title: 'Count', value: 'count' },
  { title: 'Number', value: 'number' },
  { title: 'Duration (minutes)', value: 'duration' },
]
const AGGREGATIONS: { title: string; value: Aggregation; kind: Metric['kind']; unit: string }[] = [
  { title: 'Did any activity (yes/no)', value: 'count', kind: 'boolean', unit: '' },
  { title: 'Number of activities', value: 'count', kind: 'count', unit: 'activities' },
  { title: 'Total distance', value: 'sum_distance_km', kind: 'number', unit: 'km' },
  { title: 'Total moving time', value: 'sum_duration_min', kind: 'duration', unit: 'min' },
  { title: 'Total elevation gain', value: 'sum_elevation_m', kind: 'number', unit: 'm' },
]

const blank = (): MetricInput => ({
  name: '',
  description: '',
  kind: 'boolean',
  unit: '',
  goal: null,
  color: COLORS[0]!,
  icon: ICONS[0]!,
  source: 'manual',
  activity_filter: null,
})

const form = ref<MetricInput>(blank())
const aggIndex = ref(0)
const types = ref<string[]>([])
const activityTypes = ref<string[]>([])
const saving = ref(false)
const error = ref('')

watch(
  () => props.open,
  async (open) => {
    if (!open) return
    error.value = ''
    const m = props.metric
    form.value = m
      ? { ...m, activity_filter: m.activity_filter ? { ...m.activity_filter } : null }
      : blank()
    types.value = m?.activity_filter?.types ?? []
    aggIndex.value = Math.max(
      0,
      AGGREGATIONS.findIndex(
        (a) =>
          a.value === (m?.activity_filter?.aggregation ?? 'count') &&
          a.kind === (m?.kind ?? 'boolean'),
      ),
    )
    activityTypes.value = await api.activityTypes().catch(() => [])
  },
)

const isEdit = computed(() => !!props.metric)
const valid = computed(() => form.value.name.trim().length > 0)

async function save() {
  saving.value = true
  error.value = ''
  try {
    const body: MetricInput = {
      ...form.value,
      goal:
        form.value.goal === null || (form.value.goal as unknown) === ''
          ? null
          : Number(form.value.goal),
    }
    if (body.source === 'activity') {
      const agg = AGGREGATIONS[aggIndex.value]!
      body.kind = agg.kind
      body.unit = agg.unit
      body.activity_filter = { types: types.value, aggregation: agg.value }
    } else {
      body.activity_filter = null
    }
    if (body.kind === 'boolean') body.goal = null
    const saved = isEdit.value
      ? await api.updateMetric(props.metric!.id, body)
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
  <v-dialog :model-value="open" max-width="560" @update:model-value="emit('close')">
    <v-card :title="isEdit ? 'Edit metric' : 'New metric'">
      <v-card-text>
        <v-btn-toggle
          v-if="!isEdit"
          v-model="form.source"
          mandatory
          color="primary"
          variant="outlined"
          divided
          class="mb-4"
        >
          <v-btn value="manual" prepend-icon="mdi-pencil">Log manually</v-btn>
          <v-btn value="activity" prepend-icon="mdi-sync">From activities</v-btn>
        </v-btn-toggle>

        <v-text-field v-model="form.name" label="Name" autofocus />
        <v-text-field v-model="form.description" label="Description (optional)" />

        <template v-if="form.source === 'manual'">
          <v-row dense>
            <v-col cols="12" sm="6">
              <v-select v-model="form.kind" :items="KINDS" label="Type" />
            </v-col>
            <v-col cols="12" sm="6">
              <v-text-field
                v-if="form.kind !== 'boolean'"
                v-model="form.unit"
                label="Unit"
                placeholder="glasses, pages, kg…"
              />
            </v-col>
          </v-row>
        </template>
        <template v-else>
          <v-combobox
            v-model="types"
            :items="activityTypes"
            label="Activity types"
            hint="E.g. Run, TrailRun, Ride. Leave empty to include every activity."
            persistent-hint
            multiple
            chips
            closable-chips
            class="mb-3"
          />
          <v-select
            v-model="aggIndex"
            :items="AGGREGATIONS.map((a, i) => ({ title: a.title, value: i }))"
            label="Daily value"
          />
        </template>

        <v-text-field
          v-if="
            form.kind !== 'boolean' ||
            (form.source === 'activity' && AGGREGATIONS[aggIndex]!.kind !== 'boolean')
          "
          v-model.number="form.goal"
          type="number"
          label="Daily goal (optional)"
          hint="A day counts toward your streak when it reaches the goal."
          persistent-hint
          clearable
          class="mb-3"
        />

        <div class="text-caption mb-1">Color</div>
        <div class="d-flex flex-wrap ga-2 mb-4">
          <v-btn
            v-for="c in COLORS"
            :key="c"
            :color="c"
            icon
            size="32"
            :aria-label="`Color ${c}`"
            @click="form.color = c"
          >
            <v-icon v-if="form.color === c" size="18">mdi-check</v-icon>
          </v-btn>
        </div>

        <div class="text-caption mb-1">Icon</div>
        <div class="d-flex flex-wrap ga-1">
          <v-btn
            v-for="i in ICONS"
            :key="i"
            :icon="i"
            size="36"
            :variant="form.icon === i ? 'tonal' : 'text'"
            :color="form.icon === i ? form.color : undefined"
            @click="form.icon = i"
          />
        </div>
        <v-alert v-if="error" type="error" density="compact" class="mt-3">{{ error }}</v-alert>
      </v-card-text>
      <v-card-actions>
        <v-spacer />
        <v-btn variant="text" @click="emit('close')">Cancel</v-btn>
        <v-btn color="primary" :disabled="!valid" :loading="saving" @click="save">
          {{ isEdit ? 'Save' : 'Create' }}
        </v-btn>
      </v-card-actions>
    </v-card>
  </v-dialog>
</template>
