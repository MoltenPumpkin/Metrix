/**
 * Vitest configuration for the frontend assignments.
 *
 * Tests import your code from `../exercise/...`. When the `SOLUTION`
 * environment variable is set, the `use-solution` plugin rewrites those
 * paths in the test files to `../solution/...`, so the same tests check the
 * reference answer.
 *
 * Run through `learning/check.sh`, which passes this file with `--config`.
 */
import { fileURLToPath } from 'node:url'
import vue from '@vitejs/plugin-vue'
import { defineConfig, type Plugin } from 'vitest/config'

const useSolution: Plugin = {
  name: 'use-solution',
  enforce: 'pre',
  transform(code, id) {
    if (!process.env.SOLUTION || !id.includes('/tests/')) return null
    return code.replaceAll(/(['"])\.\.\/exercise\//g, '$1../solution/')
  },
}

export default defineConfig({
  root: fileURLToPath(new URL('.', import.meta.url)),
  plugins: [useSolution, vue()],
  test: {
    environment: 'jsdom',
    include: ['**/tests/**/*.test.ts'],
    // The cache doesn't know that SOLUTION changes how tests are transformed,
    // so it could run the solution when you asked for your exercise (or the reverse).
    fsModuleCache: false,
  },
})
