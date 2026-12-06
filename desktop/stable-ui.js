/* STABLE v16.0 — visible controls backed by the real local Python API.
 * No background microphone/camera activity, silent file edits or agent runs.
 */
(()=>{'use strict';
const $=id=>document.getElementById(id);
const base='http://127.0.0.1:8010/nexus/stable';
const nav=view=>document.querySelector(`[data-view-link="${view}"]`)?.click();
const output=(id,value)=>{if($(id))$(id).textContent=typeof value==='string'?value:JSON.stringify(value,null,2)};
const draft=[];
let reviewed=null;
const shortName=x=>String(x).replaceAll('_',' ').toUpperCase();
async function api(route,body){
 const controller=new AbortController();const timer=setTimeout(()=>controller.abort(),13000);
 try{const r=await fetch(base+route,{method:body?'POST':'GET',headers:{'Content-Type':'application/json'},body:body?JSON.stringify(body):undefined,signal:controller.signal});
 let obj;try{obj=await r.json()}catch{throw Error(`Invalid API response (HTTP ${r.status})`)}
 if(!r.ok)throw Error(typeof obj.detail==='string'?obj.detail:`HTTP ${r.status}`);
 return obj
 }finally{clearTimeout(timer)}
}
function renderDraft(){
 const root=$('stableDraft');root.replaceChildren();
 if(!draft.length){const empty=document.createElement('div');empty.className='stable-muted';empty.textContent='No steps added yet.';root.append(empty);return}
 draft.forEach((step,i)=>{
  const line=document.createElement('div');line.className='stable-step';
  const span=document.createElement('span');span.textContent=`${i+1}. ${shortName(step.kind)}${step.path?` · ${step.path}`:''}`;
  const remove=document.createElement('button');remove.textContent='REMOVE';remove.type='button';remove.addEventListener('click',()=>{draft.splice(i,1);reviewed=null;$('stableExecute').disabled=true;renderDraft()});
  line.append(span,remove);root.append(line);
 });
}
function showProbe(feature){
 const row=document.createElement('div');row.className='stable-check-row';row.dataset.state=feature.state;
 const title=document.createElement('b');title.textContent=shortName(feature.id);
 const status=document.createElement('span');status.textContent=feature.state==='detected'?'DETECTED':'NOT DETECTED';
 const detail=document.createElement('small');detail.textContent=feature.detail;
 row.append(title,status,detail);return row;
}
function resources(result){
 const cpu=result.cpu_percent??null,ram=result.ram_percent??null;
 $('stableLoad').textContent=cpu==null?'NO DATA':`${Math.round(cpu)}% CPU`;
 $('stableCpuText').textContent=cpu==null?'—':`${cpu}%`;
 $('stableRamText').textContent=ram==null?'—':`${ram}%`;
 $('stableCpuBar').style.width=cpu==null?'0%':`${Math.min(100,Math.max(0,cpu))}%`;
 $('stableRamBar').style.width=ram==null?'0%':`${Math.min(100,Math.max(0,ram))}%`;
 if(result.available)$('stableResourceHint').textContent=`RAM available: ${result.ram_available_gb} GB. Battery: ${result.battery_percent??'unknown'}%. Visual settings affect only JARVIS.`;
}
async function health(){
 $('stableBackend').textContent='PROBING';const h=await api('/health');
 $('stableBackend').textContent='RESPONDING';$('stableOllama').textContent=h.models.connected?'CONNECTED':'OFFLINE';
 const found=h.features.filter(x=>x.state==='detected').length;$('stableChecks').textContent=`${found} / ${h.features.length}`;
 $('stableCoreState').textContent=h.safe_mode?'SAFE MODE ACTIVE':h.models.connected?'LOCAL AI DETECTED':'OFFLINE TOOLS AVAILABLE';
 const root=$('stableFeatureRows');root.replaceChildren();h.features.forEach(x=>root.append(showProbe(x)));
 resources(h.resources);
 if(h.conserve_motion_recommended)$('stableResourceHint').textContent+=' Resource pressure detected: consider reduced motion.';
}
async function execute(action){
 switch(action){
 case 'health':await health();return;
 case 'integrations':output('stableRecoverOut',await api('/integrations'));return;
 case 'resources':resources(await api('/resources'));return;
 case 'recovery':output('stableRecoverOut',await api('/recovery'));return;
 case 'receipts':output('stableRecoverOut',await api('/receipts'));return;
 case 'route':
 case 'offline':{
  const text=$('stablePrompt').value.trim();if(!text)throw Error('Type a request first.');
  const result=await api(action==='route'?'/command/route':'/command/offline',{text});
  const view=result.view||result.next_view;
  output('stableRouteOut',`${result.note||result.response}\n\nNo action was executed. Suggested destination: ${view}.`);
  if(view && confirm(`Open ${view.toUpperCase()}? This only navigates; it will not run your request automatically.`))nav(view);
  return;
 }
 case 'addstep':{
  if(draft.length>=8)throw Error('At most eight steps per mission.');
  const kind=$('stableStepKind').value,path=$('stableStepPath').value.trim();
  if(['workspace_scan','file_hash','read_excerpt'].includes(kind)&&!path)throw Error('This operation needs a relative workspace path.');
  draft.push({kind,path:['workspace_scan','file_hash','read_excerpt'].includes(kind)?path:''});
  reviewed=null;$('stableExecute').disabled=true;renderDraft();return;
 }
 case 'preview':{
  if(!draft.length)throw Error('Add at least one step.');
  const result=await api('/missions/preview',{steps:draft});
  reviewed={id:result.id,sha256:result.sha256,steps:JSON.stringify(draft)};
  $('stableExecute').disabled=false;
  output('stableMissionOut',`MISSION ${result.id}\nSTATE: ${result.state}\nSHA-256: ${result.sha256}\n\n${result.steps.map((s,i)=>`${i+1}. ${s.kind}${s.path?' · '+s.path:''}`).join('\n')}\n\nOnly the reviewed read-only operations may run.`);return;
 }
 case 'execute':{
  if(!reviewed||reviewed.steps!==JSON.stringify(draft))throw Error('Preview these exact steps before execution.');
  const statement=draft.map((s,i)=>`${i+1}. ${s.kind}${s.path?' · '+s.path:''}`).join('\n');
  if(!confirm(`RUN REVIEWED READ-ONLY MISSION?\n\n${statement}\n\nNo files or OS settings will be changed. Each result will be checkpointed.`))return;
  $('stableExecute').disabled=true;
  try{output('stableMissionOut',await api(`/missions/${reviewed.id}/execute`,{sha256:reviewed.sha256,confirmed:true}));}
  finally{reviewed=null;}return;
 }
 case 'missions':output('stableMissionOut',await api('/missions'));return;
 default:throw Error('Unknown stable operation.');
 }
}
for(const button of document.querySelectorAll('[data-stable-action]'))button.addEventListener('click',async()=>{
 const action=button.dataset.stableAction;const target=['health'].includes(action)?'stableCoreState':['route','offline'].includes(action)?'stableRouteOut':['addstep','preview','execute','missions'].includes(action)?'stableMissionOut':'stableRecoverOut';
 button.disabled=true;const previous=button.textContent;button.textContent='WORKING…';
 try{await execute(action)}catch(e){if(action==='health')$('stableBackend').textContent='OFFLINE';output(target,'Not completed: '+(e.message||e))}
 finally{button.disabled=false;button.textContent=previous;if(action==='execute')button.disabled=true}
});
for(const button of document.querySelectorAll('[data-stable-nav]'))button.addEventListener('click',()=>nav(button.dataset.stableNav));
$('stablePrompt')?.addEventListener('keydown',e=>{if(e.key==='Enter')document.querySelector('[data-stable-action="route"]')?.click()});
const checkbox=$('stableReduceMotion');
try{checkbox.checked=localStorage.getItem('jarvis_stable_reduce_motion')==='1'}catch{console.warn('Saved motion preference unavailable.');}
function applyMotion(value){document.body.classList.toggle('stable-reduced',value);try{localStorage.setItem('jarvis_stable_reduce_motion',value?'1':'0')}catch{console.warn('Motion preference could not be saved.');}}
applyMotion(checkbox.checked);
checkbox.addEventListener('change',()=>applyMotion(checkbox.checked));
document.querySelector('[data-view-link="stable"]')?.addEventListener('click',()=>health().catch(e=>{output('stableCoreState','Backend offline: '+e.message);$('stableBackend').textContent='OFFLINE'}));
if(window.location.hash==='#stable')health().catch(()=>{});
})();
