<script setup lang="ts">
import { ref } from 'vue'
import { useTheme } from 'vuetify'

const drawer = ref<boolean | null>(null)
const theme = useTheme()

function toggleTheme() {
  theme.change(theme.global.current.value.dark ? 'light' : 'dark')
}
</script>

<template>
  <v-app>
    <v-navigation-drawer v-model="drawer">
      <v-list nav>
        <v-list-item
          prepend-icon="mdi-view-dashboard"
          title="Dashboard"
          :to="{ name: 'dashboard' }"
          exact
        />
        <v-list-item
          prepend-icon="mdi-connection"
          title="Integrations"
          :to="{ name: 'integrations' }"
        />
      </v-list>
    </v-navigation-drawer>
    <v-app-bar flat border="b">
      <v-app-bar-nav-icon @click="drawer = !drawer" />
      <v-app-bar-title>Metrix</v-app-bar-title>
      <v-btn icon="mdi-theme-light-dark" aria-label="Toggle theme" @click="toggleTheme" />
    </v-app-bar>
    <v-main>
      <router-view />
    </v-main>
  </v-app>
</template>
