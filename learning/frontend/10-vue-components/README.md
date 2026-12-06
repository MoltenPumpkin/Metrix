# 10 · Vue components

| | |
|---|---|
| **Track** | Frontend |
| **You'll build** | Small versions of the pieces of `src/components/MetricCard.vue`: a stat tile, a "done today" toggle, and a streak summary that combines tiles |
| **Time** | 1 hour |
| **Prerequisites** | [08 · TypeScript basics](../08-typescript-basics/). Basic HTML. |

## What you'll learn

- **Single-File Components** (`.vue` files): `<script setup>`, `<template>` and `<style scoped>`
- Passing data **down** with **props** (`defineProps`)
- Sending events **up** with **emits** (`defineEmits`)
- Template syntax: `{{ }}`, `v-if`/`v-else`, `v-for` with `:key`, `:attr` binding and `@event` listeners
- Using one component inside another
- Testing components with **Vue Test Utils**

## Background

### A component

```vue
<script setup lang="ts">
const props = defineProps<{
  name: string
  count?: number          // ? = optional
}>()

const emit = defineEmits<{
  greet: [name: string]   // the event "greet" carries one string
}>()
</script>

<template>
  <button :title="`Say hi to ${name}`" @click="emit('greet', name)">
    Hi {{ name }}<span v-if="count !== undefined"> ×{{ count }}</span>
  </button>
</template>

<style scoped>
button { font-weight: bold; }   /* only affects this component */
</style>
```

- `{{ expression }}` prints a value as text.
- `:title="..."` (short for `v-bind:title`) sets an attribute from a JavaScript expression.
- `@click="..."` (short for `v-on:click`) runs code on an event.
- Props are read-only. To change something, a child **emits** an event and the parent decides what to do.

### Using a component

```vue
<script setup lang="ts">
import Greeter from './Greeter.vue'
const people = ['Ada', 'Grace']
</script>

<template>
  <Greeter v-for="person in people" :key="person" :name="person" @greet="console.log" />
</template>
```

`:key` lets Vue track each item in a list when it changes.

### Testing a component

```ts
import { mount } from '@vue/test-utils'
const wrapper = mount(Greeter, { props: { name: 'Ada' } })
expect(wrapper.text()).toContain('Hi Ada')
await wrapper.find('button').trigger('click')
expect(wrapper.emitted('greet')).toEqual([['Ada']])
```

## Your task

Build three components in `exercise/`. Read the tests in `tests/components.test.ts` for the exact markup they look for.

### 1. `StatTile.vue`

- Props: `label: string`, `value: string | number`.
- Renders a `<div class="stat-tile">` containing `<div class="value">` with the value and `<div class="label">` with the label.

### 2. `HabitToggle.vue`

- Props: `done: boolean`, `label: string`.
- Renders a `<button>` with the attribute `aria-pressed` set to `"true"` or `"false"` from `done`.
- The button's text is `✓ {label}` when done, and `○ {label}` when not.
- Clicking it emits `toggle` with the **new** state (`!done`). It must **not** change `done` itself.

### 3. `StreakSummary.vue`

- Props: `current: number`, `longest: number`, `daysDone: number`.
- Renders three `StatTile`s, in this order: `Current streak`, `Best streak`, `Days done`. Use a `v-for` over an array.
- Streak values show as `"{n} d"` (e.g. `"3 d"`); days done shows just the number.
- When `current` equals `longest` and is above 0, also show `<p class="record">New record!</p>`.

## Check your work

```bash
learning/check.sh 10
```

## Hints

<details>
<summary>Hint 1: a list for v-for</summary>

Build it from the props inside `<script setup>`:

```ts
const tiles = computed(() => [
  { label: 'Current streak', value: `${props.current} d` },
  ...
])
```

`computed` is covered properly in the next assignment. Here it just keeps the list up to date when the props change.
</details>

<details>
<summary>Hint 2: aria-pressed</summary>

`:aria-pressed="done"` works: Vue writes `true`/`false` as text. `aria-pressed` tells screen readers the button is a toggle and whether it's on.
</details>

## Stretch goals

- Add a `color` prop to `HabitToggle` and use it for the button's text colour when done.
- Make `StatTile` accept a `<slot>` for an icon.

## How this maps to Metrix

`src/components/MetricCard.vue` contains the same ideas: the streak numbers, and a button that toggles today and tells its parent (`emit('changed')`). The real app uses Vuetify components (`v-card`, `v-btn`) for the styling; you'll switch to those in the capstone.
