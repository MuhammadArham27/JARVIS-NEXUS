import {test,expect} from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';
import {mockQaAuth, unlockQaHud} from '../auth-fixture.mjs';
const groups=['COMMAND CORE','AI BRAIN','MISSIONS','WORKSPACE & KNOWLEDGE','COMMUNICATIONS','VISION & DEVICES','ANALYTICS','SYSTEM & GUARDIAN'];
const liveReads=new Set(['/health','/nexus/system','/nexus/reminders','/nexus/selftest/report']);
const mock={
 '/health':{status:'ok'},
 '/nexus/system':{ok:true,cpu_percent:25,memory_percent:40,disk_percent:60,battery_percent:null},
 '/nexus/reminders':{ok:true,reminders:[{id:1,title:'Synthetic QA reminder'}]},
 '/nexus/selftest/report':{ok:true,status:'PARTIAL',stage:'Synthetic QA report',running:false,completed_stages:0,total_stages:10},
 '/memory':{ok:true,memories:[]},
 '/nexus/omega/models':{ok:true,models:[]},
};
const pendingByPage=new WeakMap();
const closing=new WeakSet();

test.beforeEach(async({page},info)=>{
 const real=info.project.name==='real';
 const pending=new Set();
 pendingByPage.set(page,pending);
 await page.routeWebSocket('**/*',ws=>ws.close());
 await page.route('**/*',async route=>{
  if(closing.has(page))return route.abort();
  const u=new URL(route.request().url());
  if(u.origin==='http://127.0.0.1:5199')return route.continue();
  if(u.origin!=='http://127.0.0.1:8010')return route.abort();
  const headers={'access-control-allow-origin':'http://127.0.0.1:5199','access-control-allow-headers':'*','access-control-allow-methods':'GET, POST, OPTIONS'};
  const method=route.request().method();
  if(method==='OPTIONS')return route.fulfill({status:204,headers});
  if(await mockQaAuth(route,u.pathname,headers))return;
  if(method!=='GET')return route.fulfill({status:403,headers,json:{detail:'Write blocked by browser diagnostic fixture'}});
  if(real&&liveReads.has(u.pathname)){
   const port=Number(process.env.JARVIS_TEST_PORT);
   if(!port||port===8000||port===8010||port===8765)throw Error('Unsafe test port');
   const work=(async()=>{
    try{
     const response=await route.fetch({url:`http://127.0.0.1:${port}${u.pathname}${u.search}`,timeout:5000,maxRedirects:0});
     if(closing.has(page))return route.abort();
     return await route.fulfill({response,headers:{...response.headers(),...headers}});
    }catch(error){
     if(!closing.has(page))throw error;
     // A request canceled by navigation during teardown cannot be fulfilled.
    }
   })();
   pending.add(work);
   try{await work;}finally{pending.delete(work);}
   return;
  }
  return route.fulfill({status:200,headers,json:mock[u.pathname]??{ok:true,items:[],results:[],reminders:[],models:[],checks:[],features:[]}});
 });
});
test.afterEach(async({page})=>{
 // Leave interception installed: removing it could let polling reach the real API.
 if (!page || !pendingByPage.has(page)) return;
 closing.add(page);
 await page.goto('about:blank',{waitUntil:'commit',timeout:5000});
 await Promise.allSettled([...pendingByPage.get(page)]);
});
async function openHUD(page){
 await page.goto('/');
 // Wait for the real startup sequence, not a hidden or forced click.
 await page.waitForFunction(()=>sessionStorage.getItem('jarvis_v7_boot_seen')==='true');
 await expect(page.locator('#sgBoot')).toBeHidden();
 await unlockQaHud(page);
}
for(const name of groups){
 test(`navigation: ${name}`,async({page})=>{
  // A group opens up to sixteen real views. Allow startup separately; each
  // individual expect() retains its original assertion and timeout.
  test.setTimeout(60000);
  const errors=[];page.on('pageerror',e=>errors.push(e.message));
  await openHUD(page);
  const nav=page.getByRole('navigation',{name:'Main options',exact:true});
  await expect(nav.getByRole('button')).toHaveCount(8);
  await nav.getByRole('button',{name,exact:true}).click();
  await expect(nav.getByRole('button',{name,exact:true})).toHaveAttribute('aria-pressed','true');
  const sub=page.getByRole('navigation',{name:'Selected option tools'});
  const buttons=sub.locator('button:visible');
  const keys=await buttons.evaluateAll(nodes=>nodes.map(node=>node.dataset.viewLink));
  expect(keys.length).toBeGreaterThan(0);
  test.setTimeout(30000 + keys.length * 8000);
  for(const key of keys){
   await test.step(`Open ${key}`,async()=>{
    await sub.locator(`button[data-view-link="${key}"]:visible`).click();
    await expect(page.locator('.view.active')).toHaveCount(1);
    await expect(page.locator('.view.active')).toHaveAttribute('data-view',key);
   });
  }
  expect(errors).toEqual([]);
 });
}
test('keyboard navigation and diagnostic dialog',async({page})=>{
 const errors=[];page.on('pageerror',e=>errors.push(e.message));
 await openHUD(page);
 await page.getByRole('navigation',{name:'Main options',exact:true}).getByRole('button',{name:'SYSTEM & GUARDIAN',exact:true}).click();
 await page.getByRole('button',{name:'Self-test center',exact:true}).click();
 const run=page.getByRole('button',{name:'RUN FULL DIAGNOSTIC'});
 await expect(run).toBeVisible();
 let confirmedPrompt=false;
 page.once('dialog',async dlg=>{confirmedPrompt=dlg.type()==='confirm';await dlg.dismiss();});
 await run.click();
 expect(confirmedPrompt).toBe(true);
 await page.keyboard.press('Control+k');
 await expect(page.getByRole('dialog',{name:'Command palette'})).toBeVisible();
 await page.keyboard.press('Escape');
 await page.keyboard.press('Control+l');
 await expect(page.locator('#prompt')).toBeFocused();
 expect(errors).toEqual([]);
});
for(const size of [{width:1280,height:720},{width:1920,height:1080}]){
 test(`HUD screenshots and accessibility ${size.width}`,async({page},info)=>{
  await page.setViewportSize(size);
  await page.emulateMedia({reducedMotion:'reduce'});
  await openHUD(page);
  await expect(page.locator('.nxhud')).toBeVisible();
  await expect(page.locator('#nxhud-connection')).toHaveText('LOCAL API CONNECTED');
  const nav=page.getByRole('navigation',{name:'Main options',exact:true});
  for(const name of groups){
   await nav.getByRole('button',{name,exact:true}).click();
   await page.screenshot({path:info.outputPath(`${name.replace(/[^a-z0-9]/gi,'_')}-${size.width}.png`),animations:'disabled',fullPage:true});
  }
  await nav.getByRole('button',{name:'COMMAND CORE',exact:true}).click();
  const result=await new AxeBuilder({page}).include('.nxhud').analyze();
  expect(result.violations).toEqual([]);
 });
}
