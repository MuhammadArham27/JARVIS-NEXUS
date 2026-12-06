"""Real Chromium UI render with simulated backend data; does NOT prove live hardware integration."""
import re
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1];html=(ROOT/'desktop/index.html').read_text('utf8')
for name in re.findall(r'<link rel="stylesheet" href="/([^"/]+\.css)"\s*/>',html):
 html=html.replace(f'<link rel="stylesheet" href="/{name}" />','<style>'+(ROOT/'desktop'/name).read_text()+'</style>')
for name in re.findall(r'<script type="module" src="/([^"/]+\.js)"></script>',html):
 html=html.replace(f'<script type="module" src="/{name}"></script>','<script type="module">'+(ROOT/'desktop'/name).read_text()+'</script>')
with sync_playwright() as p:
 browser=p.chromium.launch(headless=True,executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage','--enable-webgl-software-rendering'])
 page=browser.new_page(viewport={'width':1536,'height':930},device_scale_factor=1)
 errors=[];page.on('pageerror',lambda error:errors.append(str(error)))
 page.evaluate('''() => {
 const cache={};for(const k of ['localStorage','sessionStorage'])Object.defineProperty(window,k,{configurable:true,value:{getItem:x=>cache[x]??null,setItem:(x,v)=>cache[x]=String(v),removeItem:x=>delete cache[x]}});
 window.fetch=async (url,init)=>{
  let data={ok:true,items:[],version:'14.0'};const s=String(url);
  if(s.includes('/nexus/nebula/readiness'))data={ok:true,production_ready:false,checks:{backend_python:{state:'detected'},camera_hardware:{state:'unverified'},voice_biometrics:{state:'not_implemented'},ffmpeg:{state:'detected'}},blocking_items:['camera_hardware','voice_biometrics']};
  if(s.includes('/nexus/nebula/missions/preview'))data={ok:true,dry_run:true,review_token:'12345678901234567890123456789012',steps:[{kind:'system_check'}]};
  if(s.includes('/nexus/nebula/missions/create'))data={ok:true,id:'aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa',steps:1};
  if(s.includes('/nexus/nebula/missions')&&(!init||!init.body))data={ok:true,missions:[{id:'aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa',title:'Review project',steps:2,status:'pending',created:'2026-11-14'}]};
  if(s.includes('/nexus/nebula/status'))data={ok:true,version:'14.0',missions:1,media_indexes:3};
  if(s.includes('/nexus/nebula/communication'))data={ok:true,channels:{local_email_drafts:'available'}};
  return {ok:true,status:200,json:async()=>data};
 };
 }''')
 page.set_content(html,wait_until='domcontentloaded');page.wait_for_timeout(900)
 for name in ['nebula','nebula-missions','nebula-tools','nebula-connect','nebula-guard','horizon','eclipse','apex']:
  page.locator(f'[data-view-link="{name}"]').first.click()
  assert page.locator(f'#view-{name}').evaluate('el=>el.classList.contains("active")'),name
 page.locator('[data-view-link="nebula"]').click();page.wait_for_timeout(330)
 assert page.locator('#nbReactor').evaluate('e=>e.getContext("2d").getImageData(e.width/2,e.height/2,1,1).data[3]')>0
 page.screenshot(path=str(ROOT/'NEBULA_COMMAND_PREVIEW.png'),full_page=False)
 page.locator('[data-view-link="nebula-missions"]').click()
 page.locator('[data-nb-action="planMission"]').click();page.wait_for_timeout(150)
 assert 'review_token' in page.locator('#nbMissionPlanOut').inner_text()
 page.screenshot(path=str(ROOT/'NEBULA_MISSIONS_PREVIEW.png'),full_page=False)
 page.locator('[data-view-link="nebula-guard"]').click();page.wait_for_timeout(240)
 assert page.locator('.nb-metric').count()>=3
 page.screenshot(path=str(ROOT/'NEBULA_READINESS_PREVIEW.png'),full_page=False)
 assert not errors,errors[:8]
 browser.close()
print('NEBULA Chromium UI navigation/reactor/actions passed with simulated backend status.')
