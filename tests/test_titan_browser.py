"""Optional Chromium smoke test with mocked local backend; no real external requests."""
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
try:
    from playwright.sync_api import sync_playwright
except ImportError:
 print('Playwright not installed: skipped browser render; structural check available.');raise SystemExit(0)
html=(ROOT/'desktop/index.html').read_text('utf8')
for file in ['styles.css','singularity.css','quantum.css','cosmos.css','prime.css','titan.css']:
 html=html.replace(f'<link rel="stylesheet" href="/{file}" />','<style>'+(ROOT/'desktop'/file).read_text('utf8')+'</style>')
for file in ['renderer.js','hud.js','nexus-ui.js','omega-ui.js','infinity-ui.js','infinity-3d.js','singularity-ui.js','quantum-ui.js','cosmos-ui.js','prime-ui.js','titan-ui.js']:
 html=html.replace(f'<script type="module" src="/{file}"></script>','<script type="module">'+(ROOT/'desktop'/file).read_text('utf8')+'</script>')
shim='''<script>
window.fetch=async(url,opts)=>{const path=String(url);let data={ok:true,items:[],profiles:[],goals:[],events:[],watches:[],branches:[],status:'online',models:[],version:'10.0',profile:'default',airgap:false,safe_mode:false,retention_days:30,counts:{},supported:[]};
if(path.endsWith('/health'))data={status:'ok',ok:true};
if(path.includes('/nexus/titan/profiles'))data={ok:true,items:[{id:'default',name:'Default',active:true}]};
if(path.includes('/nexus/titan/widgets'))data={ok:true,items:[]};
if(path.includes('/nexus/titan/status'))data={ok:true,version:'10.0',profile:'default',airgap:false,safe_mode:false,counts:{skills:0,widgets:0}};
if(path.includes('/nexus/prime/status'))data={ok:true,status:'ok',version:'9.0',budgets:{},diagnostics:{},policies:{},resource:{}};
if(path.includes('/nexus/prime/goals'))data={ok:true,items:[]};
return {ok:true,status:200,json:async()=>data,text:async()=>JSON.stringify(data)};
};
</script>'''
html=html.replace('</head>',shim+'</head>')
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 page=browser.new_page(viewport={'width':1440,'height':920},device_scale_factor=1)
 errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
 page.evaluate('''() => { const mem={};Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>mem[k]??null,setItem:(k,v)=>mem[k]=String(v),removeItem:k=>delete mem[k]}});Object.defineProperty(window,'sessionStorage',{configurable:true,value:{getItem:k=>mem[k]??null,setItem:(k,v)=>mem[k]=String(v)}});}''')
 page.set_content(html,wait_until='domcontentloaded',timeout=30000)
 page.wait_for_timeout(600)
 # Browser previews are sample data only, not real device integration tests.
 page.locator('[data-view-link="titan"]').click()
 page.wait_for_timeout(200)
 assert page.locator('#view-titan').evaluate('(e)=>e.classList.contains("active")')
 assert page.locator('#titanOrbitCanvas').evaluate('(e)=>e.getBoundingClientRect().width')>400
 page.screenshot(path=str(ROOT/'TITAN_COMMAND_PREVIEW.png'),full_page=False)
 for view,filename in [('titan-mind','TITAN_INTELLIGENCE_PREVIEW.png'),('titan-engineering','TITAN_DEVELOPER_PREVIEW.png'),('titan-guardian','TITAN_GUARDIAN_PREVIEW.png')]:
  page.locator(f'[data-view-link="{view}"]').click();page.wait_for_timeout(160)
  assert page.locator(f'#view-{view}').evaluate('(e)=>e.classList.contains("active")')
  if view=='titan-engineering':page.screenshot(path=str(ROOT/filename),full_page=False)
 page.locator('[data-view-link="titan"]').click()
 assert 'TITAN' in page.locator('#viewTitle').inner_text()
 # Check a real control's simulated UI wiring without external tools.
 page.locator('[data-titan-action="status"]').click()
 page.wait_for_timeout(120)
 assert 'version' in page.locator('#titanHealthOut').inner_text()
 print('Page errors:',errors[:5]);assert not errors,errors
 browser.close()
print('TITAN CHROMIUM UI SMOKE RENDER PASSED')
