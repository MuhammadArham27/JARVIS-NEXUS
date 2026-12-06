/* JARVIS NEXUS COMPLETE v17.0 — one command cockpit with actual local APIs.
 * Does not auto-start camera, microphone or external services.
 * v17 session token is MEMORY-ONLY, never localStorage or URL parameters.
 */
(()=>{'use strict';
const root=document.getElementById('view-complete');
if(!root)return;
const $=id=>document.getElementById(id), base='http://127.0.0.1:8010/nexus/complete';
let session=null,reviewed=null,rollbackId=null, syncDigest=null;
window.addEventListener('jarvis:local-session',event=>{const token=event.detail?.token;session=typeof token==='string'&&token.length<200?token:null;});

let steps=[];
const out=(id,val)=>{const el=$(id);if(el)el.textContent=typeof val==='string'?val:JSON.stringify(val,null,2)};
const error=err=>err instanceof Error?err.message:String(err);
async function api(path,body){
 const c=new AbortController(),t=setTimeout(()=>c.abort(),18000);
 try{const r=await fetch(base+path,{method:body===undefined?'GET':'POST',headers:{'Content-Type':'application/json',...(session?{'X-Jarvis-Session':session}:{})},body:body===undefined?undefined:JSON.stringify(body),signal:c.signal});
 let obj;try{obj=await r.json()}catch{throw Error('Non-JSON server response (HTTP '+r.status+')')}
 if(!r.ok)throw Error(typeof obj.detail==='string'?obj.detail:`HTTP ${r.status}`);
 return obj;
 }finally{clearTimeout(t)}
}
function theme(){
 root.dataset.theme=$('completeTheme').value;
 root.dataset.layout=$('completeLayout').value;
 root.dataset.motion=$('completeMotion').value;
}
for(const id of ['completeTheme','completeLayout','completeMotion'])$(id)?.addEventListener('change',theme);
function drawSteps(){
 const el=$('completeDraft');el.replaceChildren();
 if(!steps.length){el.textContent='No steps drafted.';return}
 steps.forEach((s,i)=>{
 const row=document.createElement('div');row.className='complete-step';
 const txt=document.createElement('span');txt.textContent=`${i+1}. ${s.kind} — ${s.path}`;
 const btn=document.createElement('button');btn.type='button';btn.textContent='REMOVE';
 btn.addEventListener('click',()=>{steps.splice(i,1);reviewed=null;$('completeExecute').disabled=true;drawSteps()});
 row.append(txt,btn);el.append(row);
 });
}
function drawHealth(h){
 $('completePlatform').textContent=h.release==='17.0-development'?'BACKEND ONLINE':'UNKNOWN';
 $('completeAI').textContent=h.local_models?.connected?'OLLAMA READY':'MODEL UNVERIFIED';
 const r=h.resources||{};$('completeResource').textContent=r.available?`${Math.round(r.cpu_percent)}% CPU`:'UNAVAILABLE';
 const el=$('completeHealthRows');el.replaceChildren();
 [...h.checks,...h.dependency_probes].forEach(v=>{
  const line=document.createElement('div');line.className='complete-status-item';
  const title=document.createElement('strong');title.textContent=v.id.replaceAll('_',' ').toUpperCase();
  const state=document.createElement('span');state.textContent=' / '+v.state.toUpperCase();
  const note=document.createElement('small');note.textContent=v.detail;
  line.append(title,state,note);el.append(line);
 });
}
async function action(name){
 switch(name){
 case 'health':drawHealth(await api('/health'));return;
 case 'enroll':{
  const pw=$('completePassphrase').value;if(!window.confirm('Enroll this local passphrase? It will protect NEW v17 routes, not older JARVIS APIs.'))return;
  const result=await api('/auth/enroll',{passphrase:pw,confirmed:true});$('completePassphrase').value='';out('completeAuthOutput',result);return;
 }
 case 'login':{
  const pw=$('completePassphrase').value;const r=await api('/auth/login',{passphrase:pw});$('completePassphrase').value='';session=r.token;window.dispatchEvent(new CustomEvent('jarvis:local-session',{detail:{token:session}}));
  $('completeAuthState').textContent='UNLOCKED';out('completeAuthOutput','Local v17 session unlocked for 10 minutes. Protected local requests use the shared session in strict mode.');return;
 }
 case 'logout':{
  if(session)await api('/auth/logout',{});session=null;window.dispatchEvent(new CustomEvent('jarvis:local-session',{detail:{token:null}}));$('completeAuthState').textContent='LOCKED';out('completeAuthOutput','Sensitive v17 controls are locked.');return;
 }
 case 'add-step':{
  const kind=$('completeStepKind').value, path=$('completeStepPath').value.trim();
  const row={kind,path};if(kind==='write_text')row.content=$('completeStepContent').value;
  if(kind==='copy_file')row.source=$('completeStepSource').value.trim();
  if(steps.length>=6)throw Error('Six steps maximum.');
  steps.push(row);reviewed=null;$('completeExecute').disabled=true;drawSteps();return;
 }
 case 'preview':{
  const r=await api('/missions/preview',{steps});reviewed=r;rollbackId=null;
  $('completeExecute').disabled=false;$('completeRollback').disabled=true;
  out('completeMissionOutput',r);return;
 }
 case 'execute':{
  if(!reviewed)throw Error('Preview the exact plan first.');
  if(!session)throw Error('Unlock the v17 session before executing.');
  if(!window.confirm('Execute the reviewed file changes inside JARVIS_WORKSPACE? Verify the displayed diffs and SHA-256 first.'))return;
  const r=await api(`/missions/${encodeURIComponent(reviewed.id)}/run`,{confirmed:true,sha256:reviewed.sha256});
  rollbackId=r.id;reviewed=null;$('completeExecute').disabled=true;$('completeRollback').disabled=!r.rollback_available;
  out('completeMissionOutput',r);return;
 }
 case 'rollback':{
  if(!rollbackId||!session)throw Error('No approved completed mission to roll back.');
  if(!window.confirm('Restore the prior file versions? Changes made after the mission will cause a refusal.'))return;
  const r=await api(`/missions/${encodeURIComponent(rollbackId)}/rollback`,{confirmed:true});
  rollbackId=null;$('completeRollback').disabled=true;out('completeMissionOutput',r);return;
 }
 case 'memory':{
  const q=$('completeMemoryQuery').value.trim();out('completeMemoryOutput',await api('/memory/search',{query:q,limit:30}));return;
 }
 case 'save-prefs':{
  if(!session)throw Error('Unlock v17 before saving preferences.');
  const settings={theme:$('completeTheme').value,layout:$('completeLayout').value,motion:$('completeMotion').value};
  const results=[];for(const [key,value]of Object.entries(settings))results.push(await api('/preferences',{key,value}));
  out('completePrefsOutput',{ok:true,saved:settings});return;
 }
 case 'sync-export':{
  if(!session)throw Error('Unlock v17 first.');
  if(!window.confirm('Encrypt and save a local memory + non-secret preference snapshot?'))return;
  const result=await api('/sync/export',{passphrase:$('completeSyncPass').value,confirmed:true,include_legacy:true});
  $('completeSyncPass').value='';syncDigest=null;$('completeSyncImport').disabled=true;out('completeSyncOutput',result);return;
 }
 case 'sync-preview':{
  if(!session)throw Error('Unlock v17 first.');
  const r=await api('/sync/preview',{path:$('completeSyncPath').value,passphrase:$('completeSyncPass').value});
  syncDigest=r.sha256;$('completeSyncImport').disabled=false;out('completeSyncOutput',r);return;
 }
 case 'sync-import':{
  if(!syncDigest||!session)throw Error('Review the encrypted import first.');
  if(!window.confirm('Add non-conflicting memory records from this reviewed file? Existing memories will not be overwritten.'))return;
  const r=await api('/sync/import',{path:$('completeSyncPath').value,passphrase:$('completeSyncPass').value,
    sha256:syncDigest,confirmed:true,apply_preferences:false});
  $('completeSyncPass').value='';syncDigest=null;$('completeSyncImport').disabled=true;out('completeSyncOutput',r);return;
 }
 case 'update':{
  if(!session)throw Error('Unlock v17 before checking update files.');
  const body={manifest:$('completeUpdateManifest').value,archive:$('completeUpdateArchive').value,public_key:$('completeUpdateKey').value,confirmed:true};
  if(!window.confirm('Verify a signed ZIP without installing it? The public key must be trusted independently.'))return;
  out('completeUpdateOutput',await api('/update/verify',body));return;
 }
 case 'notify':{
  if(!session)throw Error('Unlock v17 before saving a notification.');
  out('completeNotificationsOutput',await api('/notifications',{title:$('completeNoteTitle').value,message:$('completeNoteMessage').value}));return;
 }
 case 'inbox':out('completeNotificationsOutput',await api('/notifications'));return;
 case 'activity':out('completeNotificationsOutput',await api('/activity'));return;
 }
}
root.addEventListener('click',async e=>{
 const go=e.target.closest('[data-complete-nav]');if(go){document.querySelector(`[data-view-link="${go.dataset.completeNav}"]`)?.click();return}
 const btn=e.target.closest('[data-complete-action]');if(!btn||btn.disabled)return;
 btn.disabled=true;try{await action(btn.dataset.completeAction)}catch(err){
  const category=['enroll','login','logout'].includes(btn.dataset.completeAction)?'completeAuthOutput':
    ['add-step','preview','execute','rollback'].includes(btn.dataset.completeAction)?'completeMissionOutput':
    ['sync-export','sync-preview','sync-import'].includes(btn.dataset.completeAction)?'completeSyncOutput':
    btn.dataset.completeAction==='memory'?'completeMemoryOutput':
    btn.dataset.completeAction==='update'?'completeUpdateOutput':
    btn.dataset.completeAction==='save-prefs'?'completePrefsOutput':'completeNotificationsOutput';
  out(category,'ERROR: '+error(err));
 }finally{if(!['execute','rollback','sync-import'].includes(btn.dataset.completeAction))btn.disabled=false;
   else if(btn.dataset.completeAction==='execute')btn.disabled=!reviewed;
   else if(btn.dataset.completeAction==='rollback')btn.disabled=!rollbackId;
   else btn.disabled=!syncDigest;
 }
});
async function initialize(){
 try{const r=await api('/auth/status');$('completeAuthState').textContent=r.enrolled?'LOCKED':'SETUP NEEDED'}catch{$('completeAuthState').textContent='UNAVAILABLE'}
 try{const p=await api('/preferences');for(const [key,id]of [['theme','completeTheme'],['layout','completeLayout'],['motion','completeMotion']])if(p.settings[key])$(id).value=p.settings[key];theme()}catch{console.warn('Could not restore command preferences.')}
}
initialize();
})();
