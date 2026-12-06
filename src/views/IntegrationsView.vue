<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { api, type IntegrationStatus } from '@/api'

const route = useRoute()
const router = useRouter()
const items = ref<IntegrationStatus[]>([])
const busy = ref<string | null>(null)
const message = ref<{ type: 'success' | 'error' | 'info'; text: string } | null>(null)

const META: Record<string, { title: string; icon: string; color: string }> = {
  strava: { title: 'Strava', icon: 'mdi-run-fast', color: '#e76624' },
}

async function load() {
  items.value = await api.integrations()
}

async function connect(provider: string) {
  try {
    const { url } = await api.authorizeUrl(provider)
    window.location.href = url
  } catch (e) {
    message.value = { type: 'error', text: (e as Error).message }
  }
}

async function sync(provider: string, full = false) {
  busy.value = provider
  try {
    const { synced } = await api.sync(provider, full)
    message.value = { type: 'success', text: `Synced ${synced} activities.` }
    await load()
  } catch (e) {
    message.value = { type: 'error', text: (e as Error).message }
  } finally {
    busy.value = null
  }
}

async function disconnect(provider: string) {
  await api.disconnect(provider)
  await load()
}

onMounted(async () => {
  if (route.query.connected)
    message.value = { type: 'success', text: `Connected ${route.query.connected}.` }
  if (route.query.error)
    message.value = { type: 'error', text: `Connection failed: ${route.query.error}` }
  if (route.query.connected || route.query.error) router.replace({ query: {} })
  await load()
})
</script>

<template>
  <v-container>
    <h1 class="text-h5 mb-4">Integrations</h1>
    <v-alert
      v-if="message"
      :type="message.type"
      closable
      class="mb-4"
      @click:close="message = null"
    >
      {{ message.text }}
    </v-alert>

    <v-row>
      <v-col v-for="i in items" :key="i.provider" cols="12" md="6">
        <v-card>
          <v-card-item>
            <template #prepend>
              <v-avatar :color="META[i.provider]?.color" variant="tonal" rounded="lg">
                <v-icon :icon="META[i.provider]?.icon ?? 'mdi-link'" />
              </v-avatar>
            </template>
            <v-card-title>{{ META[i.provider]?.title ?? i.provider }}</v-card-title>
            <v-card-subtitle>
              <template v-if="i.connected">
                Connected{{ i.athlete_name ? ` as ${i.athlete_name}` : '' }} ·
                {{ i.activity_count }} activities
              </template>
              <template v-else>Not connected</template>
            </v-card-subtitle>
          </v-card-item>
          <v-card-text>
            <div v-if="i.last_synced_at" class="text-body-2 text-medium-emphasis">
              Last synced {{ new Date(i.last_synced_at).toLocaleString() }}
            </div>
            <v-alert v-if="!i.configured" type="info" variant="tonal" density="compact">
              Set <code>STRAVA_CLIENT_ID</code> and <code>STRAVA_CLIENT_SECRET</code> in
              <code>server/.env</code> to enable this integration.
            </v-alert>
          </v-card-text>
          <v-card-actions>
            <template v-if="i.connected">
              <v-btn
                :loading="busy === i.provider"
                prepend-icon="mdi-sync"
                @click="sync(i.provider)"
                >Sync now</v-btn
              >
              <v-btn :disabled="!!busy" variant="text" @click="sync(i.provider, true)"
                >Full resync</v-btn
              >
              <v-spacer />
              <v-btn color="error" variant="text" @click="disconnect(i.provider)">Disconnect</v-btn>
            </template>
            <v-btn v-else color="primary" :disabled="!i.configured" @click="connect(i.provider)"
              >Connect</v-btn
            >
          </v-card-actions>
        </v-card>
      </v-col>
      <v-col cols="12" md="6">
        <v-card variant="outlined">
          <v-card-item prepend-icon="mdi-watch" title="Garmin & others" subtitle="Import via API" />
          <v-card-text class="text-body-2">
            Garmin has no open public API. Push activities from any source with
            <code>POST /api/activities/import/garmin</code> (see the README), then create a metric
            "From activities" to track them.
          </v-card-text>
        </v-card>
      </v-col>
    </v-row>
  </v-container>
</template>
