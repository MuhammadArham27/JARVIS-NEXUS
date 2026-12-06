"""Inlined Chromium UI simulation, no hardware or real API calls."""
import json
import re
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
html=(ROOT/'desktop/index.html').read_text(encoding='utf8')
for css in re.findall(r'<link rel="stylesheet" href="/([^"/]+\.css)"\s*/>',html):
    html=html.replace(f'<link rel="stylesheet" href="/{css}" />','<style>'+(ROOT/'desktop'/css).read_text('utf8')+'</style>')
for js in re.findall(r'<script type="module" src="/([^"/]+\.js)"></script>',html):
    html=html.replace(f'<script type="module" src="/{js}"></script>','<script type="module">'+(ROOT/'desktop'/js).read_text('utf8')+'</script>')
catalog=json.loads((ROOT/'desktop/feature-catalog.json').read_text())
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage','--enable-webgl-software-rendering'])
    page=browser.new_page(viewport={'width':1480,'height':900})
    errors=[];page.on('pageerror',lambda err:errors.append(str(err)))
    page.evaluate('''() => {const m={};for(const prop of ['localStorage','sessionStorage'])Object.defineProperty(window,prop,{configurable:true,value:{getItem:k=>m[k]??null,setItem:(k,v)=>m[k]=String(v),removeItem:k=>delete m[k]}})}''')
    page.evaluate('''catalog => {window.fetch=async (url, options={}) => {
       const u=String(url),body=options.body?JSON.parse(options.body):{};
       if(u.includes('feature-catalog.json'))return {ok:true,status:200,json:async()=>catalog};
       let data={ok:true};
       if(u.endsWith('/sync/export'))data={ok:true,path:'C:/approved/sync.jvpack',sha256:'a'.repeat(64),legacy_memories:2};
       else if(u.endsWith('/sync/preview'))data={ok:true,sha256:'a'.repeat(64),add_legacy:2,conflicts:0};
       else if(u.endsWith('/sync/import'))data={ok:true,legacy_added:2,compartment_added:1};
       else if(u.endsWith('/preferences'))data=options.method==='POST'?{ok:true,key:body.key,value:body.value}:{ok:true,items:[]};
       else if(u.endsWith('/voice/challenge'))data={ok:true,challenge_id:'abc123',spoken_phrase:'silver comet forest window'};
       else if(u.endsWith('/status'))data={ok:true,version:'15.3',encrypted_sync:'additive import'};
       else if(u.includes('apps/verify-release'))data={ok:true,verified:true,files_checked:3};
       return {ok:true,status:200,json:async()=>data};
    }}''',catalog)
    page.on('dialog',lambda dlg:dlg.accept())
    page.set_content(html,wait_until='domcontentloaded');page.wait_for_timeout(500)
    page.locator('[data-view-link="completion"]').click();page.wait_for_timeout(200)
    assert page.locator('#completion-plus').is_visible()
    page.locator('#cp3ExportPass').fill('a-presentation-test-passphrase')
    page.locator('[data-cp3-action="export"]').click();page.wait_for_timeout(150)
    assert 'sync.jvpack' in page.locator('#cp3ExportOut').inner_text()
    page.locator('#cp3ImportPath').fill('C:/approved/sync.jvpack')
    page.locator('#cp3ImportPass').fill('a-presentation-test-passphrase')
    page.locator('[data-cp3-action="preview"]').click();page.wait_for_timeout(150)
    assert 'add_legacy' in page.locator('#cp3ImportOut').inner_text()
    page.locator('[data-cp3-action="import"]').click();page.wait_for_timeout(150)
    assert 'legacy_added' in page.locator('#cp3ImportOut').inner_text()
    page.locator('[data-cp3-action="satellite"]').click();page.wait_for_timeout(80)
    assert 'Raspberry Pi' in page.locator('#cp3SatelliteOut').inner_text()
    page.locator('[data-cp3-action="challenge"]').click();page.wait_for_timeout(150)
    assert 'silver comet' in page.locator('#cp3ChallengeOut').inner_text()
    page.screenshot(path=str(ROOT/'COMPLETION_PLUS_INTERFACE_PREVIEW.png'))
    assert not errors,errors[:8]
    browser.close()
print('COMPLETION_PLUS_BROWSER_PASS: navigation, encrypted export/import controls, optional satellite, challenge panels')
