/* JARVIS v19 — explicit approvals only; no captures or desktop actions on page load. */
(()=>{'use strict';
const root=document.getElementById('view-v19');if(!root)return;
const el=id=>document.getElementById(id);
const BASE='http://127.0.0.1:8010/nexus/v19';
let session=null, plan=null;
window.addEventListener('jarvis:local-session',event=>{const token=event.detail?.token;session=typeof token==='string'&&token.length<200?token:null;});

const show=(id,x)=>{const e=el(id);if(e)e.textContent=typeof x==='string'?x:JSON.stringify(x,null,2)};
async function api(path,body,auth=false){
 if(auth&&!session)throw Error('Unlock JARVIS first with your local passphrase or Windows Hello.');
 const c=new AbortController(),timeout=setTimeout(()=>c.abort(),15000);
 const headers={'Content-Type':'application/json'};if(auth)headers['X-Jarvis-Session']=session;
 try{const r=await fetch(BASE+path,{method:body===undefined?'GET':'POST',headers,body:body===undefined?undefined:JSON.stringify(body),signal:c.signal});const j=await r.json();if(!r.ok)throw Error(j.detail||`HTTP ${r.status}`);return j}finally{clearTimeout(timeout)}
}
const actions={
 health:async()=>{const d=await api('/readiness');el('v19Backend').textContent='CONNECTED';el('v19Platform').textContent=d.platform;el('v19Strict').textContent=d.strict_auth_enabled?'ENABLED':'OFF';el('v19DesktopGate').textContent=d.desktop_actions_enabled?'REVIEW ONLY':'DISABLED';
   const target=el('v19Readiness');target.replaceChildren();for(const f of d.features){const box=document.createElement('div');const title=document.createElement('strong'),status=document.createElement('small'),req=document.createElement('p');title.textContent=f.name;status.textContent=f.status;req.textContent=f.requires;box.append(title,status,req);target.append(box)}
   show('v19TestsOut',d.windows_hello_verified_on_this_pc?'Windows Hello device verified':'Windows Hello and hardware tests are not automatically verified by dependency checks.');},
 hardware:async()=>show('v19HardwareOut',await api('/hardware/diagnostic-status')),
 login:async()=>{const phrase=el('v19Pass').value;el('v19Pass').value='';const r=await fetch('http://127.0.0.1:8010/nexus/complete/auth/login',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({passphrase:phrase})});const j=await r.json();if(!r.ok)throw Error(j.detail||`HTTP ${r.status}`);session=j.token;window.dispatchEvent(new CustomEvent('jarvis:local-session',{detail:{token:session}}));show('v19AuthOut','Unlocked for 10 minutes. Session token stays in memory only.');},
 hello:async()=>{if(!confirm('Request Windows Hello consent now?'))return;const r=await fetch('http://127.0.0.1:8010/nexus/pro/auth/windows-hello',{method:'POST',headers:{'Content-Type':'application/json'},body:'{}'});const j=await r.json();if(!r.ok)throw Error(j.detail||`HTTP ${r.status}`);session=j.token;window.dispatchEvent(new CustomEvent('jarvis:local-session',{detail:{token:session}}));show('v19AuthOut','Windows Hello approved; short-lived local session issued.');},
 logout:async()=>{let revoked=true;if(session){try{const response=await fetch('http://127.0.0.1:8010/nexus/complete/auth/logout',{method:'POST',headers:{'Content-Type':'application/json','X-Jarvis-Session':session},body:'{}'});revoked=response.ok;}catch{revoked=false;}}session=null;window.dispatchEvent(new CustomEvent('jarvis:local-session',{detail:{token:null}}));plan=null;show('v19AuthOut',revoked?'Locked.':'Locked locally; server logout not verified.');},
 preview:async()=>{const steps=JSON.parse(el('v19Workflow').value);plan=await api('/automation/preview',{steps},true);show('v19WorkflowOut',plan);},
 run:async()=>{if(!plan)throw Error('Review a workflow first.');if(!confirm('Execute the exact reviewed desktop actions? This may change another application and cannot be rolled back.'))return;
   const data=await api('/automation/run',{id:plan.id,sha256:plan.sha256,confirmed:true},true);plan=null;show('v19WorkflowOut',data);},
 cancel:async()=>show('v19WorkflowOut',await api('/automation/cancel',{},true)),
 stage:async()=>{if(!confirm('Stage only a release signed by a publisher whose public key you independently trust?'))return;
   const data=await api('/update/stage',{manifest:el('v19Manifest').value,archive:el('v19Archive').value,public_key:el('v19Key').value,confirmed:true},true);
   show('v19UpdateOut',{...data,manual_apply:`Close JARVIS. python tools/apply_signed_release.py apply --stage-id ${data.id} --confirmed`,manual_rollback:`python tools/apply_signed_release.py rollback --stage-id ${data.id} --confirmed`});}
};
root.addEventListener('click',async event=>{const nav=event.target.closest('[data-v19-nav]');if(nav){document.querySelector(`[data-view-link="${nav.dataset.v19Nav}"]`)?.click();return}
 const btn=event.target.closest('[data-v19]');if(!btn)return;const fn=actions[btn.dataset.v19];if(!fn)return;
 btn.disabled=true;try{await fn()}catch(e){const id={login:'v19AuthOut',hello:'v19AuthOut',logout:'v19AuthOut',preview:'v19WorkflowOut',run:'v19WorkflowOut',cancel:'v19WorkflowOut',stage:'v19UpdateOut',hardware:'v19HardwareOut'}[btn.dataset.v19]||'v19TestsOut';show(id,'ERROR: '+String(e.message||e))}finally{btn.disabled=false}
});
})();
