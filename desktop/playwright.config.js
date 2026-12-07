import {defineConfig} from '@playwright/test';
if(!process.env.JARVIS_TEST_ROOT)throw Error('Run via isolated JARVIS selftest only.');
const uiPort=5199;
export default defineConfig({
 testDir:'./qa/e2e',timeout:30000,fullyParallel:false,workers:1,retries:0,
 outputDir:'test-results',
 use:{baseURL:`http://127.0.0.1:${uiPort}`,browserName:'chromium',trace:'off',screenshot:'only-on-failure'},
 projects:[{name:'mock',use:{viewport:{width:1280,height:720}}},{name:'real',use:{viewport:{width:1920,height:1080}}}],
 webServer:{command:`node node_modules/vite/bin/vite.js --host 127.0.0.1 --port ${uiPort} --strictPort`,
 url:`http://127.0.0.1:${uiPort}`,reuseExistingServer:false,timeout:60000}
});
