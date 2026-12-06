/** The editable fields of a metric (from assignment 09). */
export interface MetricInput {
  name: string
  description: string
  kind: 'boolean' | 'number'
  unit: string
  goal: number | null
  color: string
  icon: string
}

/** Default values for a new metric. */
export function blankMetric(): MetricInput {
  return {
    name: '',
    description: '',
    kind: 'boolean',
    unit: '',
    goal: null,
    color: '#338ced',
    icon: 'mdi-check-circle',
  }
}
