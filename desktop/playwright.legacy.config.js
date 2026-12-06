import {defineConfig} from '@playwright/test';
import base from './playwright.config.js';
export default defineConfig({...base,testDir:'./qa/legacy',projects:[{name:'legacy-mock'}],retries:0,workers:1,reporter:[['json',{outputFile:'legacy-browser-results.json'}]],outputDir:'legacy-test-results'});
