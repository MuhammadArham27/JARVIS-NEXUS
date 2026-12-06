#!/usr/bin/env python3
"""Chromium integration check for real navigation/controls; backend intentionally simulated."""
import json,re
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
html=(ROOT/'desktop/index.html').read_text()
html=re.sub(r'<script[^>]+type="module"[^>]*></script>','',html)
html=re.sub(r'<link rel="stylesheet"[^>]*>','',html)
css=''.join((ROOT/'desktop'/p).read_text() for p in ('styles.css','pro.css','v19.css'))
html=html.replace('</head>','<style>'+css+'</style></head>')
with sync_playwright() as pw:
  browser=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
  page=browser.new_page(viewport={'width':1510,'height':930},device_scale_factor=1)
  errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  def handler(route):
    u=route.request.url
    if u.endswith('/nexus/v19/readiness'):
      response={'ok':True,'platform':'Windows','strict_auth_enabled':True,'desktop_actions_enabled':False,
      'windows_hello_verified_on_this_pc':False,'features':[
         {'name':'Desktop Automation','status':'approval-gated','requires':'Turn on explicitly for real Windows tests'},
         {'name':'Voice & Camera','status':'diagnostics available','requires':'Actual Windows hardware test'},
         {'name':'Windows Hello','status':'OS consent adapter','requires':'Windows Hello setup'},
         {'name':'Encrypted Sync','status':'opt-in watched relay','requires':'Paired HTTPS and shared key'},
         {'name':'Signed Updates','status':'staging + rollback','requires':'Pinned publisher key'},
         {'name':'Windows Installer','status':'build recipe','requires':'Windows packaging and testing'},
         {'name':'End-to-End Tests','status':'local API and Chromium checks','requires':'Windows real-device tests'}]}
    elif u.endswith('/nexus/v19/hardware/diagnostic-status'):
      response={'ok':True,'checks':None,'note':'No physical devices tested here.'}
    elif u.endswith('/nexus/complete/auth/login'):
      response={'ok':True,'token':'mock-temporary-session'}
    elif u.endswith('/nexus/v19/automation/preview'):
      response={'ok':True,'id':'a'*24,'sha256':'b'*64,'steps':[{'action':'open_app','app':'notepad'}]}
    elif u.endswith('/nexus/v19/automation/run'):
      response={'ok':True,'receipts':[{'step':1,'action':'open_app','ok':True}]}
    elif u.endswith('/nexus/v19/automation/cancel'):
      response={'ok':True,'note':'Canceled'}
    else:response={'ok':True}
    route.fulfill(status=200,body=json.dumps(response),headers={'Access-Control-Allow-Origin':'*','Content-Type':'application/json'})
  page.route('**/nexus/**',handler)
  page.set_content(html,wait_until='load')
  page.evaluate('Object.defineProperty(window,"localStorage",{configurable:true,value:{getItem:()=>null,setItem:()=>{}}})')
  page.add_script_tag(content=(ROOT/'desktop/hud.js').read_text())
  page.add_script_tag(content=(ROOT/'desktop/v19-ui.js').read_text())
  page.locator('[data-view-link="v19"]').click()
  assert page.locator('#view-v19').is_visible(),'v19 nav did not work'
  assert page.locator('#viewTitle').inner_text()=='TEST-READY INTEGRATIONS'
  page.locator('[data-v19="health"]').first.click()
  page.wait_for_function('document.querySelector("#v19Backend").textContent==="CONNECTED"')
  assert page.locator('#v19Readiness>div').count()==7
  page.locator('#v19Pass').fill('test-secret-passphrase')
  page.locator('[data-v19="login"]').click()
  page.wait_for_function('document.querySelector("#v19AuthOut").textContent.includes("Unlocked")')
  page.locator('[data-v19="preview"]').click()
  page.wait_for_function('document.querySelector("#v19WorkflowOut").textContent.includes("sha256")')
  page.on('dialog',lambda dialog:dialog.accept())
  page.locator('[data-v19="run"]').click()
  page.wait_for_function('document.querySelector("#v19WorkflowOut").textContent.includes("receipts")')
  page.locator('[data-v19="hardware"]').first.click()
  page.wait_for_function('document.querySelector("#v19HardwareOut").textContent.includes("No physical")')
  page.locator('[data-view-link="pro"]').click()
  assert page.locator('#view-pro').is_visible()
  page.locator('[data-view-link="v19"]').click()
  assert page.locator('#view-v19').is_visible()
  if errors:raise AssertionError(errors)
  preview=ROOT/'V19_TEST_READY_COCKPIT_PREVIEW.png'
  page.wait_for_timeout(750)
  page.screenshot(path=str(preview),full_page=False)
  print(json.dumps({'ok':True,'ui_navigation':['v19','pro','v19'],
          'mocked_backend':True,'tested':['readiness','login','workflow review','workflow execute','hardware status'],'screenshot':str(preview)},indent=2))
  browser.close()
