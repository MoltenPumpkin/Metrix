/**
 * The app's routes. The history is passed in, so tests can use an in-memory one.
 */
import { createRouter, type Router, type RouterHistory, type RouteRecordRaw } from 'vue-router'
import DashboardView from './DashboardView.vue'
import NotFoundView from './NotFoundView.vue'

export const routes: RouteRecordRaw[] = [
  // TODO: dashboard, metric (lazy-loaded, numeric id prop) and not-found
]

/** Create the router. The app passes `createWebHistory()`; tests pass `createMemoryHistory()`. */
export function createAppRouter(history: RouterHistory): Router {
  return createRouter({ history, routes })
}
