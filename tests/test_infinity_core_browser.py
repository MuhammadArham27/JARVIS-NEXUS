"""Chromium visual smoke test using synthetic responses; NOT a real Windows/hardware test."""
import re
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
html=(ROOT/'desktop/index.html').read_text('utf8')
for name in re.findall(r'<link rel="stylesheet" href="/([^"/]+\.css)"\s*/>',html):
 html=html.replace(f'<link rel="stylesheet" href="/{name}" />','<style>'+(ROOT/'desktop'/name).read_text('utf8')+'</style>')
for name in re.findall(r'<script type="module" src="/([^"/]+\.js)"></script>',html):
 html=html.replace(f'<script type="module" src="/{name}"></script>','<script type="module">'+(ROOT/'desktop'/name).read_text('utf8')+'</script>')
with sync_playwright() as p:
 browser=p.chromium.launch(headless=True,executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage','--enable-webgl-software-rendering'])
 page=browser.new_page(viewport={'width':1536,'height':940},device_scale_factor=1)
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.evaluate('''() => {
 const store={};for(const prop of ['localStorage','sessionStorage'])Object.defineProperty(window,prop,{configurable:true,value:{getItem:k=>store[k]??null,setItem:(k,v)=>store[k]=String(v),removeItem:k=>delete store[k]}});
 window.fetch=async (url,init)=>{
   const s=String(url);let d={ok:true,version:'15.0',goals:[],events:[],available:true};
   if(s.endsWith('/reliability'))d={ok:true,production_ready:false,checks:{core_python_deps:{passed:true},windows_hardware:{passed:false,status:'not tested'},live_ollama_inference:{passed:false,status:'not tested'}}};
   if(s.endsWith('/resource-governor'))d={ok:true,cpu_percent:24,ram_percent:48,battery_percent:null,recommendation:'normal',applied_changes:false};
   if(s.endsWith('/goals'))d={ok:true,goals:[{id:'abc123',title:'Build local portfolio',criteria:['README exists'],state:'planned',stages:{requirements:'pending'}}]};
   if(s.endsWith('/goals/abc123/validation'))d={ok:true,criteria:[{text:'README exists',verified:false}],passed:0,total:1};
   if(s.endsWith('/devices'))d={ok:true,remote_execution_enabled:false,known_devices:[]};
   if(s.endsWith('/mobile'))d={ok:true,mobile_friendly_ui:true,desktop_control_from_phone:false};
   if(s.includes('/robotics/simulate'))d={ok:true,hardware_commands_sent:0,simulated_pins:{'13':1}};
   if(s.includes('/permissions/preview'))d={ok:true,operations:[{permission:'local_files',enabled:true}]};
   return {ok:true,status:200,json:async()=>d};
 };}''')
 page.set_content(html,wait_until='domcontentloaded');page.wait_for_timeout(1100)
 for view in ['infinity-core','infinity-missions','infinity-workspace','infinity-devices','infinity-guardian','nebula','horizon','eclipse','dashboard']:
  page.locator(f'[data-view-link="{view}"]').first.click()
  assert page.locator(f'#view-{view}').evaluate('e=>e.classList.contains("active")'),view
 page.locator('[data-view-link="infinity-core"]').first.click();page.wait_for_timeout(400)
 assert page.locator('#icReactor').evaluate('e=>e.getContext("2d").getImageData(Math.floor(e.width/2),Math.floor(e.height/2),1,1).data[3]')>0
 page.screenshot(path=str(ROOT/'INFINITY_CORE_COMMAND_PREVIEW.png'),full_page=False)
 page.locator('[data-ic-action="refreshAll"]').click();page.wait_for_timeout(130)
 assert '15.0' in page.locator('#icCoreOut').inner_text()
 page.locator('[data-view-link="infinity-missions"]').click();page.wait_for_timeout(140)
 page.screenshot(path=str(ROOT/'INFINITY_CORE_MISSIONS_PREVIEW.png'),full_page=False)
 page.locator('[data-view-link="infinity-guardian"]').click()
 page.locator('[data-ic-action="permissionPreview"]').click();page.wait_for_timeout(130)
 assert 'local_files' in page.locator('#icSafetyOut').inner_text()
 page.screenshot(path=str(ROOT/'INFINITY_CORE_GUARDIAN_PREVIEW.png'),full_page=False)
 assert not errors,errors[:10]
 browser.close()
print('INFINITY CORE real Chromium render/navigation/reactor/control test PASSED (mock responses)')
