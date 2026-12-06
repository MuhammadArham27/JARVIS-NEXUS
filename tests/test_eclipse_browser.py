"""Render ECLIPSE UI in Chromium with fake *clearly simulated* API data."""
import re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
from playwright.sync_api import sync_playwright

html=(ROOT/'desktop/index.html').read_text('utf8')
for name in re.findall(r'<link rel="stylesheet" href="/([^"/]+\.css)"\s*/>',html):
 html=html.replace(f'<link rel="stylesheet" href="/{name}" />',"<style>"+(ROOT/'desktop'/name).read_text('utf8')+"</style>")
for name in re.findall(r'<script type="module" src="/([^"/]+\.js)"></script>',html):
 html=html.replace(f'<script type="module" src="/{name}"></script>',"<script type='module'>"+(ROOT/'desktop'/name).read_text('utf8')+"</script>")
with sync_playwright() as p:
 b=p.chromium.launch(headless=True,executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
 page=b.new_page(viewport={'width':1536,'height':960},device_scale_factor=1)
 errors=[];page.on('pageerror',lambda x:errors.append(str(x)))
 page.evaluate('''() => {
 const store={};for (const k of ['localStorage','sessionStorage'])Object.defineProperty(window,k,{configurable:true,value:{getItem:key=>store[key]??null,setItem:(key,val)=>store[key]=String(val),removeItem:key=>delete store[key]}});
 window.fetch=async url=>{
   const target=String(url);let data={ok:true,items:[],version:'12.0',checks:{microphone:{status:'needs_device_test',tested:false},voice_model:{status:'bundled',tested:false}}};
   if(target.includes('/nexus/eclipse/desktop/events'))data={ok:true,battery_percent:null,volumes:[]};
   if(target.includes('/nexus/eclipse/timeline'))data={ok:true,events:[{category:'checkpoint',outcome:'complete',created:'2026-11-14T10:00:00+00:00'}],checkpoints:[]};
   if(target.includes('/nexus/eclipse/missions') && !target.includes('checkpoints'))data={ok:true,items:[{id:'abc',title:'Demo mission',state:'queued'}]};
   if(target.includes('/nexus/eclipse/security/lab'))data={ok:true,cases:[{case:'demo',expected_flag:true,flagged:true,match:true}],total:1};
   return {ok:true,status:200,json:async()=>data};
 };
 }''')
 page.set_content(html,wait_until='domcontentloaded')
 page.wait_for_timeout(700)
 for view in ['eclipse','eclipse-missions','eclipse-desktop','eclipse-theater','eclipse-guardian','apex','titan']:
  page.locator(f'[data-view-link="{view}"]').click()
  assert page.locator(f'#view-{view}').evaluate('e=>e.classList.contains("active")'),view
 page.locator('[data-view-link="eclipse"]').click();page.wait_for_timeout(250)
 pixel=page.locator('#ecReactor').evaluate('c=>{const ctx=c.getContext("2d");return ctx.getImageData(360,220,1,1).data[3]}')
 assert pixel>0,('reactor empty',pixel)
 page.screenshot(path=str(ROOT/'ECLIPSE_COMMAND_PREVIEW.png'),full_page=False)
 page.locator('[data-view-link="eclipse-missions"]').click()
 page.locator('[data-ec-action="missionList"]').click()
 page.wait_for_timeout(120)
 assert 'Demo mission' in page.locator('#ecMissionOutput').inner_text()
 page.locator('[data-view-link="eclipse-guardian"]').click()
 page.locator('[data-ec-action="health"]').last.click()
 page.wait_for_timeout(100)
 assert page.locator('.ec-health-tile').count()==2
 page.screenshot(path=str(ROOT/'ECLIPSE_GUARDIAN_PREVIEW.png'),full_page=False)
 page.locator('[data-view-link="eclipse-theater"]').click()
 page.locator('[data-ec-action="replay"]').click()
 page.wait_for_timeout(120)
 assert 'checkpoint' in page.locator('#ecReplayCaption').inner_text()
 # filter original Chromium file-storage restrictions: no exception should remain here
 assert not errors,errors[:8]
 b.close()
print('ECLIPSE Chromium render/navigation/interaction checks PASSED')
