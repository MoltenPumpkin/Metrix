import { describe, expect, it } from 'vitest'
import { addDays, fromISODate, toISODate } from '../exercise/dates'

describe('toISODate', () => {
  it('pads months and days', () => {
    expect(toISODate(new Date(2026, 2, 5))).toBe('2026-03-05')
  })

  it('uses local time, even late in the evening', () => {
    expect(toISODate(new Date(2026, 11, 31, 23, 59))).toBe('2026-12-31')
  })
})

describe('fromISODate', () => {
  it('returns local midnight of that day', () => {
    const date = fromISODate('2026-03-05')
    expect([date.getFullYear(), date.getMonth(), date.getDate()]).toEqual([2026, 2, 5])
    expect([date.getHours(), date.getMinutes()]).toEqual([0, 0])
  })

  it('round-trips with toISODate', () => {
    expect(toISODate(fromISODate('2024-02-29'))).toBe('2024-02-29')
  })
})

describe('addDays', () => {
  it('moves forward and back', () => {
    expect(toISODate(addDays(new Date(2026, 2, 10), 1))).toBe('2026-03-11')
    expect(toISODate(addDays(new Date(2026, 2, 10), -10))).toBe('2026-02-28')
  })

  it('crosses years', () => {
    expect(toISODate(addDays(new Date(2026, 11, 31), 1))).toBe('2027-01-01')
  })

  it('does not change the date it was given', () => {
    const original = new Date(2026, 2, 10)
    addDays(original, 5)
    expect(toISODate(original)).toBe('2026-03-10')
  })
})
