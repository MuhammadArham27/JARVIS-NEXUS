#!/usr/bin/env python3
"""Chromium UI interaction test with *mocked* backend responses; not hardware testing."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
css=(ROOT/'desktop/complete.css').read_text()
fragment=(ROOT/'desktop/complete-view.html').read_text()
js=(ROOT/'desktop/complete-ui.js').read_text()
html='<html><head><meta charset="utf-8"><style>body{margin:0;background:#030d18;color:white;font-family:Segoe UI,sans-serif;padding:30px}.complete-view{max-width:1380px;margin:auto}</style><style>'+css+'</style></head><body>'+fragment+'</body></html>'

def test():
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
        page=browser.new_page(viewport={'width':1450,'height':900},device_scale_factor=1)
        errs=[]
        page.on('pageerror',lambda e:errs.append(str(e)))
        def handler(route):
            url=route.request.url; method=route.request.method
            payload={'ok':True}
            if url.endswith('/auth/status'):payload={'enrolled':False}
            elif url.endswith('/preferences'):payload={'settings':{'theme':'cyan','layout':'mission','motion':'normal'}}
            elif url.endswith('/health'):payload={'release':'17.0-development','checks':[{'id':'windows_hello','state':'not_implemented','detail':'Requires Windows integration'}],
                'dependency_probes':[{'id':'local_voice_model','state':'detected','detail':'Files only; not tested'}],
                'resources':{'available':True,'cpu_percent':12},'local_models':{'connected':False}}
            elif url.endswith('/memory/search'):payload={'ok':True,'items':[{'source':'memory','excerpt':'JARVIS test example'}]}
            elif url.endswith('/auth/enroll'):payload={'ok':True}
            elif url.endswith('/auth/login'):payload={'ok':True,'token':'a-test-token','expires_in_seconds':600}
            elif url.endswith('/missions/preview'):payload={'ok':True,'id':'a'*32,'sha256':'b'*64,'steps':[{'kind':'write_text','path':'example.md','diff':'+ Example'}]}
            elif url.endswith('/run'):payload={'ok':True,'id':'a'*32,'state':'verified','rollback_available':True}
            elif url.endswith('/rollback'):payload={'ok':True,'state':'rolled_back'}
            elif url.endswith('/notifications'):payload={'ok':True,'items':[]}
            route.fulfill(status=200,headers={'Access-Control-Allow-Origin':'*','Content-Type':'application/json'},body=json.dumps(payload))
        page.route('**/nexus/complete/**',handler)
        page.set_content(html,wait_until='load')
        page.add_script_tag(content=js)
        page.wait_for_timeout(350)
        assert page.get_by_text('ONE CORE.').is_visible()
        page.locator('[data-complete-action="health"]').first.click()
        page.wait_for_function("document.getElementById('completePlatform').textContent === 'BACKEND ONLINE'",timeout=9000)
        assert 'WINDOWS HELLO' in page.locator('#completeHealthRows').inner_text()
        page.locator('#completeTheme').select_option('purple')
        assert page.locator('#view-complete').get_attribute('data-theme')=='purple'
        page.locator('#completeMemoryQuery').fill('JARVIS')
        page.locator('[data-complete-action="memory"]').click()
        page.wait_for_function("document.getElementById('completeMemoryOutput').textContent.includes('JARVIS test example')",timeout=9000)
        page.locator('#completeStepKind').select_option('write_text')
        page.locator('#completeStepPath').fill('example.md')
        page.locator('#completeStepContent').fill('Example')
        page.locator('[data-complete-action="add-step"]').click()
        assert 'example.md' in page.locator('#completeDraft').inner_text()
        page.locator('[data-complete-action="preview"]').click()
        page.wait_for_function("document.getElementById('completeMissionOutput').textContent.includes('bbbb')",timeout=9000)
        (ROOT/'COMPLETE_COCKPIT_PREVIEW.png').unlink(missing_ok=True)
        page.evaluate('window.scrollTo(0,0)')
        page.screenshot(path=str(ROOT/'COMPLETE_COCKPIT_PREVIEW.png'),full_page=False)
        assert not errs,errs
        browser.close()
        return {'status':'passed','checks':['reactor rendering','readiness','theme selection','memory search','workflow draft and review'],'mocked_backend':True}

if __name__=='__main__':
    print(json.dumps(test(),indent=2))
