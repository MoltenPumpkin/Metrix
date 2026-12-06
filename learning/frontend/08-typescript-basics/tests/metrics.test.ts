import { describe, expect, it } from 'vitest'
import { formatValue, isDone, type Metric } from '../exercise/metrics'

describe('Metric type', () => {
  it('describes the server JSON', () => {
    // This only compiles (npx vue-tsc --noEmit -p learning) once Metric is complete.
    const metric: Metric = {
      id: 1,
      name: 'Water',
      description: '',
      kind: 'number',
      unit: 'glasses',
      goal: 8,
      color: '#338ced',
      icon: 'mdi-water',
    }
    expect(metric.id).toBe(1)
  })
})

describe('isDone', () => {
  it('without a goal, counts any positive value', () => {
    expect(isDone(1, null)).toBe(true)
    expect(isDone(0, null)).toBe(false)
  })

  it('with a goal, needs the value to reach it', () => {
    expect(isDone(8, 8)).toBe(true)
    expect(isDone(7.9, 8)).toBe(false)
  })

  it('treats a goal of 0 as a real goal', () => {
    expect(isDone(0, 0)).toBe(true)
  })
})

describe('formatValue', () => {
  const habit = { kind: 'boolean', unit: '' } as const
  const water = { kind: 'number', unit: 'glasses' } as const
  const plain = { kind: 'number', unit: '' } as const

  it('shows Done / Not done for habits', () => {
    expect(formatValue(habit, 1)).toBe('Done')
    expect(formatValue(habit, 0)).toBe('Not done')
  })

  it('shows whole numbers as they are, with the unit', () => {
    expect(formatValue(water, 8)).toBe('8 glasses')
  })

  it('rounds other numbers to one decimal', () => {
    expect(formatValue(water, 2.5)).toBe('2.5 glasses')
    expect(formatValue(plain, 10 / 3)).toBe('3.3')
  })

  it('leaves out a missing unit', () => {
    expect(formatValue(plain, 4)).toBe('4')
  })
})
