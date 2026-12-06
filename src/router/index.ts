/**
 * Client-side routes.
 *
 * - `/` lists every metric ({@link DashboardView}).
 * - `/metrics/:id` shows one metric in detail (`MetricView`, loaded on demand).
 */
import { createRouter, createWebHistory } from 'vue-router'
import DashboardView from '@/views/DashboardView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/', name: 'dashboard', component: DashboardView },
    {
      path: '/metrics/:id',
      name: 'metric',
      component: () => import('@/views/MetricView.vue'),
      // Pass the id to the view as a number prop instead of reading the route.
      props: (route) => ({ id: Number(route.params.id) }),
    },
  ],
})

export default router
