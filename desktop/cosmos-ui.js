/* COSMOS v8 UI — no HTML injection: service results use textContent only. */
const cx=(id)=>document.getElementById(id);
const CX_BASE='http://127.0.0.1:8010/nexus/cosmos';
let cxPatchToken='',cxArtifactToken='',cxDesignToken='',cxToolToken='',cxAudio=0,cxSpeech=false,cxUniverseShift=0;
const cxMotion=localStorage.getItem('jarvis_cosmos_motion')!=='off' && !window.matchMedia('(prefers-reduced-motion: reduce)').matches;
let cxAnim=cxMotion;
async function cxAPI(path, method='GET', body=undefined){
 const controller=new AbortController(),timeout=setTimeout(()=>controller.abort(),105000);
 try{
  const response=await fetch(CX_BASE+path,{method,headers:{'Content-Type':'application/json'},body:body===undefined?undefined:JSON.stringify(body),signal:controller.signal});
  const json=await response.json().catch(()=>({detail:'Non-JSON response from backend.'}));
  if(!response.ok)throw new Error(typeof json.detail==='string'?json.detail:`HTTP ${response.status}`);
  return json;
 }finally{clearTimeout(timeout);}
}
function cxOutput(id,data){const element=cx(id);if(!element)return;element.textContent=typeof data==='string'?data:JSON.stringify(data,null,2);}
function cxAlert(message){const toast=cx('toast');if(toast){toast.textContent='COSMOS / '+String(message).slice(0,240);toast.classList.add('show');setTimeout(()=>toast.classList.remove('show'),4500);}}
function cxConfirm(message){return window.confirm('JARVIS COSMOS / DESKTOP APPROVAL\n\n'+message+'\n\nContinue?');}
function cxBtn(root,label,fn){const b=document.createElement('button');b.type='button';b.textContent=label;b.addEventListener('click',async()=>{b.disabled=true;try{await fn();}catch(e){cxAlert(e.message)}finally{b.disabled=false}});root.appendChild(b);return b;}
function cxRow(root,title,subtitle){const row=document.createElement('div');row.className='cx-item';const detail=document.createElement('div');const strong=document.createElement('strong');strong.textContent=title;const small=document.createElement('span');small.textContent=subtitle;detail.append(strong,small);row.appendChild(detail);root.appendChild(row);return row;}
function cxStr(id){return (cx(id)?.value||'').trim();}
function cxFileList(){return cxStr('cxContextFiles').split(/\r?\n/).map(a=>a.trim()).filter(Boolean).slice(0,4);}
function cxJson(id){try{return JSON.parse(cxStr(id));}catch{throw Error('Enter valid JSON in '+id+'.');}}
async function cxReadFile(input,limit=2500000){const file=input.files[0];if(!file)throw Error('Choose an image.');if(file.size>limit)throw Error('Image exceeds 2.5 MB.');return new Promise((resolve,reject)=>{const reader=new FileReader();reader.onload=()=>resolve(String(reader.result));reader.onerror=()=>reject(Error('Cannot read file.'));reader.readAsDataURL(file)});}
function cxNav(view){const button=document.querySelector(`[data-view-link="${view}"]`);if(button)button.click();}
const COSMOS={
 async health(){const data=await cxAPI('/health');cxOutput('cxHealthResult',data);cxOutput('cxTrustHealth',data);await COSMOS.approvalRefresh();},
 async privacy(){cxOutput('cxPrivacyResult',await cxAPI('/privacy'));},
 async trace(){const root=cx('cxTraceList');root.replaceChildren();const data=await cxAPI('/timeline');for(const t of data.items)cxRow(root,t.tool+' / '+t.status,t.at+' · '+t.elapsed+' ms');if(!data.items.length)cxRow(root,'No actions yet','COSMOS logs tool metadata only.');},
 async workspaceList(){const root=cx('cxWorkspaces');root.replaceChildren();const d=await cxAPI('/workspaces');for(const w of d.items){const row=cxRow(root,w.title,w.folder);cxBtn(row,'RESTORE',async()=>{if(!cxConfirm('Restore JARVIS view and layout from '+w.title+'?'))return;const r=await cxAPI('/workspaces/'+encodeURIComponent(w.id)+'/restore','POST',{confirmed:true});cxOutput('cxHealthResult',r);if(r.snapshot?.view)cxNav(r.snapshot.view);});}if(!d.items.length)cxRow(root,'No saved capsules','Save an approved workspace above.');},
 async saveWorkspace(){const view=document.querySelector('.view.active')?.dataset.view||'cosmos';const r=await cxAPI('/workspaces','POST',{title:cxStr('cxWorkspaceName'),folder:cxStr('cxWorkspaceFolder'),snapshot:{view,layout:'default',notes:cxStr('cxWorkspaceNote')}});cxAlert('Workspace capsule saved');cxOutput('cxHealthResult',r);await COSMOS.workspaceList();},
 async sessionSave(){if(!window.jarvisDesktop?.saveCosmosSession)throw Error('Electron desktop app required.');const view=document.querySelector('.view.active')?.dataset.view||'cosmos';const r=await window.jarvisDesktop.saveCosmosSession({view});cxOutput('cxHealthResult',r);},
 async architect(){cxOutput('cxArchitectResult',await cxAPI('/project/plan','POST',{task:cxStr('cxAppTask')}));},
 async testProject(){const d=await cxAPI('/project/static-tests','POST',{folder:cxStr('cxTestFolder')||cxStr('cxWorkspaceFolder')});cxOutput('cxArchitectResult',d);cxOutput('cxTrustHealth',d);},
 async chooseCode(){const path=await window.jarvisDesktop?.pickFile?.();if(path)cx('cxCodePath').value=path;else cxAlert('Electron file chooser unavailable; paste a selected file path.');},
 async suggestCode(){cxPatchToken='';cxOutput('cxCodeResult','Consulting the local Ollama model...');const d=await cxAPI('/pair/suggest','POST',{path:cxStr('cxCodePath'),instructions:cxStr('cxCodeInstruction')});cxPatchToken=d.token;cxOutput('cxCodeResult',d.diff+'\n\n'+d.notice);await COSMOS.approvalRefresh();},
 async applyCode(){if(!cxPatchToken)throw Error('Generate and inspect a patch first.');if(!cxConfirm('APPLY the displayed patch? A local rollback backup will be created.'))return;const d=await cxAPI('/pair/apply','POST',{token:cxPatchToken,confirmed:true});cxPatchToken='';cx('cxRollbackReceipt').value=d.receipt;cxOutput('cxCodeResult',d);await COSMOS.approvalRefresh();},
 async rollbackCode(){const receipt=cxStr('cxRollbackReceipt');if(!cxConfirm('Restore the original content associated with this rollback receipt? Current file hash must still match.'))return;cxOutput('cxCodeResult',await cxAPI('/pair/rollback','POST',{receipt,confirmed:true}));},
 async designCode(){cxDesignToken='';cxOutput('cxDesignResult','Sending your selected still image to locally configured Ollama vision...');const image=await cxReadFile(cx('cxDesignImage'));const d=await cxAPI('/design-to-code','POST',{image,request:cxStr('cxDesignPrompt'),model:cxStr('cxDesignModel')});cxDesignToken=d.token;cxOutput('cxDesignResult',d.html+'\n\n'+d.notice);await COSMOS.approvalRefresh();},
 async exportDesign(){if(!cxDesignToken)throw Error('Generate the image-to-HTML code first.');if(!cxConfirm('Export the unexecuted HTML draft as a local file?'))return;cxOutput('cxDesignResult',await cxAPI('/artifacts/export','POST',{token:cxDesignToken,confirmed:true}));cxDesignToken='';},
 async artifactPreview(){cxArtifactToken='';const d=await cxAPI('/artifacts/preview','POST',{title:cxStr('cxArtifactTitle'),body:cxStr('cxArtifactBody'),kind:cxStr('cxArtifactType')});cxArtifactToken=d.token;cxOutput('cxArtifactResult',d);await COSMOS.approvalRefresh();},
 async artifactExport(){if(!cxArtifactToken)throw Error('Review the artifact first.');if(!cxConfirm('Write this document to your local COSMOS_Artifacts folder?'))return;const d=await cxAPI('/artifacts/export','POST',{token:cxArtifactToken,confirmed:true});cxArtifactToken='';cxOutput('cxArtifactResult',d);},
 async decision(){cxOutput('cxDecisionResult',await cxAPI('/decision','POST',{goal:cxStr('cxDecisionGoal'),options:cxJson('cxDecisionOptions')}));},
 async branchRefresh(){const d=await cxAPI('/branches');for(const select of [cx('cxBranchParent'),cx('cxBranchCurrent')]){const selected=select.value;select.replaceChildren();select.add(new Option(select.id==='cxBranchParent'?'Start fresh':'Select a conversation',''));for(const b of d.branches)select.add(new Option(b.title+' ('+b.id.slice(0,6)+')',b.id));select.value=selected;}},
 async branchCreate(){const d=await cxAPI('/branches','POST',{title:cxStr('cxBranchName'),parent:cxStr('cxBranchParent')||null});await COSMOS.branchRefresh();cx('cxBranchCurrent').value=d.id;cxOutput('cxBranchResult',d);},
 async branchRead(){const id=cxStr('cxBranchCurrent');if(!id)throw Error('Select a branch first.');cxOutput('cxBranchResult',await cxAPI('/branches/'+encodeURIComponent(id)));},
 async branchMessage(){const id=cxStr('cxBranchCurrent');if(!id)throw Error('Select a branch first.');cxOutput('cxBranchResult',await cxAPI('/branches/'+encodeURIComponent(id)+'/messages','POST',{role:'note',body:cxStr('cxBranchText')}));cx('cxBranchText').value='';},
 async chooseContext(){const path=await window.jarvisDesktop?.pickFile?.();if(!path)throw Error('Choose a supported local file using the Electron desktop.');const old=cxStr('cxContextFiles');cx('cxContextFiles').value=old?old+'\n'+path:path;},
 async readClipboard(){if(!window.jarvisDesktop?.readClipboard)throw Error('Electron desktop required for clipboard access.');if(!cxConfirm('Read up to 2000 characters from your local clipboard?'))return;cx('cxContextClipboard').value=(await window.jarvisDesktop.readClipboard()).slice(0,2000);},
 async context(){cxOutput('cxContextResult',await cxAPI('/context','POST',{files:cxFileList(),clipboard:cxStr('cxContextClipboard')}));},
 async delegate(){cxOutput('cxDelegationResult',await cxAPI('/agents/delegate','POST',{task:cxStr('cxDelegationTask'),roles:cxStr('cxDelegationRoles').split(',').map(s=>s.trim()).filter(Boolean).slice(0,4)}));},
 async hubPreview(){cxToolToken='';const tool=cxStr('cxTool');let payload={};if(tool==='review_steps')payload={steps:[{action:'wait',seconds:1}]};const d=await cxAPI('/hub/preview','POST',{tool,payload});cxToolToken=d.token;cxOutput('cxToolResult',d);},
 async hubRun(){if(!cxToolToken)throw Error('Review the tool and permissions first.');if(!cxConfirm('Run this reviewed read-only tool?'))return;cxOutput('cxToolResult',await cxAPI('/hub/run','POST',{token:cxToolToken,confirmed:true}));cxToolToken='';},
 async debug(){cxOutput('cxDebugResult',await cxAPI('/agents/debug','POST',{steps:cxJson('cxDebugSteps')}));},
 async watchCreate(){cxOutput('cxCollaborationResult',await cxAPI('/watches','POST',{folder:cxStr('cxWatchFolder')}));await COSMOS.watchRefresh();},
 async watchRefresh(){const root=cx('cxWatchList');root.replaceChildren();const d=await cxAPI('/watches');for(const w of d.watches){const row=cxRow(root,w.active?'MONITORING':'PAUSED',w.folder);cxBtn(row,w.active?'PAUSE':'ENABLE',async()=>{if(!cxConfirm(`${w.active?'Stop':'Start'} a 12-second metadata-only folder watcher?`))return;await cxAPI('/watches/'+encodeURIComponent(w.id)+'/switch','POST',{confirmed:true,enabled:!w.active});await COSMOS.watchRefresh();});}for(const event of d.events.slice(0,6))cxRow(root,'File change recorded',event.at+' • '+event.change);if(!d.watches.length)cxRow(root,'No folders monitored','Add an approved directory first.');},
 async watchPoll(){if(!cxConfirm('Check opted-in folders for metadata changes now?'))return;cxOutput('cxCollaborationResult',await cxAPI('/watches/poll','POST',{confirmed:true}));await COSMOS.watchRefresh();},
 async approvalRefresh(){const root=cx('cxApprovalList');root.replaceChildren();const d=await cxAPI('/approvals');const pending=d.items.filter(i=>i.status==='pending');cx('cxPendingCount').textContent=String(pending.length);for(const item of d.items.slice(0,18)){const row=cxRow(root,item.summary,item.kind.toUpperCase()+' • '+item.status+' • '+item.created);if(item.status==='pending')cxBtn(row,'DENY',async()=>{if(!cxConfirm('Deny and invalidate this proposed action?'))return;await cxAPI('/approvals/'+encodeURIComponent(item.id)+'/deny','POST',{confirmed:true});await COSMOS.approvalRefresh();});}if(!d.items.length)cxRow(root,'Inbox clear','No COSMOS proposals recorded yet.');},
 async collaboration(){cxOutput('cxCollaborationResult',await cxAPI('/collaboration'));},
 async phoneImport(){if(!cxConfirm('Import remote command requests as review-only local entries? No action will run.'))return;cxOutput('cxCollaborationResult',await cxAPI('/collaboration/import','POST',{confirmed:true}));await COSMOS.approvalRefresh();},
 async overlay(){if(!window.jarvisDesktop?.toggleOverlay)throw Error('Electron desktop required.');cxOutput('cxHealthResult',{overlay_open:await window.jarvisDesktop.toggleOverlay()});},
 async annotation(){if(!window.jarvisDesktop?.openAnnotator)throw Error('Electron desktop required.');if(!cxConfirm('Open a temporary transparent annotation layer over the screen?'))return;cxOutput('cxHealthResult',await window.jarvisDesktop.openAnnotator());},
 focus(){document.body.classList.toggle('omega-focus');cxAlert('Focus mode toggled.');},
 motion(){cxAnim=!cxAnim;document.body.classList.toggle('cx-reduced-motion',!cxAnim);localStorage.setItem('jarvis_cosmos_motion',cxAnim?'on':'off');cxAlert(cxAnim?'Cinematic motion on':'Reduced motion enabled');},
 universeReset(){cxUniverseShift=0;cx('cxUniverseInfo').textContent='NEURAL UNIVERSE RECENTERED';},
 voiceTry(){if(!('speechSynthesis' in window))throw Error('Operating system speech unavailable.');if(!cxConfirm('Speak a short greeting using the operating system voice?'))return;speechSynthesis.cancel();const u=new SpeechSynthesisUtterance('JARVIS COSMOS online. Your intelligence universe awaits.');u.rate=.95;u.onstart=()=>cx('cxAvatarState').textContent='SPEAKING / COSMOS READY';u.onend=()=>cx('cxAvatarState').textContent='VOICE SIGNAL / STANDBY';speechSynthesis.speak(u);},
 voiceStop(){speechSynthesis?.cancel?.();cx('cxAvatarState').textContent='VOICE SIGNAL / STOPPED';},
};
for(const btn of document.querySelectorAll('[data-cx-action]'))btn.addEventListener('click',async()=>{
 const action=btn.dataset.cxAction,fn=COSMOS[action];if(typeof fn!=='function')return;
 btn.disabled=true;const original=btn.textContent;btn.textContent='PROCESSING…';
 try{await fn();}catch(e){cxAlert(e.message);const route={architect:'cxArchitectResult',suggestCode:'cxCodeResult',designCode:'cxDesignResult',artifactPreview:'cxArtifactResult',testProject:'cxArchitectResult'};if(route[action])cxOutput(route[action],'Error: '+e.message);}
 finally{btn.disabled=false;btn.textContent=original;}
});
const CX_NAV_REFRESH={cosmos:'approvalRefresh','cosmos-workshop':'branchRefresh','cosmos-agents':'watchRefresh','cosmos-trust':'health'};
for(const btn of document.querySelectorAll('[data-view-link]')){
 const action=CX_NAV_REFRESH[btn.dataset.viewLink];if(action)btn.addEventListener('click',()=>COSMOS[action]().catch(e=>cxAlert(e.message)));
}
document.addEventListener('jarvis-audio-level',e=>{cxAudio=Math.max(0,Math.min(1,Number(e.detail)||0));});
const cxVoiceElement=cx('voiceStatus');if(cxVoiceElement){new MutationObserver(()=>{const status=(cxVoiceElement.textContent||'').toLowerCase();cxSpeech=status.includes('speaking');const avatar=document.querySelector('.cx-avatar');avatar?.classList.toggle('speaking',cxSpeech);cx('cxAvatarState').textContent=cxSpeech?'SPEAKING / AUDIO LINK ACTIVE':status.includes('listen')?'LISTENING / VOICE LINK ACTIVE':'VOICE SIGNAL / STANDBY';}).observe(cxVoiceElement,{subtree:true,childList:true,characterData:true});}
// All renders are local procedural geometry, never remote telemetry.
const cxCanvas=cx('cxReactor'),cxCtx=cxCanvas?.getContext('2d');
const cxParticles=Array.from({length:180},(_,i)=>({a:i*2.3999632,r:105+Math.random()*150,s:.2+Math.random()*.6}));
function cxDrawReactor(ms){if(!cxCtx)return;const w=cxCanvas.width,h=cxCanvas.height,x=w/2,y=h/2,still=!cxAnim||document.body.classList.contains('q-energy-saver');const t=still?0:ms*.00035;cxCtx.clearRect(0,0,w,h);
 cxCtx.save();cxCtx.translate(x,y);const strength=Math.min(.4,cxAudio*.28+(cxSpeech?.09:0));
 for(let i=0;i<10;i++){const r=110+i*13;cxCtx.beginPath();cxCtx.arc(0,0,r,t*(i%2?-1:1)+i*.44,t*(i%2?-1:1)+i*.44+Math.PI*1.4);cxCtx.lineWidth=i===2?3:1.2;cxCtx.strokeStyle=`rgba(${i%3===0?'122,118,255':'43,216,255'},${.1+((i%3)*.07)+strength})`;cxCtx.stroke();}
 for(let k=0;k<4;k++){cxCtx.save();cxCtx.rotate((k%2?-1:1)*t*.8+k*.9);cxCtx.setLineDash([4,9,13,22]);cxCtx.strokeStyle=k%2?'#4479bb77':'#3be8ff99';cxCtx.lineWidth=2;cxCtx.beginPath();cxCtx.arc(0,0,150+k*23,0,Math.PI*2);cxCtx.stroke();cxCtx.restore();}
 for(const p of cxParticles){const a=p.a+t*p.s;const r=p.r+Math.sin(t*4+p.a)*10;cxCtx.fillStyle=`rgba(102,223,255,${.15+p.s*.65})`;cxCtx.beginPath();cxCtx.arc(Math.cos(a)*r,Math.sin(a)*r*.82,p.s*2,0,Math.PI*2);cxCtx.fill();}
 cxCtx.strokeStyle='#8deaffdd';cxCtx.lineWidth=3+strength*5;cxCtx.beginPath();cxCtx.arc(0,0,96+strength*16,0,Math.PI*2);cxCtx.stroke();cxCtx.shadowColor='#55ccff';cxCtx.shadowBlur=32;cxCtx.fillStyle='rgba(27,137,195,.12)';cxCtx.beginPath();cxCtx.arc(0,0,88+strength*8,0,Math.PI*2);cxCtx.fill();cxCtx.restore();cx('cxCoreState').textContent=cxSpeech?'SYNTHESIZING VOICE':'AWAITING SIGNAL';
}
const cxSpace=cx('cxUniverse'),cxSpaceCtx=cxSpace?.getContext('2d');
const cxNodes=[['COSMOS','cosmos',.50,.53],['PROJECT FORGE','forge',.21,.30],['QUANTUM LAB','quantum-lab',.76,.23],['WORKSHOP','cosmos-workshop',.38,.23],['AGENT NETWORK','cosmos-agents',.80,.57],['MEMORY','memory',.22,.72],['PRIVACY','cosmos-trust',.64,.80],['AI CHAT','chat',.53,.73],['AUTOMATION','automation',.14,.48]];
let cxHitTargets=[];
function cxDrawUniverse(ms){if(!cxSpaceCtx)return;const w=cxSpace.width,h=cxSpace.height,ctx=cxSpaceCtx,t=(!cxAnim||document.body.classList.contains('q-energy-saver'))?0:ms*.00018;ctx.clearRect(0,0,w,h);const grad=ctx.createRadialGradient(w*.5,h*.45,20,w*.5,h*.45,w*.7);grad.addColorStop(0,'#10365b');grad.addColorStop(1,'#071224');ctx.fillStyle=grad;ctx.fillRect(0,0,w,h);
 ctx.lineWidth=1;for(let i=-8;i<=8;i++){ctx.strokeStyle='rgba(52,136,178,.10)';ctx.beginPath();const y=h*.5+i*18;ctx.moveTo(0,y);ctx.lineTo(w,y);ctx.stroke();}
 const pos=cxNodes.map(([name,view,u,v],i)=>{const z=Math.sin(t+i*1.3+cxUniverseShift)*.10;return {name,view,x:w*(u+z*.4),y:h*(v+Math.cos(t+i)*.022),z};});
 for(let i=0;i<pos.length;i++)for(let j=i+1;j<pos.length;j++){const a=pos[i],b=pos[j];if(Math.hypot(a.x-b.x,a.y-b.y)<420){ctx.beginPath();ctx.moveTo(a.x,a.y);ctx.lineTo(b.x,b.y);ctx.strokeStyle='rgba(73,167,216,.16)';ctx.stroke();}}
 cxHitTargets=[];pos.forEach((n,i)=>{const radius= i===0?27:14+n.z*10;ctx.shadowBlur=i===0?25:14;ctx.shadowColor=i===0?'#51edff':'#3c9eff';ctx.fillStyle=i===0?'rgba(40,226,255,.65)':'rgba(24,133,196,.55)';ctx.strokeStyle=i===0?'#a4f5ff':'#58bfe7';ctx.lineWidth=2;ctx.beginPath();ctx.arc(n.x,n.y,radius,0,Math.PI*2);ctx.fill();ctx.stroke();ctx.shadowBlur=0;ctx.fillStyle='#b6ecff';ctx.font=`${i===0?'bold 16px':'bold 11px'} Rajdhani, sans-serif`;ctx.textAlign='center';ctx.fillText(n.name,n.x,n.y+radius+23);cxHitTargets.push({...n,radius:Math.max(radius+20,32)});});
}
function cxSpaceSelect(clientX,clientY){const rect=cxSpace.getBoundingClientRect();const x=(clientX-rect.left)*cxSpace.width/rect.width,y=(clientY-rect.top)*cxSpace.height/rect.height;const node=cxHitTargets.find(n=>Math.hypot(n.x-x,n.y-y)<n.radius);if(node){cx('cxUniverseInfo').textContent='OPENING / '+node.name;cxNav(node.view);}}
cxSpace?.addEventListener('click',e=>cxSpaceSelect(e.clientX,e.clientY));
cxSpace?.addEventListener('keydown',e=>{if(['Enter',' '].includes(e.key)){e.preventDefault();cxNav(cxNodes[(Math.abs(cxUniverseShift)+1)%cxNodes.length][1]);}if(e.key==='ArrowRight'){cxUniverseShift++;cx('cxUniverseInfo').textContent='NETWORK ROTATION '+cxUniverseShift;}});
let cxLastFrame=0;function cxRender(t){if(document.visibilityState==='visible'&&t-cxLastFrame>=(cxAnim?33:500)){cxLastFrame=t;const view=document.querySelector('.view.active')?.dataset.view;if(view==='cosmos'){cxDrawReactor(t);cxDrawUniverse(t);}}requestAnimationFrame(cxRender)}requestAnimationFrame(cxRender);
window.jarvisDesktop?.loadCosmosSession?.().then(s=>{if(s?.view&&document.querySelector(`[data-view-link="${s.view}"]`))cxNav(s.view);}).catch(()=>{});
