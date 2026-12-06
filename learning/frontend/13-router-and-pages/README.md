# 13 · Router and pages

| | |
|---|---|
| **Track** | Frontend |
| **You'll build** | `src/router/index.ts`, `src/App.vue` and simple versions of `DashboardView.vue` and `MetricView.vue` |
| **Time** | 1.5 hours |
| **Prerequisites** | [09 · API client](../09-api-client/), [10 · Vue components](../10-vue-components/), [11 · Reactivity and forms](../11-reactivity-and-forms/) |

## What you'll learn

- **Client-side routing** with Vue Router: URLs that show different pages without reloading
- Route **parameters** (`/metrics/:id`) passed to a page as **props**
- `<RouterLink>` and `<RouterView>`
- **Lazy-loading** a page only when it's visited
- Loading data when a page opens (`onMounted`), and when its parameter changes (`watch`)
- Showing **loading**, **error** and **empty** states
- **Mocking a module** in tests with `vi.mock`, and waiting for promises with `flushPromises`

## Background

### Routes

A router maps URLs to page components:

```ts
import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', name: 'home', component: HomeView },
    { path: '/books/:id', name: 'book', component: () => import('./BookView.vue'), props: true },
  ],
})
```

- `:id` is a **parameter**: `/books/7` matches with `id = '7'`. It's always a **string**.
- `component: () => import(...)` **lazy-loads** the page: its code is only downloaded when someone visits it.
- `props: true` passes the parameters to the page as props. `props: (route) => ({ id: Number(route.params.id) })` lets you convert them first.
- A path of `/:pathMatch(.*)*` matches everything else, for a "not found" page.

In the template, `<RouterLink :to="{ name: 'book', params: { id: 7 } }">` makes a link and `<RouterView />` shows the current page.

### Loading data

```ts
const books = ref<Book[]>([])
const loading = ref(true)
const error = ref('')

onMounted(async () => {
  try {
    books.value = await api.listBooks()
  } catch (e) {
    error.value = (e as Error).message
  } finally {
    loading.value = false
  }
})
```

When the **same** page is reused for a different parameter (going from `/books/1` to `/books/2`), Vue doesn't mount it again. `watch(() => props.id, load, { immediate: true })` handles both the first load and later changes.

### Mocking the API in tests

```ts
vi.mock('../exercise/api')          // every export becomes a fake function
vi.mocked(api.listMetrics).mockResolvedValue([water])
const wrapper = mount(DashboardView, { global: { plugins: [router] } })
await flushPromises()               // let the pending promises finish
```

## Your task

`api.ts` and `StatTile.vue` are your work from assignments 09 and 10.

### 1. `exercise/router.ts`

Fill in `routes` (the tests use `createAppRouter(createMemoryHistory())`, so the history is passed in):

| Path | Name | Component | Notes |
|---|---|---|---|
| `/` | `dashboard` | `DashboardView` | |
| `/metrics/:id` | `metric` | `MetricView` | Lazy-loaded. Pass `id` as a **number** prop. |
| anything else | `not-found` | `NotFoundView` | Provided. |

### 2. `exercise/App.vue`

A `<header>` containing a `<RouterLink>` to the dashboard with the text `Metrix`, then a `<main>` containing the `<RouterView />`.

### 3. `exercise/DashboardView.vue`

Load `api.listMetrics()` when the page opens, then show one of:

- while loading: `<p class="loading">Loading…</p>`
- on error: `<p class="error">Could not load metrics: {message}</p>`
- no metrics: `<p class="empty">No metrics yet.</p>`
- otherwise: a `<ul>` with an `<li>` per metric, each holding a `<RouterLink>` to that metric's page whose text is the metric's name.

### 4. `exercise/MetricView.vue`

- Prop: `id: number`.
- Load `api.getMetric(id)` and `api.getStats(id)` **at the same time** (`Promise.all`), when the page opens and **whenever `id` changes**.
- Show `<h1>` with the metric's name, then three `StatTile`s: `Current streak` (`"{n} d"`), `Best streak` (`"{n} d"`) and `Completion` (`"{percent}%"`, rounded to a whole number).
- On error, show `<p class="error">{message}</p>`.

## Check your work

```bash
learning/check.sh 13
```

## Hints

<details>
<summary>Hint 1: converting the id</summary>

```ts
props: (route) => ({ id: Number(route.params.id) })
```
</details>

<details>
<summary>Hint 2: two requests at once</summary>

```ts
const [m, s] = await Promise.all([api.getMetric(props.id), api.getStats(props.id)])
```
</details>

## Stretch goals

- Give the not-found page a link back to the dashboard.
- Add the entry dialog from the real app: clicking a day on the metric page lets you log it.
- Show the heatmap from assignment 12 on the metric page.

## How this maps to Metrix

`src/router/index.ts` has the same two routes. `src/views/DashboardView.vue` and `src/views/MetricView.vue` load data the same way, then show it with the components from assignments 10–12 (`MetricCard`, `YearHeatmap`) and Vuetify.
