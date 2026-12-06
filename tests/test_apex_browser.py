"""Chromium render and interaction check with mocked UI data; no hardware, network or AI."""
import re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
try:
    from playwright.sync_api import sync_playwright
except ImportError:
 print('Playwright unavailable; browser test skipped.');raise SystemExit(0)
source=(ROOT/'desktop/index.html').read_text('utf-8')
for filename in re.findall(r'<link rel="stylesheet" href="/([^"/]+\.css)"\s*/>',source):
 source=source.replace(f'<link rel="stylesheet" href="/{filename}" />','<style>'+(ROOT/'desktop'/filename).read_text('utf-8')+'</style>')
for filename in re.findall(r'<script type="module" src="/([^"/]+\.js)"></script>',source):
 source=source.replace(f'<script type="module" src="/{filename}"></script>','<script type="module">'+(ROOT/'desktop'/filename).read_text('utf-8')+'</script>')
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
 page=browser.new_page(viewport={'width':1536,'height':960})
 page.evaluate('''() => {const d={};const fake={getItem:k=>d[k]||null,setItem:(k,v)=>{d[k]=String(v)},removeItem:k=>{delete d[k]}};for(const n of ['localStorage','sessionStorage'])Object.defineProperty(window,n,{configurable:true,value:fake});window.fetch=async (url,options)=>{url=String(url);let obj={ok:true};if(url.includes('/nexus/apex/reality'))obj={ok:true,features:[{name:'Microphone',status:'untested',detail:'Needs hardware testing.'},{name:'Python checks',status:'verified_by_static_checks',detail:'Tested separately.'}],environment:{camera:'not_tested'},status_semantics:{}};if(url.includes('/nexus/apex/missions/preview'))obj={ok:true,goal:'demo',criteria:'demo',stages:[{id:1,title:'review',state:'review_required'}]};return {ok:true,status:200,json:async()=>obj};};}''')
 errors=[];page.on('pageerror',lambda x:errors.append(str(x)))
 page.set_content(source,wait_until='domcontentloaded')
 for view in ['apex','apex-missions','apex-engineering','apex-vision','apex-guardian','titan']:
  page.locator(f'[data-view-link="{view}"]').click();assert page.locator(f'#view-{view}').evaluate('e=>e.classList.contains("active")'),view
 page.locator('[data-view-link="apex-missions"]').click();page.locator('[data-apex-action="previewMission"]').click();page.wait_for_timeout(120)
 assert 'stages' in page.locator('#apexMissionResult').inner_text()
 page.locator('[data-view-link="apex"]').click();page.wait_for_timeout(500)
 assert page.locator('#apexHealthTiles .apex-health').count()==2
 assert page.locator('#apexReactor').evaluate('e=>e.getContext("2d").getImageData(370,220,1,1).data[3]')>0
 assert not errors,errors[:8]
 browser.close()
print('APEX v11 Chromium navigation and simulated UI checks passed')
