/**
 * The app's routes. The history is passed in, so tests can use an in-memory one.
 */
import { createRouter, type Router, type RouterHistory, type RouteRecordRaw } from 'vue-router'
import DashboardView from './DashboardView.vue'
import NotFoundView from './NotFoundView.vue'

export const routes: RouteRecordRaw[] = [
  { path: '/', name: 'dashboard', component: DashboardView },
  {
    path: '/metrics/:id',
    name: 'metric',
    // Loaded the first time someone opens a metric.
    component: () => import('./MetricView.vue'),
    // Route parameters are strings; the page wants a number.
    props: (route) => ({ id: Number(route.params.id) }),
  },
  { path: '/:pathMatch(.*)*', name: 'not-found', component: NotFoundView },
]

/** Create the router. The app passes `createWebHistory()`; tests pass `createMemoryHistory()`. */
export function createAppRouter(history: RouterHistory): Router {
  return createRouter({ history, routes })
}
