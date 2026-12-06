"""OMEGA PRIME v9 UI structure + optional Chromium smoke render with local assets."""
import re
import subprocess
from html.parser import HTMLParser
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
HTML=(ROOT/'desktop/index.html').read_text('utf-8');JS=(ROOT/'desktop/prime-ui.js').read_text('utf-8')
class Parse(HTMLParser):
 def __init__(self):super().__init__();self.ids=[];self.views=[];self.nav=[];self.actions=[]
 def handle_starttag(self,tag,attrs):
  x=dict(attrs)
  if 'id' in x:self.ids.append(x['id'])
  if 'data-view' in x:self.views.append(x['data-view'])
  if 'data-view-link' in x:self.nav.append(x['data-view-link'])
  if 'data-prime-action' in x:self.actions.append(x['data-prime-action'])
p=Parse();p.feed(HTML)
assert len(p.ids)==len(set(p.ids)),'Duplicate element ids'
for v in ('prime','prime-brain','prime-engineering','prime-guardian'):assert v in p.views and v in p.nav,v
assert len(p.actions)>=38,len(p.actions)
missing=[a for a in set(p.actions) if not re.search(r'\b(?:async\s+)?'+re.escape(a)+r'\s*\(',JS)]
assert not missing,'Buttons without actions: '+str(missing)
for f in ['main.js','preload.cjs','hud.js','renderer.js','prime-ui.js']:
 subprocess.run(['node','--check',str(ROOT/'desktop'/f)],check=True,capture_output=True)
assert '/nexus/prime' in (ROOT/'backend/nexus_prime_routes.py').read_text()
assert 'app.include_router(prime_router)' in (ROOT/'backend/main.py').read_text()
print('OMEGA PRIME V9 UI STRUCTURE + NAVIGATION CONTRACTS PASSED',len(p.actions),'controls')

# Browser smoke: render the actual HTML/CSS and modules without network dependencies.
try:
 from playwright.sync_api import sync_playwright
except ImportError:
 print('Playwright unavailable: only structure checks performed');raise SystemExit(0)

html=HTML
for file in ['styles.css','singularity.css','quantum.css','cosmos.css','prime.css']:
 href=f'<link rel="stylesheet" href="/{file}" />'
 html=html.replace(href,'<style>'+ (ROOT/'desktop'/file).read_text('utf-8') +'</style>')
for file in ['renderer.js','hud.js','nexus-ui.js','omega-ui.js','infinity-ui.js','infinity-3d.js','singularity-ui.js','quantum-ui.js','cosmos-ui.js','prime-ui.js']:
 src=f'<script type="module" src="/{file}"></script>'
 html=html.replace(src,'<script type="module">'+(ROOT/'desktop'/file).read_text('utf-8')+'</script>')
# Block external network and provide test-only health response, no user data.
shim='''<script>
window.__primeRequests=[]; window.fetch=async function(url,options){let path=String(url);window.__primeRequests.push({path,method:options?.method||'GET'});let data={ok:true,version:'9.0',status:'ok',goals:[],items:[],events:[],rules:[],budgets:[],test_runs:[],permissions:[],workspaces:[],branches:[],status:'online', model:'mock',models:[]};
if(path.includes('/health'))data={status:'ok',ok:true};
if(path.includes('/nexus/prime/status'))data={ok:true,version:'9.0',budgets:{ok:true,budgets:[]},diagnostics:{ok:true},policies:{ok:true,rules:[]},resource:{ok:true,cpu_percent:11,ram_percent:33}};
if(path.includes('/nexus/prime/goals'))data={ok:true,items:[]};
return {ok:true,status:200,json:async()=>data,text:async()=>JSON.stringify(data)};
};
</script>'''
html=html.replace('</head>',shim+'</head>')
try:
 with sync_playwright() as playwright:
  browser=playwright.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
  page=browser.new_page(viewport={'width':1440,'height':930},device_scale_factor=1)
  errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  # The sandbox blocks local HTTP and synthetic domains. Provide a test-only
  # in-memory storage shim before loading HTML on about:blank.
  page.evaluate('''() => { const memory = {}; Object.defineProperty(window, 'localStorage', {configurable:true,value:{getItem:k=>memory[k]??null,setItem:(k,v)=>memory[k]=String(v),removeItem:k=>delete memory[k]}}); Object.defineProperty(window, 'sessionStorage', {configurable:true,value:{getItem:k=>memory[k]??null,setItem:(k,v)=>memory[k]=String(v),removeItem:k=>delete memory[k]}}) }''')
  page.set_content(html,wait_until='domcontentloaded',timeout=25000)
  page.wait_for_timeout(900)
  page.locator('[data-view-link="prime"]').click()
  assert page.locator('#view-prime').evaluate('(el)=>el.classList.contains("active")'),'Prime view did not activate'
  assert page.locator('#primeReactor').is_visible()
  page.wait_for_timeout(900)
  page.locator('#toast').evaluate('(el)=>{el.classList.remove("show")}')
  screen=ROOT/'PRIME_BRIDGE_PREVIEW.png';page.screenshot(path=str(screen),full_page=False)
  page.locator('[data-view-link="prime-brain"]').click()
  assert page.locator('#view-prime-brain').evaluate('(el)=>el.classList.contains("active")')
  page.locator('[data-view-link="prime-engineering"]').click()
  assert page.locator('#view-prime-engineering').evaluate('(el)=>el.classList.contains("active")')
  page.wait_for_timeout(650)
  page.locator('#toast').evaluate('(el)=>el.classList.remove("show")')
  screen2=ROOT/'PRIME_ENGINEERING_PREVIEW.png';page.screenshot(path=str(screen2),full_page=False)
  page.locator('[data-view-link="prime-guardian"]').click()
  assert page.locator('#view-prime-guardian').evaluate('(el)=>el.classList.contains("active")')
  page.locator('[data-prime-action="policies"]').click()
  page.wait_for_timeout(200)
  assert page.evaluate('window.__primeRequests.some(x=>x.path.includes("/nexus/prime/policies"))')
  page.locator('[data-view-link="cosmos"]').click()
  assert page.locator('#view-cosmos').evaluate('(el)=>el.classList.contains("active")'), 'Previous COSMOS screen missing'
  # No unknown DOM references should crash core v9 controller.
  assert page.locator('#primeReactor').evaluate('(el)=>el.getContext("2d").getImageData(380,280,1,1).data[3]')>0
  print('BROWSER_ERRORS',errors[:20]); primeErrors=[x for x in errors if 'prime' in x.lower() or 'PRIME' in x]
  assert not primeErrors,'Prime JavaScript errors: '+str(primeErrors[:5])
  browser.close()
  print('OMEGA PRIME CHROMIUM UI NAVIGATION + RENDER PASSED; preview images created')
except Exception as exc:
 print('CHROMIUM UI RENDER UNAVAILABLE:',type(exc).__name__,str(exc)[:500]);raise
