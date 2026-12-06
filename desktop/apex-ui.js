/* APEX v11 — real read-only diagnostics, explicit approvals, and procedural HUD. */
const ax=id=>document.getElementById(id);
const axText=id=>String(ax(id)?.value??'').trim();
const AXURL='http://127.0.0.1:8010/nexus/apex';
const axGo=view=>document.querySelector(`[data-view-link="${view}"]`)?.click();
const axShow=(id,obj)=>{const el=ax(id);if(el)el.textContent=typeof obj==='string'?obj:JSON.stringify(obj,null,2);};
const axToast=msg=>{const el=ax('toast');if(el){el.textContent='APEX / '+String(msg).slice(0,250);el.classList.add('show');setTimeout(()=>el.classList.remove('show'),4400);}};
const axApproval=message=>window.confirm('J.A.R.V.I.S. APEX / EXPLICIT LOCAL APPROVAL\n\n'+message+'\n\nContinue?');
const axJSON=id=>{try{return JSON.parse(axText(id));}catch{throw Error(`Invalid JSON in ${id}`);}};
async function axAPI(route,method='GET',payload){const controller=new AbortController();const timer=setTimeout(()=>controller.abort(),18000);try{const response=await fetch(AXURL+route,{method,headers:{'Content-Type':'application/json'},body:payload===undefined?undefined:JSON.stringify(payload),signal:controller.signal});const data=await response.json().catch(()=>({detail:'Invalid backend JSON'}));if(!response.ok)throw Error(typeof data.detail==='string'?data.detail:`HTTP ${response.status}`);return data;}finally{clearTimeout(timer);}}
const axPost=(route,data)=>axAPI(route,'POST',data);
let axMotion=!matchMedia('(prefers-reduced-motion: reduce)').matches&&localStorage.getItem('jarvis_apex_motion')!=='off';
let axSpeak=false,axLevel=0,axLast=0,axNodes=[];
const axViews=[['APEX CORE','apex'],['MISSION LAB','apex-missions'],['ENGINEERING','apex-engineering'],['VISION 360','apex-vision'],['REALITY GUARD','apex-guardian'],['VOICE','dashboard'],['NEURAL VAULT','security'],['TITAN','titan']];
const APEX={
 async reality(){const data=await axAPI('/reality');drawHealth('apexHealthTiles',data.features);drawHealth('apexRealityFull',data.features);const el=ax('apexHealthTimestamp');if(el)el.textContent='LOCAL CHECK '+new Date().toLocaleTimeString();axShow('apexFirstRunResult',{environment:data.environment,status_semantics:data.status_semantics});return data;},
 async firstRun(){axShow('apexFirstRunResult',await axAPI('/health/first-run'));},
 async previewMission(){axShow('apexMissionResult',await axPost('/missions/preview',{goal:axText('apexGoal'),criteria:axText('apexCriteria')}));},
 async saveMission(){const plan=await axPost('/missions/preview',{goal:axText('apexGoal'),criteria:axText('apexCriteria')});if(!axApproval(`Save this local mission?\n\n${plan.stages.map(s=>s.id+'. '+s.title).join('\n')}\nNo actions will execute.`))return;axShow('apexMissionResult',await axPost('/missions',{goal:plan.goal,criteria:plan.criteria,stages:plan.stages,confirmed:true}));},
 async listMissions(){axShow('apexMissionResult',await axAPI('/missions'));},
 async correction(){axShow('apexCorrectionResult',await axPost('/missions/correction',{expected:axText('apexExpected'),observed:axText('apexObserved'),error:axText('apexError')}));},
 async dependencies(){axShow('apexDependencyResult',await axPost('/tasks/dependencies',{steps:axJSON('apexDependencies')}));},
 async compile(){axShow('apexWorkflowResult',await axPost('/workflows/compile',{text:axText('apexWorkflowText')}));},
 async structure(){axShow('apexWorkflowResult',await axPost('/voice/structure',{text:axText('apexWorkflowText')}));},
 async context(){axShow('apexKnowledgeResult',await axPost('/workspace/context',{folder:axText('apexFolder')}));},
 async fusion(){axShow('apexKnowledgeResult',await axPost('/workspace/fusion',{folder:axText('apexFolder'),query:axText('apexQuestion')}));},
 async architecture(){axShow('apexArchitectureResult',await axPost('/workspace/architecture',{folder:axText('apexEngineeringFolder')}));},
 async scan(){axShow('apexArchitectureResult',await axPost('/workspace/scan',{folder:axText('apexEngineeringFolder')}));},
 async impact(){axShow('apexImpactResult',await axPost('/workspace/impact',{folder:axText('apexEngineeringFolder'),changed:axText('apexChangedFile')}));},
 async migration(){axShow('apexMigrationResult',await axPost('/workspace/migration',{folder:axText('apexEngineeringFolder'),target:axText('apexMigrationTarget')}));},
 async readiness(){axShow('apexReadinessResult',await axPost('/releases/readiness',{folder:axText('apexEngineeringFolder')}));},
 async dryRun(){axShow('apexDryRunResult',await axPost('/actions/dry-run',{path:axText('apexPatchPath'),replacement:axText('apexReplacement')}));},
 async meeting(){axShow('apexMeetingResult',await axPost('/meetings/search',{folder:axText('apexMeetingFile'),query:axText('apexMeetingQuery')}));},
 async watch(){if(!axApproval('Register a local file-change watcher for the chosen folder? The watcher only observes selected file metadata.'))return;axShow('apexWatcherResult',await axPost('/watch/register',{folder:axText('apexEngineeringFolder')}));},
 async objects(){if(!axApproval('Allow one selected local image to be analyzed by your installed local Ollama vision model? Do not include sensitive photos.'))return;axShow('apexObjectResult',await axPost('/vision/objects',{path:axText('apexObjectPath'),model:axText('apexObjectModel'),prompt:axText('apexObjectPrompt'),confirmed:true}));},
 async compareFrames(){if(!axApproval('Read the two selected local images for pixel difference analysis? No webcam is activated.'))return;axShow('apexImageResult',await axPost('/vision/frames',{first:axText('apexImageA'),second:axText('apexImageB'),confirmed:true}));},
 async repairAdvice(){if(!axApproval('Inspect two saved screenshots and display non-destructive CSS inspection guidance?'))return;axShow('apexImageResult',await axPost('/vision/ui-repair',{first:axText('apexImageA'),second:axText('apexImageB'),confirmed:true}));},
 async devices(){axShow('apexDevicesResult',await axAPI('/devices'));},
 async revokeDevices(){if(!axApproval('Stop the JARVIS LAN phone bridge and revoke all current pairing tokens?'))return;axShow('apexDevicesResult',await axPost('/devices/revoke-all',{confirmed:true}));},
 async integrity(){axShow('apexIntegrityResult',await axPost('/models/integrity',{path:axText('apexModelPath'),expected:axText('apexExpectedHash')}));},
 async compatibility(){axShow('apexCompatibilityResult',await axPost('/updates/compatibility',{before:axJSON('apexSettingsOld'),after:axJSON('apexSettingsNew')}));},
 async faults(){axShow('apexFaultResult',await axPost('/incidents/isolate',{text:axText('apexLogs')}));},
 motionToggle(){axMotion=!axMotion;localStorage.setItem('jarvis_apex_motion',axMotion?'on':'off');axShow('apexMotionResult',{ok:true,motion_enabled:axMotion,reduced_motion:matchMedia('(prefers-reduced-motion: reduce)').matches});},
 async greet(){if(!('speechSynthesis'in window))throw Error('OS speech synthesis not available.');if(!axApproval('Speak one short greeting using the operating-system voice?'))return;window.speechSynthesis.cancel();const u=new SpeechSynthesisUtterance('JARVIS APEX online. Reality checks and mission intelligence are ready.');u.rate=.96;u.onstart=()=>{axSpeak=true;document.querySelector('.apex-face')?.classList.add('speaking');};u.onend=()=>APEX.stopVoice();u.onerror=()=>APEX.stopVoice();window.speechSynthesis.speak(u);},
 stopVoice(){window.speechSynthesis?.cancel?.();axSpeak=false;document.querySelector('.apex-face')?.classList.remove('speaking');}
};
function drawHealth(where,items){const host=ax(where);if(!host)return;host.replaceChildren();for(const item of items){const row=document.createElement('div');row.className='apex-health';const description=document.createElement('div');const title=document.createElement('strong');title.textContent=item.name;const small=document.createElement('small');small.textContent=item.detail;description.append(title,small);const tag=document.createElement('span');tag.className='apex-chip '+item.status;tag.textContent=({verified_by_static_checks:'STATIC CHECK',available_not_live_tested:'NEEDS LIVE TEST',dependency_missing:'DEPENDENCY MISSING',untested:'UNTESTED'})[item.status]||item.status;row.append(description,tag);host.append(row);}}
for(const btn of document.querySelectorAll('[data-apex-nav]'))btn.addEventListener('click',()=>axGo(btn.dataset.apexNav));
for(const btn of document.querySelectorAll('[data-apex-action]'))btn.addEventListener('click',async()=>{const fn=APEX[btn.dataset.apexAction];if(typeof fn!=='function')return;btn.disabled=true;const text=btn.textContent;btn.textContent='WORKING…';try{await fn();}catch(err){axToast(err?.message||'Request failed.')}finally{btn.disabled=false;btn.textContent=text;}});
for(const btn of document.querySelectorAll('[data-apex-mode]'))btn.addEventListener('click',()=>{const mode=btn.dataset.apexMode;for(const name of ['coding','research','meeting','monitor'])document.body.classList.toggle('apex-'+name,name===mode);localStorage.setItem('jarvis_apex_cockpit',mode);axToast(`${mode.toUpperCase()} cockpit layout`);});
const lastMode=localStorage.getItem('jarvis_apex_cockpit');if(['coding','research','meeting','monitor'].includes(lastMode))document.body.classList.add('apex-'+lastMode);
document.querySelector('[data-view-link="apex"]')?.addEventListener('click',()=>APEX.reality().catch(e=>axToast(e.message)));
document.querySelector('[data-view-link="apex-guardian"]')?.addEventListener('click',()=>APEX.reality().catch(e=>axToast(e.message)));
document.addEventListener('jarvis-audio-level',e=>{axLevel=Math.min(1,Math.max(0,Number(e.detail)||0));});
const voiceLine=ax('voiceStatus');if(voiceLine)new MutationObserver(()=>{const x=voiceLine.textContent.toLowerCase();axSpeak=x.includes('speaking');}).observe(voiceLine,{subtree:true,childList:true,characterData:true});
const reactor=ax('apexReactor');const rctx=reactor?.getContext('2d');const galaxy=ax('apexGalaxy');const gctx=galaxy?.getContext('2d');
const stars=Array.from({length:90},(_,i)=>({x:((i*67.323)%740),y:((i*43.83)%440),r:0.4+(i%4)*.22}));
function drawReactor(t){if(!rctx)return;const w=reactor.width,h=reactor.height,cx=w/2,cy=h/2,scale=Math.min(w,h)*.30,animated=axMotion?t*.0007:0,energy=axSpeak?.9:axLevel*.75;rctx.clearRect(0,0,w,h);const glow=rctx.createRadialGradient(cx,cy,2,cx,cy,scale*1.8);glow.addColorStop(0,'#0a67865e');glow.addColorStop(.6,'#083c6542');glow.addColorStop(1,'#020d1800');rctx.fillStyle=glow;rctx.fillRect(0,0,w,h);
for(let i=0;i<6;i++){const radius=scale*(.46+i*.17),start=animated*(i%2?1:-1)+(i*.8);rctx.lineWidth=i===2?5:1.5;rctx.strokeStyle=i===2?'#75eeffcc':'#28bbee99';rctx.shadowBlur=i===2?13:4;rctx.shadowColor='#23deff';rctx.beginPath();rctx.arc(cx,cy,radius,start,start+(i%3===0?4.4:5.65));rctx.stroke();}rctx.shadowBlur=0;
for(let k=0;k<48;k++){const ang=k*Math.PI*2/48+animated*.2,inner=scale*1.15,outer=inner+(k%4===0?12:5);rctx.strokeStyle='#73deff88';rctx.beginPath();rctx.moveTo(cx+Math.cos(ang)*inner,cy+Math.sin(ang)*inner);rctx.lineTo(cx+Math.cos(ang)*outer,cy+Math.sin(ang)*outer);rctx.stroke();}
for(let i=0;i<stars.length;i++){const star=stars[i],a=animated*(.3+(i%7)*.08);rctx.fillStyle=i%3===0?'#66e6ff88':'#d2f7ff44';rctx.beginPath();rctx.arc(star.x+Math.sin(a+i)*2,star.y+Math.cos(a+i)*2,star.r+(energy*.3),0,Math.PI*2);rctx.fill();}}
function drawGalaxy(t){if(!gctx)return;const w=galaxy.width,h=galaxy.height,rot=axMotion?t*.00012:0;gctx.clearRect(0,0,w,h);gctx.fillStyle='#061626';gctx.fillRect(0,0,w,h);for(let i=0;i<50;i++){const x=(i*107.6)%w,y=(i*47.7)%h;gctx.fillStyle='#7ae3ff40';gctx.fillRect(x,y,1.5,1.5);}const cx=w/2,cy=h/2,r=Math.min(w,h)*.34;axNodes=axViews.map((entry,i)=>{const a=(i/axViews.length)*Math.PI*2+rot;return {name:entry[0],view:entry[1],x:cx+Math.cos(a)*r*1.24,y:cy+Math.sin(a)*r*.72};});gctx.strokeStyle='#39c5ff3e';gctx.lineWidth=1;for(const p of axNodes){gctx.beginPath();gctx.moveTo(cx,cy);gctx.lineTo(p.x,p.y);gctx.stroke();}gctx.beginPath();gctx.ellipse(cx,cy,r*1.3,r*.76,0,0,2*Math.PI);gctx.stroke();gctx.fillStyle='#2bbfef';gctx.beginPath();gctx.arc(cx,cy,14,0,Math.PI*2);gctx.fill();for(const p of axNodes){gctx.shadowColor='#32c9ef';gctx.shadowBlur=12;gctx.beginPath();gctx.fillStyle='#1e9ac6';gctx.arc(p.x,p.y,8,0,Math.PI*2);gctx.fill();gctx.shadowBlur=0;gctx.fillStyle='#c8f4ff';gctx.textAlign='center';gctx.font='bold 11px Segoe UI';gctx.fillText(p.name,p.x,p.y+25);}}
function selectGalaxy(e){const box=galaxy.getBoundingClientRect();const x=(e.clientX-box.left)*galaxy.width/box.width,y=(e.clientY-box.top)*galaxy.height/box.height;const found=axNodes.find(n=>Math.hypot(n.x-x,n.y-y)<28);if(found){ax('apexGalaxyCaption').textContent=found.name+' — OPEN MODULE';axGo(found.view);}}
galaxy?.addEventListener('click',selectGalaxy);
galaxy?.addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();axGo('apex-missions');}});
function tick(ms){requestAnimationFrame(tick);if(document.hidden||ms-axLast<(axMotion?36:550))return;axLast=ms;if(document.querySelector('.view.active')?.dataset.view==='apex'){drawReactor(ms);drawGalaxy(ms);}const status=ax('apexReactorState');if(status)status.textContent=axSpeak?'SPEAKING / OS SYNTHESIS':axLevel>.2?'VOICE LEVEL DETECTED':'CORE READY / VISUALIZATION';}
requestAnimationFrame(tick);
