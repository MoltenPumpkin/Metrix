# 12 · Heatmap

| | |
|---|---|
| **Track** | Frontend |
| **You'll build** | `src/components/YearHeatmap.vue`: a calendar with one coloured square per day |
| **Time** | 1.5 hours |
| **Prerequisites** | [08 · TypeScript basics](../08-typescript-basics/), [10 · Vue components](../10-vue-components/), [11 · Reactivity and forms](../11-reactivity-and-forms/) |

## What you'll learn

- Splitting a component into **pure logic** (easy to test) and **rendering**
- Laying out a calendar grid with date arithmetic
- Drawing with **SVG**: `<svg>`, `viewBox`, `<rect>`, `<title>`
- Encoding a value as colour strength (a **sequential** scale in one hue)
- Emitting events from elements created with `v-for`

## Background

### The grid

The heatmap has one **column per week** and one **row per weekday**, Monday at the top. The last column holds `end` (usually today), so the newest day is at the bottom right of a full column, or part-way down the last one:

```
          week 0  week 1  …  week 52
Mon  row 0   ■       ■          ■
Tue  row 1   ■       ■          ■
…
Thu  row 3   ■       ■          ■   ← end (a Thursday): the last column stops here
Fri  row 4   ■       ■
Sun  row 6   ■       ■
```

JavaScript's `getDay()` returns 0 for **Sunday** to 6 for Saturday. To make Monday row 0: `(date.getDay() + 6) % 7`.

The first day shown is the Monday of the first column: go back `(weeks - 1) * 7` days from `end`, plus `end`'s own row.

### Colour strength

Each day gets a **level** from 0 to 4:

| Level | When |
|---|---|
| 0 | No entry, or a value of 0 or less. Drawn grey. |
| 1 | A value above 0 that **isn't done** (below the goal). |
| 2–4 | Done. `ceil(4 × value / fullStrength)`, capped at 4 and at least 2. |

`fullStrength` is 1 for yes/no metrics, the goal for number metrics that have one, and otherwise the largest value shown (at least 1).

One hue at different strengths reads as "more" or "less" at a glance; a rainbow of colours would have to be learned from a legend.

### SVG in Vue

SVG is HTML-like markup for drawings, so Vue templates can generate it like any other element:

```vue
<svg :viewBox="`0 0 ${width} ${height}`" width="100%">
  <rect v-for="cell in cells" :key="cell.day" :x="cell.week * 14" :y="cell.row * 14"
        width="12" height="12" rx="2" :fill="color" @click="emit('select', cell.day)">
    <title>{{ cell.day }}</title>   <!-- the browser shows this as a tooltip -->
  </rect>
</svg>
```

`viewBox` sets the drawing's own coordinate system; `width="100%"` then scales the whole drawing to fit its container.

## Your task

`dates.ts` and `metrics.ts` are your work from assignment 08.

### 1. `exercise/heatmap.ts` (pure functions)

- **`levelFor(value, goal, fullStrength)`**: the table above. `value` is `undefined` for a day with no entry.
- **`fullStrengthFor(metric, entries)`**: as described above.
- **`buildGrid({ metric, entries, end, weeks, today })`**: returns one `Cell` per day, from the first Monday to `end` inclusive, in date order. Each cell has `day`, `week` (column), `row`, `level`, `entry` (or `undefined`) and `isFuture` (`day > today`; comparing `YYYY-MM-DD` strings works).

### 2. `exercise/YearHeatmap.vue`

- Props: `metric`, `entries`, `end`, and optional `weeks` (default 53) and `today` (default: today's date).
- Draws an `<svg>` with `role="img"` and an `aria-label` of `"{metric name}: one square per day"`.
- One `<rect class="cell">` per cell, with `data-day` set to its day, positioned at `x = week * 14` and `y = row * 14`, 12 × 12.
  - Level 0: add the class `empty` and no `fill`.
  - Levels 1–4: `fill` is the metric's colour, `fill-opacity` is `0.3`, `0.55`, `0.8` or `1`.
  - A `<title>` inside each rect reading `"{formatted day} · {value}"`, e.g. `"Tue, Mar 10, 2026 · 8 glasses"`, or `"… · No entry"`. Use `formatDay` (provided in `heatmap.ts`) and `formatValue`.
- Clicking a cell emits `select` with its day, unless it's in the future.

## Check your work

```bash
learning/check.sh 12
```

## Hints

<details>
<summary>Hint 1: building the grid</summary>

```ts
const endDate = fromISODate(end)
const endRow = (endDate.getDay() + 6) % 7
const first = addDays(endDate, -((weeks - 1) * 7 + endRow))
for (let week = 0; week < weeks; week++) {
  for (let row = 0; row < 7; row++) {
    const date = addDays(first, week * 7 + row)
    if (date > endDate) break
    ...
  }
}
```
</details>

<details>
<summary>Hint 2: finding a day's entry quickly</summary>

Build a `Map` once: `new Map(entries.map((e) => [e.day, e]))`, then `byDay.get(day)` for each cell.
</details>

<details>
<summary>Hint 3: withDefaults</summary>

```ts
const props = withDefaults(defineProps<{ weeks?: number; today?: string }>(), {
  weeks: 53,
  today: () => toISODate(new Date()),
})
```
</details>

## Stretch goals

- Add month labels along the top (a month starts in a column when that column's Monday is day 1–7 of the month).
- Replace the `<title>` with a custom tooltip that follows the mouse, as the real app does.
- Add a "Less ▢▢▢▢ More" legend.

## How this maps to Metrix

`src/components/YearHeatmap.vue` does the same, with the grid logic inside the component, plus month and weekday labels, a hover tooltip and a legend. It is used on the dashboard cards (26 weeks, compact) and on the metric page (53 weeks).
