import js from '@eslint/js';
import globals from 'globals';
export default [
 {ignores:['node_modules/**','dist/**','build-electron/**','test-results/**','playwright-report/**']},
 js.configs.recommended,
 {files:['**/*.js','**/*.mjs','**/*.cjs'],languageOptions:{ecmaVersion:'latest',globals:{...globals.browser,...globals.node}},
  linterOptions:{reportUnusedDisableDirectives:'error'}}
];
