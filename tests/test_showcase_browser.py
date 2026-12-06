"""Render the real new Faculty Showcase HTML/CSS/JS in Chromium with simulated API responses.
Does not validate hardware or external service integrations.
"""
import json
import re
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
html=(ROOT/'desktop/index.html').read_text(encoding='utf-8')
for name in re.findall(r'<link rel="stylesheet" href="/([^"/]+\.css)"\s*/>',html):
 html=html.replace(f'<link rel="stylesheet" href="/{name}" />','<style>'+(ROOT/'desktop'/name).read_text(encoding='utf-8')+'</style>')
for name in re.findall(r'<script type="module" src="/([^"/]+\.js)"></script>',html):
 html=html.replace(f'<script type="module" src="/{name}"></script>','<script type="module">'+(ROOT/'desktop'/name).read_text(encoding='utf-8')+'</script>')
catalog=json.loads((ROOT/'desktop/feature-catalog.json').read_text(encoding='utf-8'))
with sync_playwright() as p:
 browser=p.chromium.launch(headless=True,executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage','--enable-webgl-software-rendering'])
 page=browser.new_page(viewport={'width':1536,'height':940},device_scale_factor=1)
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.add_init_script('''() => {}''')
 page.evaluate('''() => {
 const mem={};for(const prop of ['localStorage','sessionStorage'])Object.defineProperty(window,prop,{configurable:true,value:{getItem:k=>mem[k]??null,setItem:(k,v)=>mem[k]=String(v),removeItem:k=>delete mem[k]}});
 }''')
 page.evaluate('''(cat) => {window.__SC_CATALOG=cat;window.fetch=async (url,init)=>{
  const address=String(url);
  if(address.endsWith('/feature-catalog.json'))return {ok:true,status:200,json:async()=>window.__SC_CATALOG};
  if(address.endsWith('/nexus/showcase/readiness'))return {ok:true,status:200,json:async()=>({checks:{backend:{status:'detected',detail:'Simulated'},ollama:{status:'not-detected',detail:'Simulated'},camera:{status:'untested',detail:'Simulated'}}})};
  return {ok:true,status:200,json:async()=>({ok:true,version:'15.0',goals:[],events:[],available:true})};};}''',catalog)
 page.set_content(html,wait_until='domcontentloaded')
 page.wait_for_timeout(1300)
 page.locator('[data-view-link="showcase"]').click()
 assert page.locator('#view-showcase').evaluate('e=>e.classList.contains("active")')
 assert page.locator('#scCount').inner_text()==str(len(catalog['features']))
 assert page.locator('#scVersions').inner_text()==str(len({x['version'] for x in catalog['features']}))
 assert page.locator('.sc-feature').count()==45
 page.locator('#scSearch').fill('Voice')
 assert 0<page.locator('.sc-feature').count()<=45
 page.locator('#scSearch').fill('')
 page.locator('#scVersion').select_option('v15')
 assert page.locator('.sc-feature').count()==32
 page.locator('#scVersion').select_option('')
 page.locator('#scHealthBtn').click();page.wait_for_timeout(300)
 assert page.locator('.sc-readyline').count()==3
 page.screenshot(path=str(ROOT/'FACULTY_FEATURE_ATLAS_PREVIEW.png'),full_page=False)
 assert not errors,errors[:10]
 browser.close()
print('FACULTY SHOWCASE Chromium: render/search/navigation/readiness PASSED (simulated backend)')
