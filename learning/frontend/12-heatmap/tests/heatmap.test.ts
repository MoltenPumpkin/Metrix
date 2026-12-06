import { beforeAll, describe, expect, it } from 'vitest'
import { buildGrid, fullStrengthFor, levelFor, type Cell, type Entry } from '../exercise/heatmap'

const entry = (day: string, value = 1): Entry => ({ day, value, note: '' })
const habit = { kind: 'boolean', goal: null } as const

describe('fullStrengthFor', () => {
  it('is 1 for habits', () => {
    expect(fullStrengthFor(habit, [entry('2026-03-10', 5)])).toBe(1)
  })
  it('is the goal when there is one', () => {
    expect(fullStrengthFor({ kind: 'number', goal: 8 }, [entry('2026-03-10', 20)])).toBe(8)
  })
  it('is the largest value otherwise, at least 1', () => {
    expect(fullStrengthFor({ kind: 'number', goal: null }, [entry('a', 3), entry('b', 12)])).toBe(12)
    expect(fullStrengthFor({ kind: 'number', goal: null }, [])).toBe(1)
    expect(fullStrengthFor({ kind: 'number', goal: null }, [entry('a', 0.5)])).toBe(1)
  })
})

describe('levelFor', () => {
  it('is 0 without a positive value', () => {
    expect(levelFor(undefined, null, 1)).toBe(0)
    expect(levelFor(0, null, 1)).toBe(0)
    expect(levelFor(-1, null, 1)).toBe(0)
  })
  it('is 1 when below the goal', () => {
    expect(levelFor(7, 8, 8)).toBe(1)
  })
  it('scales done days from 2 to 4', () => {
    expect(levelFor(1, null, 1)).toBe(4)
    expect(levelFor(8, 8, 8)).toBe(4)
    expect(levelFor(20, 8, 8)).toBe(4) // capped
    expect(levelFor(1, null, 10)).toBe(2) // at least 2
    expect(levelFor(6, null, 10)).toBe(3)
  })
})

describe('buildGrid', () => {
  // 2026-03-12 is a Thursday.
  let grid: Cell[] = []
  beforeAll(() => {
    grid = buildGrid({
      metric: habit,
      entries: [entry('2026-03-12'), entry('2026-03-02')],
      end: '2026-03-12',
      weeks: 3,
      today: '2026-03-11',
    })
  })

  it('starts on the Monday of the first column and ends on `end`', () => {
    expect(grid[0]?.day).toBe('2026-02-23')
    expect(grid[0]?.row).toBe(0)
    expect(grid.at(-1)?.day).toBe('2026-03-12')
  })

  it('has full columns, then a partial last column', () => {
    expect(grid).toHaveLength(2 * 7 + 4)
    expect(grid.at(-1)).toMatchObject({ week: 2, row: 3 })
  })

  it('is in date order', () => {
    const days = grid.map((c) => c.day)
    expect(days).toEqual([...days].sort())
  })

  it('attaches entries and levels', () => {
    const march2 = grid.find((c) => c.day === '2026-03-02')
    expect(march2).toMatchObject({ week: 1, row: 0, level: 4 })
    expect(march2?.entry?.value).toBe(1)
    expect(grid.find((c) => c.day === '2026-03-03')).toMatchObject({ level: 0, entry: undefined })
  })

  it('marks days after today as future', () => {
    expect(grid.find((c) => c.day === '2026-03-12')?.isFuture).toBe(true)
    expect(grid.find((c) => c.day === '2026-03-11')?.isFuture).toBe(false)
  })

  it('handles an end on a Sunday', () => {
    const sunday = buildGrid({ metric: habit, entries: [], end: '2026-03-15', weeks: 1, today: '2026-03-15' })
    expect(sunday.map((c) => c.day)).toEqual([
      '2026-03-09',
      '2026-03-10',
      '2026-03-11',
      '2026-03-12',
      '2026-03-13',
      '2026-03-14',
      '2026-03-15',
    ])
  })
})
