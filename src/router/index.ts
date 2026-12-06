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
      props: (route) => ({ id: Number(route.params.id) }),
    },
    {
      path: '/integrations',
      name: 'integrations',
      component: () => import('@/views/IntegrationsView.vue'),
    },
  ],
})

export default router
