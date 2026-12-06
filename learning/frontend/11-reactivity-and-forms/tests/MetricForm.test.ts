import { mount, type VueWrapper } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'
import MetricForm from '../exercise/MetricForm.vue'
import { blankMetric, type MetricInput } from '../exercise/types'

const water: MetricInput = {
  ...blankMetric(),
  name: 'Water',
  kind: 'number',
  unit: 'glasses',
  goal: 8,
}

function field(wrapper: VueWrapper, name: string) {
  return wrapper.find(`[name="${name}"]`)
}

async function submit(wrapper: VueWrapper): Promise<MetricInput | undefined> {
  await wrapper.find('form').trigger('submit')
  return wrapper.emitted<[MetricInput]>('submit')?.at(-1)?.[0]
}

describe('MetricForm', () => {
  it('starts blank and disabled', () => {
    const wrapper = mount(MetricForm)
    expect((field(wrapper, 'name').element as HTMLInputElement).value).toBe('')
    expect(wrapper.find('button[type="submit"]').attributes('disabled')).toBeDefined()
  })

  it('enables saving once there is a name', async () => {
    const wrapper = mount(MetricForm)
    await field(wrapper, 'name').setValue('   ')
    expect(wrapper.find('button[type="submit"]').attributes('disabled')).toBeDefined()
    await field(wrapper, 'name').setValue('Meditate')
    expect(wrapper.find('button[type="submit"]').attributes('disabled')).toBeUndefined()
  })

  it('shows unit and goal only for numbers', async () => {
    const wrapper = mount(MetricForm)
    expect(field(wrapper, 'unit').exists()).toBe(false)
    expect(field(wrapper, 'goal').exists()).toBe(false)
    await field(wrapper, 'kind').setValue('number')
    expect(field(wrapper, 'unit').exists()).toBe(true)
    expect(field(wrapper, 'goal').exists()).toBe(true)
  })

  it('submits a cleaned habit', async () => {
    const wrapper = mount(MetricForm)
    await field(wrapper, 'name').setValue('  Meditate  ')
    await field(wrapper, 'description').setValue('10 min')
    expect(await submit(wrapper)).toEqual({ ...blankMetric(), name: 'Meditate', description: '10 min' })
  })

  it('submits a number with a numeric goal', async () => {
    const wrapper = mount(MetricForm)
    await field(wrapper, 'name').setValue('Water')
    await field(wrapper, 'kind').setValue('number')
    await field(wrapper, 'unit').setValue('glasses')
    await field(wrapper, 'goal').setValue('8')
    expect(await submit(wrapper)).toEqual(water)
  })

  it('turns an emptied goal into null', async () => {
    const wrapper = mount(MetricForm, { props: { initial: water } })
    await field(wrapper, 'goal').setValue('')
    expect((await submit(wrapper))?.goal).toBeNull()
  })

  it('drops goal and unit when switching to yes/no', async () => {
    const wrapper = mount(MetricForm, { props: { initial: water } })
    await field(wrapper, 'kind').setValue('boolean')
    const body = await submit(wrapper)
    expect(body?.goal).toBeNull()
    expect(body?.unit).toBe('')
  })

  it('shows a goal preview', async () => {
    const wrapper = mount(MetricForm, { props: { initial: water } })
    expect(wrapper.find('.goal-preview').text()).toBe('Goal: 8 glasses per day')
    await field(wrapper, 'goal').setValue('')
    expect(wrapper.find('.goal-preview').exists()).toBe(false)
  })

  it('fills in and follows the initial metric', async () => {
    const wrapper = mount(MetricForm, { props: { initial: water } })
    expect((field(wrapper, 'name').element as HTMLInputElement).value).toBe('Water')
    await wrapper.setProps({ initial: { ...water, name: 'Sleep', unit: 'hours' } })
    expect((field(wrapper, 'name').element as HTMLInputElement).value).toBe('Sleep')
  })

  it('never changes the initial object', async () => {
    const initial = { ...water }
    const wrapper = mount(MetricForm, { props: { initial } })
    await field(wrapper, 'name').setValue('Changed')
    expect(initial.name).toBe('Water')
  })

  it('emits cancel', async () => {
    const wrapper = mount(MetricForm)
    await wrapper.find('button.cancel').trigger('click')
    expect(wrapper.emitted('cancel')).toHaveLength(1)
  })
})
