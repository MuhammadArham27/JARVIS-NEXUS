"""Chromium visual smoke test; all backend responses in this test are clearly simulated."""
import re
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
html=(ROOT/'desktop/index.html').read_text('utf8')
for name in re.findall(r'<link rel="stylesheet" href="/([^"/]+\.css)"\s*/>',html):
 html=html.replace(f'<link rel="stylesheet" href="/{name}" />', '<style>'+(ROOT/'desktop'/name).read_text('utf8')+'</style>')
for name in re.findall(r'<script type="module" src="/([^"/]+\.js)"></script>',html):
 html=html.replace(f'<script type="module" src="/{name}"></script>','<script type="module">'+(ROOT/'desktop'/name).read_text('utf8')+'</script>')
with sync_playwright() as p:
 b=p.chromium.launch(headless=True,executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage','--enable-webgl-software-rendering'])
 page=b.new_page(viewport={'width':1512,'height':940},device_scale_factor=1)
 errors=[];page.on('pageerror',lambda x:errors.append(str(x)))
 page.evaluate('''() => {
 const store={};for(const k of ['localStorage','sessionStorage'])Object.defineProperty(window,k,{configurable:true,value:{getItem:key=>store[key]??null,setItem:(key,val)=>store[key]=String(val),removeItem:key=>delete store[key]}});
 window.fetch=async (url,init)=>{
  const u=String(url);let d={ok:true,items:[],version:'13.0'};
  if(u.includes('/nexus/horizon/briefing'))d={ok:true,date:'2026-11-14',reminders:[{kind:'reminder',title:'Code review'}],unread_notifications:2,recent_learning:[],changed_websites:[]};
  if(u.includes('/nexus/horizon/installation/check'))d={ok:true,dependencies:{fastapi:true,pypdf:true},commands:{node:true,ffmpeg:true},hardware:{microphone:'not tested',camera:'not tested'}};
  if(u.includes('/nexus/horizon/learning'))d={ok:true,sessions:[{topic:'Java',minutes:30,score:80}],minutes_total:30};
  if(u.includes('/nexus/horizon/network'))d={ok:true,visible_connections:13,connection_states:{ESTABLISHED:7},top_destination_ports:{443:5}};
  if(u.includes('/nexus/horizon/notifications'))d={ok:true,items:[{id:'one',title:'Review release',urgency:3}]};
  return {ok:true,status:200,json:async()=>d};
 };
 }''')
 page.set_content(html,wait_until='domcontentloaded');page.wait_for_timeout(800)
 for view in ['horizon','horizon-studio','horizon-devices','horizon-archive','horizon-lab','eclipse','apex','dashboard']:
  page.locator(f'[data-view-link="{view}"]').first.click()
  assert page.locator(f'#view-{view}').evaluate('el=>el.classList.contains("active")'),view
 page.locator('[data-view-link="horizon"]').click();page.wait_for_timeout(380)
 assert page.locator('#hzReactor').evaluate('el=>{const c=el.getContext("2d");return c.getImageData(el.width/2,el.height/2,1,1).data[3]}')>0
 page.screenshot(path=str(ROOT/'HORIZON_COMMAND_PREVIEW.png'),full_page=False)
 page.locator('[data-hz-action="briefing"]').first.click();page.wait_for_timeout(90)
 assert 'Code review' in page.locator('#hzBriefingOut').inner_text() or 'Code review' in page.locator('#hzReactorOut').inner_text()
 page.locator('[data-view-link="horizon-studio"]').click()
 page.screenshot(path=str(ROOT/'HORIZON_STUDIO_PREVIEW.png'),full_page=False)
 page.locator('[data-view-link="horizon-lab"]').click()
 page.locator('[data-hz-action="install"]').last.click();page.wait_for_timeout(90)
 assert 'dependencies' in page.locator('#hzInstallOut').inner_text()
 page.screenshot(path=str(ROOT/'HORIZON_LAB_PREVIEW.png'),full_page=False)
 assert not errors,errors[:5]
 b.close()
print('HORIZON Chromium navigation/render/API wiring checks passed (mocked API data).')
