/**
 * ESLint configuration for the Vue/TypeScript frontend.
 *
 * - `flat/recommended` Vue rules: likely bugs plus readability conventions.
 * - `strictTypeChecked` TypeScript rules: these use type information, so they
 *   catch things like unhandled promises and unsafe `any` values.
 * - oxlint runs first (it's much faster); rules it already covers are turned
 *   off here so they aren't reported twice.
 * - Formatting is left to Prettier.
 */
import { globalIgnores } from 'eslint/config'
import { defineConfigWithVueTs, vueTsConfigs } from '@vue/eslint-config-typescript'
import pluginVue from 'eslint-plugin-vue'
import pluginOxlint from 'eslint-plugin-oxlint'
import skipFormatting from 'eslint-config-prettier/flat'

export default defineConfigWithVueTs(
  {
    name: 'app/files-to-lint',
    files: ['**/*.{vue,ts,mts,tsx}'],
  },

  // learning/ holds unfinished exercises; its solutions are checked by `learning/check.sh --all`.
  globalIgnores(['**/dist/**', '**/coverage/**', 'server/**', 'learning/**']),

  ...pluginVue.configs['flat/recommended'],
  vueTsConfigs.strictTypeChecked,

  {
    name: 'app/rules',
    rules: {
      // Number values in template strings are fine (e.g. `${count} days`).
      '@typescript-eslint/restrict-template-expressions': ['error', { allowNumber: true }],
    },
  },

  ...pluginOxlint.buildFromOxlintConfigFile('.oxlintrc.json'),

  skipFormatting,
)
