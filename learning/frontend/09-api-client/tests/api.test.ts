import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { api, rangeQuery, request } from '../exercise/api'

/** A fake `fetch` that answers every call with the next prepared response. */
const fetchMock = vi.fn<typeof fetch>()

function respondWith(status: number, body?: unknown, statusText = ''): void {
  const text = body === undefined ? null : typeof body === 'string' ? body : JSON.stringify(body)
  fetchMock.mockResolvedValueOnce(new Response(text, { status, statusText }))
}

/** The URL and options of the n-th fetch call. */
function call(n = 0): { url: string; init: RequestInit } {
  const args = fetchMock.mock.calls[n]
  if (!args) throw new Error(`fetch was called ${fetchMock.mock.calls.length} times`)
  return { url: String(args[0]), init: args[1] ?? {} }
}

beforeEach(() => {
  fetchMock.mockReset()
  vi.stubGlobal('fetch', fetchMock)
})
afterEach(() => {
  vi.unstubAllGlobals()
})

describe('request', () => {
  it('GETs /api + path and returns the JSON', async () => {
    respondWith(200, [{ id: 1 }])
    await expect(request('GET', '/metrics')).resolves.toEqual([{ id: 1 }])
    expect(call().url).toBe('/api/metrics')
    expect(call().init.method).toBe('GET')
    expect(call().init.body).toBeUndefined()
    expect(call().init.headers).toBeUndefined()
  })

  it('sends a body as JSON with a Content-Type header', async () => {
    respondWith(201, { id: 1 })
    await request('POST', '/metrics', { name: 'Water' })
    expect(call().init.body).toBe('{"name":"Water"}')
    expect(call().init.headers).toEqual({ 'Content-Type': 'application/json' })
  })

  it('returns undefined for 204', async () => {
    respondWith(204)
    await expect(request('DELETE', '/metrics/1')).resolves.toBeUndefined()
  })

  it('throws the detail of an error', async () => {
    respondWith(404, { detail: 'Metric not found' })
    await expect(request('GET', '/metrics/9')).rejects.toThrow('Metric not found')
  })

  it('stringifies a detail that is not a string', async () => {
    respondWith(422, { detail: [{ msg: 'Field required' }] })
    await expect(request('POST', '/metrics', {})).rejects.toThrow('[{"msg":"Field required"}]')
  })

  it('falls back to the status text when the body is not JSON', async () => {
    respondWith(502, '<html>Bad gateway</html>', 'Bad Gateway')
    await expect(request('GET', '/metrics')).rejects.toThrow('Bad Gateway')
  })
})

describe('rangeQuery', () => {
  it('is empty without dates', () => {
    expect(rangeQuery()).toBe('')
  })

  it('includes only the given parts', () => {
    expect(rangeQuery('2026-01-01')).toBe('?start=2026-01-01')
    expect(rangeQuery(undefined, '2026-01-31')).toBe('?end=2026-01-31')
    expect(rangeQuery('2026-01-01', '2026-01-31')).toBe('?start=2026-01-01&end=2026-01-31')
  })
})

describe('api', () => {
  const cases: [string, () => Promise<unknown>, string, string, unknown][] = [
    ['listMetrics', () => api.listMetrics(), 'GET', '/api/metrics', undefined],
    ['getMetric', () => api.getMetric(3), 'GET', '/api/metrics/3', undefined],
    [
      'createMetric',
      () =>
        api.createMetric({
          name: 'Water',
          description: '',
          kind: 'number',
          unit: 'glasses',
          goal: 8,
          color: '#338ced',
          icon: 'mdi-water',
        }),
      'POST',
      '/api/metrics',
      {
        name: 'Water',
        description: '',
        kind: 'number',
        unit: 'glasses',
        goal: 8,
        color: '#338ced',
        icon: 'mdi-water',
      },
    ],
    ['updateMetric', () => api.updateMetric(3, { goal: 10 }), 'PATCH', '/api/metrics/3', { goal: 10 }],
    ['deleteMetric', () => api.deleteMetric(3), 'DELETE', '/api/metrics/3', undefined],
    ['listEntries', () => api.listEntries(3), 'GET', '/api/metrics/3/entries', undefined],
    [
      'listEntries with range',
      () => api.listEntries(3, '2026-01-01', '2026-01-31'),
      'GET',
      '/api/metrics/3/entries?start=2026-01-01&end=2026-01-31',
      undefined,
    ],
    [
      'setEntry',
      () => api.setEntry(3, '2026-03-10', 6, 'ok'),
      'PUT',
      '/api/metrics/3/entries/2026-03-10',
      { value: 6, note: 'ok' },
    ],
    [
      'setEntry without a note',
      () => api.setEntry(3, '2026-03-10', 1),
      'PUT',
      '/api/metrics/3/entries/2026-03-10',
      { value: 1, note: '' },
    ],
    [
      'deleteEntry',
      () => api.deleteEntry(3, '2026-03-10'),
      'DELETE',
      '/api/metrics/3/entries/2026-03-10',
      undefined,
    ],
    ['getStats', () => api.getStats(3), 'GET', '/api/metrics/3/stats', undefined],
    [
      'getStats with start',
      () => api.getStats(3, '2026-01-01'),
      'GET',
      '/api/metrics/3/stats?start=2026-01-01',
      undefined,
    ],
  ]

  it.each(cases)('%s', async (_name, run, method, url, body) => {
    respondWith(200, {})
    await run()
    expect(call().init.method).toBe(method)
    expect(call().url).toBe(url)
    const sent = call().init.body
    expect(sent === undefined ? undefined : JSON.parse(String(sent))).toEqual(body)
  })
})
