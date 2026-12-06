/* OMEGA PRIME v9 — local-first cockpit. No untrusted HTML insertion or surprise execution. */
const pr=id=>document.getElementById(id);
const PR_API='http://127.0.0.1:8010/nexus/prime';
let primeReleaseToken='',primeSpeak=false,primeVoiceLevel=0;
let primeMotion=localStorage.getItem('jarvis_prime_motion')!=='off'&&!matchMedia('(prefers-reduced-motion: reduce)').matches;
const primeToast=s=>{const t=pr('toast');if(!t)return;t.textContent='OMEGA PRIME / '+String(s).slice(0,240);t.classList.add('show');setTimeout(()=>t.classList.remove('show'),4700);};
const primeText=id=>String(pr(id)?.value||'').trim();
const primeShow=(id,data)=>{if(pr(id))pr(id).textContent=typeof data==='string'?data:JSON.stringify(data,null,2);};
const primeYes=s=>window.confirm('JARVIS OMEGA PRIME / LOCAL DESKTOP REVIEW\n\n'+s+'\n\nContinue?');
const primeJSON=id=>{try{return JSON.parse(primeText(id))}catch{throw Error('Enter valid JSON in '+id)}};
const primeNav=name=>document.querySelector(`[data-view-link="${name}"]`)?.click();
async function primeAPI(path,method='GET',body){
 const controller=new AbortController(),timeout=setTimeout(()=>controller.abort(),90000);
 try{
  const response=await fetch(PR_API+path,{method,headers:{'Content-Type':'application/json'},body:body===undefined?undefined:JSON.stringify(body),signal:controller.signal});
  const json=await response.json().catch(()=>({detail:'Backend returned invalid JSON.'}));
  if(!response.ok)throw Error(typeof json.detail==='string'?json.detail:`Request failed: HTTP ${response.status}`);
  return json;
 }finally{clearTimeout(timeout)}
}
function primeRow(root,title,subtitle,buttons=[]){const div=document.createElement('div');div.className='cx-item';const text=document.createElement('div'),head=document.createElement('strong'),desc=document.createElement('span');head.textContent=title;desc.textContent=subtitle;text.append(head,desc);div.append(text);for(const [label,action] of buttons){const b=document.createElement('button');b.textContent=label;b.addEventListener('click',action);div.append(b)}root.append(div);return div}
const PRIME={
 async system(){const d=await primeAPI('/status');primeShow('primeHealthOut',d);primeShow('primeQualityOut',d);pr('primeEngineStatus').textContent='ONLINE';},
 async goalDraft(){primeShow('primeGoalOut','Consulting local Ollama. The draft will not be executed automatically...');primeShow('primeGoalOut',await primeAPI('/models/goal-draft','POST',{goal:primeText('primeGoalTitle')}));},
 async goalCreate(){const steps=primeJSON('primeGoalSteps');const d=await primeAPI('/goals','POST',{title:primeText('primeGoalTitle'),acceptance:primeText('primeAcceptance'),milestones:steps});primeShow('primeGoalOut',d);pr('primeVerifyGoal').value=d.goal.id;await PRIME.goalRefresh();},
 async goalRefresh(){const root=pr('primeGoals');root.replaceChildren();const data=await primeAPI('/goals');for(const g of data.items){primeRow(root,g.title,g.status+' / '+g.id.slice(0,12),[['DETAILS',async()=>{const d=await primeAPI('/goals/'+encodeURIComponent(g.id));primeShow('primeGoalOut',d);pr('primeVerifyGoal').value=g.id;const m=d.milestones.find(x=>x.status!=='verified');if(m)pr('primeVerifyMilestone').value=m.id;}]])}if(!data.items.length)primeRow(root,'No goals yet','Create a mission above.');},
 async verify(){if(!primeYes('Verify this milestone using real file evidence or a recorded passing test?'))return;const kind=primeText('primeVerifyKind'),value=primeText('primeVerifyValue');const evidence=kind==='test_result'?{kind,test_id:value}:{kind,file:value,sha256:primeText('primeVerifyHash')};primeShow('primeVerifyOut',await primeAPI('/goals/'+encodeURIComponent(primeText('primeVerifyGoal'))+'/milestones/'+encodeURIComponent(primeText('primeVerifyMilestone'))+'/verify','POST',{confirmed:true,evidence}));await PRIME.goalRefresh();},
 async dependencies(){primeShow('primeGraphOut',await primeAPI('/goals/dependencies/preview','POST',{steps:primeJSON('primeGraph')}));},
 async debate(){primeShow('primeDebateOut','Consulting the selected locally installed models...');const models=primeText('primeDebateModels').split(',').map(x=>x.trim()).filter(Boolean);primeShow('primeDebateOut',await primeAPI('/models/debate','POST',{question:primeText('primeDebatePrompt'),models}));},
 async memories(){primeShow('primeMemoryOut',await primeAPI('/memory/review'));},
 async pulse(){primeShow('primeProjectOut',await primeAPI('/projects/pulse','POST',{folder:primeText('primeProjectFolder')}));},
 async tests(){primeShow('primeProjectOut',await primeAPI('/projects/tests','POST',{folder:primeText('primeProjectFolder')}));},
 async doctor(){primeShow('primeProjectOut',await primeAPI('/projects/doctor','POST',{folder:primeText('primeProjectFolder')}));},
 async git(){primeShow('primeProjectOut',await primeAPI('/projects/git-recovery','POST',{folder:primeText('primeProjectFolder')}));},
 async workflow(){primeShow('primeWorkflowOut',await primeAPI('/workflows/preview','POST',{nodes:primeJSON('primeWorkflowSteps')}));},
 async visual(){if(!primeYes('Read two selected local screenshots to compute a pixel difference?'))return;primeShow('primeVisualOut',await primeAPI('/visual/compare','POST',{first:primeText('primeImgOne'),second:primeText('primeImgTwo'),confirmed:true}));},
 async apiPreview(){primeShow('primeApiOut',await primeAPI('/integrations/preview','POST',{name:primeText('primeApiName'),url:primeText('primeApiUrl')}));},
 async apiSave(){if(!primeYes('Register this validated public HTTPS host? No credentials will be saved.'))return;primeShow('primeApiOut',await primeAPI('/integrations','POST',{name:primeText('primeApiName'),url:primeText('primeApiUrl'),confirmed:true}));},
 async isolate(){primeShow('primeIsolateOut',await primeAPI('/tests/isolated-preview','POST',{language:primeText('primeCodeLanguage'),code:primeText('primeCodeInput')}));},
 async releasePreview(){primeReleaseToken='';const d=await primeAPI('/releases/preview','POST',{name:primeText('primeReleaseName'),folder:primeText('primeProjectFolder')});primeReleaseToken=d.token;primeShow('primeReleaseOut',d);},
 async releaseBuild(){if(!primeReleaseToken)throw Error('Preview the release first.');if(!primeYes('Build the reviewed source ZIP in your project folder, including a SHA-256 manifest?'))return;primeShow('primeReleaseOut',await primeAPI('/releases/build','POST',{token:primeReleaseToken,confirmed:true}));primeReleaseToken='';},
 async evidence(){primeShow('primeEvidenceOut',await primeAPI('/evidence','POST',{path:primeText('primeEvidenceFile'),sha256:primeText('primeEvidenceHash')}));},
 async policies(){primeShow('primePolicyOut',await primeAPI('/policies'));},
 async policySet(){if(!primeYes('Change a local tool permission rule? This may affect how v9 tools work.'))return;primeShow('primePolicyOut',await primeAPI('/policies','POST',{tool:primeText('primePolicyTool'),mode:primeText('primePolicyMode'),confirmed:true}));},
 async budget(){primeShow('primeBudgetOut',await primeAPI('/budgets'));},
 async budgetSave(){if(!primeYes('Change the local session budget?'))return;primeShow('primeBudgetOut',await primeAPI('/budgets','POST',{category:primeText('primeBudgetKind'),max_units:Number(primeText('primeBudgetLimit')),confirmed:true}));},
 async budgetReset(){if(!primeYes('Reset the spent count for this budget?'))return;primeShow('primeBudgetOut',await primeAPI('/budgets/reset','POST',{category:primeText('primeBudgetKind'),confirmed:true}));},
 async resources(){primeShow('primeBudgetOut',await primeAPI('/resources'));},
 async incidentCreate(){const d=await primeAPI('/incidents','POST',{kind:primeText('primeIncidentKind'),summary:primeText('primeIncidentText')});primeShow('primeIncidentOut',d);await PRIME.incidents();},
 async incidents(){const root=pr('primeIncidents');root.replaceChildren();const d=await primeAPI('/incidents');for(const i of d.items){primeRow(root,i.kind.toUpperCase()+' / '+i.status,i.summary,[...(i.status==='open'?[['RESOLVE',async()=>{if(!primeYes('Mark this incident as resolved?'))return;await primeAPI('/incidents/'+encodeURIComponent(i.id)+'/resolve','POST',{confirmed:true});await PRIME.incidents()}]]:[])])}if(!d.items.length)primeRow(root,'No incidents recorded','Create a report to start incident tracking.');},
 async secretStatus(){primeShow('primeSecretOut',await primeAPI('/secrets/status'));},
 async secretSave(){if(!primeYes('Store this secret only in an available secure OS credential vault? No plaintext fallback.'))return;try{primeShow('primeSecretOut',await primeAPI('/secrets','POST',{name:primeText('primeSecretName'),value:pr('primeSecretValue').value,confirmed:true}));}finally{pr('primeSecretValue').value='';}},
 async secretDelete(){if(!primeYes('Permanently delete this selected secret from the OS credential manager?'))return;primeShow('primeSecretOut',await primeAPI('/secrets/'+encodeURIComponent(primeText('primeSecretName')),'DELETE',{confirmed:true}));},
 async quality(){primeShow('primeQualityOut',await primeAPI('/quality'));},
 async timeline(){const root=pr('primeTimeline');root.replaceChildren();const d=await primeAPI('/timeline');for(const e of d.events.slice(0,50))primeRow(root,e.action+' / '+e.outcome,e.at);if(!d.events.length)primeRow(root,'No recorded v9 actions','This timeline contains metadata only.');},
 async sessionSave(){if(!window.jarvisDesktop?.saveCosmosSession)throw Error('Requires Electron desktop.');const view=document.querySelector('.view.active')?.dataset.view||'prime';primeShow('primeDesktopOut',await window.jarvisDesktop.saveCosmosSession({view}));},
 async fullScreen(){if(!window.jarvisDesktop?.primeFullScreen)throw Error('Launch the Electron desktop application.');if(!primeYes('Toggle fullscreen for the JARVIS main window?'))return;primeShow('primeDesktopOut',await window.jarvisDesktop.primeFullScreen());},
 async monitor(){if(!window.jarvisDesktop?.primeMonitorLayout)throw Error('Launch Electron on a multi-monitor desktop.');if(!primeYes('Move only the JARVIS window to the next connected display?'))return;primeShow('primeDesktopOut',await window.jarvisDesktop.primeMonitorLayout());},
 async overlay(){if(!window.jarvisDesktop?.toggleOverlay)throw Error('Launch Electron to enable the floating HUD.');primeShow('primeDesktopOut',{ok:true,opened:await window.jarvisDesktop.toggleOverlay()});},
 motion(){primeMotion=!primeMotion;document.body.classList.toggle('prime-motion-off',!primeMotion);localStorage.setItem('jarvis_prime_motion',primeMotion?'on':'off');primeToast(primeMotion?'Cinematic effects enabled':'Reduced motion mode enabled');},
 energy(){const current=localStorage.getItem('jarvis_prime_energy')==='on';localStorage.setItem('jarvis_prime_energy',current?'off':'on');document.body.classList.toggle('prime-motion-off',!current);primeMotion=current;primeToast(current?'Energy saving disabled':'Energy saving enabled: decorative motion reduced');},
 speak(){if(!('speechSynthesis' in window))throw Error('System speech synthesis unavailable.');if(!primeYes('Speak a short JARVIS status greeting aloud?'))return;speechSynthesis.cancel();const utterance=new SpeechSynthesisUtterance('Omega Prime online. Goal intelligence and safety protocols are ready.');utterance.rate=.93;utterance.onstart=()=>{primeSpeak=true;pr('primeAvatarStatus').textContent='VOICE ACTIVE';pr('primeReactorLabel').textContent='SPEAKING'};utterance.onend=()=>PRIME.silence();utterance.onerror=()=>PRIME.silence();speechSynthesis.speak(utterance);},
 silence(){window.speechSynthesis?.cancel?.();primeSpeak=false;pr('primeAvatarStatus').textContent='SYSTEM IDLE';pr('primeReactorLabel').textContent='CORE / STANDBY';}
};
for(const button of document.querySelectorAll('[data-prime-nav]'))button.addEventListener('click',()=>primeNav(button.dataset.primeNav));
for(const button of document.querySelectorAll('[data-prime-action]'))button.addEventListener('click',async()=>{
 const action=button.dataset.primeAction,fn=PRIME[action];if(typeof fn!=='function')return;
 button.disabled=true;const text=button.textContent;button.textContent='PROCESSING…';
 try{await fn()}catch(e){primeToast(e?.message||'Unknown error');const output={goalDraft:'primeGoalOut',goalCreate:'primeGoalOut',debate:'primeDebateOut',releaseBuild:'primeReleaseOut',releasePreview:'primeReleaseOut',tests:'primeProjectOut',visual:'primeVisualOut',fullScreen:'primeDesktopOut',monitor:'primeDesktopOut'}[action];if(output)primeShow(output,'Error: '+e.message)}finally{button.disabled=false;button.textContent=text}
});
for(const [view,action] of [['prime','system'],['prime-brain','goalRefresh'],['prime-guardian','policies']]){
 document.querySelector(`[data-view-link="${view}"]`)?.addEventListener('click',()=>PRIME[action]().catch(()=>{}));
}
document.addEventListener('jarvis-audio-level',e=>{primeVoiceLevel=Math.min(1,Math.max(0,Number(e.detail)||0))});
const observed=pr('voiceStatus');if(observed)new MutationObserver(()=>{const s=observed.textContent.toLowerCase();primeSpeak=s.includes('speaking');if(pr('primeAvatarStatus'))pr('primeAvatarStatus').textContent=primeSpeak?'VOICE ACTIVE':s.includes('listen')?'LISTENING':'SYSTEM IDLE';}).observe(observed,{characterData:true,childList:true,subtree:true});
// Local-only 2D procedural avatar and reactor visuals; never transmit pixels or motion metadata.
const pCanvas=pr('primeReactor'),pCtx=pCanvas?.getContext('2d');const pNodes=pr('primeUniverse'),pNc=pNodes?.getContext('2d');
const pStars=Array.from({length:230},(_,i)=>({a:i*2.3999632,r:102+(i*31%170),p:.1+(i%11)*.08}));
const pUniverseNodes=[['MISSIONS','prime-brain',.45,.45],['ENGINEERING','prime-engineering',.75,.29],['GUARDIAN','prime-guardian',.75,.71],['COSMOS','cosmos',.23,.3],['QUANTUM','quantum',.22,.75],['AI CHAT','chat',.49,.78],['NEURAL VAULT','security',.58,.17],['AUTOMATION','automation',.83,.51]];
let pPositions=[],pFrame=0;
function drawReactor(ms){if(!pCtx)return;const ctx=pCtx,w=pCanvas.width,h=pCanvas.height,x=w/2,y=h/2,move=primeMotion&&localStorage.getItem('jarvis_prime_energy')!=='on',t=move?ms*.00039:0;
 ctx.clearRect(0,0,w,h);ctx.save();ctx.translate(x,y);let level=Math.min(.6,primeVoiceLevel*.35+(primeSpeak?.2:0));
 for(let i=0;i<9;i++){const r=92+i*17;ctx.save();ctx.rotate(t*(i%2?1:-1)*(1+i*.08));ctx.beginPath();ctx.strokeStyle=`rgba(${i%3?'50,217,255':'142,120,255'},${.13+i*.022+level*.35})`;ctx.lineWidth=i%3===0?3:1.3;ctx.setLineDash([16+i*4,7,3,12]);ctx.arc(0,0,r,0,Math.PI*2);ctx.stroke();ctx.restore()}
 ctx.setLineDash([]);ctx.strokeStyle='#82ecff99';ctx.lineWidth=3;ctx.beginPath();ctx.arc(0,0,91+level*22,0,Math.PI*2);ctx.stroke();
 for(let i=0;i<5;i++){let r=135+i*35,a=t*(i%2?-1:1)*.7;ctx.strokeStyle='rgba(75,202,238,.13)';ctx.beginPath();ctx.arc(0,0,r,a,a+Math.PI*.95);ctx.stroke()}
 for(const star of pStars){const a=star.a+t*star.p,rr=star.r+Math.sin(a*2)*8;ctx.fillStyle=`rgba(110,231,255,${.15+star.p*.65})`;ctx.beginPath();ctx.arc(Math.cos(a)*rr,Math.sin(a)*rr*.84,star.p*2.3,0,7);ctx.fill()}
 for(let i=0;i<48;i++){const a=i*Math.PI*2/48+t*.4;let lo=70+level*30,hi=lo+11+Math.sin(i*12.27+t*5)*6+level*45;ctx.strokeStyle='#2ee1feac';ctx.lineWidth=1.5;ctx.beginPath();ctx.moveTo(Math.cos(a)*lo,Math.sin(a)*lo);ctx.lineTo(Math.cos(a)*hi,Math.sin(a)*hi);ctx.stroke()}
 ctx.shadowColor='#2bcaff';ctx.shadowBlur=33;const grad=ctx.createRadialGradient(0,0,2,0,0,76);grad.addColorStop(0,'#154f7290');grad.addColorStop(.7,'#06254344');grad.addColorStop(1,'#0a253200');ctx.fillStyle=grad;ctx.beginPath();ctx.arc(0,0,76,0,7);ctx.fill();ctx.restore();
 pr('primeReactorLabel').textContent=primeSpeak?'CORE / VOICE SYNTHESIS':primeVoiceLevel>.1?'CORE / AUDIO INPUT':'CORE / STANDBY';
 pr('prime-avatar-card')?.classList?.toggle('prime-speaking',primeSpeak);
 document.querySelector('.prime-avatar-card')?.classList.toggle('prime-speaking',primeSpeak);
}
function drawUniverse(ms){if(!pNc)return;const ctx=pNc,w=pNodes.width,h=pNodes.height,t=primeMotion?ms*.00026:0;
 ctx.clearRect(0,0,w,h);const bg=ctx.createRadialGradient(w*.46,h*.49,10,w*.46,h*.49,w*.65);bg.addColorStop(0,'#183e68');bg.addColorStop(1,'#040d1c');ctx.fillStyle=bg;ctx.fillRect(0,0,w,h);
 for(let i=0;i<100;i++){ctx.fillStyle=`rgba(174,228,255,${.08+(i%7)*.06})`;ctx.fillRect((i*83)%w,((i*149)+t*15)%h,1+(i%3)/2,1+(i%3)/2)}
 const points=pUniverseNodes.map(([title,view,a,b],i)=>({title,view,x:w*(a+Math.sin(t+i*1.6)*.016),y:h*(b+Math.cos(t+i*2.1)*.022),radius:i===0?25:14}));
 for(let i=0;i<points.length;i++)for(let j=i+1;j<points.length;j++){if(Math.hypot(points[i].x-points[j].x,points[i].y-points[j].y)>430)continue;ctx.beginPath();ctx.moveTo(points[i].x,points[i].y);ctx.lineTo(points[j].x,points[j].y);ctx.strokeStyle='#58b4f033';ctx.lineWidth=1.3;ctx.stroke()}
 for(const pt of points){ctx.shadowBlur=18;ctx.shadowColor='#5ddaff';ctx.strokeStyle='#83eaff';ctx.fillStyle=pt.title==='MISSIONS'?'#35c8e9b9':'#196eada9';ctx.lineWidth=2;ctx.beginPath();ctx.arc(pt.x,pt.y,pt.radius,0,7);ctx.fill();ctx.stroke();ctx.shadowBlur=0;ctx.fillStyle='#dcf9ff';ctx.font='bold 13px Rajdhani, sans-serif';ctx.textAlign='center';ctx.fillText(pt.title,pt.x,pt.y+pt.radius+19)}pPositions=points;
}
pNodes?.addEventListener('click',e=>{const b=pNodes.getBoundingClientRect(),x=(e.clientX-b.left)*pNodes.width/b.width,y=(e.clientY-b.top)*pNodes.height/b.height;const p=pPositions.find(a=>Math.hypot(a.x-x,a.y-y)<a.radius+18);if(p)primeNav(p.view)});
pNodes?.addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();primeNav('prime-brain')}else if(e.key==='ArrowRight'){e.preventDefault();primeNav('prime-engineering')}});
function primeRender(ms){requestAnimationFrame(primeRender);if(document.hidden||ms-pFrame<(primeMotion?35:550))return;pFrame=ms;if(document.querySelector('.view.active')?.dataset.view==='prime'){drawReactor(ms);drawUniverse(ms)}}requestAnimationFrame(primeRender);
