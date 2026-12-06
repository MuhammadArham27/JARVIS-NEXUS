"""PRO view inside the real index/navigation, with external scripts omitted and mock API."""
from pathlib import Path
import re,json
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
html=(ROOT/'desktop/index.html').read_text()
html=re.sub(r'<script[^>]+type="module"[^>]*></script>','',html)
html=re.sub(r'<link rel="stylesheet"[^>]*>','',html)
html=html.replace('</head>','<style>'+(ROOT/'desktop/styles.css').read_text()+(ROOT/'desktop/pro.css').read_text()+'</style></head>')
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
 page=browser.new_page(viewport={'width':1440,'height':900})
 errors=[];page.on('pageerror',lambda x:errors.append(str(x)))
 page.set_content(html,wait_until='load')
 page.evaluate('Object.defineProperty(window, "localStorage", {configurable:true,value:{getItem:()=>null,setItem:()=>{}}})')
 page.add_script_tag(content=(ROOT/'desktop/hud.js').read_text())
 page.add_script_tag(content=(ROOT/'desktop/pro-ui.js').read_text())
 assert page.locator('[data-view="pro"]').is_visible(),'v18 is not default view'
 assert page.locator('#viewTitle').inner_text()=='PRO OPERATIONS BRIDGE'
 page.locator('[data-view-link="complete"]').click()
 assert page.locator('[data-view="complete"]').is_visible(),'Legacy complete view missing'
 page.locator('[data-view-link="pro"]').click()
 assert page.locator('[data-view="pro"]').is_visible()
 page.locator('#proSearchQuery').fill('sample text')
 assert not errors,errors
 print(json.dumps({'ok':True,'views':['pro','complete','pro'],'errors':errors,'mock_backend':True},indent=2))
 browser.close()
