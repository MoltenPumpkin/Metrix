# 08 · TypeScript basics

| | |
|---|---|
| **Track** | Frontend |
| **You'll build** | The types and helpers from `src/api.ts` and `src/utils/dates.ts` |
| **Time** | 45 minutes–1 hour |
| **Prerequisites** | Basic JavaScript: variables, functions, objects, arrays. Assignments 01–06 help you recognise the data. |

## What you'll learn

- How TypeScript adds **types** to JavaScript, and why that helps
- `interface`, **union types** (`'boolean' | 'number'`), `null`, and `Pick<>`
- Template strings, `padStart`, and number formatting
- JavaScript's `Date`, and why Metrix avoids UTC for calendar days
- Writing tests with **Vitest** (`describe`, `it`, `expect`)

## Background

### Types

TypeScript is JavaScript plus type annotations. They're checked by your editor and by `vue-tsc`, then removed when the code runs:

```ts
interface Book {
  title: string
  pages: number
  /** `null` while unrated. */
  rating: number | null
}

type Format = 'paperback' | 'ebook' // a union: only these two strings are allowed

function describe(book: Book, format: Format): string {
  return `${book.title} (${book.pages} pages, ${format})`
}

describe({ title: 'Dune', pages: 412, rating: null }, 'ebook') // ok
describe({ title: 'Dune' }, 'audio')                           // two type errors
```

`Pick<Book, 'title' | 'pages'>` is a type with only those fields. It's useful when a function needs just part of an object.

### Matching the server

The server's JSON has a fixed shape (the Pydantic models from assignments 02–06). Declaring that shape in TypeScript means a typo such as `metric.gaol` is caught before the code runs.

### Dates without time zones

A `Date` is a moment in time, not a calendar day. `new Date().toISOString()` converts to **UTC**, so at 11 pm in New York it already says tomorrow. Metrix sends days as `YYYY-MM-DD` strings and always builds them from **local** time:

```ts
const d = new Date(2026, 2, 10)   // March 10th, local midnight. Months count from 0!
d.getFullYear()  // 2026
d.getMonth()     // 2   (March)
d.getDate()      // 10
'7'.padStart(2, '0') // '07'
```

## Your task

### 1. `exercise/metrics.ts`

- Declare `MetricKind` as the union `'boolean' | 'number'`.
- Fill in the `Metric` interface to match the server's JSON: `id: number`, `name: string`, `description: string`, `kind: MetricKind`, `unit: string`, `goal: number | null`, `color: string`, `icon: string`.
- **`isDone(value, goal)`**: the same rule as Python's `is_done`: with a goal, `value >= goal`; without (`null`), `value > 0`.
- **`formatValue(metric, value)`**:
  - yes/no metrics: `'Done'` when `value > 0`, otherwise `'Not done'`;
  - numbers: whole numbers as is (`8`), others with one decimal (`2.5`, `3.333…` → `3.3`), followed by a space and the unit if there is one (`'8 glasses'`).

### 2. `exercise/dates.ts`

- **`toISODate(date)`**: `Date` → `'YYYY-MM-DD'` using local time.
- **`fromISODate(text)`**: `'YYYY-MM-DD'` → local midnight `Date`.
- **`addDays(date, days)`**: a **new** `Date` that many days later (negative goes back). Don't change the `Date` you were given.

## Check your work

```bash
learning/check.sh 08
```

To check your types too, run `npx vue-tsc --noEmit -p learning`.

## Hints

<details>
<summary>Hint 1: one decimal place</summary>

`Number.isInteger(8)` is `true`; `(3.333).toFixed(1)` is `'3.3'`.
</details>

<details>
<summary>Hint 2: adding days across months</summary>

`date.setDate(date.getDate() + 30)` handles month and year boundaries for you. Copy first: `const result = new Date(date)`.
</details>

## Stretch goals

- Write `daysBetween(a, b)` that returns the number of calendar days between two `'YYYY-MM-DD'` strings. Watch out for daylight-saving changes!
- Make the TypeScript compiler catch a mistake: pass `'colour'` as a kind and read the error.

## How this maps to Metrix

`Metric`, `isDone` and `formatValue` are in `src/api.ts`; the date helpers are in `src/utils/dates.ts`. Every component from assignment 10 on uses them.
