import { flushPromises, mount } from '@vue/test-utils'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { createMemoryHistory } from 'vue-router'
import { api, type Metric, type MetricStats } from '../exercise/api'
import App from '../exercise/App.vue'
import DashboardView from '../exercise/DashboardView.vue'
import MetricView from '../exercise/MetricView.vue'
import { createAppRouter, routes } from '../exercise/router'
import StatTile from '../exercise/StatTile.vue'

vi.mock('../exercise/api')

const metric = (id: number, name: string): Metric => ({
  id,
  name,
  description: '',
  kind: 'boolean',
  unit: '',
  goal: null,
  color: '#338ced',
  icon: 'mdi-check-circle',
})

const stats: MetricStats = {
  current_streak: 3,
  longest_streak: 7,
  days_done: 100,
  days_in_range: 365,
  completion_rate: 0.274,
  total: 100,
  average: 1,
  start: '2025-03-11',
  end: '2026-03-10',
}

/** Create a router already showing `path`. */
async function routerAt(path: string) {
  const router = createAppRouter(createMemoryHistory())
  await router.push(path)
  await router.isReady()
  return router
}

beforeEach(() => {
  vi.resetAllMocks()
})

describe('routes', () => {
  it('has the three named routes', () => {
    expect(routes.map((r) => r.name)).toEqual(['dashboard', 'metric', 'not-found'])
  })

  it('passes the metric id as a number', async () => {
    const router = await routerAt('/metrics/42')
    const route = router.currentRoute.value
    expect(route.name).toBe('metric')
    const record = route.matched[0]
    const props = record?.props.default
    expect(typeof props === 'function' ? props(route) : undefined).toEqual({ id: 42 })
  })

  it('lazy-loads the metric page', () => {
    const record = routes.find((r) => r.name === 'metric')
    expect(typeof record?.component).toBe('function')
  })

  it('sends unknown URLs to not-found', async () => {
    const router = await routerAt('/nope/really')
    expect(router.currentRoute.value.name).toBe('not-found')
  })
})

describe('App', () => {
  it('shows a header link and the current page', async () => {
    vi.mocked(api.listMetrics).mockResolvedValue([])
    const router = await routerAt('/')
    const wrapper = mount(App, { global: { plugins: [router] } })
    await flushPromises()
    const link = wrapper.find('header a')
    expect(link.text()).toBe('Metrix')
    expect(link.attributes('href')).toBe('/')
    expect(wrapper.find('main .empty').exists()).toBe(true)
  })
})

describe('DashboardView', () => {
  async function mountDashboard() {
    const router = await routerAt('/')
    return mount(DashboardView, { global: { plugins: [router] } })
  }

  it('shows loading, then the metrics as links', async () => {
    vi.mocked(api.listMetrics).mockResolvedValue([metric(1, 'Meditate'), metric(2, 'Water')])
    const wrapper = await mountDashboard()
    expect(wrapper.find('.loading').exists()).toBe(true)
    await flushPromises()
    expect(wrapper.find('.loading').exists()).toBe(false)
    const links = wrapper.findAll('li a')
    expect(links.map((a) => a.text())).toEqual(['Meditate', 'Water'])
    expect(links.map((a) => a.attributes('href'))).toEqual(['/metrics/1', '/metrics/2'])
  })

  it('shows an empty state', async () => {
    vi.mocked(api.listMetrics).mockResolvedValue([])
    const wrapper = await mountDashboard()
    await flushPromises()
    expect(wrapper.find('.empty').text()).toBe('No metrics yet.')
  })

  it('shows errors', async () => {
    vi.mocked(api.listMetrics).mockRejectedValue(new Error('Failed to fetch'))
    const wrapper = await mountDashboard()
    await flushPromises()
    expect(wrapper.find('.error').text()).toBe('Could not load metrics: Failed to fetch')
    expect(wrapper.find('.loading').exists()).toBe(false)
  })
})

describe('MetricView', () => {
  it('loads the metric and its stats', async () => {
    vi.mocked(api.getMetric).mockResolvedValue(metric(1, 'Meditate'))
    vi.mocked(api.getStats).mockResolvedValue(stats)
    const wrapper = mount(MetricView, { props: { id: 1 } })
    await flushPromises()
    expect(api.getMetric).toHaveBeenCalledWith(1)
    expect(api.getStats).toHaveBeenCalledWith(1)
    expect(wrapper.find('h1').text()).toBe('Meditate')
    expect(wrapper.findAllComponents(StatTile).map((t) => t.props())).toEqual([
      { label: 'Current streak', value: '3 d' },
      { label: 'Best streak', value: '7 d' },
      { label: 'Completion', value: '27%' },
    ])
  })

  it('reloads when the id changes', async () => {
    vi.mocked(api.getMetric).mockImplementation((id) =>
      Promise.resolve(metric(id, id === 1 ? 'Meditate' : 'Water')),
    )
    vi.mocked(api.getStats).mockResolvedValue(stats)
    const wrapper = mount(MetricView, { props: { id: 1 } })
    await flushPromises()
    await wrapper.setProps({ id: 2 })
    await flushPromises()
    expect(wrapper.find('h1').text()).toBe('Water')
  })

  it('shows errors', async () => {
    vi.mocked(api.getMetric).mockRejectedValue(new Error('Metric not found'))
    vi.mocked(api.getStats).mockResolvedValue(stats)
    const wrapper = mount(MetricView, { props: { id: 9 } })
    await flushPromises()
    expect(wrapper.find('.error').text()).toBe('Metric not found')
  })
})
