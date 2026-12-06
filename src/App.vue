<script setup lang="ts">
/**
 * Root component: the app bar and the area where the current page renders.
 */
</script>

<template>
  <v-app>
    <v-app-bar flat border="b">
      <v-app-bar-title>
        <router-link :to="{ name: 'dashboard' }" class="title-link">Metrix</router-link>
      </v-app-bar-title>
    </v-app-bar>
    <v-main>
      <router-view />
    </v-main>
  </v-app>
</template>

<style scoped>
.title-link {
  color: inherit;
  text-decoration: none;
}
</style>
