"""Chromium simulation for v15.2 new Integration Completion screen.
No network, actual audio device, camera, satellite or local Ollama is used.
"""
import json
import re
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
html=(ROOT/'desktop/index.html').read_text(encoding='utf-8')
for css in re.findall(r'<link rel="stylesheet" href="/([^"/]+\.css)"\s*/>',html):
    html=html.replace(f'<link rel="stylesheet" href="/{css}" />','<style>'+(ROOT/'desktop'/css).read_text(encoding='utf-8')+'</style>')
for js in re.findall(r'<script type="module" src="/([^"/]+\.js)"></script>',html):
    html=html.replace(f'<script type="module" src="/{js}"></script>','<script type="module">'+(ROOT/'desktop'/js).read_text(encoding='utf-8')+'</script>')
catalog=json.loads((ROOT/'desktop/feature-catalog.json').read_text())
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage','--enable-webgl-software-rendering'])
    page=browser.new_page(viewport={'width':1440,'height':900},device_scale_factor=1)
    errors=[];page.on('pageerror',lambda err:errors.append(str(err)))
    page.evaluate('''() => {const m={};for(const prop of ['localStorage','sessionStorage'])Object.defineProperty(window,prop,{configurable:true,value:{getItem:k=>m[k]??null,setItem:(k,v)=>m[k]=String(v),removeItem:k=>delete m[k]}})}''')
    page.evaluate('''catalog => {window.fetch=async (url, options) => {
       if(String(url).includes('feature-catalog.json'))return {ok:true,status:200,json:async()=>catalog};
       if(String(url).endsWith('/nexus/completion/status'))return {ok:true,status:200,json:async()=>({ok:true,version:'15.2',speaker_similarity:'requires_optional_library',biometric_authorization:'disabled_by_design'})};
       if(String(url).endsWith('/nexus/completion/sync/status'))return {ok:true,status:200,json:async()=>({ok:true,stored_ciphertext_only:true,message_count:0})};
       if(String(url).endsWith('/nexus/completion/audio/inspect'))return {ok:true,status:200,json:async()=>({ok:true,duration_seconds:1})};
       return {ok:true,status:200,json:async()=>({ok:true,goals:[],checks:{},enabled:false})};
    };}''',catalog)
    page.on('dialog',lambda dialog:dialog.accept())
    page.set_content(html,wait_until='domcontentloaded')
    page.wait_for_timeout(800)
    page.locator('[data-view-link="completion"]').click()
    page.wait_for_timeout(300)
    assert page.locator('[data-view="completion"]').evaluate('e=>e.classList.contains("active")')
    page.locator('[data-cp-action="sync"]').first.click();page.wait_for_timeout(300)
    assert 'ciphertext' in page.locator('#cpSyncOut').inner_text()
    page.locator('#cpWav').fill('C:\\ApprovedWorkspace\\voice.wav')
    page.locator('[data-cp-action="inspect"]').click();page.wait_for_timeout(400)
    assert 'duration_seconds' in page.locator('#cpAudioOut').inner_text()
    page.screenshot(path=str(ROOT/'INTEGRATION_COMPLETION_PREVIEW.png'))
    assert not errors,errors[:5]
    browser.close()
print('COMPLETION_BROWSER_PASS: navigation, mock API status, consented WAV control, integration view')
