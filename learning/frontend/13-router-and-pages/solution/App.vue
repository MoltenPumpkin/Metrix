<script setup lang="ts">
/** Root component: a header with a link home, and the current page. */
</script>

<template>
  <header>
    <RouterLink :to="{ name: 'dashboard' }">Metrix</RouterLink>
  </header>
  <main>
    <RouterView />
  </main>
</template>
