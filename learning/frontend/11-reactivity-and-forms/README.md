# 11 · Reactivity and forms

| | |
|---|---|
| **Track** | Frontend |
| **You'll build** | A plain-HTML version of `src/components/MetricFormDialog.vue`: the form for creating and editing a metric |
| **Time** | 1–1.5 hours |
| **Prerequisites** | [09 · API client](../09-api-client/) (the `MetricInput` type), [10 · Vue components](../10-vue-components/) |

## What you'll learn

- **Reactivity**: `ref` for state, `computed` for values derived from state, `watch` for reacting to changes
- Two-way binding with **`v-model`** on inputs, selects and textareas, and the `.number` and `.trim` modifiers
- Showing fields conditionally
- Handling a form's `submit` event with `@submit.prevent`
- Cleaning up user input before sending it to a server

## Background

### ref and computed

```ts
import { computed, ref, watch } from 'vue'

const count = ref(0)                              // reactive state: read/write count.value
const doubled = computed(() => count.value * 2)   // recalculated whenever count changes
count.value++                                     // anything showing count or doubled updates

watch(count, (now, before) => console.log(`${before} → ${now}`))   // run code on a change
```

In the template you leave out `.value`: `{{ count }}`.

A `ref` holding an object is deeply reactive: `form.value.name = 'x'` updates the page too.

### v-model

`v-model` connects an input to state in both directions:

```vue
<input v-model="form.name" />                  <!-- string -->
<input v-model.number="form.goal" type="number" />   <!-- converted to a number when possible -->
<select v-model="form.kind">
  <option value="boolean">Yes / no</option>
  <option value="number">Number</option>
</select>
```

Careful: when a number input is **emptied**, `v-model.number` gives `''`, not `null`, even though the TypeScript type says `number`. Your code has to handle that.

### Forms

```vue
<form @submit.prevent="save">   <!-- .prevent stops the browser reloading the page -->
  ...
  <button type="submit" :disabled="!canSave">Save</button>
</form>
```

## Your task

Build `exercise/MetricForm.vue`.

**Props:** `initial?: MetricInput` (when editing an existing metric).
**Emits:** `submit` with a cleaned `MetricInput`, and `cancel`.

The tests find the form's fields by their `name` attribute:

| Field | Element | Notes |
|---|---|---|
| `name` | `<input>` | Required. |
| `description` | `<input>` | |
| `kind` | `<select>` | Options `boolean` ("Yes / no habit") and `number` ("Number"). |
| `unit` | `<input>` | **Only shown when kind is `number`.** |
| `goal` | `<input type="number">` | **Only shown when kind is `number`.** |

Plus a `<button type="submit">` and a `<button type="button" class="cancel">`.

**Behaviour:**

1. The form starts with `initial` if given, otherwise with the defaults in `blankMetric()` (provided).
2. **When `initial` changes**, reset the form to it (`watch`). Editing the form must never change the `initial` object itself, so copy it.
3. The submit button is **disabled** while the name is empty or only spaces (`computed`).
4. Under the goal field, show a preview `<p class="goal-preview">` reading `Goal: 8 glasses per day`, only when the metric is a number with a goal.
5. On submit, emit `submit` with a **cleaned** copy (`toRequestBody`):
   - the name with surrounding spaces removed;
   - `goal` as a number, or `null` if the field is empty;
   - for yes/no metrics, `goal: null` and `unit: ''`, whatever was typed before switching kind.
6. The cancel button emits `cancel`.

## Check your work

```bash
learning/check.sh 11
```

## Hints

<details>
<summary>Hint 1: copying an object</summary>

`{ ...props.initial }` makes a shallow copy, which is enough here because every field is a string, number or null.
</details>

<details>
<summary>Hint 2: watching a prop</summary>

Watch a function that returns the prop: `watch(() => props.initial, reset)`. Pass `{ immediate: true }` to also run it once at the start, which can replace your initial setup.
</details>

<details>
<summary>Hint 3: an emptied number field</summary>

```ts
const goal = form.value.goal as number | string | null
body.goal = goal === '' || goal === null ? null : Number(goal)
```
</details>

## Stretch goals

- Add a row of colour swatches (radio buttons) bound to `form.color`.
- Show an error message under the name field once it has been touched and is empty.

## How this maps to Metrix

`src/components/MetricFormDialog.vue` has the same state, `watch`, `canSave` and `toRequestBody`. It uses Vuetify's `v-text-field` and `v-select` in place of `<input>` and `<select>`, and calls the API itself instead of emitting the body.
