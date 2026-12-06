/* INFINITY CORE v15. Each operation is initiated by a visible, user-clicked button. */
const IC_URL='http://127.0.0.1:8010/nexus/infinity-core';
const ic=id=>document.getElementById(id);
const icText=id=>String(ic(id)?.value||'').trim();
const icJson=id=>{try{return JSON.parse(icText(id))}catch{throw Error('Invalid JSON in '+id)}};
const icOut=(id,obj)=>{const el=ic(id);if(el)el.textContent=typeof obj==='string'?obj:JSON.stringify(obj,null,2)};
const icConfirm=message=>{if(!window.confirm(message))throw Error('Cancelled; no action was performed.')};
const icNav=view=>document.querySelector(`[data-view-link="${view}"]`)?.click();
const icClips=[];
let icAnimation=true,icMode=0,icVisible=false;
async function icCall(path,body){
 const aborter=new AbortController();const timeout=setTimeout(()=>aborter.abort(),52000);
 try{const response=await fetch(IC_URL+path,{method:body===undefined?'GET':'POST',headers:{'Content-Type':'application/json'},body:body===undefined?undefined:JSON.stringify(body),signal:aborter.signal});const result=await response.json();if(!response.ok)throw Error(typeof result.detail==='string'?result.detail:'HTTP '+response.status);return result}
 finally{clearTimeout(timeout)}
}
const IC={
 async refreshAll(){await Promise.all([IC.status(),IC.reliability(),IC.resources()])},
 async status(){icOut('icCoreOut',await icCall('/status'))},
 async goals(){const r=await icCall('/goals');icOut('icGoalOut',r);if(!icText('icGoalId')&&r.goals?.length)ic('icGoalId').value=r.goals[0].id},
 async goalCreate(){const title=icText('icGoalTitle'),criteria=icText('icGoalCriteria').split('\n').map(x=>x.trim()).filter(Boolean);icConfirm('Create a new persistent mission with these exact criteria?');const r=await icCall('/goals',{title,criteria,confirmed:true});ic('icGoalId').value=r.id;icOut('icGoalOut',r)},
 async goalStage(){icConfirm('Change this goal stage? Previous stages must complete in order.');icOut('icGoalOut',await icCall('/goals/stage',{id:icText('icGoalId'),stage:icText('icStage'),state:icText('icStageState'),confirmed:true}))},
 async goalCheck(){const payload={path:icText('icCheckPath'),expected:icText('icCheckExpected')};if(icText('icCheckKind')==='test_receipt')payload.test_passed=window.confirm('Has a test actually passed? Cancel means FALSE, not cancel the operation.');icConfirm('Record the reviewed verification evidence for this goal?');icOut('icCheckOut',await icCall('/goals/check',{id:icText('icGoalId'),criterion:icText('icCheckCriterion'),kind:icText('icCheckKind'),payload,confirmed:true}))},
 async goalValidation(){icOut('icCheckOut',await icCall('/goals/'+encodeURIComponent(icText('icGoalId'))+'/validation'))},
 async council(){const question=icText('icCouncilPrompt'),models=icText('icCouncilModels').split(',').map(x=>x.trim()).filter(Boolean);icOut('icCouncilOut',await icCall('/council',{question,models}))},
 async research(){icOut('icResearchOut',await icCall('/research',{text:icText('icResearchQuestion')}))},
 async voiceCompile(){icOut('icVoiceOut',await icCall('/voice/compile',{text:icText('icVoiceText')}))},
 async macroSave(){const phrase=icText('icMacroPhrase'),steps=icJson('icMacroSteps');icConfirm('Save only the reviewed, restricted macro steps? Macros are NOT executed automatically.');icOut('icVoiceOut',await icCall('/macros',{phrase,steps,confirmed:true}))},
 async macroList(){icOut('icVoiceOut',await icCall('/macros'))},
 async macroMatch(){icOut('icVoiceOut',await icCall('/macros/match',{text:icText('icVoiceText')}))},
 async skillSave(){icConfirm('Save these plain text examples as an interpretable intent-recognition skill? No model training or code execution occurs.');icOut('icSkillOut',await icCall('/skills',{name:icText('icSkillName'),examples:icJson('icSkillExamples'),confirmed:true}))},
 async skillSuggest(){icOut('icSkillOut',await icCall('/skills/suggest',{text:icText('icVoiceText')}))},
 async decisions(){const r=await icCall('/decisions');icOut('icDecisionsOut',r);icOut('icPrivacyOut',r)},
 async fileSearch(){icOut('icFilesOut',await icCall('/files/search',{folder:icText('icFolder'),query:icText('icSearch')}))},
 async suggestions(){icOut('icFilesOut',await icCall('/suggestions',{folder:icText('icFolder')}))},
 async projectProgress(){icOut('icFilesOut',await icCall('/project/progress',{folder:icText('icFolder')}))},
 async browserPreview(){icOut('icBrowserOut',await icCall('/browser/preview',{url:icText('icBrowserUrl'),actions:icJson('icBrowserActions')}))},
 async clipboardCapture(){if(!window.jarvisDesktop?.readClipboard)throw Error('Clipboard access requires the Electron desktop app, not a browser preview.');icConfirm('Read current clipboard content into memory for an opt-in privacy check? Sensitive content is not stored.');const raw=String(await window.jarvisDesktop.readClipboard());const r=await icCall('/clipboard/check',{text:raw});if(r.keep){icClips.unshift({time:new Date().toLocaleString(),text:raw.slice(0,1000)});icClips.splice(20)}icOut('icClipboardOut',{policy:r,kept_count:icClips.length,content_not_sent_to_server_storage:true})},
 async clipboardShow(){icOut('icClipboardOut',icClips.map(c=>({time:c.time,text:c.text})))},
 async clipboardClear(){icClips.length=0;icOut('icClipboardOut','Local clipboard session history cleared.')},
 async schedule(){icConfirm('Save this review-only reminder? It will NOT execute desktop commands.');icOut('icScheduleOut',await icCall('/schedule',{label:icText('icTimerLabel'),kind:'reminder',due:icText('icTimerDue'),confirmed:true}))},
 async due(){icOut('icScheduleOut',await icCall('/schedule/due'))},
 async scheduleAck(){icConfirm('Acknowledge this reminder?');icOut('icScheduleOut',await icCall('/schedule/ack',{id:icText('icTimerId'),confirmed:true}))},
 async windowsPreview(){icOut('icWinOut',await icCall('/windows/preview',{action:icText('icWinAction')}))},
 async faults(){icOut('icFaultOut',await icCall('/faults/review',{text:icText('icFaultText')}))},
 async homePreview(){icOut('icHomeOut',await icCall('/home/preview',{entity_id:icText('icEntity'),action:icText('icHomeAction')}))},
 async homeExecute(){icConfirm('This will send a REAL device command to your LOCAL Home Assistant instance. Are you authorizing this device and action?');icOut('icHomeOut',await icCall('/home/execute',{entity_id:icText('icEntity'),action:icText('icHomeAction'),confirmed:true}))},
 async robotics(){icOut('icRobotOut',await icCall('/robotics/simulate',{program:icJson('icRobotProgram')}))},
 async mobile(){const r=await icCall('/mobile');icOut('icMobileOut',r);icOut('icDevicesOut',r)},
 async devices(){const r=await icCall('/devices');icOut('icDevicesOut',r);icOut('icMobileOut',r)},
 async permissionPreview(){icOut('icSafetyOut',await icCall('/permissions/preview',{actions:icJson('icPermissionsPlan')}))},
 async threatReview(){icOut('icSafetyOut',await icCall('/security/review',{text:icText('icThreatText')}))},
 async memoryExport(){if(!icText('icMemoryPassphrase'))throw Error('Enter your export passphrase.');icConfirm('Encrypt only the selected memory compartment into a local package? Do not lose your passphrase.');const r=await icCall('/memory/export',{compartment:icText('icMemoryCompartment'),passphrase:icText('icMemoryPassphrase'),confirmed:true});ic('icMemoryPath').value=r.path;ic('icMemoryPassphrase').value='';icOut('icMemoryOut',r)},
 async memoryVerify(){const r=await icCall('/memory/verify',{path:icText('icMemoryPath'),passphrase:icText('icMemoryPassphrase')});ic('icMemoryPassphrase').value='';icOut('icMemoryOut',r)},
 async compatibility(){const r=await icCall('/compatibility');icOut('icRealityOut',r);icOut('icHealthOut',r)},
 async reliability(){const r=await icCall('/reliability');icOut('icRealityOut',r);icOut('icHealthOut',r)},
 async resources(){const r=await icCall('/resource-governor');icOut('icRealityOut',r);icOut('icHealthOut',r)},
 async recovery(){icOut('icRecoveryOut',await icCall('/recovery/verify',{path:icText('icRecoveryPath'),expected_sha256:icText('icRecoveryHash')}))},
 async privacy(){icOut('icPrivacyOut',await icCall('/privacy'))},
 toggleEffects(){icAnimation=!icAnimation;icOut('icCoreOut',icAnimation?'Reactor animation enabled':'Reactor animation paused')},
 avatarStyle(){icMode=(icMode+1)%3;ic('icAvatar').dataset.mode=String(icMode)},
 avatarSpeak(){if(!('speechSynthesis' in window))throw Error('Your system has no speech synthesis.');icConfirm('Speak a short JARVIS status through the computer speakers?');speechSynthesis.cancel();const u=new SpeechSynthesisUtterance('Infinity Core online. Mission safeguards enabled.');u.onstart=()=>{ic('icAvatar')?.classList.add('speaking')};const end=()=>{ic('icAvatar')?.classList.remove('speaking')};u.onend=end;u.onerror=end;speechSynthesis.speak(u)}
};
for(const button of document.querySelectorAll('[data-ic-action]'))button.addEventListener('click',async()=>{if(button.disabled)return;const action=button.dataset.icAction;button.disabled=true;const before=button.textContent;button.textContent='PROCESSING…';try{if(typeof IC[action]!=='function')throw Error('Unknown action');await IC[action]()}catch(e){const output=button.closest('.ic-card')?.querySelector('.ic-output')||ic('icCoreOut');if(output)output.textContent='ERROR: '+String(e?.message||e)}finally{button.textContent=before;button.disabled=false}});
for(const button of document.querySelectorAll('[data-ic-nav]'))button.addEventListener('click',()=>icNav(button.dataset.icNav));

// Render-only effects. No automatic microphone/screen access or external requests.
(function animateCore(){const canvas=ic('icReactor');if(!canvas)return;const ctx=canvas.getContext('2d');if(!ctx)return;
 const w=canvas.width,h=canvas.height,cx=w*.50,cy=h*.50;const reduced=window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
 const particles=Array.from({length:105},(_,i)=>({a:i*2.399,r:90+(i%13)*15,phase:i*.49,size:i%5===0?2:1}));let tick=0;
 function draw(){if(!document.body.contains(canvas))return;icVisible=Boolean(document.querySelector('[data-view="infinity-core"].active'));if(icVisible){ctx.clearRect(0,0,w,h);const bg=ctx.createRadialGradient(cx,cy,20,cx,cy,w*.42);bg.addColorStop(0,'#123f65');bg.addColorStop(.4,'#0b1d44');bg.addColorStop(1,'#060d1d');ctx.fillStyle=bg;ctx.fillRect(0,0,w,h);
  ctx.save();ctx.translate(cx,cy);for(let ring=0;ring<8;ring++){const radius=38+ring*17;ctx.beginPath();ctx.ellipse(0,0,radius*(1.04+ring*.02),radius*.66,-.25,0,Math.PI*2);ctx.strokeStyle=`rgba(${ring%2?139:68},${ring%2?169:230},255,${.17+ring*.035})`;ctx.lineWidth=ring%3===0?3:1;ctx.stroke();ctx.save();ctx.rotate((tick*.002*(ring%2?-1:1))+(ring*.41));ctx.strokeStyle='rgba(107,237,255,.65)';ctx.lineWidth=3;ctx.beginPath();ctx.arc(0,0,radius,-.4,1.3);ctx.stroke();ctx.restore()}
  const beam=ctx.createRadialGradient(0,0,5,0,0,78);beam.addColorStop(0,'#dcffff');beam.addColorStop(.28,'#59dcff');beam.addColorStop(1,'rgba(50,155,254,0)');ctx.fillStyle=beam;ctx.beginPath();ctx.arc(0,0,78,0,Math.PI*2);ctx.fill();for(const p of particles){const a=p.a+tick*.001*(p.phase%3-.9);const r=p.r+8*Math.sin(tick*.014+p.phase);ctx.fillStyle=`rgba(101,210,255,${.22+.25*(1+Math.sin(a*4))/2})`;ctx.beginPath();ctx.arc(Math.cos(a)*r*1.3,Math.sin(a)*r*.49,p.size,0,Math.PI*2);ctx.fill()}ctx.restore();
  ctx.font='700 12px ui-monospace, monospace';ctx.fillStyle='#7bddf5';ctx.fillText('INTELLIGENCE / VERIFIED',22,30);ctx.fillStyle='#566f9c';ctx.fillText('J.A.R.V.I.S. — v15.0',w-190,30);if(icAnimation&&!reduced)tick++;}
 requestAnimationFrame(draw)}draw();})();

(function neuronMap(){const canvas=ic('icUniverse');if(!canvas)return;const g=canvas.getContext('2d');if(!g)return;const spots=[{x:.21,y:.24,name:'MISSIONS',view:'infinity-missions'},{x:.69,y:.2,name:'WORKSPACE',view:'infinity-workspace'},{x:.5,y:.53,name:'CORE',view:'infinity-core'},{x:.8,y:.72,name:'DEVICES',view:'infinity-devices'},{x:.24,y:.78,name:'GUARDIAN',view:'infinity-guardian'}];function render(){const w=canvas.width,h=canvas.height;g.clearRect(0,0,w,h);g.fillStyle='#050f20';g.fillRect(0,0,w,h);g.strokeStyle='rgba(78,169,242,.19)';for(let i=0;i<spots.length;i++)for(let j=i+1;j<spots.length;j++){g.beginPath();g.moveTo(spots[i].x*w,spots[i].y*h);g.lineTo(spots[j].x*w,spots[j].y*h);g.stroke()}spots.forEach(p=>{const x=p.x*w,y=p.y*h;const grad=g.createRadialGradient(x,y,1,x,y,28);grad.addColorStop(0,'#e1fbff');grad.addColorStop(.2,'#78eaff');grad.addColorStop(1,'rgba(37,159,255,0)');g.fillStyle=grad;g.beginPath();g.arc(x,y,28,0,Math.PI*2);g.fill();g.fillStyle='#c4ecff';g.font='bold 12px ui-monospace,monospace';g.textAlign='center';g.fillText(p.name,x,y+43)})}render();canvas.addEventListener('click',e=>{const r=canvas.getBoundingClientRect();const x=(e.clientX-r.left)/r.width,y=(e.clientY-r.top)/r.height;let pick=spots.map(p=>({...p,d:Math.hypot(p.x-x,p.y-y)})).sort((a,b)=>a.d-b.d)[0];if(pick.d<.14){ic('icUniverseOut').textContent='Opening '+pick.name;icNav(pick.view)}});canvas.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();icNav('infinity-missions')}})})();

for(const view of ['infinity-core','infinity-missions','infinity-guardian'])document.querySelector(`[data-view-link="${view}"]`)?.addEventListener('click',()=>{if(view==='infinity-core')IC.status().catch(()=>{});if(view==='infinity-missions')IC.goals().catch(()=>{});if(view==='infinity-guardian')IC.reliability().catch(()=>{})});
