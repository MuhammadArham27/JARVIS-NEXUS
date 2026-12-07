/* PRO 18.0 — consent-gated read-only health UI + explicit local permission switches. */
(()=>{'use strict';
const root=document.querySelector('#view-pro');if(!root)return;
const el=id=>document.getElementById(id);
const BASE='http://127.0.0.1:8010/nexus/pro';
let authSession=null;
window.addEventListener('jarvis:local-session',event=>{const token=event.detail?.token;authSession=typeof token==='string'&&token.length<200?token:null;});
// In explicit strict-auth mode, existing JARVIS frontend fetch() calls inherit
// the short-lived token ONLY when targeting the local backend. No credentials go to other hosts.
const originalFetch=window.fetch.bind(window);
window.fetch=(input,init)=>{
  let url;try{url=new URL(typeof input==='string'?input:input.url,location.href)}catch{return originalFetch(input,init)}
  if(authSession && url.origin==='http://127.0.0.1:8010'){
    const headers=new Headers(init?.headers || (input instanceof Request?input.headers:undefined));
    headers.set('X-Jarvis-Session',authSession);
    return originalFetch(input,{...init,headers});
  }
  return originalFetch(input,init);
};
const output=(id,value)=>{const target=el(id);if(target)target.textContent=typeof value==='string'?value:JSON.stringify(value,null,2)};
async function api(path,body,session=false){
 const headers={'Content-Type':'application/json'};
 if(session){if(!authSession)throw Error('Unlock with your v17 passphrase or Windows Hello first.');headers['X-Jarvis-Session']=authSession;}
 const controller=new AbortController();const timeout=setTimeout(()=>controller.abort(),12000);
 try{const res=await fetch(BASE+path,{method:body===undefined?'GET':'POST',headers,body:body===undefined?undefined:JSON.stringify(body),signal:controller.signal});
   const data=await res.json();if(!res.ok)throw Error(data.detail||`HTTP ${res.status}`);return data;
 }finally{clearTimeout(timeout)}
}
async function refresh(){const d=await api('/readiness');el('proHealthState').textContent='CONNECTED / v18';el('proRequests').textContent=d.metrics?.requests_sampled??0;
 el('proCpu').textContent=d.metrics?.resources?.cpu_percent==null?'UNTESTED':`${Math.round(d.metrics.resources.cpu_percent)}%`;
 el('proModels').textContent=d.checks.find(x=>x.name==='offline_voice_model')?.state==='not_available'?'MODEL MISSING':'LOCAL MODEL';
 const list=el('proStatusList');list.replaceChildren();for(const s of d.checks){const node=document.createElement('div'),name=document.createElement('b'),state=document.createElement('small'),detail=document.createElement('p');
 name.textContent=s.name.replaceAll('_',' ').toUpperCase();state.textContent=s.state.toUpperCase();detail.textContent=s.detail;node.append(name,state,detail);list.append(node)}
}
async function loadPermissions(){const d=await api('/permissions'),list=el('proPermissionList');list.replaceChildren();for(const [name,value] of Object.entries(d.tools)){
 const row=document.createElement('div'),title=document.createElement('b'),button=document.createElement('button');title.textContent=name.toUpperCase()+' — '+(value?'ENABLED':'BLOCKED');
 button.textContent=value?'DISABLE':'ENABLE';button.onclick=async()=>{if(!confirm(`Change ${name} to ${value?'disabled':'enabled'}? This affects selected JARVIS routes, not Windows permissions.`))return;
 try{await api('/permissions',{tool:name,enabled:!value,confirmed:true},true);await loadPermissions();output('proPermissionOut',`${name} ${value?'disabled':'enabled'} for selected routes.`);}catch(ex){output('proPermissionOut',ex.message);}};
 row.append(title,document.createElement('br'),button);list.append(row);
 }}
const actions={
 unlock:async()=>{const pw=el('proPassphrase').value;el('proPassphrase').value='';
  const res=await fetch('http://127.0.0.1:8010/nexus/complete/auth/login',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({passphrase:pw})});
  const data=await res.json();if(!res.ok)throw Error(data.detail||`HTTP ${res.status}`);
  authSession=data.token;window.dispatchEvent(new CustomEvent('jarvis:local-session',{detail:{token:authSession}}));output('proPermissionOut','PRO operations unlocked for 10 minutes; the session stays in memory only.');},
 lock:async()=>{let revoked=true;if(authSession){try{const response=await fetch('http://127.0.0.1:8010/nexus/complete/auth/logout',{method:'POST',headers:{'Content-Type':'application/json','X-Jarvis-Session':authSession},body:'{}'});revoked=response.ok;}catch{revoked=false;} }
  authSession=null;window.dispatchEvent(new CustomEvent('jarvis:local-session',{detail:{token:null}}));output('proPermissionOut',revoked?'PRO controls locked.':'Local controls locked; server logout not verified.');},
 refresh:async()=>{await refresh();await loadPermissions()},
 permissions:loadPermissions,
 activity:async()=>output('proPermissionOut',await api('/privacy/history')),
 search:async()=>output('proSearchOut',await api('/search',{query:el('proSearchQuery').value.trim(),limit:30,include_memory:true})),
 voice:async()=>output('proVoiceOut',await api('/voice/devices')),
 sync:async()=>output('proSyncOut',await api('/sync/status')),
 performance:async()=>output('proPerformanceOut',await api('/performance')),
 quality:async()=>output('proPerformanceOut',await api('/quality')),
 release:async()=>output('proReleaseOut',await api('/release/status')),
 hello:async()=>{if(!confirm('Request a local Windows Hello verification prompt (only on supported Windows devices)?'))return;
  const d=await api('/auth/windows-hello',{});authSession=d.token;window.dispatchEvent(new CustomEvent('jarvis:local-session',{detail:{token:authSession}}));output('proHelloOut','Windows Hello approved. Local v17/v18 session available for 5 minutes; older APIs still have their original authorization boundaries.');}
};
root.addEventListener('click',async event=>{
 const nav=event.target.closest('[data-pro-nav]');if(nav){document.querySelector(`[data-view-link="${nav.dataset.proNav}"]`)?.click();return}
 const button=event.target.closest('[data-pro-action]');if(!button)return;const fn=actions[button.dataset.proAction];if(!fn)return;
 button.disabled=true;try{await fn()}catch(e){const slot={unlock:'proPermissionOut',lock:'proPermissionOut',hello:'proHelloOut',search:'proSearchOut',permissions:'proPermissionOut',activity:'proPermissionOut',voice:'proVoiceOut',sync:'proSyncOut',performance:'proPerformanceOut',quality:'proPerformanceOut',release:'proReleaseOut'}[button.dataset.proAction]||'proStatusList';output(slot,'ERROR: '+String(e.message||e));}finally{button.disabled=false}
});
})();


/* JARVIS_GLOBAL_AUTH_GATE_V1 */
(()=>{
'use strict';

const ORIGIN='http://127.0.0.1:8010';
const AUTH=ORIGIN+'/nexus/complete/auth';

let active=null;
let timer=null;
let enrolled=null;
let busy=false;

const dialog=document.createElement('dialog');
dialog.id='jarvis-global-login';
dialog.style.cssText=
'background:#0b1b2a;color:#e5f7ff;border:1px solid #346779;'+
'border-radius:16px;padding:28px;width:min(420px,85vw);'+
'box-shadow:0 0 65px #0009;font-family:system-ui';

dialog.innerHTML=`
<h2 style="color:#67e8f9;margin-top:0">J.A.R.V.I.S. NEXUS</h2>
<h3>Secure local access</h3>
<p id="jarvis-auth-message" role="status">
Checking local authentication...
</p>
<form id="jarvis-auth-form">
<label for="jarvis-global-pass">Local passphrase</label>
<input id="jarvis-global-pass" type="password"
 required minlength="12" maxlength="128"
 autocomplete="current-password"
 style="display:block;width:100%;box-sizing:border-box;
 padding:12px;margin:12px 0;background:#07111b;
 color:white;border:1px solid #346779;border-radius:6px">
<button id="jarvis-auth-submit" type="submit" disabled
 style="width:100%;padding:12px;background:#67e8f9;
 color:#082030;border:0;border-radius:6px;font-weight:bold">
UNLOCK JARVIS
</button>
</form>
<button id="jarvis-auth-retry" type="button"
 style="margin-top:12px">Retry connection</button>
<button id="jarvis-auth-dismiss" type="button"
 style="margin:12px 0 0 8px">Continue locked</button>
<p style="font-size:12px;color:#91aebd">
Session credentials remain in memory.
PRO strict mode remains enabled.
</p>`;

const toggle=document.createElement('button');
toggle.id='jarvis-auth-toggle';
toggle.type='button';
toggle.textContent='LOGIN / UNLOCK';
toggle.style.cssText=
'position:fixed;top:12px;right:20px;z-index:9999;'+
'padding:10px 15px;border:1px solid #67e8f9;'+
'border-radius:7px;background:#102434;color:#67e8f9;'+
'font-weight:bold;cursor:pointer';

document.body.append(dialog,toggle);

const get=id=>document.getElementById(id);
const message=get('jarvis-auth-message');
const input=get('jarvis-global-pass');
const submit=get('jarvis-auth-submit');

async function api(path,body,token){
 const headers={'Content-Type':'application/json'};
 if(token)headers['X-Jarvis-Session']=token;

 const response=await fetch(AUTH+path,{
  method:body===undefined?'GET':'POST',
  headers,
  body:body===undefined?undefined:JSON.stringify(body),
  redirect:'error',
  signal:AbortSignal.timeout(15000)
 });

 const result=await response.json();

 if(!response.ok)throw Error(
 typeof result.detail==='string'
 ?result.detail:'HTTP '+response.status);

 return result;
}

function broadcast(token,ttlMs){
 window.dispatchEvent(new CustomEvent(
 'jarvis:local-session',{detail:{token,ttlMs}}));
}

async function refresh(){
 if(busy)return;
 submit.disabled=true;

 try{
  const status=await api('/status');

  if(typeof status.enrolled!=='boolean')
   throw Error('Unexpected authentication status.');

  enrolled=status.enrolled;
  message.textContent=enrolled
   ?'Enter your existing local passphrase.'
   :'Create a local passphrase of at least 12 characters.';

  submit.textContent=enrolled
   ?'UNLOCK JARVIS':'CREATE LOCAL ACCOUNT';

  submit.disabled=false;
 }catch{
  message.textContent=
  'Local authentication unavailable. Retry connection.';
 }
}

function openGate(){
 if(!dialog.open)dialog.showModal();
 refresh();
}

window.addEventListener('jarvis:local-session',event=>{
 const token=event.detail?.token;

 active=typeof token==='string'&&token.length<200?token:null;

 clearTimeout(timer);

 toggle.textContent=active?'LOCK JARVIS':'LOGIN / UNLOCK';

 if(active){
  if(dialog.open)dialog.close();

  const ttl=Math.min(
   Number(event.detail?.ttlMs)||300000,600000);

  timer=setTimeout(()=>{
   const previous=active;

   if(previous)
    api('/logout',{},previous).catch(()=>{});

   broadcast(null);
   openGate();
   message.textContent='Session expired. Unlock again.';
  },ttl);
 }
});

get('jarvis-auth-form').addEventListener('submit',async event=>{
 event.preventDefault();

 if(busy||enrolled===null)return;

 busy=true;
 submit.disabled=true;

 const phrase=input.value;

 try{
  if(!enrolled){
   if(!confirm('Create your local JARVIS account?'))return;

   await api('/enroll',{
    passphrase:phrase,confirmed:true
   });

   enrolled=true;
  }

  const result=await api('/login',{passphrase:phrase});

  if(typeof result.token!=='string'||!result.token)
   throw Error('No valid session received.');

  broadcast(result.token,600000);

 }catch(error){
  message.textContent=error.message;
 }finally{
  input.value='';
  busy=false;
  submit.disabled=false;
 }
});

toggle.addEventListener('click',async()=>{
 if(!active){
  openGate();
  return;
 }

 let revoked=true;

 try{
  await api('/logout',{},active);
 }catch{
  revoked=false;
 }

 broadcast(null);
 openGate();

 if(!revoked)
  message.textContent=
   'Locked locally. Server logout was not verified.';
});

get('jarvis-auth-retry').addEventListener('click',refresh);
get('jarvis-auth-dismiss').addEventListener('click',()=>{
 input.value='';
 dialog.close();
});

const original=window.fetch.bind(window);

window.fetch=async(input,init)=>{
 const sessionAtRequest=active;
 const response=await original(input,init);

 let url;

 try{
  url=new URL(
   input instanceof Request?input.url:String(input),
   location.href);
 }catch{return response;}

 if(url.origin===ORIGIN&&response.status===403){
  try{
   const result=await response.clone().json();

   if(result.detail==='PRO strict mode requires local login first.'
      &&active===sessionAtRequest){
    broadcast(null);
    openGate();
   }
  }catch{
   // Non-JSON responses have no authentication error detail.
  }
 }

 return response;
};

openGate();

})();
