import {defineConfig} from 'vitest/config';
export default defineConfig({test:{include:['qa/unit/**/*.test.js'],environment:'node'}});
