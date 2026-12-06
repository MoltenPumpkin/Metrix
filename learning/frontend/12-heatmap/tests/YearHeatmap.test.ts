import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'
import YearHeatmap from '../exercise/YearHeatmap.vue'
import type { Metric } from '../exercise/metrics'

const water: Metric = {
  id: 1,
  name: 'Water',
  description: '',
  kind: 'number',
  unit: 'glasses',
  goal: 8,
  color: '#338ced',
  icon: 'mdi-water',
}

function mountHeatmap() {
  return mount(YearHeatmap, {
    props: {
      metric: water,
      entries: [
        { day: '2026-03-10', value: 8, note: '' },
        { day: '2026-03-09', value: 4, note: '' },
      ],
      end: '2026-03-12',
      weeks: 2,
      today: '2026-03-11',
    },
  })
}

describe('YearHeatmap', () => {
  it('draws an accessible svg', () => {
    const svg = mountHeatmap().find('svg')
    expect(svg.attributes('role')).toBe('img')
    expect(svg.attributes('aria-label')).toBe('Water: one square per day')
  })

  it('draws one rect per day', () => {
    expect(mountHeatmap().findAll('rect.cell')).toHaveLength(7 + 4)
  })

  it('positions squares by week and weekday', () => {
    const rect = mountHeatmap().find('rect[data-day="2026-03-10"]') // week 1, Tuesday
    expect(rect.attributes('x')).toBe('14')
    expect(rect.attributes('y')).toBe('14')
    expect(rect.attributes('width')).toBe('12')
  })

  it('colours by level', () => {
    const wrapper = mountHeatmap()
    const done = wrapper.find('rect[data-day="2026-03-10"]')
    expect(done.attributes('fill')).toBe('#338ced')
    expect(done.attributes('fill-opacity')).toBe('1')
    expect(wrapper.find('rect[data-day="2026-03-09"]').attributes('fill-opacity')).toBe('0.3')
    const empty = wrapper.find('rect[data-day="2026-03-11"]')
    expect(empty.classes()).toContain('empty')
    expect(empty.attributes('fill')).toBeUndefined()
  })

  it('has a tooltip for each day', () => {
    const wrapper = mountHeatmap()
    expect(wrapper.find('rect[data-day="2026-03-10"] title').text()).toBe(
      'Tue, Mar 10, 2026 · 8 glasses',
    )
    expect(wrapper.find('rect[data-day="2026-03-11"] title').text()).toBe(
      'Wed, Mar 11, 2026 · No entry',
    )
  })

  it('emits select for past days only', async () => {
    const wrapper = mountHeatmap()
    await wrapper.find('rect[data-day="2026-03-09"]').trigger('click')
    await wrapper.find('rect[data-day="2026-03-12"]').trigger('click') // future
    expect(wrapper.emitted('select')).toEqual([['2026-03-09']])
  })
})
