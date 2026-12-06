<script setup lang="ts">
import { ref } from 'vue'

const count = ref(0);

function changeCount(){
  count.value += 1;
}
</script>

<template>
  <v-app>
    <v-app-bar title="Metrix" />
    <v-main>
      <v-container>
        {{ count }}
        <v-btn color="primary" prepend-icon="mdi-check" @click="changeCount">It works</v-btn>
        <span v-for="i in count">TEST<br></span>
      </v-container>
    </v-main>
  </v-app>
</template>

<style scoped></style>
