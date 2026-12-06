# 09 · API client

| | |
|---|---|
| **Track** | Frontend |
| **You'll build** | `src/api.ts`: the typed functions the Vue app uses to talk to the server |
| **Time** | 1 hour |
| **Prerequisites** | [06 · Entries and stats](../../python/06-entries-and-stats/) (the endpoints), [08 · TypeScript basics](../08-typescript-basics/) |

## What you'll learn

- **Promises** and `async`/`await`
- Making HTTP requests with `fetch`, including JSON bodies and headers
- **Generics**: `request<Metric>(...)` returns a `Promise<Metric>`
- Turning HTTP errors into thrown `Error`s
- Building query strings with `URLSearchParams`
- **Mocking** `fetch` in tests, so they run without a server

## Background

### Promises and async/await

A network request takes time, so `fetch` returns a **Promise**: a value that arrives later. Inside an `async` function, `await` pauses until it arrives:

```ts
async function loadUser(id: number): Promise<User> {
  const response = await fetch(`/api/users/${id}`)
  if (!response.ok) throw new Error(`HTTP ${response.status}`)
  return (await response.json()) as User
}
```

`response.ok` is `true` for status 200–299. `fetch` only rejects on network failures, so **you** must check `ok` for errors such as 404.

### Sending JSON

```ts
await fetch('/api/metrics', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ name: 'Water' }),
})
```

### Generics

A generic function takes a type as a parameter, written in `<>`. One `request<T>` function can then serve every endpoint:

```ts
function first<T>(items: T[]): T | undefined {
  return items[0]
}
first<number>([1, 2]) // number | undefined
```

### Error bodies from FastAPI

FastAPI errors look like `{"detail": "Metric not found"}`. Validation errors (422) have a `detail` that is a **list** of problems rather than a string.

### Mocking fetch

The tests replace the global `fetch` with a fake that records each call and returns a prepared `Response`. They then check *what you sent* (URL, method, body) and *what you returned*.

## Your task

The types in `exercise/api.ts` are complete. Implement:

1. **`request<T>(method, path, body?)`**
   - Fetch `/api` + `path` with that method.
   - If there's a body: send it as JSON, with the `Content-Type: application/json` header. If there isn't: send no body and no headers.
   - If the response isn't OK, throw an `Error` whose message is the JSON `detail` when it's a string, `JSON.stringify(detail)` when it's anything else, or the response's `statusText` when the body has no `detail` or isn't JSON.
   - For status **204**, return `undefined`; otherwise return the parsed JSON.
2. **`rangeQuery(start?, end?)`**: `''` when both are missing, otherwise `?start=…&end=…` with only the parts that are given.
3. **Each function in `api`**, using `request` (see the table in the file's comments and the endpoints from assignment 06).

## Check your work

```bash
learning/check.sh 09
```

## Hints

<details>
<summary>Hint 1: reading an error body safely</summary>

`await response.json().catch(() => ({}))` gives `{}` when the body isn't JSON, instead of throwing.
</details>

<details>
<summary>Hint 2: optional headers</summary>

`headers: body === undefined ? undefined : { 'Content-Type': 'application/json' }`. The same pattern works for `body`.
</details>

## Stretch goals

- Use the solution against your server from assignment 06: start it, then in the browser console of any page served by Vite, `await api.listMetrics()`.
- Add a timeout with `AbortController`, so a request fails after 10 seconds.

## How this maps to Metrix

This is `src/api.ts` almost line for line. Every Vue component that loads or saves data calls these functions.
