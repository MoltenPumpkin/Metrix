/**
 * Frontend entry point: creates the Vue app with the router and Vuetify and
 * mounts it on `#app` in `index.html`.
 */
import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import vuetify from './vuetify'

createApp(App).use(router).use(vuetify).mount('#app')
