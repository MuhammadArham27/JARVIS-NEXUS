// Migrated legacy Chromium assertions. All API traffic is synthetic.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {mockQaAuth, unlockQaHud} from '../auth-fixture.mjs';

const groups = {
  'COMMAND CORE': ['dashboard','apex','titan','eclipse','horizon','nebula','infinity-core','prime','cosmos'],
  'AI BRAIN': ['titan-mind'],
  'MISSIONS': ['apex-missions','eclipse-missions','infinity-missions','nebula-missions','prime-brain'],
  'WORKSPACE & KNOWLEDGE': ['apex-engineering','horizon-studio','horizon-archive','infinity-workspace','prime-engineering','titan-engineering'],
  'COMMUNICATIONS': ['completion'],
  'VISION & DEVICES': ['apex-vision','eclipse-desktop','horizon-devices','infinity-devices','nebula-tools'],
  'ANALYTICS': ['eclipse-theater','horizon-lab','showcase'],
  'SYSTEM & GUARDIAN': ['apex-guardian','eclipse-guardian','infinity-guardian','nebula-guard','prime-guardian','titan-guardian']
};
groups.COMMUNICATIONS.push('nebula-connect');
const fake = {
  '/health':{status:'ok'},
  '/nexus/system':{ok:true,cpu_percent:25,memory_percent:40,disk_percent:60},
  '/nexus/apex/reality':{features:[{name:'Microphone',status:'untested',detail:'Synthetic'},{name:'Python checks',status:'verified_by_static_checks',detail:'Synthetic'}],environment:{camera:'not_tested'},status_semantics:{}},
  '/nexus/apex/missions/preview':{goal:'demo',criteria:'demo',stages:[{id:1,title:'review',state:'review_required'}]},
  '/nexus/completion/status':{version:'15.2',biometric_authorization:'disabled_by_design'},
  '/nexus/completion/sync/status':{stored_ciphertext_only:true,message_count:0},
  '/nexus/completion/audio/inspect':{duration_seconds:1},
  '/nexus/completion-plus/sync/export':{path:'C:/approved/sync.jvpack',sha256:'a'.repeat(64),legacy_memories:2},
  '/nexus/completion-plus/sync/preview':{sha256:'a'.repeat(64),add_legacy:2,conflicts:0},
  '/nexus/completion-plus/sync/import':{legacy_added:2,compartment_added:1},
  '/nexus/completion-plus/voice/challenge':{challenge_id:'abc123',spoken_phrase:'silver comet forest window'},
  '/nexus/completion-plus/status':{version:'15.3',encrypted_sync:'additive import'},
  '/nexus/eclipse/desktop/events':{battery_percent:null,volumes:[]},
  '/nexus/eclipse/timeline':{events:[{category:'checkpoint',outcome:'complete',created:'2026-11-14T10:00:00+00:00'}],checkpoints:[]},
  '/nexus/eclipse/missions':{items:[{id:'abc',title:'Demo mission',state:'queued'}]},
  '/nexus/eclipse/security/windows-health':{checks:{microphone:{status:'needs_device_test',tested:false},voice_model:{status:'bundled',tested:false}}},
  '/nexus/eclipse/security/lab':{cases:[{case:'demo',expected_flag:true,flagged:true,match:true}],total:1},
  '/nexus/horizon/briefing':{date:'2026-11-14',reminders:[{kind:'reminder',title:'Code review'}],unread_notifications:2,recent_learning:[],changed_websites:[]},
  '/nexus/horizon/installation/check':{dependencies:{fastapi:true,pypdf:true},commands:{node:true,ffmpeg:true},hardware:{microphone:'not tested',camera:'not tested'}},
  '/nexus/horizon/learning':{sessions:[{topic:'Java',minutes:30,score:80}],minutes_total:30},
  '/nexus/horizon/network':{visible_connections:13,connection_states:{ESTABLISHED:7},top_destination_ports:{443:5}},
  '/nexus/horizon/notifications':{items:[{id:'one',title:'Review release',urgency:3}]},
  '/nexus/infinity-core/status':{version:'15.0'},
  '/nexus/infinity-core/reliability':{production_ready:false,checks:{core_python_deps:{passed:true},windows_hardware:{passed:false,status:'not tested'},live_ollama_inference:{passed:false,status:'not tested'}}},
  '/nexus/infinity-core/resource-governor':{cpu_percent:24,ram_percent:48,battery_percent:null,recommendation:'normal',applied_changes:false},
  '/nexus/infinity-core/goals':{goals:[{id:'abc123',title:'Build local portfolio',criteria:['README exists'],state:'planned',stages:{requirements:'pending'}}]},
  '/nexus/infinity-core/devices':{remote_execution_enabled:false,known_devices:[]},
  '/nexus/infinity-core/permissions/preview':{operations:[{permission:'local_files',enabled:true}]},
  '/nexus/nebula/status':{version:'14.0',missions:1,media_indexes:3},
  '/nexus/nebula/readiness':{production_ready:false,checks:{backend_python:{state:'detected'},camera_hardware:{state:'unverified'},voice_biometrics:{state:'not_implemented'},ffmpeg:{state:'detected'}},blocking_items:['camera_hardware','voice_biometrics']},
  '/nexus/nebula/missions/preview':{dry_run:true,review_token:'12345678901234567890123456789012',steps:[{kind:'system_check'}]},
  '/nexus/nebula/missions':{missions:[{id:'a'.repeat(32),title:'Review project',steps:2,status:'pending',created:'2026-11-14'}]},
  '/nexus/nebula/communication':{channels:{local_email_drafts:'available'}},
  '/nexus/prime/status':{version:'9.0',budgets:{budgets:[]},diagnostics:{},policies:{rules:[]},resource:{cpu_percent:11,ram_percent:33}},
  '/nexus/titan/status':{version:'10.0',profile:'default',airgap:false,safe_mode:false,counts:{skills:0,widgets:0}},
  '/nexus/titan/profiles':{items:[{id:'default',name:'Default',active:true}]},
  '/nexus/showcase/readiness':{checks:{backend:{status:'detected',detail:'Simulated'},ollama:{status:'not-detected',detail:'Simulated'},camera:{status:'untested',detail:'Simulated'}}}
};
export const names = ['test_apex_browser.py','test_completion_browser.py','test_completion_plus_browser.py','test_eclipse_browser.py','test_horizon_browser.py','test_infinity_core_browser.py','test_nebula_browser.py','test_prime_ui.py','test_showcase_browser.py','test_titan_browser.py'];
export async function runLegacy(page, name, baseURL, screenshot) {
  const errors=[], requests=[];
  page.on('pageerror', error=>errors.push(error.message));
  page.on('dialog', dialog=>dialog.accept());
  await page.routeWebSocket('**/*',ws=>ws.close());
  await page.route('**/*', async route=>{
    const u=new URL(route.request().url());
    if(u.origin===baseURL) return route.continue();
    if(u.origin!=='http://127.0.0.1:8010')return route.abort();
    requests.push(u.pathname);
    const headers={'access-control-allow-origin':baseURL,'access-control-allow-headers':'*','access-control-allow-methods':'GET, POST, PUT, DELETE, OPTIONS'};
    if(route.request().method()==='OPTIONS')return route.fulfill({status:204,headers});
    if(await mockQaAuth(route,u.pathname,headers))return;
    const generic={ok:true,status:'ok',items:[],results:[],reminders:[],models:[],checks:{},features:[],goals:[],events:[],permissions:[],branches:[],workspaces:[],available:true};
    return route.fulfill({status:200,headers,json:{...generic,...fake[u.pathname]}});
  });
  await page.goto(baseURL+'/');
  await page.waitForFunction(()=>sessionStorage.getItem('jarvis_v7_boot_seen')==='true');
  await page.locator('#sgBoot').waitFor({state:'hidden'});
  await unlockQaHud(page);
  const nav=page.getByRole('navigation',{name:'Main options',exact:true});
  const sub=page.getByRole('navigation',{name:'Selected option tools'});
  async function move(view) {
    const group=Object.entries(groups).find(([,views])=>views.includes(view))?.[0];
    assert.ok(group, `Unknown legacy view: ${view}`);
    await nav.getByRole('button',{name:group,exact:true}).click();
    await sub.locator(`button[data-view-link="${view}"]:visible`).click();
    await page.locator(`#view-${view}.active`).waitFor({state:'visible'});
    assert.equal(await page.locator('.view.active').count(),1);
  }
  async function views(keys){for(const key of keys)await move(key);}
  async function text(selector,value){await page.waitForFunction(({selector,value})=>document.querySelector(selector)?.textContent.includes(value),{selector,value});}
  async function count(selector,n){await page.waitForFunction(({selector,n})=>document.querySelectorAll(selector).length===n,{selector,n});}
  async function pixel(selector,x=null,y=null){
    await page.waitForFunction(({selector,x,y})=>{
      const canvas=document.querySelector(selector);
      if(!canvas||!canvas.width||!canvas.height)return false;
      const cx=x===null?Math.floor(canvas.width/2):x,cy=y===null?Math.floor(canvas.height/2):y;
      return canvas.getContext('2d').getImageData(cx,cy,1,1).data[3]>0;
    },{selector,x,y});
  }
  async function action(selector, which='first'){await page.locator(selector)[which]().click();}
  if(name==='test_apex_browser.py'){
    await views(['apex','apex-missions','apex-engineering','apex-vision','apex-guardian','titan','apex-missions']);
    await action('[data-apex-action="previewMission"]');await text('#apexMissionResult','stages');
    await move('apex');await count('#apexHealthTiles .apex-health',2);await pixel('#apexReactor',370,220);
  }else if(name==='test_completion_browser.py'){
    await move('completion');await action('[data-cp-action="sync"]');await text('#cpSyncOut','ciphertext');
    await page.locator('#cpWav').fill('C:\\ApprovedWorkspace\\voice.wav');
    await action('[data-cp-action="inspect"]');await text('#cpAudioOut','duration_seconds');
  }else if(name==='test_completion_plus_browser.py'){
    await move('completion');await page.locator('#completion-plus').waitFor({state:'visible'});
    await page.locator('#cp3ExportPass').fill('a-presentation-test-passphrase');
    await action('[data-cp3-action="export"]');await text('#cp3ExportOut','sync.jvpack');
    await page.locator('#cp3ImportPath').fill('C:/approved/sync.jvpack');
    await page.locator('#cp3ImportPass').fill('a-presentation-test-passphrase');
    await action('[data-cp3-action="preview"]');await text('#cp3ImportOut','add_legacy');
    await action('[data-cp3-action="import"]');await text('#cp3ImportOut','legacy_added');
    await action('[data-cp3-action="satellite"]');await text('#cp3SatelliteOut','Raspberry Pi');
    await action('[data-cp3-action="challenge"]');await text('#cp3ChallengeOut','silver comet');
  }else if(name==='test_eclipse_browser.py'){
    await views(['eclipse','eclipse-missions','eclipse-desktop','eclipse-theater','eclipse-guardian','apex','titan','eclipse']);
    await pixel('#ecReactor',360,220);await move('eclipse-missions');
    await action('[data-ec-action="missionList"]');await text('#ecMissionOutput','Demo mission');
    await move('eclipse-guardian');await action('[data-ec-action="health"]','last');await count('.ec-health-tile',2);
    await move('eclipse-theater');await action('[data-ec-action="replay"]');await text('#ecReplayCaption','checkpoint');
  }else if(name==='test_horizon_browser.py'){
    await views(['horizon','horizon-studio','horizon-devices','horizon-archive','horizon-lab','eclipse','apex','dashboard','horizon']);
    await pixel('#hzReactor');await action('[data-hz-action="briefing"]');
    await page.waitForFunction(()=>['#hzBriefingOut','#hzReactorOut'].some(sel=>document.querySelector(sel)?.textContent.includes('Code review')));
    await views(['horizon-studio','horizon-lab']);await action('[data-hz-action="install"]','last');await text('#hzInstallOut','dependencies');
  }else if(name==='test_infinity_core_browser.py'){
    await views(['infinity-core','infinity-missions','infinity-workspace','infinity-devices','infinity-guardian','nebula','horizon','eclipse','dashboard','infinity-core']);
    await pixel('#icReactor');await action('[data-ic-action="refreshAll"]');await text('#icCoreOut','15.0');
    await views(['infinity-missions','infinity-guardian']);await action('[data-ic-action="permissionPreview"]');await text('#icSafetyOut','local_files');
  }else if(name==='test_nebula_browser.py'){
    await views(['nebula','nebula-missions','nebula-tools','nebula-connect','nebula-guard','horizon','eclipse','apex','nebula']);
    await pixel('#nbReactor');await move('nebula-missions');await action('[data-nb-action="planMission"]');await text('#nbMissionPlanOut','review_token');
    await move('nebula-guard');await page.waitForFunction(()=>document.querySelectorAll('.nb-metric').length>=3);
  }else if(name==='test_prime_ui.py'){
    const ids=await page.locator('[id]').evaluateAll(nodes=>nodes.map(n=>n.id));
    assert.equal(ids.length,new Set(ids).size);
    const actions=await page.locator('[data-prime-action]').evaluateAll(nodes=>nodes.map(n=>n.dataset.primeAction));
    assert.ok(actions.length>=38);
    const source=readFileSync(new URL('../../prime-ui.js',import.meta.url),'utf8');
    for(const a of new Set(actions))assert.ok(source.includes(a+'('),`Missing PRIME action ${a}`);
    const routes=readFileSync(new URL('../../../backend/nexus_prime_routes.py',import.meta.url),'utf8');
    const main=readFileSync(new URL('../../../backend/main.py',import.meta.url),'utf8');
    assert.ok(routes.includes('/nexus/prime')&&main.includes('app.include_router(prime_router)'));
    await move('prime');await page.locator('#primeReactor').waitFor({state:'visible'});await pixel('#primeReactor',380,280);
    await views(['prime-brain','prime-engineering','prime-guardian']);await action('[data-prime-action="policies"]');
    await page.waitForFunction(()=>document.querySelector('#view-prime-guardian')?.classList.contains('active'));
    assert.ok(requests.some(x=>x.includes('/nexus/prime/policies')));
    await move('cosmos');
  }else if(name==='test_showcase_browser.py'){
    const catalog=JSON.parse(readFileSync(new URL('../../feature-catalog.json',import.meta.url),'utf8'));
    await move('showcase');await text('#scCount',String(catalog.features.length));
    await text('#scVersions',String(new Set(catalog.features.map(x=>x.version)).size));await count('.sc-feature',45);
    await page.locator('#scSearch').fill('Voice');
    await page.waitForFunction(()=>{const n=document.querySelectorAll('.sc-feature').length;return n>0&&n<=45;});
    await page.locator('#scSearch').fill('');await page.locator('#scVersion').selectOption('v15');await count('.sc-feature',32);
    await page.locator('#scVersion').selectOption('');await page.locator('#scHealthBtn').click();await count('.sc-readyline',3);
  }else if(name==='test_titan_browser.py'){
    await move('titan');await page.waitForFunction(()=>document.querySelector('#titanOrbitCanvas').getBoundingClientRect().width>400);
    await views(['titan-mind','titan-engineering','titan-guardian','titan']);
    // The consolidated HUD intentionally replaced branded titles with neutral labels.
    await text('#viewTitle','Control center');await action('[data-titan-action="status"]');await text('#titanHealthOut','version');
  }else throw Error(`Unmapped legacy test ${name}`);
  await screenshot();
  assert.deepEqual(errors,[]);
}
