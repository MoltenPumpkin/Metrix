import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'
import HabitToggle from '../exercise/HabitToggle.vue'
import StatTile from '../exercise/StatTile.vue'
import StreakSummary from '../exercise/StreakSummary.vue'

describe('StatTile', () => {
  it('shows the value and the label', () => {
    const wrapper = mount(StatTile, { props: { label: 'Current streak', value: '3 d' } })
    expect(wrapper.find('.stat-tile').exists()).toBe(true)
    expect(wrapper.find('.value').text()).toBe('3 d')
    expect(wrapper.find('.label').text()).toBe('Current streak')
  })

  it('accepts numbers', () => {
    const wrapper = mount(StatTile, { props: { label: 'Days', value: 42 } })
    expect(wrapper.find('.value').text()).toBe('42')
  })

  it('updates when props change', async () => {
    const wrapper = mount(StatTile, { props: { label: 'Days', value: 1 } })
    await wrapper.setProps({ value: 2 })
    expect(wrapper.find('.value').text()).toBe('2')
  })
})

describe('HabitToggle', () => {
  it('shows the not-done state', () => {
    const wrapper = mount(HabitToggle, { props: { done: false, label: 'Meditate' } })
    const button = wrapper.find('button')
    expect(button.text()).toBe('○ Meditate')
    expect(button.attributes('aria-pressed')).toBe('false')
  })

  it('shows the done state', () => {
    const wrapper = mount(HabitToggle, { props: { done: true, label: 'Meditate' } })
    expect(wrapper.find('button').text()).toBe('✓ Meditate')
    expect(wrapper.find('button').attributes('aria-pressed')).toBe('true')
  })

  it('emits the new state on click, without changing itself', async () => {
    const wrapper = mount(HabitToggle, { props: { done: false, label: 'Meditate' } })
    await wrapper.find('button').trigger('click')
    expect(wrapper.emitted('toggle')).toEqual([[true]])
    // The parent owns `done`, so the button still shows the old state.
    expect(wrapper.find('button').text()).toBe('○ Meditate')
  })

  it('emits false when it was done', async () => {
    const wrapper = mount(HabitToggle, { props: { done: true, label: 'Meditate' } })
    await wrapper.find('button').trigger('click')
    expect(wrapper.emitted('toggle')).toEqual([[false]])
  })
})

describe('StreakSummary', () => {
  it('renders three StatTiles in order', () => {
    const wrapper = mount(StreakSummary, { props: { current: 3, longest: 7, daysDone: 120 } })
    const tiles = wrapper.findAllComponents(StatTile)
    expect(tiles).toHaveLength(3)
    expect(tiles.map((t) => t.props())).toEqual([
      { label: 'Current streak', value: '3 d' },
      { label: 'Best streak', value: '7 d' },
      { label: 'Days done', value: 120 },
    ])
  })

  it('celebrates a record streak', () => {
    const wrapper = mount(StreakSummary, { props: { current: 7, longest: 7, daysDone: 7 } })
    expect(wrapper.find('.record').text()).toBe('New record!')
  })

  it('does not celebrate otherwise', () => {
    for (const props of [
      { current: 3, longest: 7, daysDone: 10 },
      { current: 0, longest: 0, daysDone: 0 },
    ]) {
      expect(mount(StreakSummary, { props }).find('.record').exists()).toBe(false)
    }
  })
})
