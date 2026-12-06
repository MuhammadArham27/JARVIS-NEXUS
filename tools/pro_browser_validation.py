#!/usr/bin/env python3
"""Chromium interface test with mocked API payloads. Never tests a real Windows device."""
from pathlib import Path
import json
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
html='''<html><head><meta charset="utf-8"><style>body{background:#040f1c;color:#ddd;margin:0;font-family:Segoe UI,sans-serif}</style><style>'''+(ROOT/'desktop/pro.css').read_text()+'''</style></head><body>'''+(ROOT/'desktop/pro-view.html').read_text()+'''</body></html>'''
js=(ROOT/'desktop/pro-ui.js').read_text()

def run():
 with sync_playwright() as pw:
  browser=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-gpu','--disable-dev-shm-usage'])
  page=browser.new_page(viewport={'width':1450,'height':900},device_scale_factor=1)
  errors=[];page.on('pageerror',lambda ex:errors.append(str(ex)))
  permission={'camera':True,'microphone':True,'screen':True,'automation':True,'network':True,'files':True}
  def handler(route):
   url=route.request.url
   if url.endswith('/readiness'):
    res={'version':'18.0-development','ok':True,'checks':[{'name':'windows_hello','state':'not_available','detail':'Windows required'},
    {'name':'offline_voice_model','state':'detected_unverified','detail':'Files detected, hardware unverified'},
    {'name':'speech_recognition','state':'detected_unverified','detail':'Vosk installed'}],
    'metrics':{'requests_sampled':21,'resources':{'cpu_percent':12.5}}}
   elif url.endswith('/permissions'):
    if route.request.method=='POST':
     data=json.loads(route.request.post_data);permission[data['tool']]=data['enabled']
    res={'ok':True,'tools':permission}
   elif url.endswith('/auth/login'):res={'ok':True,'token':'temporary-example','expires_in_seconds':600}
   elif url.endswith('/search'):res={'ok':True,'items':[{'source':'workspace_content','path':'README.md','line':7,'excerpt':'PRO sample match'}]}
   elif url.endswith('/voice/devices'):res={'ok':True,'recorded':False,'devices':[]}
   elif url.endswith('/sync/status'):res={'ok':True,'mode':'manual_or_explicitly_reviewed'}
   elif url.endswith('/performance'):res={'ok':True,'requests_sampled':8,'p95_ms':40}
   elif url.endswith('/quality'):res={'ok':True,'items':[]}
   elif url.endswith('/release/status'):res={'ok':True,'auto_update':False}
   elif url.endswith('/privacy/history'):res={'ok':True,'items':[]}
   else:res={'ok':True}
   route.fulfill(status=200,body=json.dumps(res),headers={'Access-Control-Allow-Origin':'*','Content-Type':'application/json'})
  page.route('**/nexus/**',handler)
  page.set_content(html,wait_until='load')
  page.add_script_tag(content=js)
  page.locator('[data-pro-action="refresh"]').first.click()
  page.wait_for_function("document.querySelector('#proHealthState').textContent.includes('CONNECTED')",timeout=8000)
  assert page.locator('#proStatusList').get_by_text('WINDOWS HELLO').count()==1
  page.locator('#proSearchQuery').fill('PRO')
  page.locator('[data-pro-action="search"]').click()
  page.wait_for_function("document.querySelector('#proSearchOut').textContent.includes('PRO sample match')",timeout=8000)
  page.locator('#proPassphrase').fill('local-secret-18')
  page.locator('[data-pro-action="unlock"]').click()
  page.wait_for_function("document.querySelector('#proPermissionOut').textContent.includes('unlocked')",timeout=8000)
  page.on('dialog',lambda dialog:dialog.accept())
  page.locator('#proPermissionList button').first.click()
  page.wait_for_function("document.querySelector('#proPermissionOut').textContent.includes('camera disabled')",timeout=8000)
  assert not errors,errors
  shot=ROOT/'PRO_COMMAND_PREVIEW.png'
  page.evaluate('window.scrollTo(0,0)');page.screenshot(path=str(shot),full_page=False)
  browser.close()
  return {'ok':True,'checks':['readiness','search','passphrase login','permission gate','rendering'],'simulated_backend':True,'screenshot':str(shot)}

if __name__=='__main__':print(json.dumps(run(),indent=2))
